"""Tests for the checklist generation service."""

from __future__ import annotations

import pytest

from app.services.checklist_generator import (
    generate_checklist,
    _normalise_code,
    _resolve_visa_key,
    _get_required_docs,
    _get_optional_docs,
    _get_application_steps,
    _get_warnings,
    _COUNTRY_NAMES,
    _SHORT_STAY_DAYS,
    _LONG_STAY_DAYS,
)
from app.models.visa import ChecklistRequest, ChecklistData


# ── Country Code Normalization ─────────────────────────────────────────


class TestNormaliseCode:
    def test_alpha2_usa(self):
        assert _normalise_code("US") == "US"

    def test_alpha2_gb(self):
        assert _normalise_code("GB") == "GB"

    def test_alpha3_usa(self):
        assert _normalise_code("USA") == "US"

    def test_alpha3_gbr(self):
        assert _normalise_code("GBR") == "GB"

    def test_alpha3_ind(self):
        assert _normalise_code("IND") == "IN"

    def test_case_insensitive(self):
        assert _normalise_code("us") == "US"

    def test_unknown_passthrough(self):
        assert _normalise_code("ZZ") == "ZZ"

    def test_alpha3_deu(self):
        assert _normalise_code("DEU") == "DE"

    def test_alpha3_fra(self):
        assert _normalise_code("FRA") == "FR"


# ── Visa Type Resolution ──────────────────────────────────────────────


class TestResolveVisaKey:
    def test_tourist(self):
        assert _resolve_visa_key("tourist") == "tourist"

    def test_visitor_alias(self):
        assert _resolve_visa_key("visitor") == "tourist"

    def test_business(self):
        assert _resolve_visa_key("business") == "business"

    def test_student(self):
        assert _resolve_visa_key("student") == "student"

    def test_study_alias(self):
        assert _resolve_visa_key("study") == "student"

    def test_work(self):
        assert _resolve_visa_key("work") == "work"

    def test_employment_alias(self):
        assert _resolve_visa_key("employment") == "work"

    def test_unknown_defaults_tourist(self):
        assert _resolve_visa_key("astronaut") == "tourist"

    def test_transit(self):
        assert _resolve_visa_key("transit") == "transit"

    def test_medical(self):
        assert _resolve_visa_key("medical") == "medical"

    def test_family(self):
        assert _resolve_visa_key("family") == "family"


# ── Country Name Resolution ────────────────────────────────────────────


class TestCountryNames:
    def test_us(self):
        assert "United States" == _COUNTRY_NAMES.get("US")

    def test_gb(self):
        assert "United Kingdom" == _COUNTRY_NAMES.get("GB")

    def test_ca(self):
        assert "Canada" == _COUNTRY_NAMES.get("CA")

    def test_unknown_returns_none(self):
        assert _COUNTRY_NAMES.get("ZZ") is None


# ── Required Documents ─────────────────────────────────────────────────


class TestRequiredDocs:
    def test_us_tourist(self):
        docs = _get_required_docs("US", "tourist")
        assert len(docs) >= 4
        names = [d["name"] for d in docs]
        assert any("passport" in n.lower() for n in names)

    def test_gb_tourist(self):
        docs = _get_required_docs("GB", "tourist")
        assert len(docs) >= 3

    def test_ca_tourist(self):
        docs = _get_required_docs("CA", "tourist")
        assert len(docs) >= 3

    def test_unknown_country_fallback(self):
        docs = _get_required_docs("ZZ", "tourist")
        assert len(docs) >= 3

    def test_us_student(self):
        docs = _get_required_docs("US", "student")
        assert len(docs) >= 4

    def test_all_docs_have_categories(self):
        for code in ["US", "GB", "CA"]:
            for vt in ["tourist", "business", "student"]:
                docs = _get_required_docs(code, vt)
                for doc in docs:
                    assert "name" in doc
                    assert "category" in doc


# ── Optional Documents ─────────────────────────────────────────────────


class TestOptionalDocs:
    def test_returns_list(self):
        docs = _get_optional_docs("tourist")
        assert isinstance(docs, list)
        assert len(docs) >= 1

    def test_all_have_names(self):
        docs = _get_optional_docs("tourist")
        for doc in docs:
            assert "name" in doc


# ── Application Steps ──────────────────────────────────────────────────


class TestApplicationSteps:
    def test_us_steps(self):
        steps = _get_application_steps("US", "tourist")
        assert len(steps) >= 5
        orders = [s["order"] for s in steps]
        assert orders == sorted(orders)

    def test_gb_steps(self):
        steps = _get_application_steps("GB", "tourist")
        assert len(steps) >= 5

    def test_ca_steps(self):
        steps = _get_application_steps("CA", "tourist")
        assert len(steps) >= 5

    def test_steps_have_descriptions(self):
        steps = _get_application_steps("US", "tourist")
        for step in steps:
            assert step["title"]
            assert step["description"]


