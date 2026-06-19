"""Async MongoDB client and history persistence helpers using Motor."""

import logging
from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import get_settings

logger = logging.getLogger(__name__)

_client: AsyncIOMotorClient | None = None


def get_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        settings = get_settings()
        _client = AsyncIOMotorClient(
            settings.mongodb_url,
            serverSelectionTimeoutMS=3000,
            uuidRepresentation="standard",
        )
        logger.info("Motor MongoDB client created: %s", settings.mongodb_url)
    return _client


def get_db() -> AsyncIOMotorDatabase:
    settings = get_settings()
    return get_client()[settings.mongodb_db]


async def close_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None


# ── Collection names ──────────────────────────────────────────────────────────

COLLECTION = "history"

HistoryType = Literal["chat", "research", "slides"]


# ── CRUD helpers ──────────────────────────────────────────────────────────────

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


async def save_history_item(item_type: HistoryType, title: str, data: dict[str, Any]) -> str:
    """Insert or upsert a history item. Returns the item _id."""
    db = get_db()
    item_id = data.get("id") or str(uuid4())
    now = _now()
    doc = {
        "_id": item_id,
        "type": item_type,
        "title": title,
        "created_at": now,
        "updated_at": now,
        **{k: v for k, v in data.items() if k != "id"},
    }
    # Upsert so re-saves update rather than duplicate
    await db[COLLECTION].replace_one({"_id": item_id}, doc, upsert=True)
    return item_id


async def list_history(item_type: HistoryType | None = None, limit: int = 100) -> list[dict]:
    db = get_db()
    query: dict = {}
    if item_type:
        query["type"] = item_type
    cursor = db[COLLECTION].find(query, {"_id": 1, "type": 1, "title": 1, "created_at": 1, "updated_at": 1})
    cursor = cursor.sort("updated_at", -1).limit(limit)
    results = []
    async for doc in cursor:
        doc["id"] = doc.pop("_id")
        results.append(doc)
    return results


async def get_history_item(item_id: str) -> dict | None:
    db = get_db()
    doc = await db[COLLECTION].find_one({"_id": item_id})
    if doc is None:
        return None
    doc["id"] = doc.pop("_id")
    return doc


async def delete_history_item(item_id: str) -> bool:
    db = get_db()
    result = await db[COLLECTION].delete_one({"_id": item_id})
    return result.deleted_count > 0


async def find_slides_by_research_id(research_id: str, topic: str | None = None) -> dict | None:
    """Return the most recent slides document linked to a research paper.

    Falls back to a topic match for decks created before research_id linking was added.
    """
    db = get_db()
    doc = await db[COLLECTION].find_one(
        {"type": "slides", "research_id": research_id},
        sort=[("updated_at", -1)],
    )
    if doc is None and topic:
        doc = await db[COLLECTION].find_one(
            {"type": "slides", "topic": topic},
            sort=[("updated_at", -1)],
        )
    if doc is None:
        return None
    doc["id"] = doc.pop("_id")
    return doc
