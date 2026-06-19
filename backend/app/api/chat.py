"""Streaming chat endpoint — LangGraph ReAct agent with MCP tools."""

import json
import logging
import uuid
from typing import AsyncGenerator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

from app.models.schemas import (
    ChatRequest,
    DoneEvent,
    ErrorEvent,
    TextDeltaEvent,
    ThreadEvent,
    ToolCallEvent,
    ToolResultEvent,
)
from app.services.mcp_orchestrator import get_server_label, get_server_tag

logger = logging.getLogger(__name__)
router = APIRouter()


def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


async def _chat_stream(request: ChatRequest, app_request: Request) -> AsyncGenerator[str, None]:
    graph = app_request.app.state.graph
    thread_id = request.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id, "enabled_sources": request.enabled_sources}, "recursion_limit": 25}

    # Only send the latest user message — LangGraph loads prior history from checkpointer
    latest = request.messages[-1].content
    logger.info("Chat stream | thread_id=%s | message_len=%d", thread_id, len(latest))

    # Emit thread_id first so the frontend can persist it
    yield _sse(ThreadEvent(thread_id=thread_id).model_dump())

    try:
        async for event in graph.astream_events(
            {"messages": [HumanMessage(content=latest)]},
            config=config,
            version="v2",
        ):
            kind = event["event"]

            if kind == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                content = chunk.content
                if content:
                    yield _sse(TextDeltaEvent(content=content).model_dump())

            elif kind == "on_tool_start":
                tool_name: str = event["name"]
                tool_input = event["data"].get("input") or {}
                if not isinstance(tool_input, dict):
                    tool_input = {}
                logger.info("Tool start | %s | input=%s", tool_name, json.dumps(tool_input, default=str))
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
                # ToolNode wraps output in ToolMessage; extract .content if present
                result_str = raw_output.content if hasattr(raw_output, "content") else str(raw_output)
                logger.info("Tool end | %s | result_len=%d | preview=%s", tool_name, len(result_str), result_str[:200])
                yield _sse(
                    ToolResultEvent(
                        tool_call_id=event["run_id"],
                        tool_name=tool_name,
                        result=result_str,
                    ).model_dump()
                )

    except Exception as exc:
        logger.exception("Error in chat stream: %s", exc)
        yield _sse(ErrorEvent(message=str(exc)).model_dump())

    yield _sse(DoneEvent().model_dump())


@router.post("/chat")
async def chat(request: ChatRequest, app_request: Request) -> StreamingResponse:
    return StreamingResponse(
        _chat_stream(request, app_request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
