"""Tests for the agent tools (LangChain @tool functions)."""

from __future__ import annotations

import pytest

from app.agents.tools import (
    _resolve_country_code,
    _matches_visa,
    _status_emoji,
    application_tracker,
    document_analyzer,
    document_checklist,
    visa_requirement_search,
)
from app.services import visa_service


# ── Helper functions ───────────────────────────────────────────────────


class TestResolveCountryCode:
    def test_united_states(self):
        assert _resolve_country_code("United States") == "US"

    def test_usa(self):
        assert _resolve_country_code("usa") == "US"

    def test_uk(self):
        assert _resolve_country_code("UK") == "GB"

    def test_canada(self):
        assert _resolve_country_code("canada") == "CA"

    def test_unknown_passthrough(self):
        assert _resolve_country_code("mars") == "MARS"

    def test_germany(self):
        assert _resolve_country_code("germany") == "DE"

    def test_france(self):
        assert _resolve_country_code("France") == "FR"

    def test_australia(self):
        assert _resolve_country_code("australia") == "AU"


class TestMatchesVisa:
    def test_match_by_name(self):
        vt = visa_service.get_visa_types("US")[0]  # B-1
        assert _matches_visa(vt, "business")

    def test_no_match(self):
        vt = visa_service.get_visa_types("US")[0]
        assert not _matches_visa(vt, "student work permit")

    def test_match_by_description(self):
        vt = visa_service.get_visa_types("US")[1]  # B-2
        assert _matches_visa(vt, "tourist")


class TestStatusEmoji:
    def test_approved(self):
        assert _status_emoji("approved") == "✅"

    def test_rejected(self):
        assert _status_emoji("rejected") == "❌"

    def test_documents_gathering(self):
        assert _status_emoji("documents_gathering") == "📋"

    def test_unknown_status(self):
        assert _status_emoji("mystery") == "📄"


# ── visa_requirement_search tool ───────────────────────────────────────


class TestVisaRequirementSearch:
    def test_search_us_tourist(self):
        result = visa_requirement_search.invoke({"country": "United States", "visa_type": "tourist"})
        assert "B-2 Tourist" in result or "Tourist" in result
        assert "Requirements" in result

    def test_search_gb_visitor(self):
        result = visa_requirement_search.invoke({"country": "United Kingdom", "visa_type": "visitor"})
        assert "Visitor" in result

    def test_search_no_match(self):
        result = visa_requirement_search.invoke({"country": "United States", "visa_type": "astronaut"})
        assert "couldn't find" in result.lower() or "available" in result.lower()

    def test_search_canada_tourist(self):
        result = visa_requirement_search.invoke({"country": "Canada", "visa_type": "tourist"})
        assert "Canada" in result

    def test_search_by_code(self):
        result = visa_requirement_search.invoke({"country": "US", "visa_type": "student"})
        assert "F-1" in result or "Student" in result


# ── document_checklist tool ────────────────────────────────────────────


class TestDocumentChecklist:
    def test_basic_checklist(self):
        result = document_checklist.invoke({
            "traveler_profile": "Indian tourist visiting for vacation",
            "visa_type": "tourist",
        })
        assert "Document Checklist" in result
        assert "Required Documents" in result

    def test_student_checklist_has_tips(self):
        result = document_checklist.invoke({
            "traveler_profile": "University student going to study",
            "visa_type": "student",
        })
        assert "Personalised Tips" in result
        assert "acceptance letter" in result.lower()

    def test_business_checklist_has_tips(self):
        result = document_checklist.invoke({
            "traveler_profile": "Business employee attending conference",
            "visa_type": "business",
        })
        assert "employer" in result.lower()

    def test_family_checklist_has_tips(self):
        result = document_checklist.invoke({
            "traveler_profile": "Family visit to relatives",
            "visa_type": "family",
        })
        assert "invitation letter" in result.lower()

    def test_checklist_items_present(self):
        result = document_checklist.invoke({
            "traveler_profile": "General traveler",
            "visa_type": "tourist",
        })
        assert "- [ ]" in result


# ── document_analyzer tool ─────────────────────────────────────────────


