"""Collects and dispatches tools across all MCP servers."""

import json
import logging
import time
from typing import Any

from fastmcp import Client

from app.mcp_servers.sql_server import mcp as sql_mcp
from app.mcp_servers.vector_server import mcp as vector_mcp
from app.mcp_servers.web_search_server import mcp as websearch_mcp

logger = logging.getLogger(__name__)

# Namespace separator: "<server>__<tool>"
_SEP = "__"

_SERVERS = {
    "sql": sql_mcp,
    "vector": vector_mcp,
    "websearch": websearch_mcp,
}

SERVER_LABELS = {
    "sql": "Sales Database",
    "vector": "Sentiment Reports",
    "websearch": "Web Search",
}

# Source-type tag shown in the UI
SERVER_TAGS = {
    "sql": "database",
    "vector": "vector",
    "websearch": "web",
}


async def get_all_tools() -> list[dict]:
    """Return all tools from all servers in OpenAI function-calling format."""
    tools: list[dict] = []
    for server_name, server in _SERVERS.items():
        async with Client(server) as client:
            server_tools = await client.list_tools()
            logger.debug("Server '%s' — %d tools: %s", server_name, len(server_tools), [t.name for t in server_tools])
            for tool in server_tools:
                tools.append({
                    "type": "function",
                    "function": {
                        "name": f"{server_name}{_SEP}{tool.name}",
                        "description": (
                            f"[{SERVER_LABELS[server_name]}] {tool.description or ''}"
                        ),
                        "parameters": tool.inputSchema,
                    },
                })
    logger.debug("Total tools loaded: %d", len(tools))
    return tools


async def call_tool(namespaced_name: str, arguments: dict[str, Any]) -> str:
    """Execute a tool and return its result as a string."""
    if _SEP not in namespaced_name:
        logger.error("Malformed tool name: %s", namespaced_name)
        return json.dumps({"error": f"Malformed tool name: {namespaced_name}"})

    server_name, tool_name = namespaced_name.split(_SEP, 1)
    server = _SERVERS.get(server_name)
    if server is None:
        logger.error("Unknown server '%s' for tool '%s'", server_name, namespaced_name)
        return json.dumps({"error": f"Unknown server: {server_name}"})

    logger.info("Dispatching tool '%s' on server '%s' | args=%s", tool_name, server_name, json.dumps(arguments, default=str))
    t0 = time.perf_counter()
    async with Client(server) as client:
        result = await client.call_tool(tool_name, arguments)
    elapsed = time.perf_counter() - t0

    # FastMCP >=2 returns a CallToolResult with a .content list
    items = result.content if hasattr(result, "content") else result
    parts: list[str] = []
    for item in items:
        if hasattr(item, "text"):
            parts.append(item.text)
        else:
            parts.append(str(item))
    result_str = "\n".join(parts)
    logger.info("Tool '%s' completed | elapsed=%.2fs | result_len=%d", namespaced_name, elapsed, len(result_str))
    return result_str


def get_server_label(namespaced_name: str) -> str:
    server_name = namespaced_name.split(_SEP, 1)[0]
    return SERVER_LABELS.get(server_name, server_name)


def get_server_tag(namespaced_name: str) -> str:
    server_name = namespaced_name.split(_SEP, 1)[0]
    return SERVER_TAGS.get(server_name, "unknown")
