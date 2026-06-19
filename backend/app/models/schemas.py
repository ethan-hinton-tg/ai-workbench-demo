from typing import Any, Literal

from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    thread_id: str | None = None  # omit to start a new conversation
    enabled_sources: list[str] | None = None  # e.g. ["sql", "vector"] — None means all


# ── SSE event types sent to the frontend ─────────────────────────────────────

class ThreadEvent(BaseModel):
    type: Literal["thread"] = "thread"
    thread_id: str


class ToolCallEvent(BaseModel):
    type: Literal["tool_call_start"] = "tool_call_start"
    tool_call_id: str
    tool_name: str
    tool_label: str
    tool_tag: str
    arguments: dict[str, Any]


class ToolResultEvent(BaseModel):
    type: Literal["tool_result"] = "tool_result"
    tool_call_id: str
    tool_name: str
    result: str


class TextDeltaEvent(BaseModel):
    type: Literal["text_delta"] = "text_delta"
    content: str


class ThinkingDeltaEvent(BaseModel):
    type: Literal["thinking_delta"] = "thinking_delta"
    content: str


class ErrorEvent(BaseModel):
    type: Literal["error"] = "error"
    message: str


class DoneEvent(BaseModel):
    type: Literal["done"] = "done"


# ── Sources status ────────────────────────────────────────────────────────────

class AddDocumentRequest(BaseModel):
    document_id: str
    content: str
    metadata: dict[str, Any] | None = None
