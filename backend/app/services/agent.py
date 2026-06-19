"""LangGraph ReAct agent backed by MCP tools, with optional MongoDB checkpointing."""

import logging
from typing import Optional

from langchain_core.messages import SystemMessage
from langchain_core.runnables import RunnableLambda, RunnableConfig
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, create_model

from app.config import get_settings
from app.services.mcp_orchestrator import call_tool, list_tools_for_server, SERVER_LABELS
from app.services import mcp_orchestrator

logger = logging.getLogger(__name__)

_SOURCE_DESCRIPTIONS = {
    "genie": "**Databricks Genie** — Ask natural-language questions about your data. "
             "Genie translates your question into SQL and returns the answer with the underlying data.",
    "vector": "**Vector Search** — Semantic search over indexed documents in Databricks Vector Search. "
              "Use this to find relevant content by meaning rather than exact keywords.",
    "websearch": "**Web Search** — Live internet search via Tavily for current news and external information.",
}

# Populated dynamically from the tools each server exposes; used only to
# build the restriction prompt when a source is disabled.
_DISABLED_TOOLS: dict[str, list[str]] = {}


def build_system_prompt(enabled_sources: list[str] | None = None) -> str:
    all_sources = list(_SOURCE_DESCRIPTIONS.keys())
    active = enabled_sources if enabled_sources is not None else all_sources

    active_descs = "\n".join(
        f"{i + 1}. {_SOURCE_DESCRIPTIONS[s]}"
        for i, s in enumerate(s for s in all_sources if s in active)
    )

    disabled = [s for s in all_sources if s not in active]
    restriction = ""
    if disabled:
        disabled_tool_names = [t for s in disabled for t in _DISABLED_TOOLS.get(s, [])]
        if disabled_tool_names:
            restriction = (
                f"\n\nIMPORTANT: Only use tools from the enabled sources above. "
                f"Do NOT call these disabled tools: {', '.join(disabled_tool_names)}."
            )

    return (
        "You are an AI assistant with access to Databricks-powered data tools. "
        "You have access to these data sources via tools:\n\n"
        f"{active_descs}\n\n"
        "Always use the appropriate tools to ground your answers in real data. "
        "Cite which source(s) you used. "
        "Separate paragraphs and distinct thoughts with a blank line. "
        f"Do not use country flag emojis in your responses.{restriction}"
    )


def build_research_section_prompt(
    topic: str,
    section_title: str,
    section_description: str,
    enabled_tools: list[str],
    prior_sections: list[tuple[str, str]],
) -> str:
    """Build the system prompt for writing a single research paper section."""
    all_sources = list(_SOURCE_DESCRIPTIONS.keys())
    active_descs = "\n".join(
        f"- {_SOURCE_DESCRIPTIONS[s]}"
        for s in all_sources if s in enabled_tools
    )

    disabled = [s for s in all_sources if s not in enabled_tools]
    restriction = ""
    if disabled:
        disabled_tools = [t for s in disabled for t in _DISABLED_TOOLS.get(s, [])]
        restriction = (
            f"\n\nIMPORTANT: Only use tools from the enabled sources above. "
            f"Do NOT call these disabled tools: {', '.join(disabled_tools)}."
        )

    prior_text = ""
    if prior_sections:
        prior_text = "\n\n---\nPREVIOUS SECTIONS ALREADY WRITTEN (maintain continuity):\n" + "\n\n".join(
            f"### {title}\n{content}" for title, content in prior_sections
        )

    return (
        f'You are a professional research analyst writing a paper on: "{topic}"\n\n'
        f'You are currently writing the section: "{section_title}"\n'
        f"Section objective: {section_description}\n\n"
        f"Available data sources:\n{active_descs or '(none enabled)'}"
        f"{restriction}\n\n"
        "Instructions:\n"
        "- Write 3-5 paragraphs of professional, flowing prose\n"
        "- Separate each paragraph with a blank line (double newline)\n"
        "- Ground your claims in real data retrieved via tools\n"
        "- Do NOT include a section heading in your output — just the body text\n"
        "- Maintain narrative continuity with previously written sections\n"
        "- Output ONLY the section prose — no preamble, no commentary about what you are going to do, no statements like 'Let me search...' or 'I'll now...' or 'Here is the section:'\n"
        "- Begin your response immediately with the first sentence of the section content"
        f"{prior_text}"
    )


