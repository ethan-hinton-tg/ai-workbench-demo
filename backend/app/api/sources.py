"""Data source status endpoints for Databricks managed MCP sources."""

import logging

import httpx
from fastapi import APIRouter

from app.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/sources/status")
async def get_sources_status() -> dict:
    """Return connectivity status for each configured data source."""
    settings = get_settings()
    host = settings.databricks_host.rstrip("/")
    headers = {"Authorization": f"Bearer {settings.databricks_token}"}

    # Genie — probe the space endpoint
    genie_status: dict
    if not settings.genie_space_id:
        genie_status = {"connected": False, "error": "GENIE_SPACE_ID not configured"}
    else:
        try:
            resp = httpx.get(
                f"{host}/api/2.0/genie/spaces/{settings.genie_space_id}",
                headers=headers,
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                genie_status = {
                    "connected": True,
                    "space_id": settings.genie_space_id,
                    "title": data.get("title", ""),
                }
            else:
                genie_status = {"connected": False, "error": f"HTTP {resp.status_code}"}
        except Exception as exc:
            genie_status = {"connected": False, "error": str(exc)}

    # Vector Search — probe via MCP initialize (POST only; GET returns 405)
    vector_status: dict
    if not settings.vector_search_path:
        vector_status = {"connected": False, "error": "VECTOR_SEARCH_PATH not configured"}
    else:
        try:
            resp = httpx.post(
                f"{host}/api/2.0/mcp/ai-search/{settings.vector_search_path}",
                headers={**headers, "Content-Type": "application/json", "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2025-03-26"},
                json={"jsonrpc": "2.0", "id": "probe", "method": "initialize", "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "ai-workbench", "version": "1.0.0"}}},
                timeout=10,
            )
            if resp.status_code in (200, 201):
                vector_status = {
                    "connected": True,
                    "path": settings.vector_search_path,
                }
            else:
                vector_status = {"connected": False, "error": f"HTTP {resp.status_code}"}
        except Exception as exc:
            vector_status = {"connected": False, "error": str(exc)}

    return {
        "genie": genie_status,
        "vector": vector_status,
        "websearch": {"connected": True, "provider": "Tavily"},
    }

