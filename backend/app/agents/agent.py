from __future__ import annotations

import logging
from typing import Any, Optional

from langchain_core.messages import SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.tools import BaseTool

from ..utils.config import get_settings
from .memory import VisaChatMessageHistory, get_memory, load_from_chat_messages
from .tools import (
    AGENT_SYSTEM_PROMPT,
    application_tracker,
    document_analyzer,
    document_checklist,
    visa_requirement_search,
)
from ..models.chat import ChatMessage, ChatSession

logger = logging.getLogger(__name__)

# ── Register tools in a list so the agent can enumerate them ────────────

TOOLS: list[BaseTool] = [
    visa_requirement_search,
    document_checklist,
    document_analyzer,
    application_tracker,
]


# ── LLM factory ─────────────────────────────────────────────────────────

_llm_instance: Any = None


def _build_llm_for_agent():
    """Build a ChatOpenAI model with tool-calling, or None for fallback."""
    settings = get_settings()

    if not settings.openai_api_key:
        logger.info("No OPENAI_API_KEY set – agent will use rule-based fallback")
        return None

    try:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            model=settings.openai_model or "gpt-4o-mini",
            openai_api_key=settings.openai_api_key,
            openai_api_base=settings.openai_base_url,
            temperature=0.2,
            timeout=60,
        )
        logger.info("Agent LLM initialised (model=%s)", settings.openai_model)
        return llm
    except Exception:
        logger.exception("Failed to initialise ChatOpenAI for agent")
        return None


def _get_llm():
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = _build_llm_for_agent()
    return _llm_instance


# ── LangGraph / LCEL agent ──────────────────────────────────────────────

def _walk_thought_chain(thought: Any) -> str:
    """Walk a LangGraph AgentAction/AgentFinish tuple and produce readable output."""
    import json

    if isinstance(thought, list):
        return "\n".join(_walk_thought_chain(t) for t in thought)

    # AgentFinish
    if hasattr(thought, "return_values"):
        messages: list[Any] = thought.return_values.get("messages", [])  # type: ignore[union-attr]
        if messages:
            return messages[-1].content if hasattr(messages[-1], "content") else str(messages[-1])
        return str(thought.return_values.get("output", ""))

    # AgentAction
    if hasattr(thought, "tool"):
        return f"[Tool: {thought.tool} with {thought.tool_input}]"  # type: ignore[union-attr]

    return str(thought)


# ── Fallback agent (rule-based tool routing) ────────────────────────────

def _fallback_agent_invoke(user_message: str) -> str:
    """Rule-based routing when no LLM is available."""
    lower = user_message.lower()
    import re
    words = set(re.findall(r"[a-z0-9]+", lower))

    # Priority 1: Application Tracker (most specific phrases first)
    if "application" in words and any(w in words for w in ["create", "new", "start", "track", "status"]):
        if any(w in words for w in ["create", "new", "start"]):
            country = _extract_country(lower)
            visa_type = _extract_visa_type(lower) or "tourist"
            result = application_tracker.invoke({"action": "create", "country": country, "visa_type": visa_type})
            return result + "\n\n_🧰 Tools used: application_tracker_"
        else:
            result = application_tracker.invoke({"action": "status"})
            return result + "\n\n_🧰 Tools used: application_tracker_"

    # Priority 2: Document Analyzer (specific document checks)
    if any(w in lower for w in ["analyze", "analyse", "verify my", "check my passport",
                                 "validate", "bank statement"]):
        doc_name = _extract_document_name(lower, user_message)
        result = document_analyzer.invoke({"uploaded_document": doc_name})
        return result + "\n\n_🧰 Tools used: document_analyzer_"

    # Priority 3: Visa Requirement Search (when country is explicitly mentioned)
    if any(w in lower for w in ["requirement", "fee", "processing time", "eligible", "cost"]) \
       and _extract_country(lower):
        country = _extract_country(lower)
        visa_type = _extract_visa_type(lower) or "tourist"
        result = visa_requirement_search.invoke({"country": country, "visa_type": visa_type})
        return result + "\n\n_🧰 Tools used: visa_requirement_search_"

    # Priority 4: Document Checklist
    if any(w in lower for w in ["document checklist", "what document", "need to prepare",
                                 "what do i need", "upload"]):
        profile = _extract_profile(lower, user_message)
        result = document_checklist.invoke({"traveler_profile": profile, "visa_type": _extract_visa_type(lower) or "tourist"})
        return result + "\n\n_🧰 Tools used: document_checklist_"

    # Priority 5: Broad visa question with country mention
    if _extract_country(lower) and any(w in lower for w in ["visa", "tourist", "student", "work"]):
        country = _extract_country(lower)
        visa_type = _extract_visa_type(lower) or "tourist"
        result = visa_requirement_search.invoke({"country": country, "visa_type": visa_type})
        return result + "\n\n_🧰 Tools used: visa_requirement_search_"

    # Priority 6: Document passport/photo/checklist check
    if any(w in lower for w in ["passport", "photograph", "photo", "checklist"]):
        doc_name = _extract_document_name(lower, user_message)
        if any(w in lower for w in ["analyze", "analyse", "verify", "validate", "check"]):
            result = document_analyzer.invoke({"uploaded_document": doc_name})
            return result + "\n\n_🧰 Tools used: document_analyzer_"
        else:
            profile = _extract_profile(lower, user_message)
            result = document_checklist.invoke({"traveler_profile": profile, "visa_type": _extract_visa_type(lower) or "tourist"})
            return result + "\n\n_🧰 Tools used: document_checklist_"

    # Priority 7: Generic document matching
    if any(w in words for w in ["document", "documents"]):
        profile = _extract_profile(lower, user_message)
        result = document_checklist.invoke({"traveler_profile": profile, "visa_type": _extract_visa_type(lower) or "tourist"})
        return result + "\n\n_🧰 Tools used: document_checklist_"

    # Fallback to RAG
    from ..rag.rag_chain import answer_with_rag
    result = answer_with_rag(user_message)
    answer = result["answer"]
    return answer + "\n\n_🧰 Tools used: RAG knowledge base_"


