from __future__ import annotations

from typing import Any

from langchain_core.tools import tool

from ..models.document import DocumentChecklistItem
from ..models.visa import VisaApplication, VisaCountry, VisaRequirement, VisaType
from ..rag.retriever import retrieve_documents, format_context
from ..services import document_analyzer as doc_analyzer_service, document_service, visa_service

# ── Agent system prompt ─────────────────────────────────────────────────

AGENT_SYSTEM_PROMPT = """You are a visa and travel document assistant powered by a LangChain agent.

You have access to four tools:

1. **visa_requirement_search**  –  Look up visa requirements for a specific country and visa type.
   Use this when the user asks about visa eligibility, requirements, processing times, or fees.

2. **document_checklist**  –  Generate a personalized document checklist based on the user's travel profile.
   Use this when the user wants to know what documents they need to prepare.

3. **document_analyzer**  –  Analyze an uploaded document to verify it meets visa requirements.
   Use this when the user asks about reviewing or validating a specific document.

4. **application_tracker**  –  Look up or create a visa application record and check its status.
   Use this when the user wants to check application progress or create a new application.

Guidelines:
- Always identify the country and visa type before calling a tool. If the user hasn't specified, ask.
- When the user mentions a country name, map it to its two-letter country code (US, GB, CA, AU, JP, IN, etc.).
- After calling a tool, summarise the results in a clear, helpful format with bullet points.
- If the user's question doesn't match any tool, use the RAG knowledge base directly."""


# ── Tool implementations ─────────────────────────────────────────────────


@tool
def visa_requirement_search(country: str, visa_type: str) -> str:
    """Look up visa requirements, eligibility, processing times, and fees.

    Args:
        country: Country name (e.g. "United States") or two-letter code ("US").
        visa_type: Type of visa (e.g. "B-2 Tourist", "Student", "Tourist").
    """
    code = _resolve_country_code(country)

    # Find matching visa types
    available = visa_service.get_visa_types(code)
    matched = [v for v in available if _matches_visa(v, visa_type)]

    if not matched:
        type_names = "\n".join(f"  - {v.name} ({v.id})" for v in available[:6])
        return (
            f"I couldn't find a visa type matching '{visa_type}' for {country}.\n"
            f"Available visa types for {country}:\n{type_names}\n\n"
            "Please specify one of the above."
        )

    vt = matched[0]
    reqs = visa_service.get_requirements(code, vt.id)

    lines = [
        f"## {vt.name} – {country}",
        f"**Description:** {vt.description}",
        f"**Processing time:** {vt.processing_time}",
        f"**Fee:** {vt.fee}",
        "",
        "### Requirements",
    ]

    for req in reqs:
        lines.append(f"\n**{req.category}**")
        for item in req.items:
            lines.append(f"- {item}")

    return "\n".join(lines)


@tool
def document_checklist(
    traveler_profile: str,
    visa_type: str = "tourist",
) -> str:
    """Generate a personalised document checklist based on the traveler's profile.

    Args:
        traveler_profile: Description of the traveler's situation – include things like
                          nationality, purpose of travel, employment status, budget.
        visa_type: Type of visa being applied for (tourist, student, work, etc.).
    """
    items = document_service.get_checklist(visa_type)

    lines = [
        f"## Document Checklist — {visa_type.title()} Visa",
        "",
        f"Based on your profile: _{traveler_profile}_",
        "",
        "### Required Documents",
    ]

    required = [i for i in items if i.required]
    optional = [i for i in items if not i.required]

    for item in required:
        lines.append(f"- [ ] {item.name}")

    if optional:
        lines.append("\n### Recommended (not required)")
        for item in optional:
            lines.append(f"- [ ] {item.name}")

    # Add personalised tips based on profile
    profile_lower = traveler_profile.lower()
    tips: list[str] = []

    if "student" in profile_lower or "university" in profile_lower:
        tips = [
            "Include your acceptance letter from the educational institution.",
            "Provide proof of tuition fee payment or financial support.",
            "Show evidence of accommodation near your institution.",
        ]
    elif "work" in profile_lower or "employee" in profile_lower or "business" in profile_lower:
        tips = [
            "Include a letter from your employer detailing your role and leave.",
            "Provide recent payslips and bank statements.",
            "If self-employed, include business registration and tax returns.",
        ]
    elif "family" in profile_lower or "visit" in profile_lower:
        tips = [
            "Include an invitation letter from your host.",
            "Provide proof of the host's immigration status or citizenship.",
            "Bring photos or evidence of your relationship if appropriate.",
        ]

    if tips:
        lines.append("\n### Personalised Tips")
        for tip in tips:
            lines.append(f"- {tip}")

    lines.append(
        "\n---\n"
        "_Tip: Gather all original documents plus one photocopy of each._"
    )

    return "\n".join(lines)


