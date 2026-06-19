"""Collects and dispatches tools across all MCP servers.

Databricks-managed MCP servers (Genie, Vector Search) are called via the
MCP Streamable HTTP transport using plain httpx — no mcp/fastmcp SDK required.

Web search is handled locally as a plain function.

Expected Databricks managed MCP endpoint format:
  Genie:         {host}/api/2.0/mcp/genie/spaces/{space_id}
  Vector Search: {host}/api/2.0/mcp/vector-search/indexes/{index_name}
"""

import json
import logging
import time
import uuid
from typing import Any

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

_SEP = "__"

SERVER_LABELS = {
    "genie": "Databricks Genie",
    "vector": "Vector Search",
    "websearch": "Web Search",
}

SERVER_TAGS = {
    "genie": "database",
    "vector": "vector",
    "websearch": "web",
}

# Remote MCP server configs: name → {url, headers}
_REMOTE_SERVERS: dict[str, dict] = {}

# Local tool registry: server_name → list of tool descriptors (from WEB_SEARCH_TOOLS)
_LOCAL_SERVERS: dict[str, list[dict]] = {}


def init_servers() -> None:
    """Initialise remote and local server registries. Call once at startup."""
    global _REMOTE_SERVERS, _LOCAL_SERVERS

    settings = get_settings()
    host = settings.databricks_host.rstrip("/")
    auth = {"Authorization": f"Bearer {settings.databricks_token}"}

    remotes: dict[str, dict] = {}

    if settings.genie_space_id:
        remotes["genie"] = {
            "url": f"{host}/api/2.0/mcp/genie/{settings.genie_space_id}",
            "headers": auth,
        }
        logger.info("Registered Databricks Genie MCP | space_id=%s", settings.genie_space_id)
    else:
        logger.warning("GENIE_SPACE_ID not set — Genie MCP server will not be available")

    if settings.vector_search_path:
        remotes["vector"] = {
            "url": f"{host}/api/2.0/mcp/ai-search/{settings.vector_search_path}",
            "headers": auth,
        }
        logger.info("Registered Databricks Vector Search MCP | path=%s", settings.vector_search_path)
    else:
        logger.warning("VECTOR_SEARCH_PATH not set — Vector Search MCP server will not be available")

    _REMOTE_SERVERS = remotes

    from app.mcp_servers.web_search_server import WEB_SEARCH_TOOLS
    _LOCAL_SERVERS["websearch"] = WEB_SEARCH_TOOLS
    logger.info("Registered local web search tools")


# ── MCP Streamable HTTP helpers ───────────────────────────────────────────────

def _rpc_payload(method: str, params: dict | None = None) -> dict:
    return {
        "jsonrpc": "2.0",
        "id": str(uuid.uuid4())[:8],
        "method": method,
        "params": params or {},
    }


def _parse_mcp_response(resp: httpx.Response) -> dict:
    """Parse a response that is either plain JSON or an SSE stream."""
    content_type = resp.headers.get("content-type", "")
    if "text/event-stream" in content_type:
        for line in resp.text.splitlines():
            if line.startswith("data:"):
                try:
                    data = json.loads(line[5:].strip())
                    if "result" in data or "error" in data:
                        return data
                except json.JSONDecodeError:
                    pass
        return {"error": "No result found in SSE response"}
    return resp.json()


async def _mcp_call(
    url: str,
    headers: dict,
    method: str,
    params: dict | None = None,
    session_id: str | None = None,
) -> tuple[dict, str | None]:
    """Send one JSON-RPC request to an MCP Streamable HTTP endpoint.
    Returns (parsed_response, session_id_from_response).
    """
    payload = _rpc_payload(method, params)
    req_headers = {
        **headers,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2025-03-26",
    }
    if session_id:
        req_headers["Mcp-Session-Id"] = session_id

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(url, headers=req_headers, json=payload)
        resp.raise_for_status()

    new_session_id = resp.headers.get("Mcp-Session-Id", session_id)
    return _parse_mcp_response(resp), new_session_id


