from datetime import datetime

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    id: str
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str
    timestamp: datetime


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1, max_length=10000)


class ChatSession(BaseModel):
    id: str
    title: str
    messages: list[ChatMessage] = []
    created_at: datetime


class ChatResponse(BaseModel):
    success: bool = True
    data: ChatMessage


class ChatSessionResponse(BaseModel):
    success: bool = True
    data: ChatSession | list[ChatSession]
