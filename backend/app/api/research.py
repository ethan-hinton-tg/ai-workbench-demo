"""Research paper generation endpoints."""

import json
import logging
import uuid
from typing import AsyncGenerator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from app.config import get_settings
from app.models.schemas import DoneEvent, ErrorEvent, TextDeltaEvent, ThinkingDeltaEvent, ToolCallEvent, ToolResultEvent
from app.services.agent import build_research_section_prompt
from app.services.mcp_orchestrator import get_server_label, get_server_tag

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Request / response models ─────────────────────────────────────────────────

class ResearchSection(BaseModel):
    id: str
    title: str
    description: str
    enabled_tools: list[str] = ["sql", "vector", "websearch"]


class ResearchPlanRequest(BaseModel):
    topic: str


class ResearchPlanResponse(BaseModel):
    sections: list[ResearchSection]


class ResearchGenerateRequest(BaseModel):
    topic: str
    sections: list[ResearchSection]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


def _make_llm(streaming: bool = False) -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.chat_model,
        base_url=f"{settings.databricks_host}/serving-endpoints",
        api_key=settings.databricks_token,
        streaming=streaming,
        max_tokens=4096,
    )


# ── Plan endpoint ─────────────────────────────────────────────────────────────

@router.post("/research/plan", response_model=ResearchPlanResponse)
async def plan_research(request: ResearchPlanRequest) -> ResearchPlanResponse:
    """Return a suggested paper structure for the given topic."""
    llm = _make_llm()
    structured_llm = llm.with_structured_output(ResearchPlanResponse)

    prompt = (
        f'You are planning a professional research paper on: "{request.topic}"\n\n'
        "Available data sources:\n"
        "- sql: Sales Database (orders, customers, products, regions, revenue trends)\n"
        "- vector: Sentiment Reports (consumer surveys and qualitative sentiment analysis)\n"
        "- websearch: Web Search (live internet search for market intelligence and news)\n\n"
        "Create a well-structured research paper with 4-6 sections. For each section:\n"
        "1. Give it a clear, professional title\n"
        "2. Write a 1-2 sentence description of what the section covers\n"
        "3. Suggest which data sources are most appropriate (sql / vector / websearch)\n\n"
        "Include a logical flow: e.g. introduction → data analysis → qualitative insights → "
        "external context → conclusions. Each section id should be 'sec_1', 'sec_2', etc."
    )

    try:
        result = await structured_llm.ainvoke(prompt)
        return result
    except Exception as exc:
        logger.exception("Structured output failed, returning default plan: %s", exc)
        # Fallback default plan
        return ResearchPlanResponse(sections=[
            ResearchSection(id="sec_1", title="Executive Summary", description="High-level overview of the topic and key findings.", enabled_tools=["websearch"]),
            ResearchSection(id="sec_2", title="Market Overview", description="Quantitative analysis of market data and trends.", enabled_tools=["sql"]),
            ResearchSection(id="sec_3", title="Consumer Sentiment", description="Qualitative analysis of consumer attitudes and perceptions.", enabled_tools=["vector"]),
            ResearchSection(id="sec_4", title="Competitive Landscape", description="External context, competitor activity and industry developments.", enabled_tools=["websearch"]),
            ResearchSection(id="sec_5", title="Conclusions & Recommendations", description="Synthesis of findings and strategic recommendations.", enabled_tools=["sql", "vector", "websearch"]),
        ])


# ── Generate endpoint ─────────────────────────────────────────────────────────