async def _init_mcp_session(url: str, headers: dict) -> str | None:
    """Perform MCP initialize handshake. Returns the session ID if issued."""
    _, session_id = await _mcp_call(url, headers, "initialize", {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {"name": "ai-workbench", "version": "1.0.0"},
    })
    # Fire-and-forget initialized notification
    notify_headers = {
        **headers,
        "Content-Type": "application/json",
        "MCP-Protocol-Version": "2025-03-26",
    }
    if session_id:
        notify_headers["Mcp-Session-Id"] = session_id
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            await client.post(
                url,
                headers=notify_headers,
                json={"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
            )
        except Exception:
            pass
    return session_id


# ── Public API ────────────────────────────────────────────────────────────────

async def list_tools_for_server(server_name: str) -> list[dict]:
    """List raw MCP tool descriptors for one server."""
    # Local server
    if server_name in _LOCAL_SERVERS:
        return _LOCAL_SERVERS[server_name]

    # Remote MCP server
    config = _REMOTE_SERVERS.get(server_name)
    if not config:
        return []

    try:
        session_id = await _init_mcp_session(config["url"], config["headers"])
        result, _ = await _mcp_call(config["url"], config["headers"], "tools/list", session_id=session_id)
        return result.get("result", {}).get("tools", [])
    except Exception as exc:
        logger.error("Failed to list tools for server '%s': %s", server_name, exc)
        return []


async def call_tool(namespaced_name: str, arguments: dict[str, Any]) -> str:
    """Execute a tool and return its result as a string."""
    if _SEP not in namespaced_name:
        logger.error("Malformed tool name: %s", namespaced_name)
        return json.dumps({"error": f"Malformed tool name: {namespaced_name}"})

    server_name, tool_name = namespaced_name.split(_SEP, 1)

    logger.info("Calling tool '%s' | args=%s", namespaced_name, json.dumps(arguments, default=str))
    t0 = time.perf_counter()

    # Local tool
    if server_name in _LOCAL_SERVERS:
        for tool_def in _LOCAL_SERVERS[server_name]:
            if tool_def["name"] == tool_name:
                try:
                    result = tool_def["fn"](**arguments)
                    result_str = json.dumps(result)
                except Exception as exc:
                    result_str = json.dumps({"error": str(exc)})
                logger.info("Tool '%s' completed (local) | elapsed=%.2fs", namespaced_name, time.perf_counter() - t0)
                return result_str
        return json.dumps({"error": f"Local tool '{tool_name}' not found in '{server_name}'"})

    # Remote MCP tool
    config = _REMOTE_SERVERS.get(server_name)
    if config is None:
        return json.dumps({"error": f"Unknown server: {server_name}"})

    try:
        session_id = await _init_mcp_session(config["url"], config["headers"])
        result, _ = await _mcp_call(config["url"], config["headers"], "tools/call", {
            "name": tool_name,
            "arguments": arguments,
        }, session_id=session_id)
        content = result.get("result", {}).get("content", [])
        parts = [item["text"] for item in content if item.get("type") == "text"]
        result_str = "\n".join(parts) if parts else json.dumps(result.get("result", result))
    except Exception as exc:
        result_str = json.dumps({"error": str(exc)})

    logger.info("Tool '%s' completed | elapsed=%.2fs | result_len=%d",
                namespaced_name, time.perf_counter() - t0, len(result_str))
    return result_str


def get_server_label(namespaced_name: str) -> str:
    server_name = namespaced_name.split(_SEP, 1)[0]
    return SERVER_LABELS.get(server_name, server_name)


def get_server_tag(namespaced_name: str) -> str:
    server_name = namespaced_name.split(_SEP, 1)[0]
    return SERVER_TAGS.get(server_name, "unknown")


logger = logging.getLogger(__name__)

# Namespace separator: "<server>__<tool>"
_SEP = "__"

SERVER_LABELS = {
    "genie": "Databricks Genie",
    "vector": "Vector Search",
    "websearch": "Web Search",
}