def _dynamic_prompt(state: dict | list, config: RunnableConfig) -> list:
    messages = state.get("messages", []) if isinstance(state, dict) else state
    configurable = config.get("configurable", {})
    override = configurable.get("system_prompt_override")
    if override:
        return [SystemMessage(content=override)] + messages
    enabled = configurable.get("enabled_sources")
    return [SystemMessage(content=build_system_prompt(enabled))] + messages


_TYPE_MAP: dict[str, type] = {
    "string": str,
    "integer": int,
    "number": float,
    "boolean": bool,
    "array": list,
    "object": dict,
}


def _make_tool(server_name: str, tool_name: str, description: str, schema: dict) -> StructuredTool:
    """Wrap an MCP tool as a LangChain StructuredTool."""
    namespaced = f"{server_name}__{tool_name}"
    props = schema.get("properties", {})
    required_fields = set(schema.get("required", []))

    field_defs: dict = {}
    for fname, prop in props.items():
        py_type = _TYPE_MAP.get(prop.get("type", "string"), str)
        if fname in required_fields:
            field_defs[fname] = (py_type, ...)
        else:
            field_defs[fname] = (Optional[py_type], prop.get("default"))

    ArgsModel: type[BaseModel] = create_model(
        f"Args_{server_name}_{tool_name}",
        __base__=BaseModel,
        **field_defs,
    )

    def _make_coroutine(ns: str):
        async def _run(**kwargs) -> str:
            return await call_tool(ns, kwargs)
        return _run

    return StructuredTool.from_function(
        name=namespaced,
        description=description,
        coroutine=_make_coroutine(namespaced),
        args_schema=ArgsModel,
    )


async def build_tools() -> list[StructuredTool]:
    """Load all MCP tools and wrap them as LangChain StructuredTools."""
    all_server_names = (
        list(mcp_orchestrator._REMOTE_SERVERS.keys())
        + list(mcp_orchestrator._LOCAL_SERVERS.keys())
    )
    tools: list[StructuredTool] = []
    for server_name in all_server_names:
        server_tool_names: list[str] = []
        raw_tools = await list_tools_for_server(server_name)
        for mcp_tool in raw_tools:
            tool_name = mcp_tool["name"] if isinstance(mcp_tool, dict) else mcp_tool.name
            description = mcp_tool.get("description", "") if isinstance(mcp_tool, dict) else (mcp_tool.description or "")
            schema = (mcp_tool.get("inputSchema") or {}) if isinstance(mcp_tool, dict) else (mcp_tool.inputSchema or {})
            namespaced = f"{server_name}__{tool_name}"
            lc_tool = _make_tool(
                server_name=server_name,
                tool_name=tool_name,
                description=f"[{SERVER_LABELS[server_name]}] {description}",
                schema=schema,
            )
            tools.append(lc_tool)
            server_tool_names.append(namespaced)
            logger.debug("Registered tool: %s", lc_tool.name)
        _DISABLED_TOOLS[server_name] = server_tool_names
    logger.info("Built %d LangChain tools from MCP servers", len(tools))
    return tools


def build_graph(tools: list[StructuredTool], checkpointer=None):
    """Compile the LangGraph ReAct agent graph with a dynamic per-request system prompt."""
    settings = get_settings()
    llm = ChatOpenAI(
        model=settings.chat_model,
        base_url=f"{settings.databricks_host}/serving-endpoints",
        api_key=settings.databricks_token,
        streaming=True,
        max_tokens=4096,
    )
    graph = create_react_agent(
        model=llm,
        tools=tools,
        prompt=RunnableLambda(_dynamic_prompt),
        checkpointer=checkpointer,
    )
    logger.info("LangGraph ReAct agent compiled | tools=%d | checkpointer=%s",
                len(tools), type(checkpointer).__name__)
    return graph
