"""History API — save and retrieve chat sessions, research papers, slide decks."""

import logging
from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.db.mongo import (
    HistoryType,
    delete_history_item,
    find_slides_by_research_id,
    get_history_item,
    list_history,
    save_history_item,
)

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Request models ────────────────────────────────────────────────────────────

class SaveChatRequest(BaseModel):
    id: str | None = None          # omit to create new; provide to update
    thread_id: str
    title: str
    messages: list[dict[str, Any]]


class SaveResearchRequest(BaseModel):
    id: str | None = None
    topic: str
    plan: list[dict[str, Any]]
    section_contents: dict[str, str]   # section_id → markdown
    synthesis_content: str


class SaveSlidesRequest(BaseModel):
    id: str | None = None
    topic: str
    source_markdown: str
    slides: list[dict[str, Any]]
    slide_states: dict[str, dict[str, Any]]  # slide_id → {bullets, speaker_notes}
    selected_theme: str
    research_id: str | None = None


class HistorySummary(BaseModel):
    id: str
    type: str
    title: str
    created_at: str
    updated_at: str


class SaveResponse(BaseModel):
    id: str


# ── List & get ────────────────────────────────────────────────────────────────

@router.get("/history", response_model=list[HistorySummary])
async def list_history_items(type: Literal["chat", "research", "slides"] | None = None):
    try:
        return await list_history(type)
    except Exception as exc:
        logger.exception("Failed to list history: %s", exc)
        raise HTTPException(status_code=503, detail="History unavailable") from exc


@router.get("/history/slides/by-paper/{research_id}")
async def get_slides_by_paper(research_id: str, topic: str | None = None):
    """Return the most recent slide deck linked to a research paper."""
    try:
        doc = await find_slides_by_research_id(research_id, topic)
    except Exception as exc:
        logger.exception("Failed to lookup slides for paper %s: %s", research_id, exc)
        raise HTTPException(status_code=503, detail="History unavailable") from exc
    if doc is None:
        raise HTTPException(status_code=404, detail="Not found")
    return doc


@router.get("/history/{item_id}")
async def get_history(item_id: str):
    try:
        doc = await get_history_item(item_id)
    except Exception as exc:
        logger.exception("Failed to fetch history item %s: %s", item_id, exc)
        raise HTTPException(status_code=503, detail="History unavailable") from exc
    if doc is None:
        raise HTTPException(status_code=404, detail="Not found")
    return doc


# ── Delete ────────────────────────────────────────────────────────────────────

@router.delete("/history/{item_id}", status_code=204)
async def delete_history(item_id: str):
    try:
        deleted = await delete_history_item(item_id)
    except Exception as exc:
        logger.exception("Failed to delete history item %s: %s", item_id, exc)
        raise HTTPException(status_code=503, detail="History unavailable") from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="Not found")


# ── Save chat ─────────────────────────────────────────────────────────────────

@router.post("/history/chat", response_model=SaveResponse)
async def save_chat(req: SaveChatRequest):
    try:
        item_id = await save_history_item(
            "chat",
            req.title,
            {
                "id": req.id,
                "thread_id": req.thread_id,
                "messages": req.messages,
            },
        )
        return SaveResponse(id=item_id)
    except Exception as exc:
        logger.exception("Failed to save chat: %s", exc)
        raise HTTPException(status_code=503, detail="Could not save history") from exc


# ── Save research ─────────────────────────────────────────────────────────────

@router.post("/history/research", response_model=SaveResponse)
async def save_research(req: SaveResearchRequest):
    try:
        item_id = await save_history_item(
            "research",
            req.topic,
            {
                "id": req.id,
                "topic": req.topic,
                "plan": req.plan,
                "section_contents": req.section_contents,
                "synthesis_content": req.synthesis_content,
            },
        )
        return SaveResponse(id=item_id)
    except Exception as exc:
        logger.exception("Failed to save research: %s", exc)
        raise HTTPException(status_code=503, detail="Could not save history") from exc


# ── Save slides ───────────────────────────────────────────────────────────────

@router.post("/history/slides", response_model=SaveResponse)
async def save_slides(req: SaveSlidesRequest):
    try:
        item_id = await save_history_item(
            "slides",
            req.topic,
            {
                "id": req.id,
                "topic": req.topic,
                "source_markdown": req.source_markdown,
                "slides": req.slides,
                "slide_states": req.slide_states,
                "selected_theme": req.selected_theme,
                "research_id": req.research_id,
            },
        )
        return SaveResponse(id=item_id)
    except Exception as exc:
        logger.exception("Failed to save slides: %s", exc)
        raise HTTPException(status_code=503, detail="Could not save history") from exc
