from __future__ import annotations

import logging

from ..models.chat import ChatMessage, ChatSession
from ..utils.helpers import new_id, utcnow

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# In-memory session store
# ---------------------------------------------------------------------------
_SESSIONS: dict[str, ChatSession] = {}


# ---------------------------------------------------------------------------
# Service functions
# ---------------------------------------------------------------------------


def create_session() -> ChatSession:
    now = utcnow()
    session = ChatSession(
        id=new_id(),
        title="New Conversation",
        messages=[],
        created_at=now,
    )
    _SESSIONS[session.id] = session
    return session


def get_session(session_id: str) -> ChatSession | None:
    return _SESSIONS.get(session_id)


def get_sessions() -> list[ChatSession]:
    return list(_SESSIONS.values())


def send_message(session_id: str, content: str) -> ChatMessage:
    session = _SESSIONS.get(session_id)
    if session is None:
        session = create_session()
        _SESSIONS[session_id] = session

    now = utcnow()
    user_msg = ChatMessage(
        id=new_id(),
        role="user",
        content=content,
        timestamp=now,
    )
    session.messages.append(user_msg)

    # Update title from first user message
    if len(session.messages) == 1:
        session.title = content[:60] + ("..." if len(content) > 60 else "")

    # Lazy imports to avoid circular dependency:
    # chat_service → agents.agent → agents.tools → services → chat_service
    try:
        from ..agents.memory import load_from_chat_messages
        from ..agents.agent import agent_answer

        load_from_chat_messages(session_id, session.messages[:-1])
        result = agent_answer(content, session_id)
        response_text = result["answer"]
    except Exception:
        logger.exception("Agent failed for session %s", session_id)
        response_text = (
            "I encountered an error while searching for relevant information. "
            "Please try again or rephrase your question."
        )

    assistant_msg = ChatMessage(
        id=new_id(),
        role="assistant",
        content=response_text,
        timestamp=utcnow(),
    )
    session.messages.append(assistant_msg)
    return assistant_msg
