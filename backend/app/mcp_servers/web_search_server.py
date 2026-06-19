"""Web search tool via Tavily — plain function (no MCP server process needed)."""

import logging
import time

from tavily import TavilyClient

from app.config import get_settings

logger = logging.getLogger(__name__)

_client: TavilyClient | None = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        _client = TavilyClient(api_key=get_settings().tavily_api_key)
    return _client


def web_search(query: str, max_results: int = 5) -> dict:
    """Search the web for up-to-date information.

    Args:
        query: The search query.
        max_results: Number of results to return (1–10, default 5).
    """
    max_results = max(1, min(max_results, 10))
    client = _get_client()

    logger.info("Web search | query='%s' | max_results=%d", query, max_results)
    t0 = time.perf_counter()
    response = client.search(query=query, max_results=max_results, include_answer=True)
    logger.info("Web search completed | elapsed=%.2fs | results=%d",
                time.perf_counter() - t0, len(response.get("results", [])))

    return {
        "answer": response.get("answer", ""),
        "results": [
            {
                "title": r["title"],
                "url": r["url"],
                "content": r["content"],
                "score": round(r.get("score", 0), 4),
            }
            for r in response.get("results", [])
        ],
    }


# MCP-style tool descriptor — consumed by mcp_orchestrator without needing a server process
WEB_SEARCH_TOOLS = [
    {
        "name": "web_search",
        "description": "Search the web for up-to-date information.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query."},
                "max_results": {
                    "type": "integer",
                    "description": "Number of results to return (1–10, default 5).",
                },
            },
            "required": ["query"],
        },
        "fn": web_search,
    }
]
