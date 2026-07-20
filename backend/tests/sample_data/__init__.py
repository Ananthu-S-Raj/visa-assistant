"""Sample test data for the backend test suite."""

from __future__ import annotations

from datetime import datetime, timezone

from app.models.chat import ChatMessage, ChatSession
from app.models.visa import (
    ChecklistApplicationStep,
    ChecklistData,
    ChecklistDocument,
    ChecklistRequest,
    ChecklistWarning,
    TimelineEvent,
    VisaApplication,
    VisaCountry,
    VisaRequirement,
    VisaType,
)
from app.models.document import (
    AnalyzedField,
    DocumentAnalysisResult,
    DocumentChecklistItem,
)


def make_chat_message(
    role: str = "user",
    content: str = "Hello",
    msg_id: str = "msg-001",
) -> ChatMessage:
    return ChatMessage(
        id=msg_id,
        role=role,
        content=content,
        timestamp=datetime(2025, 1, 15, 10, 30, 0, tzinfo=timezone.utc),
    )


def make_chat_session(session_id: str = "session-001") -> ChatSession:
    return ChatSession(
        id=session_id,
        title="Test Session",
        messages=[
            make_chat_message("user", "What are the visa requirements for the US?"),
            make_chat_message("assistant", "You need a valid passport, DS-160 form, and photo."),
        ],
        created_at=datetime(2025, 1, 15, 10, 0, 0, tzinfo=timezone.utc),
    )


def make_visa_country(code: str = "US", name: str = "United States") -> VisaCountry:
    return VisaCountry(code=code, name=name, flag="🇺🇸")


def make_visa_type(vt_id: str = "us-b2", name: str = "B-2 Tourist Visa") -> VisaType:
    return VisaType(
        id=vt_id,
        name=name,
        description="For tourism and leisure travel.",
        processing_time="2-4 weeks",
        fee="$185",
    )


def make_visa_requirement(category: str = "Identity Documents") -> VisaRequirement:
    return VisaRequirement(
        category=category,
        items=["Valid passport", "Passport-size photograph", "DS-160 form"],
    )


def make_visa_application(app_id: str = "app-001") -> VisaApplication:
    now = datetime(2025, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
    return VisaApplication(
        id=app_id,
        country="US",
        visa_type="Tourist",
        status="documents_gathering",
        submitted_at=now,
        last_updated=now,
        timeline=[
            TimelineEvent(
                id="evt-001",
                status="not_started",
                title="Application Started",
                description="Process initiated.",
                date=now,
                completed=True,
            ),
            TimelineEvent(
                id="evt-002",
                status="documents_gathering",
                title="Documents Gathering",
                description="Collecting documents.",
                date=now,
                completed=True,
            ),
        ],
    )


def make_checklist_request(
    nationality: str = "IN",
    destination: str = "US",
    visa_type: str = "tourist",
) -> ChecklistRequest:
    return ChecklistRequest(
        nationality=nationality,
        destination_country=destination,
        visa_type=visa_type,
        travel_purpose="Tourism",
        duration_days=14,
    )


def make_checklist_data() -> ChecklistData:
    return ChecklistData(
        profile_summary={
            "nationality": "India",
            "nationality_code": "IN",
            "destination": "United States",
            "destination_code": "US",
            "visa_type": "Tourist",
            "visa_key": "tourist",
            "travel_purpose": "Tourism",
            "duration_days": 14,
            "duration_label": "14 days",
            "stay_category": "short_stay",
        },
        required_documents=[
            ChecklistDocument(
                name="Valid Passport",
                description="Must be valid for 6+ months",
                category="Identity",
                status="required",
                tips=["Ensure 6 months validity"],
            ),
            ChecklistDocument(
                name="DS-160 Confirmation",
                description="Completed online application",
                category="Application",
                status="required",
                tips=[],
            ),
        ],
        optional_documents=[
            ChecklistDocument(
                name="Hotel Reservations",
                description="Proof of accommodation",
                category="Supporting",
                status="optional",
                tips=["Book refundable hotels"],
            ),
        ],
        warnings=[
            ChecklistWarning(
                message="Passport must be valid for 6+ months",
                severity="warning",
                category="documents",
            ),
        ],
        application_steps=[
            ChecklistApplicationStep(
                order=1,
                title="Complete DS-160",
                description="Fill out the online application form",
                estimated_time="30 minutes",
            ),
            ChecklistApplicationStep(
                order=2,
                title="Schedule Interview",
                description="Book an embassy appointment",
                estimated_time="1-2 weeks",
            ),
        ],
        estimated_processing_time="2-4 weeks",
        estimated_cost="$185",
    )


def make_document_checklist_item(
    item_id: str = "doc-001",
    name: str = "Valid Passport",
) -> DocumentChecklistItem:
    return DocumentChecklistItem(
        id=item_id,
        name=name,
        category="Identity Documents",
        required=True,
        uploaded=False,
    )


def make_document_analysis_result() -> DocumentAnalysisResult:
    return DocumentAnalysisResult(
        document_type="Passport",
        status="incomplete",
        fields=[
            AnalyzedField(name="Full Name", value="John Doe", status="valid", message="Found: John Doe"),
            AnalyzedField(name="Passport Number", value=None, status="invalid", message="Required field missing"),
        ],
        missing_fields=["Passport Number", "Date of Birth"],
        recommendations=["Please provide all required fields."],
        confidence=0.4,
    )


SAMPLE_PASSPORT_CONTENT = (
    "Full Name: John Michael Doe\n"
    "Passport Number: AB1234567\n"
    "Nationality: American\n"
    "Date of Birth: 15/06/1990\n"
    "Issue Date: 20/01/2020\n"
    "Expiry Date: 19/01/2030"
)

SAMPLE_BANK_STATEMENT_CONTENT = (
    "Account Holder: John Doe\n"
    "Bank: First National Bank\n"
    "Statement Period: 01/07/2024\n"
    "Ending Balance: 5000.00"
)

SAMPLE_INVITATION_LETTER_CONTENT = (
    "Host Name: Jane Smith\n"
    "Host Address: 123 Main St, New York, NY 10001\n"
    "Purpose of Visit: Family vacation and sightseeing\n"
    "Duration of Visit: 14 days\n"
    "Host Signature: Jane Smith, 01/01/2025"
)

SAMPLE_EMPLOYMENT_LETTER_CONTENT = (
    "Employee Name: John Doe\n"
    "Job Title: Software Engineer\n"
    "Salary: 85000\n"
    "Leave Approval: Leave approved for Jan 15 - Jan 30\n"
    "Employer Contact: Acme Corp, 456 Oak Ave, 555-1234"
)

SAMPLE_TRAVEL_INSURANCE_CONTENT = (
    "Provider: Allianz Insurance\n"
    "Coverage Amount: 50000\n"
    "Coverage Dates: 15/01/2025\n"
    "Policy Number: POL-2025-12345"
)
