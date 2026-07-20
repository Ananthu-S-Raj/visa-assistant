from fastapi import APIRouter

from ..models.chat import ChatRequest, ChatResponse, ChatSessionResponse
from ..services import chat_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def post_message(body: ChatRequest):
    msg = chat_service.send_message(body.session_id, body.content)
    return ChatResponse(data=msg)


@router.post("/sessions", response_model=ChatSessionResponse)
def create_session():
    session = chat_service.create_session()
    return ChatSessionResponse(data=session)


@router.get("/sessions", response_model=ChatSessionResponse)
def list_sessions():
    sessions = chat_service.get_sessions()
    return ChatSessionResponse(data=sessions)


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
def get_session(session_id: str):
    session = chat_service.get_session(session_id)
    if session is None:
        from ..utils.errors import NotFoundError
        raise NotFoundError(f"Session {session_id} not found")
    return ChatSessionResponse(data=session)