async def _research_stream(
    request: ResearchGenerateRequest,
    app_request: Request,
) -> AsyncGenerator[str, None]:
    graph = app_request.app.state.graph
    prior_sections: list[tuple[str, str]] = []  # (title, content) in order
    total = len(request.sections)

    try:
        # ── Section-by-section generation ────────────────────────────────────
        for idx, section in enumerate(request.sections):
            yield _sse({
                "type": "section_start",
                "section_id": section.id,
                "section_title": section.title,
                "section_index": idx,
                "total_sections": total,
            })

            system_prompt = build_research_section_prompt(
                topic=request.topic,
                section_title=section.title,
                section_description=section.description,
                enabled_tools=section.enabled_tools,
                prior_sections=prior_sections,
            )

            user_message = (
                f"Write the '{section.title}' section of the research paper.\n\n"
                f"Section objective: {section.description}\n\n"
                "Ground your content in data from the available tools. "
                "Write 3-5 paragraphs. Do not include a section heading. "
                "Output ONLY the section prose — no preamble, no commentary, no 'Here is the section:' or similar framing. "
                "Start immediately with the first sentence of the section."
            )

            config = {
                "configurable": {
                    "thread_id": str(uuid.uuid4()),
                    "enabled_sources": section.enabled_tools,
                    "system_prompt_override": system_prompt,
                },
                "recursion_limit": 25,
            }

            # thinking_buffer: text accumulated before/between tool calls — emitted
            # as thinking_delta events when a tool starts or the run ends without tools.
            # last_text_buffer: text after the final tool call — the actual section content.
            # tool_call_seen: tracks whether any tool has been called yet this section.
            thinking_buffer = ""
            last_text_buffer = ""
            tool_call_seen = False

            async for event in graph.astream_events(
                {"messages": [HumanMessage(content=user_message)]},
                config=config,
                version="v2",
            ):
                kind = event["event"]

                if kind == "on_chat_model_stream":
                    chunk = event["data"]["chunk"]
                    content = chunk.content
                    if content:
                        if tool_call_seen:
                            last_text_buffer += content
                        else:
                            thinking_buffer += content

                elif kind == "on_tool_start":
                    # Flush accumulated thinking text before showing the tool card
                    if thinking_buffer.strip():
                        yield _sse(ThinkingDeltaEvent(content=thinking_buffer).model_dump())
                    thinking_buffer = ""
                    # Any new text after this tool will also be thinking until no more tools
                    tool_call_seen = True
                    last_text_buffer = ""  # reset — a new tool means prior inter-tool text is reasoning too

                    tool_name: str = event["name"]
                    tool_input = event["data"].get("input") or {}
                    if not isinstance(tool_input, dict):
                        tool_input = {}
                    yield _sse(
                        ToolCallEvent(
                            tool_call_id=event["run_id"],
                            tool_name=tool_name,
                            tool_label=get_server_label(tool_name),
                            tool_tag=get_server_tag(tool_name),
                            arguments=tool_input,
                        ).model_dump()
                    )

                elif kind == "on_tool_end":
                    tool_name = event["name"]
                    raw_output = event["data"].get("output", "")
                    result_str = raw_output.content if hasattr(raw_output, "content") else str(raw_output)
                    yield _sse(
                        ToolResultEvent(
                            tool_call_id=event["run_id"],
                            tool_name=tool_name,
                            result=result_str,
                        ).model_dump()
                    )

            # If no tools were called, the whole buffer is the final answer
            if not tool_call_seen:
                last_text_buffer = thinking_buffer

            # Strip any leading meta-commentary lines the model emits before the
            # actual prose (e.g. "I now have sufficient data. Let me compose it.").
            # These are short first-person sentences that precede the real content.
            # We walk line-by-line and skip lines at the start that look like
            # reasoning rather than content (short, first-person, end with period).
            _META_PREFIXES = (
                "i ", "let me", "now i", "now let", "i'll", "i've", "i have",
                "i now", "good,", "great,", "perfect,",
            )
            lines = last_text_buffer.strip().splitlines()
            while lines:
                stripped = lines[0].strip()
                lower = stripped.lower()
                is_meta = (
                    len(stripped) < 200
                    and any(lower.startswith(p) for p in _META_PREFIXES)
                )
                if is_meta:
                    lines.pop(0)
                else:
                    break
            section_text = "\n".join(lines).strip()

            if section_text:
                _CHUNK = 150
                for i in range(0, len(section_text), _CHUNK):
                    yield _sse(TextDeltaEvent(content=section_text[i:i + _CHUNK]).model_dump())

            prior_sections.append((section.title, section_text))
            yield _sse({"type": "section_done", "section_id": section.id})

        # ── Final synthesis / review ──────────────────────────────────────────
        yield _sse({"type": "review_start"})

        paper_text = "\n\n".join(f"## {title}\n{content}" for title, content in prior_sections)
        review_prompt = (
            f'You have written a research paper on: "{request.topic}"\n\n'
            f"Here is the complete paper:\n{paper_text}\n\n"
            "Now write a final \"Key Takeaways & Synthesis\" section that:\n"
            "1. Lists 4-6 concise bullet-point takeaways\n"
            "2. Follows with 2-3 paragraphs of narrative synthesis connecting findings across sections\n"
            "Write in professional analytical prose. Do NOT call any data tools."
        )

        review_llm = _make_llm(streaming=True)
        async for chunk in review_llm.astream(review_prompt):
            if chunk.content:
                yield _sse(TextDeltaEvent(content=chunk.content).model_dump())

    except Exception as exc:
        logger.exception("Error in research stream: %s", exc)
        yield _sse(ErrorEvent(message=str(exc)).model_dump())

    yield _sse(DoneEvent().model_dump())


@router.post("/research/generate")
async def generate_research(
    request: ResearchGenerateRequest,
    app_request: Request,
) -> StreamingResponse:
    return StreamingResponse(
        _research_stream(request, app_request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
