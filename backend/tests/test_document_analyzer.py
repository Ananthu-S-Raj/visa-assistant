"""Tests for document analyzer service (regex-based field extraction)."""

from __future__ import annotations

import pytest

from app.services.document_analyzer import (
    analyze,
    check_requirements,
    detect_missing_information,
    extract_information,
    generate_feedback,
    _parse_amount,
)
from tests.sample_data import (
    SAMPLE_PASSPORT_CONTENT,
    SAMPLE_BANK_STATEMENT_CONTENT,
    SAMPLE_INVITATION_LETTER_CONTENT,
    SAMPLE_EMPLOYMENT_LETTER_CONTENT,
    SAMPLE_TRAVEL_INSURANCE_CONTENT,
)


class TestParseAmount:
    def test_simple_number(self):
        assert _parse_amount("1500") == 1500.0

    def test_decimal(self):
        assert _parse_amount("1500.50") == 1500.5

    def test_with_commas(self):
        assert _parse_amount("1,500.00") == 1500.0

    def test_with_currency_symbol(self):
        assert _parse_amount("$5000") == 5000.0

    def test_with_text(self):
        assert _parse_amount("EUR 30000") == 30000.0

    def test_empty_string(self):
        assert _parse_amount("") == 0.0

    def test_garbage(self):
        assert _parse_amount("abc") == 0.0


class TestExtractInformation:
    def test_passport_all_fields(self):
        result = extract_information("passport", SAMPLE_PASSPORT_CONTENT)
        assert result["passport_number"] == "AB1234567"
        assert result["date_of_birth"] is not None
        assert result["nationality"] is not None

    def test_passport_empty_content(self):
        result = extract_information("passport", "")
        assert all(v is None for v in result.values())

    def test_bank_statement(self):
        content = "Ending Balance: 5000\nAccount Holder: John Doe\nBank: National Bank\nStatement Period: 01/01/2025"
        result = extract_information("bank_statement", content)
        assert result["ending_balance"] == "5000"

    def test_unknown_type(self):
        result = extract_information("unknown_type", "some content")
        assert result == {}


class TestCheckRequirements:
    def test_passport_with_content(self):
        extracted = extract_information("passport", SAMPLE_PASSPORT_CONTENT)
        fields = check_requirements("passport", extracted)
        valid_count = sum(1 for f in fields if f.status == "valid")
        assert valid_count >= 1

    def test_passport_empty_content(self):
        fields = check_requirements("passport", {})
        invalid_count = sum(1 for f in fields if f.status == "invalid")
        assert invalid_count >= 1


class TestDetectMissingInformation:
    def test_passport_with_content(self):
        extracted = extract_information("passport", SAMPLE_PASSPORT_CONTENT)
        missing = detect_missing_information("passport", extracted)
        assert isinstance(missing, list)

    def test_passport_empty(self):
        missing = detect_missing_information("passport", {})
        assert len(missing) >= 3


class TestGenerateFeedback:
    def test_with_fields_and_missing(self):
        feedback = generate_feedback("passport", [], ["Passport Number"])
        assert len(feedback) >= 1
        assert any("passport" in f.lower() for f in feedback)

    def test_empty_fields(self):
        feedback = generate_feedback("passport", [], [])
        assert any("no content" in f.lower() for f in feedback)


class TestAnalyzeIntegration:
    def test_passport_full_analysis(self):
        result = analyze("passport", "passport.pdf", SAMPLE_PASSPORT_CONTENT)
        assert result.document_type == "Passport"
        assert result.status in ("complete", "incomplete")
        assert 0 <= result.confidence <= 1
        assert len(result.fields) >= 3

    def test_bank_statement_analysis(self):
        result = analyze("bank_statement", "bank.pdf", SAMPLE_BANK_STATEMENT_CONTENT)
        assert result.document_type == "Bank Statement"
        assert len(result.fields) >= 2

    def test_invitation_letter_analysis(self):
        result = analyze("invitation_letter", "letter.pdf", SAMPLE_INVITATION_LETTER_CONTENT)
        assert result.document_type == "Invitation Letter"

    def test_employment_letter_analysis(self):
        result = analyze("employment_letter", "emp.pdf", SAMPLE_EMPLOYMENT_LETTER_CONTENT)
        assert result.document_type == "Employment Letter"

    def test_travel_insurance_analysis(self):
        result = analyze("travel_insurance", "insurance.pdf", SAMPLE_TRAVEL_INSURANCE_CONTENT)
        assert result.document_type == "Travel Insurance"

    def test_empty_content_low_confidence(self):
        result = analyze("passport", "empty.pdf", "")
        assert result.confidence < 0.5
        assert result.status == "incomplete"
        assert len(result.missing_fields) >= 3

    def test_recommendations_always_present(self):
        result = analyze("passport", "test.pdf", "")
        assert len(result.recommendations) >= 1

    def test_unknown_type(self):
        result = analyze("unknown_doc", "file.pdf", "some content")
        assert result.document_type
        # Unknown types have no requirements defined, so they get "complete" status
        # with 0 fields and high confidence when content is provided
        assert result.status in ("complete", "incomplete")
        assert result.fields == []