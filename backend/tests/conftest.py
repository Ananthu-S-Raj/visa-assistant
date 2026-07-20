"""Shared fixtures for the backend test suite."""

from __future__ import annotations

import os
from typing import Generator
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

os.environ["OPENAI_API_KEY"] = ""
os.environ["CHROMA_PERSIST_DIR"] = "/tmp/test_chroma"

from app.main import app
from app.services import chat_service, visa_service, document_service
from app.agents import memory as agent_memory


@pytest.fixture(autouse=True)
def _clear_stores():
    """Reset all in-memory stores between tests."""
    chat_service._SESSIONS.clear()
    visa_service._APPLICATIONS.clear()
    document_service._CHECKLISTS.clear()
    agent_memory._message_histories.clear()
    yield
    chat_service._SESSIONS.clear()
    visa_service._APPLICATIONS.clear()
    document_service._CHECKLISTS.clear()
    agent_memory._message_histories.clear()


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient."""
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture()
def sample_checklist_request() -> dict:
    return {
        "nationality": "IN",
        "destination_country": "US",
        "visa_type": "tourist",
        "travel_purpose": "Vacation and sightseeing",
        "duration_days": 14,
    }


@pytest.fixture()
def sample_chat_request() -> dict:
    return {"session_id": "test-session-1", "content": "What documents do I need for a US tourist visa?"}


@pytest.fixture()
def sample_application_request() -> dict:
    return {"country": "US", "visa_type": "Tourist"}
