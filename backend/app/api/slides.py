"""Slide deck generation endpoints."""

import json
import logging
from typing import AsyncGenerator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from app.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Request / response models ─────────────────────────────────────────────────

class DeckSlide(BaseModel):
    id: str
    title: str
    description: str
    slide_type: str = "content"  # "title" | "content" | "section" | "summary"


class SlidesPlanRequest(BaseModel):
    topic: str
    markdown_content: str


class SlidesPlanResponse(BaseModel):
    slides: list[DeckSlide]


class SlidesGenerateRequest(BaseModel):
    topic: str
    slides: list[DeckSlide]


class SlideContent(BaseModel):
    bullets: list[str]
    speaker_notes: str


# ── Helpers ───────────────────────────────────────────────────────────────────

def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


def _make_llm() -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.chat_model,
        base_url=f"{settings.databricks_host}/serving-endpoints",
        api_key=settings.databricks_token,
        max_tokens=4096,
    )


# ── Plan endpoint ─────────────────────────────────────────────────────────────

@router.post("/slides/plan", response_model=SlidesPlanResponse)
async def plan_slides(request: SlidesPlanRequest) -> SlidesPlanResponse:
    """Return a suggested slide structure derived from a research paper."""
    llm = _make_llm()
    structured_llm = llm.with_structured_output(SlidesPlanResponse)

    prompt = (
        f'You are planning a professional PowerPoint presentation on: "{request.topic}"\n\n'
        "The presentation is based on the following research paper:\n\n"
        f"{request.markdown_content[:6000]}\n\n"
        "Create a logical, engaging slide structure with 8-12 slides. Rules:\n"
        "1. The FIRST slide must have slide_type 'title' — it is the title/cover slide.\n"
        "2. Use slide_type 'section' for slides that introduce a major new topic area "
        "(no bullet content, just a divider heading). Use sparingly — 1-2 max.\n"
        "3. Use slide_type 'content' for standard slides with bullet points (most slides).\n"
        "4. The LAST slide must have slide_type 'summary' for key takeaways.\n"
        "5. Give each slide a concise, punchy title (4-7 words).\n"
        "6. Write a 1-2 sentence description of what the slide should cover — this guides "
        "content generation but is NOT shown on the slide itself.\n"
        "7. Slide ids should be 'slide_1', 'slide_2', etc.\n\n"
        "The flow should tell a clear story: context → data insights → qualitative findings "
        "→ external landscape → implications → takeaways."
    )

    try:
        result = await structured_llm.ainvoke(prompt)
        return result
    except Exception as exc:
        logger.exception("Structured output failed for slides plan: %s", exc)
        return SlidesPlanResponse(slides=[
            DeckSlide(id="slide_1", title=request.topic, description="Title slide", slide_type="title"),
            DeckSlide(id="slide_2", title="Overview", description="High-level summary of the topic.", slide_type="content"),
            DeckSlide(id="slide_3", title="Key Findings", description="Main findings from the research.", slide_type="content"),
            DeckSlide(id="slide_4", title="Key Takeaways", description="Summary of conclusions and recommendations.", slide_type="summary"),
        ])


# ── Generate endpoint ─────────────────────────────────────────────────────────

async def _slides_stream(request: SlidesGenerateRequest) -> AsyncGenerator[str, None]:
    llm = _make_llm()
    structured_llm = llm.with_structured_output(SlideContent)
    total = len(request.slides)

    try:
        for idx, slide in enumerate(request.slides):
            yield _sse({
                "type": "slide_start",
                "slide_id": slide.id,
                "slide_title": slide.title,
                "slide_index": idx,
                "total_slides": total,
            })

            # Title slides get a subtitle rather than bullets
            if slide.slide_type == "title":
                prompt = (
                    f'You are creating content for a title slide in a presentation on: "{request.topic}"\n\n'
                    f'Slide title: "{slide.title}"\n'
                    f'Slide purpose: {slide.description}\n\n'
                    "Generate:\n"
                    "- bullets: a list with exactly ONE item — a short, compelling subtitle or tagline "
                    "(max 12 words) that summarises the presentation.\n"
                    "- speaker_notes: 2-3 sentences the presenter can use to open the presentation."
                )
            elif slide.slide_type == "section":
                prompt = (
                    f'You are creating content for a section divider slide in a presentation on: "{request.topic}"\n\n'
                    f'Slide title: "{slide.title}"\n'
                    f'Slide purpose: {slide.description}\n\n'
                    "Generate:\n"
                    "- bullets: a list with exactly ONE item — a single sentence (max 15 words) "
                    "that previews what this section covers.\n"
                    "- speaker_notes: 1-2 sentences to transition into this section."
                )
            elif slide.slide_type == "summary":
                prompt = (
                    f'You are creating content for a key takeaways slide in a presentation on: "{request.topic}"\n\n'
                    f'Slide title: "{slide.title}"\n'
                    f'Slide purpose: {slide.description}\n\n'
                    "Generate:\n"
                    "- bullets: 4-6 concise, punchy takeaway statements (each max 15 words). "
                    "Start each with a strong action verb or key insight.\n"
                    "- speaker_notes: 3-4 sentences that summarise the overall narrative and call to action."
                )
            else:
                prompt = (
                    f'You are creating content for a slide in a presentation on: "{request.topic}"\n\n'
                    f'Slide title: "{slide.title}"\n'
                    f'Slide purpose: {slide.description}\n\n'
                    "Generate:\n"
                    "- bullets: 3-5 concise bullet points (each max 15 words). Each should be a "
                    "standalone insight or data point. No sub-bullets.\n"
                    "- speaker_notes: 3-4 sentences expanding on the bullets that the presenter "
                    "can use to explain the slide in more depth."
                )

            content: SlideContent = await structured_llm.ainvoke(prompt)

            yield _sse({
                "type": "slide_content",
                "slide_id": slide.id,
                "bullets": content.bullets,
                "speaker_notes": content.speaker_notes,
            })

            yield _sse({"type": "slide_done", "slide_id": slide.id})

    except Exception as exc:
        logger.exception("Error in slides stream: %s", exc)
        yield _sse({"type": "error", "message": str(exc)})

    yield _sse({"type": "done"})


@router.post("/slides/generate")
async def generate_slides(request: SlidesGenerateRequest) -> StreamingResponse:
    return StreamingResponse(
        _slides_stream(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
