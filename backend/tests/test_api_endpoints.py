"""Tests for all API endpoints."""

from __future__ import annotations

import pytest


# ── Health Check ────────────────────────────────────────────────────────


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"
        assert "Visa Assistant" in body["service"]

    def test_root_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"


# ── Chat Endpoints ─────────────────────────────────────────────────────


class TestChatEndpoints:
    def test_create_session(self, client):
        resp = client.post("/api/chat/sessions")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        data = body["data"]
        assert "id" in data
        assert data["title"] == "New Conversation"

    def test_list_sessions_empty(self, client):
        resp = client.get("/api/chat/sessions")
        assert resp.status_code == 200
        assert resp.json()["data"] == []

    def test_list_sessions_after_create(self, client):
        client.post("/api/chat/sessions")
        resp = client.get("/api/chat/sessions")
        assert len(resp.json()["data"]) == 1

    def test_get_session_not_found(self, client):
        resp = client.get("/api/chat/sessions/nonexistent-id")
        assert resp.status_code == 404

    def test_get_session_found(self, client):
        create_resp = client.post("/api/chat/sessions")
        session_id = create_resp.json()["data"]["id"]
        resp = client.get(f"/api/chat/sessions/{session_id}")
        assert resp.status_code == 200
        assert resp.json()["data"]["id"] == session_id

    def test_post_message(self, client):
        resp = client.post(
            "/api/chat",
            json={"session_id": "test-sess", "content": "Hello"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["role"] == "assistant"
        assert len(body["data"]["content"]) > 0

    def test_post_message_creates_session_automatically(self, client):
        resp = client.post(
            "/api/chat",
            json={"session_id": "auto-session", "content": "Hi there"},
        )
        assert resp.status_code == 200

    def test_post_message_updates_title(self, client):
        client.post(
            "/api/chat",
            json={"session_id": "title-test", "content": "US visa requirements"},
        )
        resp = client.get("/api/chat/sessions/title-test")
        session = resp.json()["data"]
        assert "US visa" in session["title"]

    def test_post_message_empty_content_rejected(self, client):
        resp = client.post(
            "/api/chat",
            json={"session_id": "s1", "content": ""},
        )
        assert resp.status_code == 422


# ── Checklist Endpoints ────────────────────────────────────────────────


class TestChecklistEndpoint:
    def test_generate_checklist(self, client, sample_checklist_request):
        resp = client.post("/api/generate-checklist", json=sample_checklist_request)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        data = body["data"]
        assert "required_documents" in data
        assert "optional_documents" in data
        assert "application_steps" in data
        assert "warnings" in data
        assert len(data["required_documents"]) > 0

    def test_generate_checklist_profile_summary(self, client, sample_checklist_request):
        resp = client.post("/api/generate-checklist", json=sample_checklist_request)
        profile = resp.json()["data"]["profile_summary"]
        assert profile["nationality_code"] == "IN"
        assert profile["destination_code"] == "US"

    def test_generate_checklist_missing_field(self, client):
        resp = client.post("/api/generate-checklist", json={"nationality": "US"})
        assert resp.status_code == 422


# ── Documents Endpoints ────────────────────────────────────────────────


class TestDocumentsEndpoints:
    def test_get_checklist_default(self, client):
        resp = client.get("/api/documents/checklist")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert len(body["data"]) > 0

    def test_get_checklist_has_expected_items(self, client):
        resp = client.get("/api/documents/checklist")
        names = [item["name"] for item in resp.json()["data"]]
        assert "Valid Passport" in names
        assert "Travel Insurance" in names

    def test_upload_document(self, client):
        checklist = client.get("/api/documents/checklist").json()["data"]
        doc_id = checklist[0]["id"]
        resp = client.post(
            f"/api/documents/upload?document_id={doc_id}",
            files={"file": ("passport.pdf", b"fake content", "application/pdf")},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["uploaded"] is True

    def test_toggle_complete(self, client):
        checklist = client.get("/api/documents/checklist").json()["data"]
        doc_id = checklist[0]["id"]
        resp = client.patch(f"/api/documents/{doc_id}/complete")
        assert resp.status_code == 200
        assert resp.json()["data"]["uploaded"] is True

    def test_toggle_complete_again(self, client):
        checklist = client.get("/api/documents/checklist").json()["data"]
        doc_id = checklist[0]["id"]
        client.patch(f"/api/documents/{doc_id}/complete")
        resp = client.patch(f"/api/documents/{doc_id}/complete")
        assert resp.status_code == 200
        assert resp.json()["data"]["uploaded"] is False

    def test_toggle_complete_not_found(self, client):
        resp = client.patch("/api/documents/nonexistent-id/complete")
        assert resp.status_code == 404

    def test_analyze_document(self, client):
        resp = client.post(
            "/api/documents/analyze",
            json={
                "document_type": "passport",
                "file_name": "passport.pdf",
                "content": "John Doe AB1234567 American 15/06/1990 20/01/2020 19/01/2030",
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["document_type"] == "Passport"

    def test_analyze_document_empty_content(self, client):
        resp = client.post(
            "/api/documents/analyze",
            json={
                "document_type": "passport",
                "file_name": "empty.pdf",
                "content": "",
            },
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["confidence"] < 1.0


# ── Visa Endpoints ─────────────────────────────────────────────────────


class TestVisaEndpoints:
    def test_get_countries(self, client):
        resp = client.get("/api/visa/countries")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert len(body["data"]) >= 8
        codes = [c["code"] for c in body["data"]]
        assert "US" in codes
        assert "GB" in codes

    def test_get_visa_types_us(self, client):
        resp = client.get("/api/visa/countries/US/types")
        assert resp.status_code == 200
        types = resp.json()["data"]
        assert len(types) >= 2
        ids = [v["id"] for v in types]
        assert "us-b1" in ids
        assert "us-b2" in ids

    def test_get_visa_types_empty_country(self, client):
        resp = client.get("/api/visa/countries/ZZ/types")
        assert resp.status_code == 200
        assert resp.json()["data"] == []

    def test_get_requirements_us_b2(self, client):
        resp = client.get("/api/visa/countries/US/types/us-b2/requirements")
        assert resp.status_code == 200
        reqs = resp.json()["data"]
        assert len(reqs) >= 2
        categories = [r["category"] for r in reqs]
        assert "Identity Documents" in categories

    def test_get_requirements_fallback(self, client):
        resp = client.get("/api/visa/countries/US/types/nonexistent/requirements")
        assert resp.status_code == 200
        reqs = resp.json()["data"]
        assert len(reqs) == 1
        assert reqs[0]["category"] == "General Documents"


# ── Application Tracker Endpoints ──────────────────────────────────────


class TestApplicationEndpoints:
    def test_list_applications_empty(self, client):
        resp = client.get("/api/applications")
        assert resp.status_code == 200
        assert resp.json()["data"] == []

    def test_create_application(self, client, sample_application_request):
        resp = client.post("/api/applications", json=sample_application_request)
        assert resp.status_code == 200
        body = resp.json()
        app_data = body["data"]
        assert app_data["country"] == "US"
        assert app_data["visa_type"] == "Tourist"
        assert app_data["status"] == "documents_gathering"
        assert len(app_data["timeline"]) >= 3

    def test_get_application(self, client, sample_application_request):
        create_resp = client.post("/api/applications", json=sample_application_request)
        app_id = create_resp.json()["data"]["id"]
        resp = client.get(f"/api/applications/{app_id}")
        assert resp.status_code == 200
        assert resp.json()["data"]["id"] == app_id

    def test_update_application_status(self, client, sample_application_request):
        create_resp = client.post("/api/applications", json=sample_application_request)
        app_id = create_resp.json()["data"]["id"]
        resp = client.patch(
            f"/api/applications/{app_id}/status",
            json={"status": "submitted"},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["status"] == "submitted"

    def test_list_after_create(self, client, sample_application_request):
        client.post("/api/applications", json=sample_application_request)
        resp = client.get("/api/applications")
        assert len(resp.json()["data"]) == 1


# ── Auth Endpoints ───────────────────────────────────────────────────


class TestAuthEndpoints:
    def test_register_success(self, client):
        resp = client.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "secret123", "full_name": "Test User"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert "token" in body["data"]
        assert body["data"]["user"]["email"] == "test@example.com"

    def test_register_duplicate_email(self, client):
        client.post(
            "/api/auth/register",
            json={"email": "dup@example.com", "password": "secret123", "full_name": "User"},
        )
        resp = client.post(
            "/api/auth/register",
            json={"email": "dup@example.com", "password": "secret456", "full_name": "User2"},
        )
        assert resp.status_code == 409

    def test_login_success(self, client):
        client.post(
            "/api/auth/register",
            json={"email": "login@example.com", "password": "pass123", "full_name": "Login User"},
        )
        resp = client.post(
            "/api/auth/login",
            json={"email": "login@example.com", "password": "pass123"},
        )
        assert resp.status_code == 200
        assert "token" in resp.json()["data"]

    def test_login_wrong_password(self, client):
        client.post(
            "/api/auth/register",
            json={"email": "wrong@example.com", "password": "pass123", "full_name": "User"},
        )
        resp = client.post(
            "/api/auth/login",
            json={"email": "wrong@example.com", "password": "wrongpass"},
        )
        assert resp.status_code == 401

    def test_me_with_token(self, client):
        reg = client.post(
            "/api/auth/register",
            json={"email": "me@example.com", "password": "pass123", "full_name": "Me"},
        )
        token = reg.json()["data"]["token"]
        resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.json()["data"]["user"]["email"] == "me@example.com"

    def test_me_without_token(self, client):
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401
