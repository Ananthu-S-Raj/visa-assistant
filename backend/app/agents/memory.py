from __future__ import annotations

import logging
from typing import Any

from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from ..models.chat import ChatMessage as ChatMessageModel
from ..utils.helpers import utcnow

logger = logging.getLogger(__name__)

# ── In-memory store ─────────────────────────────────────────────────────

_message_histories: dict[str, VisaChatMessageHistory] = {}


# ── LangChain-compatible history class ──────────────────────────────────


class VisaChatMessageHistory(BaseChatMessageHistory):
    """Stores conversation history for a single session.

    This implements LangChain's ``BaseChatMessageHistory`` so it can be
    plugged directly into ``RunnableWithMessageHistory`` or agent memory.
    """

    def __init__(self, session_id: str) -> None:
        self.session_id = session_id
        self._messages: list[Any] = []

    @property
    def messages(self) -> list[Any]:
        return self._messages

    def add_user_message(self, message: str) -> None:
        self._messages.append(HumanMessage(content=message))

    def add_ai_message(self, message: str) -> None:
        self._messages.append(AIMessage(content=message))

    def add_message(self, message: Any) -> None:
        self._messages.append(message)

    def clear(self) -> None:
        self._messages.clear()


def get_memory(session_id: str) -> VisaChatMessageHistory:
    """Return (or create) the message history for *session_id*."""
    if session_id not in _message_histories:
        _message_histories[session_id] = VisaChatMessageHistory(session_id)
    return _message_histories[session_id]


def remove_memory(session_id: str) -> None:
    """Delete a session's history."""
    _message_histories.pop(session_id, None)


# ── Sync conversation history from chat model messages ──────────────────


def load_from_chat_messages(
    session_id: str,
    messages: list[ChatMessageModel],
) -> VisaChatMessageHistory:
    """Populate memory from the app's ``ChatMessage`` model list."""
    memory = get_memory(session_id)
    if memory.messages:
        return memory

    for msg in messages:
        if msg.role == "user":
            memory.add_user_message(msg.content)
        else:
            memory.add_ai_message(msg.content)

    return memory
