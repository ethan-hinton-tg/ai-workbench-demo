"""MCP server — consumer sentiment vector index."""

import logging
import time

from fastmcp import FastMCP

from app.vector.store import get_collection

logger = logging.getLogger(__name__)
mcp = FastMCP("vector-server")


@mcp.tool()
def search_sentiment(query: str, n_results: int = 5) -> list[dict]:
    """Search the consumer sentiment vector index using natural language.

    Args:
        query: Natural language search query.
        n_results: Number of results to return (1–20, default 5).
    """
    n_results = max(1, min(n_results, 20))
    collection = get_collection()

    if collection.count() == 0:
        logger.warning("Vector search called but collection is empty")
        return [{"message": "No documents indexed yet. Use add_document to index content first."}]

    logger.info("Vector search | query='%s' | n_results=%d | collection_size=%d", query, n_results, collection.count())
    t0 = time.perf_counter()
    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count()),
        include=["documents", "metadatas", "distances"],
    )
    logger.info("Vector search completed | elapsed=%.2fs | hits=%d", time.perf_counter() - t0, len(results["documents"][0]))

    output = []
    for i, doc in enumerate(results["documents"][0]):
        distance = results["distances"][0][i]
        output.append({
            "rank": i + 1,
            "content": doc,
            "metadata": results["metadatas"][0][i],
            "relevance_score": round(1 - distance, 4),
        })
    return output


@mcp.tool()
def list_documents() -> list[dict]:
    """List all documents currently in the sentiment vector index."""
    collection = get_collection()

    if collection.count() == 0:
        return [{"message": "No documents indexed yet."}]

    results = collection.get(include=["metadatas"], limit=200)
    return [
        {"id": doc_id, "metadata": meta}
        for doc_id, meta in zip(results["ids"], results["metadatas"])
    ]


@mcp.tool()
def add_document(document_id: str, content: str, metadata: dict | None = None) -> dict:
    """Add or update a document in the sentiment vector index.

    Args:
        document_id: Unique identifier for this document.
        content: The full text content to embed and index.
        metadata: Optional key-value metadata (e.g. source, date, category).
    """
    collection = get_collection()
    collection.upsert(
        ids=[document_id],
        documents=[content],
        metadatas=[metadata or {}],
    )
    return {"status": "indexed", "id": document_id, "document_count": collection.count()}