@tool
def document_analyzer(uploaded_document: str) -> str:
    """Analyse an uploaded document to verify if it meets visa requirements.

    Args:
        uploaded_document: Name or description of the document being analysed.
    """
    doc_lower = uploaded_document.lower()

    # Map common names to the internal document_type key
    type_map: dict[str, str] = {
        "passport": "passport",
        "bank statement": "bank_statement",
        "bank": "bank_statement",
        "statement": "bank_statement",
        "invitation letter": "invitation_letter",
        "invitation": "invitation_letter",
        "employment letter": "employment_letter",
        "employment": "employment_letter",
        "employer letter": "employment_letter",
        "travel insurance": "travel_insurance",
        "insurance": "travel_insurance",
    }

    matched_type: str | None = None
    for keyword, doc_type in type_map.items():
        if keyword in doc_lower:
            matched_type = doc_type
            break

    if not matched_type:
        return (
            f"## Document Analysis: {uploaded_document}\n\n"
            "I don't have specific validation rules for this document type. "
            "Supported document types:\n"
            "- Passport\n"
            "- Bank Statement\n"
            "- Invitation Letter\n"
            "- Employment Letter\n"
            "- Travel Insurance\n\n"
            "_Please specify one of the above document types._"
        )

    result = doc_analyzer_service.analyze(
        document_type=matched_type,
        file_name=uploaded_document,
        content=uploaded_document,
    )

    lines = [
        f"## Document Analysis: {result.document_type}",
        f"**Status:** {result.status.title()}",
        f"**Confidence:** {result.confidence:.0%}",
        "",
    ]

    if result.fields:
        lines.append("### Fields Detected")
        for field in result.fields:
            icon = {"valid": "✓", "missing": "✗", "invalid": "✗", "warning": "⚠"}.get(field.status, "•")
            lines.append(f"- {icon} **{field.name}**: {field.message or field.value or 'Not found'}")
        lines.append("")

    if result.missing_fields:
        lines.append(f"### Missing Information ({len(result.missing_fields)})")
        for m in result.missing_fields:
            lines.append(f"- {m}")
        lines.append("")

    if result.recommendations:
        lines.append("### Recommendations")
        for r in result.recommendations:
            lines.append(f"- {r}")

    lines.append(
        "\n---\n"
        "_For a detailed analysis, upload the document file "
        "via the document analysis endpoint._"
    )

    return "\n".join(lines)


@tool
def application_tracker(
    action: str,
    country: str | None = None,
    visa_type: str | None = None,
) -> str:
    """Look up or create a visa application and check its status.

    Args:
        action: Either 'status' (check existing applications) or 'create' (start a new one).
        country: Country name or code (required for 'create').
        visa_type: Visa type name (required for 'create').
    """
    if action == "status":
        apps = visa_service.get_applications()
        if not apps:
            return (
                "You don't have any visa applications yet.\n\n"
                "Use `action='create'` to start a new application."
            )

        lines = ["## Visa Application Status\n"]
        for app in apps:
            status_emoji = _status_emoji(app.status)
            lines.append(
                f"{status_emoji} **{app.visa_type} – {app.country}**\n"
                f"   Status: {app.status.replace('_', ' ').title()}\n"
                f"   Last updated: {app.last_updated.strftime('%b %d, %Y')}\n"
            )
        return "\n".join(lines)

    elif action == "create":
        if not country or not visa_type:
            return "Please provide both a **country** and **visa type** to create an application."

        code = _resolve_country_code(country)
        app = visa_service.create_application(code, visa_type)

        lines = [
            f"## Application Created ✓",
            "",
            f"**{visa_type} – {country}**",
            f"**Status:** Documents Gathering",
            f"**Application ID:** {app.id[:8]}...",
            "",
            "### Next Steps",
            "- Collect all required documents listed in your checklist.",
            "- Upload documents for analysis and validation.",
            "- Submit the application once all documents are ready.",
            "",
            "_Tip: Use the document_checklist tool to see what you need._",
        ]
        return "\n".join(lines)

    else:
        return (
            f"Unknown action '{action}'. Use 'status' to check existing "
            f"applications or 'create' to start a new one."
        )


# ── Helpers ──────────────────────────────────────────────────────────────

_COUNTRY_MAP: dict[str, str] = {
    "united states": "US", "usa": "US", "us": "US", "america": "US",
    "united kingdom": "GB", "uk": "GB", "gb": "GB", "britain": "GB",
    "canada": "CA", "ca": "CA",
    "germany": "DE", "de": "DE",
    "france": "FR", "fr": "FR",
    "australia": "AU", "au": "AU",
    "japan": "JP", "jp": "JP",
    "india": "IN", "in": "IN",
    "schengen": "EU",
}


def _resolve_country_code(country: str) -> str:
    normalized = country.strip().lower()
    return _COUNTRY_MAP.get(normalized, normalized.upper())


def _matches_visa(vt: VisaType, query: str) -> bool:
    q = query.lower()
    return q in vt.name.lower() or q in vt.description.lower() or q in vt.id.lower()


def _status_emoji(status: str) -> str:
    emojis = {
        "not_started": "⚪",
        "documents_gathering": "📋",
        "submitted": "📨",
        "under_review": "🔄",
        "interview_scheduled": "📅",
        "decision": "⏳",
        "approved": "✅",
        "rejected": "❌",
    }
    return emojis.get(status, "📄")