class TestDocumentAnalyzer:
    def test_analyze_passport(self):
        result = document_analyzer.invoke({"uploaded_document": "passport"})
        assert "Passport" in result
        assert "Status" in result

    def test_analyze_bank_statement(self):
        result = document_analyzer.invoke({"uploaded_document": "bank statement"})
        assert "Bank Statement" in result

    def test_analyze_invitation_letter(self):
        result = document_analyzer.invoke({"uploaded_document": "invitation letter"})
        assert "Invitation Letter" in result

    def test_analyze_employment_letter(self):
        result = document_analyzer.invoke({"uploaded_document": "employment letter"})
        assert "Employment Letter" in result

    def test_analyze_travel_insurance(self):
        result = document_analyzer.invoke({"uploaded_document": "travel insurance"})
        assert "Travel Insurance" in result

    def test_analyze_unknown_document(self):
        result = document_analyzer.invoke({"uploaded_document": "birth certificate"})
        assert "don't have specific validation" in result.lower() or "Supported" in result

    def test_analyze_bank_keyword(self):
        result = document_analyzer.invoke({"uploaded_document": "bank"})
        assert "Bank Statement" in result


# ── application_tracker tool ───────────────────────────────────────────


class TestApplicationTracker:
    def test_status_no_applications(self):
        result = application_tracker.invoke({"action": "status"})
        assert "don't have any" in result.lower() or "not yet" in result.lower()

    def test_create_application(self):
        result = application_tracker.invoke({
            "action": "create",
            "country": "United States",
            "visa_type": "Tourist",
        })
        assert "Application Created" in result
        assert "Tourist" in result

    def test_create_then_status(self):
        application_tracker.invoke({
            "action": "create",
            "country": "UK",
            "visa_type": "Student",
        })
        result = application_tracker.invoke({"action": "status"})
        assert "Student" in result
        assert "GB" in result

    def test_unknown_action(self):
        result = application_tracker.invoke({"action": "delete"})
        assert "Unknown action" in result

    def test_create_without_country(self):
        result = application_tracker.invoke({
            "action": "create",
            "country": None,
            "visa_type": "Tourist",
        })
        assert "provide both" in result.lower()


# ── Fallback Agent ─────────────────────────────────────────────────────


class TestFallbackAgent:
    def test_visa_question_routes_to_search(self):
        from app.agents.agent import _fallback_agent_invoke

        result = _fallback_agent_invoke("What are the visa requirements for the US?")
        assert len(result) > 0

    def test_document_checklist_route(self):
        from app.agents.agent import _fallback_agent_invoke

        result = _fallback_agent_invoke("What documents do I need to prepare?")
        assert len(result) > 0

    def test_analyze_document_route(self):
        from app.agents.agent import _fallback_agent_invoke

        result = _fallback_agent_invoke("Can you analyze my passport?")
        assert len(result) > 0

    def test_create_application_route(self):
        from app.agents.agent import _fallback_agent_invoke

        result = _fallback_agent_invoke("Create a new application for the US tourist visa")
        assert len(result) > 0

    def test_status_check_route(self):
        from app.agents.agent import _fallback_agent_invoke

        result = _fallback_agent_invoke("Check my application status")
        assert len(result) > 0

    def test_generic_fallback_to_rag(self):
        from app.agents.agent import _fallback_agent_invoke

        result = _fallback_agent_invoke("Tell me about travel safety tips")
        assert len(result) > 0


class TestExtractionHelpers:
    def test_extract_country(self):
        from app.agents.agent import _extract_country

        assert _extract_country("visa for the united states") == "United States"
        assert _extract_country("uk visa") == "UK"
        assert _extract_country("canada tourist") == "Canada"
        assert _extract_country("no country mentioned") is None

    def test_extract_visa_type(self):
        from app.agents.agent import _extract_visa_type

        assert _extract_visa_type("tourist visa") == "tourist"
        assert _extract_visa_type("student visa") == "student"
        assert _extract_visa_type("work permit") == "work"
        assert _extract_visa_type("no type here") is None

    def test_extract_document_name(self):
        from app.agents.agent import _extract_document_name

        assert "Passport" in _extract_document_name("check my passport", "check my passport")
        assert "Bank" in _extract_document_name("bank statement", "bank statement")