# ── Agent executor ──────────────────────────────────────────────────────

_agent_instance: Any = None


def _build_agent_executor():
    """Build a LangGraph agent executor or return None for fallback."""
    llm = _get_llm()
    if llm is None:
        return None

    try:
        from langgraph.prebuilt import create_react_agent

        # Determine the correct parameter name for the version installed.
        # LangGraph >= 1.0 uses 'prompt'; older versions use 'state_modifier'.
        import inspect
        _sig = inspect.signature(create_react_agent)

        if "prompt" in _sig.parameters:
            agent = create_react_agent(
                model=llm,
                tools=TOOLS,
                prompt=AGENT_SYSTEM_PROMPT,
            )
        else:
            agent = create_react_agent(
                model=llm,
                tools=TOOLS,
                state_modifier=AGENT_SYSTEM_PROMPT,
            )
        logger.info("LangGraph agent executor created with %d tool(s)", len(TOOLS))
        return agent
    except ImportError:
        logger.warning("langgraph not installed – falling back to rule-based agent")
        return None
    except Exception:
        logger.exception("Failed to build agent executor")
        return None


def get_agent_executor():
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = _build_agent_executor()
    return _agent_instance


# ── Public entrypoint ───────────────────────────────────────────────────


def agent_answer(user_message: str, session_id: str | None = None) -> dict:
    """Route the user's question through the agent.

    Returns
    -------
    dict with keys:
        answer     – the generated response text
        tools_used – list of tools that were invoked
    """
    executor = get_agent_executor()

    if executor is not None:
        # LangGraph agent with tool calling
        try:
            memory = get_memory(session_id or "default")
            config: RunnableConfig = {"configurable": {"session_id": session_id or "default"}}

            history = memory.messages.copy()
            history.append(SystemMessage(content=AGENT_SYSTEM_PROMPT))
            from langchain_core.messages import HumanMessage

            history.append(HumanMessage(content=user_message))

            result = executor.invoke({"messages": history}, config)

            # Extract the final answer from the output messages
            output_messages = result.get("messages", [])
            if output_messages:
                final = output_messages[-1]
                answer = final.content if hasattr(final, "content") else str(final)
            else:
                answer = str(result.get("output", ""))

            # Track tools used from intermediate steps
            tools_used = []
            for msg in output_messages:
                if hasattr(msg, "additional_kwargs") and "tool_calls" in msg.additional_kwargs:
                    for tc in msg.additional_kwargs["tool_calls"]:
                        if isinstance(tc, dict) and "name" in tc:
                            tools_used.append(tc["name"])
            tools_used = list(dict.fromkeys(tools_used))

            # Append tool usage info
            if tools_used:
                answer += f"\n\n_🧰 Tools used: {', '.join(tools_used)}_"
            else:
                answer += "\n\n_🧰 Tools used: RAG knowledge base_"

            return {"answer": answer, "tools_used": tools_used}

        except Exception:
            logger.exception("LangGraph agent failed – falling back to rule-based")
            return _run_fallback(user_message)

    # Fallback to rule-based agent
    return _run_fallback(user_message)


def _run_fallback(user_message: str) -> dict:
    """Run the rule-based fallback when no LLM-based agent is available."""
    answer = _fallback_agent_invoke(user_message)

    # Determine which tool was used from the answer
    tools_used = []
    marker = "🧰 Tools used:"
    if marker in answer:
        parts = answer.split(marker)
        if len(parts) > 1:
            tools_used = [t.strip().strip("_") for t in parts[-1].split(",") if t.strip()]
        answer = answer.rsplit(f"\n\n_{marker}", 1)[0]

    return {"answer": answer, "tools_used": tools_used}


# ── Extraction helpers for fallback ─────────────────────────────────────

_COUNTRIES = [
    "united states", "usa", "us", "america",
    "united kingdom", "uk", "gb", "britain",
    "canada", "australia", "germany", "france",
    "india", "japan", "china", "schengen",
]
_VISA_TYPES = [
    "tourist", "visitor", "student", "study", "work", "employment",
    "business", "family", "transit", "medical",
]

# Acronyms should stay uppercase; everything else gets title case
_ACRONYMS = {"us", "usa", "uk", "gb"}


def _format_country_name(name: str) -> str:
    if name in _ACRONYMS:
        return name.upper()
    return name.title()


def _extract_country(lower: str) -> str | None:
    for name in _COUNTRIES:
        if name in lower:
            return _format_country_name(name)
    return None


def _extract_visa_type(lower: str) -> str | None:
    for vt in _VISA_TYPES:
        if vt in lower:
            return vt
    return None


def _extract_profile(lower: str, original: str) -> str:
    words = original.split()
    # Return original message as the profile context
    return original[:200]


def _extract_document_name(lower: str, original: str) -> str:
    docs = ["passport", "photograph", "photo", "bank statement", "bank",
            "invitation letter", "letter", "insurance", "employment letter",
            "tax return", "accommodation", "flight", "itinerary"]
    for doc in docs:
        if doc in lower:
            return doc.title()
    return original[:100]
