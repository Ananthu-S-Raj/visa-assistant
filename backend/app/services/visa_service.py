from __future__ import annotations

from datetime import datetime, timezone

from ..models.visa import (
    TimelineEvent,
    VisaApplication,
    VisaCountry,
    VisaRequirement,
    VisaType,
)
from ..utils.errors import NotFoundError
from ..utils.helpers import new_id, utcnow

# ---------------------------------------------------------------------------
# In-memory stores – swap with a real DB later
# ---------------------------------------------------------------------------
_COUNTRIES: list[VisaCountry] = [
    VisaCountry(code="US", name="United States", flag="\U0001F1FA\U0001F1F8"),
    VisaCountry(code="GB", name="United Kingdom", flag="\U0001F1EC\U0001F1E7"),
    VisaCountry(code="CA", name="Canada", flag="\U0001F1E8\U0001F1E6"),
    VisaCountry(code="DE", name="Germany", flag="\U0001F1E9\U0001F1EA"),
    VisaCountry(code="FR", name="France", flag="\U0001F1EB\U0001F1F7"),
    VisaCountry(code="AU", name="Australia", flag="\U0001F1E6\U0001F1FA"),
    VisaCountry(code="JP", name="Japan", flag="\U0001F1EF\U0001F1F5"),
    VisaCountry(code="IN", name="India", flag="\U0001F1EE\U0001F1F3"),
]

_VISA_TYPES: dict[str, list[VisaType]] = {
    "US": [
        VisaType(
            id="us-b1",
            name="B-1 Business Visitor",
            description="For business meetings, conferences, and negotiations.",
            processing_time="2-4 weeks",
            fee="$185",
        ),
        VisaType(
            id="us-b2",
            name="B-2 Tourist Visitor",
            description="For tourism, vacations, and visiting family.",
            processing_time="2-4 weeks",
            fee="$185",
        ),
        VisaType(
            id="us-f1",
            name="F-1 Student Visa",
            description="For full-time academic studies at accredited institutions.",
            processing_time="4-8 weeks",
            fee="$185",
        ),
        VisaType(
            id="us-h1b",
            name="H-1B Specialty Worker",
            description="For specialty occupations requiring a bachelor's degree.",
            processing_time="3-6 months",
            fee="$460",
        ),
    ],
    "GB": [
        VisaType(
            id="gb-visitor",
            name="Standard Visitor Visa",
            description="For tourism, family visits, and business activities.",
            processing_time="3 weeks",
            fee="£115",
        ),
        VisaType(
            id="gb-student",
            name="Student Visa (Tier 4)",
            description="For studying at a UK institution with a sponsor licence.",
            processing_time="3 weeks",
            fee="£490",
        ),
        VisaType(
            id="gb-skilled",
            name="Skilled Worker Visa",
            description="For skilled workers with a job offer from a licensed sponsor.",
            processing_time="3-8 weeks",
            fee="£259",
        ),
    ],
    "CA": [
        VisaType(
            id="ca-tourist",
            name="Visitor Visa (TRV)",
            description="For tourism and visiting family or friends.",
            processing_time="2-4 weeks",
            fee="CAD $100",
        ),
        VisaType(
            id="ca-study",
            name="Study Permit",
            description="For international students at designated learning institutions.",
            processing_time="4-12 weeks",
            fee="CAD $150",
        ),
        VisaType(
            id="ca-work",
            name="Work Permit",
            description="For foreign workers with a valid job offer.",
            processing_time="2-12 weeks",
            fee="CAD $155",
        ),
    ],
}