# ── Warnings ───────────────────────────────────────────────────────────


class TestWarnings:
    def test_returns_list(self):
        warnings = _get_warnings("US", "IN", "tourist", 14)
        assert isinstance(warnings, list)

    def test_long_stay_warning(self):
        warnings = _get_warnings("US", "IN", "tourist", 200)
        long_warnings = [w for w in warnings if "long" in w["message"].lower() or "duration" in w["message"].lower() or str(_LONG_STAY_DAYS) in w["message"]]
        assert len(long_warnings) >= 1

    def test_schengen_warning(self):
        warnings = _get_warnings("DE", "US", "tourist", 14)
        schengen_warnings = [w for w in warnings if "schengen" in w["message"].lower() or "90" in w["message"]]
        assert len(schengen_warnings) >= 1

    def test_student_visa_warning(self):
        warnings = _get_warnings("US", "IN", "student", 365)
        student_warnings = [w for w in warnings if "student" in w["message"].lower() or "study" in w["message"].lower()]
        assert len(student_warnings) >= 1

    def test_same_country_warning(self):
        warnings = _get_warnings("US", "US", "tourist", 14)
        same_warnings = [w for w in warnings if "own country" in w["message"].lower() or "domestic" in w["message"].lower()]
        assert len(same_warnings) >= 1


# ── Duration Helpers ───────────────────────────────────────────────────


class TestDurationHelpers:
    def test_short_stay_category(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="tourist",
            travel_purpose="Vacation",
            duration_days=7,
        )
        result = generate_checklist(req)
        assert result.profile_summary["stay_category"] == "short_stay"

    def test_long_stay_category(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="tourist",
            travel_purpose="Extended stay",
            duration_days=200,
        )
        result = generate_checklist(req)
        assert result.profile_summary["stay_category"] == "long_stay"

    def test_duration_label_days(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="tourist",
            travel_purpose="Vacation",
            duration_days=14,
        )
        result = generate_checklist(req)
        assert "14" in result.profile_summary["duration_label"]
        assert "day" in result.profile_summary["duration_label"].lower()

    def test_duration_label_singular(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="tourist",
            travel_purpose="Quick trip",
            duration_days=1,
        )
        result = generate_checklist(req)
        assert "1 day" == result.profile_summary["duration_label"]


# ── Full Checklist Generation ──────────────────────────────────────────


class TestGenerateChecklist:
    def test_full_us_tourist(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="tourist",
            travel_purpose="Vacation",
            duration_days=14,
        )
        result = generate_checklist(req)
        assert len(result.required_documents) >= 3
        assert len(result.application_steps) >= 5
        assert result.estimated_processing_time
        assert result.estimated_cost
        assert result.profile_summary["nationality_code"] == "IN"
        assert result.profile_summary["destination_code"] == "US"

    def test_full_gb_tourist(self):
        req = ChecklistRequest(
            nationality="US",
            destination_country="GB",
            visa_type="tourist",
            travel_purpose="Tourism",
            duration_days=10,
        )
        result = generate_checklist(req)
        assert len(result.required_documents) >= 3

    def test_full_ca_student(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="CA",
            visa_type="student",
            travel_purpose="University studies",
            duration_days=365,
        )
        result = generate_checklist(req)
        assert len(result.required_documents) >= 3

    def test_warnings_for_long_stay(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="tourist",
            travel_purpose="Extended vacation",
            duration_days=200,
        )
        result = generate_checklist(req)
        assert len(result.warnings) >= 1

    def test_profile_summary_fields(self):
        req = ChecklistRequest(
            nationality="US",
            destination_country="DE",
            visa_type="business",
            travel_purpose="Conference",
            duration_days=5,
        )
        result = generate_checklist(req)
        p = result.profile_summary
        assert "nationality" in p
        assert "destination" in p
        assert "visa_type" in p
        assert "duration_label" in p
        assert "stay_category" in p

    def test_business_visa_cost(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="business",
            travel_purpose="Conference",
            duration_days=10,
        )
        result = generate_checklist(req)
        assert "$" in result.estimated_cost

    def test_student_visa_processing(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="student",
            travel_purpose="Studies",
            duration_days=365,
        )
        result = generate_checklist(req)
        assert "week" in result.estimated_processing_time.lower()

    def test_is_checklist_data(self):
        req = ChecklistRequest(
            nationality="IN",
            destination_country="US",
            visa_type="tourist",
            travel_purpose="Trip",
            duration_days=7,
        )
        result = generate_checklist(req)
        assert isinstance(result, ChecklistData)
