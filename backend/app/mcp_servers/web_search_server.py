"""MCP server — web search via Tavily."""

import logging
import time

from fastmcp import FastMCP
from tavily import TavilyClient

from app.config import get_settings

logger = logging.getLogger(__name__)
mcp = FastMCP("websearch-server")

_client: TavilyClient | None = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        _client = TavilyClient(api_key=get_settings().tavily_api_key)
    return _client


@mcp.tool()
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
    response = client.search(
        query=query,
        max_results=max_results,
        include_answer=True,
    )
    logger.info("Web search completed | elapsed=%.2fs | results=%d | has_answer=%s",
                time.perf_counter() - t0, len(response.get("results", [])), bool(response.get("answer")))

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