_VISA_TYPE_REQUIREMENTS: dict[str, dict[str, list[VisaRequirement]]] = {
    "US": {
        "us-b1": [
            VisaRequirement(
                category="Identity Documents",
                items=[
                    "Valid passport (6+ months validity)",
                    "DS-160 confirmation page",
                    "Recent passport-size photograph",
                ],
            ),
            VisaRequirement(
                category="Financial Documents",
                items=[
                    "Bank statements (last 3-6 months)",
                    "Employment verification letter",
                    "Tax returns (last 2 years)",
                ],
            ),
            VisaRequirement(
                category="Supporting Documents",
                items=[
                    "Invitation letter from US company",
                    "Detailed travel itinerary",
                    "Proof of ties to home country",
                ],
            ),
        ],
        "us-b2": [
            VisaRequirement(
                category="Identity Documents",
                items=[
                    "Valid passport (6+ months validity)",
                    "DS-160 confirmation page",
                    "Recent passport-size photograph",
                ],
            ),
            VisaRequirement(
                category="Financial Documents",
                items=[
                    "Bank statements (last 3-6 months)",
                    "Proof of employment or retirement",
                ],
            ),
            VisaRequirement(
                category="Supporting Documents",
                items=[
                    "Travel itinerary",
                    "Hotel reservations",
                    "Proof of ties to home country",
                ],
            ),
        ],
    },
}

_APPLICATIONS: dict[str, VisaApplication] = {}

# ---------------------------------------------------------------------------
# Service functions
# ---------------------------------------------------------------------------


def get_countries() -> list[VisaCountry]:
    return list(_COUNTRIES)


def get_visa_types(country_code: str) -> list[VisaType]:
    code = country_code.upper()
    types = _VISA_TYPE_REQUIREMENTS.get(code, {})
    if types:
        return [vt for vt_group in _VISA_TYPES.get(code, []) for vt in [vt_group]]
    return list(_VISA_TYPES.get(code, []))


def get_requirements(country_code: str, visa_type_id: str) -> list[VisaRequirement]:
    code = country_code.upper()
    reqs = _VISA_TYPE_REQUIREMENTS.get(code, {}).get(visa_type_id)
    if reqs is None:
        return [
            VisaRequirement(
                category="General Documents",
                items=[
                    "Valid passport",
                    "Completed application form",
                    "Proof of financial means",
                    "Travel insurance",
                ],
            )
        ]
    return reqs


def get_applications() -> list[VisaApplication]:
    return list(_APPLICATIONS.values())


def get_application(application_id: str) -> VisaApplication:
    app = _APPLICATIONS.get(application_id)
    if app is None:
        raise NotFoundError(f"Application {application_id} not found")
    return app


def create_application(country: str, visa_type: str) -> VisaApplication:
    now = utcnow()
    app_id = new_id()

    app = VisaApplication(
        id=app_id,
        country=country,
        visa_type=visa_type,
        status="documents_gathering",
        submitted_at=now,
        last_updated=now,
        timeline=[
            TimelineEvent(
                id=new_id(),
                status="not_started",
                title="Application Started",
                description="Visa application process initiated.",
                date=now,
                completed=True,
            ),
            TimelineEvent(
                id=new_id(),
                status="documents_gathering",
                title="Documents Gathering",
                description="Collecting required documents.",
                date=now,
                completed=True,
            ),
            TimelineEvent(
                id=new_id(),
                status="submitted",
                title="Application Submitted",
                description="Application will be submitted to the embassy.",
                date=now,
                completed=False,
            ),
            TimelineEvent(
                id=new_id(),
                status="under_review",
                title="Under Review",
                description="Application is being reviewed.",
                date=now,
                completed=False,
            ),
            TimelineEvent(
                id=new_id(),
                status="decision",
                title="Decision",
                description="Final decision on the application.",
                date=now,
                completed=False,
            ),
        ],
    )
    _APPLICATIONS[app_id] = app
    return app


def update_application_status(
    application_id: str, new_status: str
) -> VisaApplication:
    app = get_application(application_id)
    now = utcnow()
    app.status = new_status
    app.last_updated = now

    for event in app.timeline:
        if event.status == new_status and not event.completed:
            event.completed = True
            event.date = now
            break

    return app
