from __future__ import annotations

from ..models.visa import (
    ChecklistApplicationStep,
    ChecklistData,
    ChecklistDocument,
    ChecklistRequest,
    ChecklistWarning,
    DocumentStatus,
    WarningSeverity,
)

# ---------------------------------------------------------------------------
# Country code mappings (ISO 3166-1 alpha-2)
# ---------------------------------------------------------------------------
_COUNTRY_NAMES: dict[str, str] = {
    "US": "United States",
    "GB": "United Kingdom",
    "CA": "Canada",
    "DE": "Germany",
    "FR": "France",
    "AU": "Australia",
    "JP": "Japan",
    "IN": "India",
    "CN": "China",
    "BR": "Brazil",
    "MX": "Mexico",
    "NG": "Nigeria",
    "ZA": "South Africa",
    "AE": "United Arab Emirates",
    "SG": "Singapore",
    "KR": "South Korea",
    "IT": "Italy",
    "ES": "Spain",
    "NL": "Netherlands",
    "SE": "Sweden",
    "CH": "Switzerland",
    "PT": "Portugal",
    "IE": "Ireland",
    "NZ": "New Zealand",
    "TH": "Thailand",
    "PH": "Philippines",
    "MY": "Malaysia",
    "ID": "Indonesia",
    "VN": "Vietnam",
    "EG": "Egypt",
    "KE": "Kenya",
    "GH": "Ghana",
    "PK": "Pakistan",
    "BD": "Bangladesh",
    "LK": "Sri Lanka",
    "NP": "Nepal",
    "RU": "Russia",
    "TR": "Turkey",
    "PL": "Poland",
    "AT": "Austria",
    "BE": "Belgium",
    "DK": "Denmark",
    "FI": "Finland",
    "NO": "Norway",
}

# ---------------------------------------------------------------------------
# Visa-type canonical keys
# ---------------------------------------------------------------------------
_VISA_TYPE_KEYS: dict[str, list[str]] = {
    "tourist": ["tourist", "visitor", "tourism", "vacation", "sightseeing", "leisure"],
    "business": ["business", "conference", "meeting", "negotiation", "b1"],
    "student": ["student", "study", "academic", "education", "f1", "tier4"],
    "work": ["work", "employment", "h1b", "skilled", "specialty", "worker"],
    "transit": ["transit", "layover", "connecting"],
    "medical": ["medical", "treatment", "health"],
    "family": ["family", "reunion", "spouse", "dependent"],
}

_VISA_TYPE_LABELS: dict[str, str] = {
    "tourist": "Tourist/Visitor Visa",
    "business": "Business Visa",
    "student": "Student Visa",
    "work": "Work/Employment Visa",
    "transit": "Transit Visa",
    "medical": "Medical Visa",
    "family": "Family/Dependent Visa",
}

# ---------------------------------------------------------------------------
# Duration-based rules
# ---------------------------------------------------------------------------
_SHORT_STAY_DAYS = 90
_LONG_STAY_DAYS = 180

# ---------------------------------------------------------------------------
# Core document requirements per country & visa type
# ---------------------------------------------------------------------------

# Maps (destination, visa_key) -> list of required documents
_REQUIRED_DOCS: dict[tuple[str, str], list[dict]] = {
    # --- US ---
    ("US", "tourist"): [
        {"name": "Valid Passport", "description": "Must be valid for at least 6 months beyond intended stay", "category": "Identity", "tips": ["Ensure at least 2 blank pages", "Check expiration date early"]},
        {"name": "DS-160 Confirmation", "description": "Online nonimmigrant visa application confirmation page", "category": "Application", "tips": ["Print the barcode page", "Save your application ID"]},
        {"name": "Visa Fee Receipt (MRV)", "description": "Proof of visa application fee payment", "category": "Financial", "tips": ["Keep receipt safe for interview"]},
        {"name": "Passport Photo", "description": "Recent 2x2 inch photograph meeting US visa requirements", "category": "Identity", "tips": ["White background", "Taken within last 6 months"]},
        {"name": "Bank Statements", "description": "Last 3-6 months of financial statements", "category": "Financial", "tips": ["Show sufficient funds for trip", "Consistent account activity"]},
        {"name": "Travel Itinerary", "description": "Detailed travel plans including flights and accommodation", "category": "Supporting", "tips": ["Include return ticket proof", "Hotel reservations help"]},
        {"name": "Proof of Ties to Home Country", "description": "Evidence of employment, property, or family connections", "category": "Supporting", "tips": ["Employment letter", "Property deeds", "Family certificates"]},
    ],
    ("US", "business"): [
        {"name": "Valid Passport", "description": "Must be valid for at least 6 months beyond intended stay", "category": "Identity", "tips": ["Ensure at least 2 blank pages"]},
        {"name": "DS-160 Confirmation", "description": "Online nonimmigrant visa application confirmation page", "category": "Application", "tips": ["Print barcode page"]},
        {"name": "Visa Fee Receipt (MRV)", "description": "Proof of visa application fee payment", "category": "Financial", "tips": []},
        {"name": "Passport Photo", "description": "Recent 2x2 inch photograph", "category": "Identity", "tips": ["White background"]},
        {"name": "Invitation Letter from US Company", "description": "Letter from US business partner on company letterhead", "category": "Supporting", "tips": ["Include company details", "Specify purpose and duration"]},
        {"name": "Employment Verification Letter", "description": "Letter from current employer confirming position and leave", "category": "Financial", "tips": ["Use company letterhead", "Include salary information"]},
        {"name": "Bank Statements", "description": "Last 3-6 months of financial statements", "category": "Financial", "tips": []},
        {"name": "Business Registration", "description": "Proof of business ownership or employment", "category": "Supporting", "tips": []},
    ],
    ("US", "student"): [
        {"name": "Valid Passport", "description": "Must be valid for at least 6 months beyond intended stay", "category": "Identity", "tips": []},
        {"name": "DS-160 Confirmation", "description": "Online nonimmigrant visa application confirmation page", "category": "Application", "tips": []},
        {"name": "Visa Fee Receipt (MRV)", "description": "Proof of visa application fee payment", "category": "Financial", "tips": []},
        {"name": "Passport Photo", "description": "Recent 2x2 inch photograph", "category": "Identity", "tips": []},
        {"name": "Form I-20", "description": "Certificate of Eligibility from SEVP-certified school", "category": "Academic", "tips": ["Must be signed by school official", "Keep copies"]},
        {"name": "SEVIS Fee Receipt (I-901)", "description": "Proof of SEVIS fee payment", "category": "Financial", "tips": ["Pay at least 3 days before interview"]},
        {"name": "Academic Transcripts", "description": "Official transcripts from previous institutions", "category": "Academic", "tips": ["Bring original and copies"]},
        {"name": "Standardized Test Scores", "description": "TOEFL, IELTS, GRE, GMAT as required", "category": "Academic", "tips": ["Verify score validity period"]},
        {"name": "Financial Evidence", "description": "Bank statements, scholarship letters, or sponsorship letters", "category": "Financial", "tips": ["Must cover first year of studies"]},
        {"name": "Proof of Ties to Home Country", "description": "Evidence of intent to return after studies", "category": "Supporting", "tips": ["Property ownership", "Family ties"]},
    ],
    ("US", "work"): [
        {"name": "Valid Passport", "description": "Must be valid for at least 6 months beyond intended stay", "category": "Identity", "tips": []},
        {"name": "DS-160 Confirmation", "description": "Online nonimmigrant visa application confirmation page", "category": "Application", "tips": []},
        {"name": "Visa Fee Receipt (MRV)", "description": "Proof of visa application fee payment", "category": "Financial", "tips": []},
        {"name": "Passport Photo", "description": "Recent 2x2 inch photograph", "category": "Identity", "tips": []},
        {"name": "Form I-797 (Approval Notice)", "description": "USCIS approval notice for petition", "category": "Application", "tips": ["Original required"]},
        {"name": "Employment Offer Letter", "description": "Detailed job offer from sponsoring employer", "category": "Supporting", "tips": ["Include salary, role, and start date"]},
        {"name": "Educational Credentials", "description": "Degrees, diplomas, and certifications", "category": "Academic", "tips": ["May need credential evaluation"]},
        {"name": "Previous Employment Records", "description": "Work experience documentation", "category": "Supporting", "tips": []},
        {"name": "Financial Documents", "description": "Bank statements and financial proof", "category": "Financial", "tips": []},
    ],
    # --- UK ---
    ("GB", "tourist"): [
        {"name": "Valid Passport", "description": "Must be valid for duration of stay", "category": "Identity", "tips": ["At least 1 blank page"]},
        {"name": "Visa Application Form", "description": "Completed online visa application", "category": "Application", "tips": ["Apply online at gov.uk"]},
        {"name": "Passport Photo", "description": "Recent passport-sized photograph meeting UK specs", "category": "Identity", "tips": ["35mm x 45mm", "No glasses"]},
        {"name": "Bank Statements", "description": "Last 6 months of financial evidence", "category": "Financial", "tips": ["Show regular income", "Minimum £100/day recommended"]},
        {"name": "Employment Letter", "description": "Letter from employer confirming leave and salary", "category": "Financial", "tips": ["On company letterhead"]},
        {"name": "Travel Itinerary", "description": "Flight bookings and accommodation details", "category": "Supporting", "tips": ["Include return flights"]},
        {"name": "Accommodation Proof", "description": "Hotel bookings or host invitation letter", "category": "Supporting", "tips": []},
    ],
    ("GB", "business"): [
        {"name": "Valid Passport", "description": "Must be valid for duration of stay", "category": "Identity", "tips": []},
        {"name": "Visa Application Form", "description": "Completed online visa application", "category": "Application", "tips": []},
        {"name": "Passport Photo", "description": "Recent passport-sized photograph", "category": "Identity", "tips": []},
        {"name": "UK Company Invitation Letter", "description": "Invitation from UK business on company letterhead", "category": "Supporting", "tips": ["Detail purpose and nature of business"]},
        {"name": "Bank Statements", "description": "Last 6 months of financial evidence", "category": "Financial", "tips": []},
        {"name": "Employment Verification", "description": "Letter confirming employment and purpose of visit", "category": "Financial", "tips": []},
    ],
    ("GB", "student"): [
        {"name": "Valid Passport", "description": "Must be valid for duration of stay", "category": "Identity", "tips": []},
        {"name": "CAS (Confirmation of Acceptance)", "description": "From licensed UK sponsor institution", "category": "Academic", "tips": ["CAS number valid for 6 months"]},
        {"name": "Visa Application Form", "description": "Completed online Student visa application", "category": "Application", "tips": []},
        {"name": "Passport Photo", "description": "Recent passport-sized photograph", "category": "Identity", "tips": []},
        {"name": "Academic Qualifications", "description": "Original certificates and transcripts", "category": "Academic", "tips": ["English translations if needed"]},
        {"name": "English Language Proof", "description": "IELTS for UKVI or equivalent test score", "category": "Academic", "tips": ["Must be UKVI-approved test"]},
        {"name": "Financial Evidence", "description": "Bank statements showing required funds", "category": "Financial", "tips": ["Must hold funds for 28 consecutive days", "Tuition + living costs"]},
        {"name": "TB Test Certificate", "description": "From approved test centre if applicable", "category": "Health", "tips": ["Required for certain nationalities"]},
    ],
    ("GB", "work"): [
        {"name": "Valid Passport", "description": "Must be valid for duration of stay", "category": "Identity", "tips": []},
        {"name": "Certificate of Sponsorship (CoS)", "description": "From licensed UK sponsor employer", "category": "Application", "tips": ["Assigned within last 3 months"]},
        {"name": "Visa Application Form", "description": "Completed online Skilled Worker visa application", "category": "Application", "tips": []},
        {"name": "Passport Photo", "description": "Recent passport-sized photograph", "category": "Identity", "tips": []},
        {"name": "Job Description & Salary Details", "description": "Evidence meeting skill and salary thresholds", "category": "Supporting", "tips": ["Must meet minimum salary requirement"]},
        {"name": "English Language Proof", "description": "IELTS or equivalent at required level", "category": "Academic", "tips": []},
        {"name": "Financial Evidence", "description": "Bank statements showing maintenance funds", "category": "Financial", "tips": []},
        {"name": "TB Test Certificate", "description": "From approved test centre if applicable", "category": "Health", "tips": []},
    ],
    # --- Canada ---
    ("CA", "tourist"): [
        {"name": "Valid Passport", "description": "Must be valid for duration of stay", "category": "Identity", "tips": []},
        {"name": "Visitor Visa Application (IMM 5257)", "description": "Completed temporary resident visa application", "category": "Application", "tips": ["Apply online or paper-based"]},
        {"name": "Passport Photo", "description": "Recent photo meeting Canadian requirements", "category": "Identity", "tips": ["50mm x 70mm"]},
        {"name": "Proof of Financial Support", "description": "Bank statements, employment letter, or sponsorship", "category": "Financial", "tips": ["Show CAD $100/day or more"]},
        {"name": "Travel Itinerary", "description": "Planned travel details and accommodation", "category": "Supporting", "tips": []},
        {"name": "Letter of Invitation", "description": "If visiting family/friends in Canada", "category": "Supporting", "tips": ["From host with Canadian status proof"]},
        {"name": "Employment/Business Proof", "description": "Evidence of ties to home country", "category": "Supporting", "tips": []},
    ],
    ("CA", "student"): [
        {"name": "Valid Passport", "description": "Must be valid for duration of study", "category": "Identity", "tips": []},
        {"name": "Study Permit Application", "description": "Completed study permit application (IMM 1294)", "category": "Application", "tips": []},
        {"name": "Letter of Acceptance (LOA)", "description": "From Designated Learning Institution (DLI)", "category": "Academic", "tips": ["Must be from DLI"]},
        {"name": "Proof of Financial Support", "description": "Evidence of tuition + CAD $10,000/year living", "category": "Financial", "tips": ["GIC recommended", "Bank statements"]},
        {"name": "Academic Transcripts", "description": "Previous academic records", "category": "Academic", "tips": []},
        {"name": "Language Test Results", "description": "IELTS or TEF scores", "category": "Academic", "tips": []},
        {"name": "Statement of Purpose", "description": "Explanation of study plans and intent to return", "category": "Supporting", "tips": ["Be specific about career goals"]},
        {"name": "Medical Exam", "description": "From panel physician if required", "category": "Health", "tips": []},
    ],
    ("CA", "work"): [
        {"name": "Valid Passport", "description": "Must be valid for duration of work", "category": "Identity", "tips": []},
        {"name": "Work Permit Application", "description": "Completed work permit application", "category": "Application", "tips": []},
        {"name": "Job Offer / LMIA", "description": "Employer-specific: LMIA or LMIA-exempt offer", "category": "Application", "tips": ["LMIA processing takes time - apply early"]},
        {"name": "Proof of Financial Support", "description": "Evidence of sufficient funds", "category": "Financial", "tips": []},
        {"name": "Employment Credentials", "description": "Work experience letters, certifications", "category": "Supporting", "tips": []},
        {"name": "Medical Exam", "description": "From panel physician if required", "category": "Health", "tips": []},
    ],
}

# ---------------------------------------------------------------------------
# Generic fallback documents
# ---------------------------------------------------------------------------

_GENERIC_REQUIRED_DOCS: list[dict] = [
    {"name": "Valid Passport", "description": "Must be valid for at least 6 months beyond intended stay", "category": "Identity", "tips": ["Check expiration date early", "Ensure blank pages available"]},
    {"name": "Visa Application Form", "description": "Completed and signed visa application form", "category": "Application", "tips": ["Fill accurately", "Keep a copy"]},
    {"name": "Passport Photos", "description": "Recent passport-sized photographs", "category": "Identity", "tips": ["Follow destination country specifications", "White background usually required"]},
    {"name": "Proof of Financial Means", "description": "Bank statements or financial guarantee", "category": "Financial", "tips": ["Show sufficient funds for trip duration", "Consistent account activity"]},
    {"name": "Travel Itinerary", "description": "Flight bookings and accommodation details", "category": "Supporting", "tips": ["Include return travel", "Match application dates"]},
    {"name": "Travel Insurance", "description": "Medical and travel insurance covering duration of stay", "category": "Financial", "tips": ["Minimum coverage often required", "Keep policy document accessible"]},
]

# ---------------------------------------------------------------------------
# Optional documents
# ---------------------------------------------------------------------------

_OPTIONAL_DOCS_BY_VISA: dict[str, list[dict]] = {
    "tourist": [
        {"name": "Hotel Reservations", "description": "Confirmed accommodation bookings", "category": "Supporting", "tips": ["Free cancellation options are safer"]},
        {"name": "Round-trip Flight Booking", "description": "Proof of return travel arrangements", "category": "Supporting", "tips": ["Refundable tickets recommended before visa approval"]},
        {"name": "Previous Travel History", "description": "Copies of previous visa stamps and travel records", "category": "Supporting", "tips": ["Strong travel history can strengthen application"]},
        {"name": "Cover Letter", "description": "Personal statement explaining purpose and plans", "category": "Supporting", "tips": ["Be concise and specific"]},
        {"name": "Property Ownership Documents", "description": "Evidence of property or assets in home country", "category": "Supporting", "tips": ["Demonstrates ties to home country"]},
    ],
    "business": [
        {"name": "Company Registration Documents", "description": "Proof of business registration", "category": "Supporting", "tips": []},
        {"name": "Conference Registration", "description": "Registration confirmation for business events", "category": "Supporting", "tips": []},
        {"name": "Previous Business Travel Records", "description": "Evidence of past business trips", "category": "Supporting", "tips": []},
        {"name": "Contract or Agreement", "description": "Business contracts to be discussed", "category": "Supporting", "tips": []},
    ],
    "student": [
        {"name": "Scholarship Letter", "description": "Proof of scholarship or financial aid", "category": "Financial", "tips": []},
        {"name": "Research Proposal", "description": "For graduate students - research plan", "category": "Academic", "tips": []},
        {"name": "Recommendation Letters", "description": "Letters from academic references", "category": "Academic", "tips": ["At least 2 recommended"]},
        {"name": "CV/Resume", "description": "Updated academic CV", "category": "Supporting", "tips": []},
    ],
    "work": [
        {"name": "Professional Certifications", "description": "Industry certifications and licenses", "category": "Academic", "tips": []},
        {"name": "Reference Letters", "description": "Professional reference letters from previous employers", "category": "Supporting", "tips": []},
        {"name": "Portfolio or Work Samples", "description": "Evidence of professional work", "category": "Supporting", "tips": []},
    ],
}

# ---------------------------------------------------------------------------
# Application steps
# ---------------------------------------------------------------------------

_BASE_STEPS: list[dict] = [
    {"order": 1, "title": "Determine Visa Requirements", "description": "Research specific visa requirements for your destination country and travel purpose.", "estimated_time": "1-2 days"},
    {"order": 2, "title": "Gather Required Documents", "description": "Collect all mandatory documents as listed in your personalized checklist.", "estimated_time": "1-2 weeks"},
    {"order": 3, "title": "Complete Application Form", "description": "Fill out the official visa application form accurately.", "estimated_time": "1-2 days"},
    {"order": 4, "title": "Pay Visa Fees", "description": "Pay the required visa application fee through approved payment methods.", "estimated_time": "1 day"},
    {"order": 5, "title": "Schedule Appointment", "description": "Book an appointment at the embassy, consulate, or visa application centre.", "estimated_time": "1-7 days"},
    {"order": 6, "title": "Attend Biometrics Appointment", "description": "Provide fingerprints and photograph at the visa application centre (if required).", "estimated_time": "1 day"},
    {"order": 7, "title": "Attend Visa Interview", "description": "Appear for a visa interview if required (mainly for US, UK, and certain visa types).", "estimated_time": "1 day"},
    {"order": 8, "title": "Wait for Processing", "description": "Allow time for visa processing. Track application status online.", "estimated_time": "Varies by country"},
    {"order": 9, "title": "Receive Decision", "description": "Collect passport with visa sticker or e-visa confirmation.", "estimated_time": "Varies"},
]

_COUNTRY_SPECIFIC_STEPS: dict[str, list[dict]] = {
    "US": [
        {"order": 2, "title": "Complete DS-160 Form", "description": "Fill out the online Nonimmigrant Visa Application (DS-160) form.", "estimated_time": "1-2 hours"},
        {"order": 3, "title": "Pay MRV Fee", "description": "Pay the Machine Readable Visa fee and save receipt.", "estimated_time": "1 day"},
        {"order": 5, "title": "Schedule US Visa Interview", "description": "Book an interview appointment at the US Embassy/Consulate.", "estimated_time": "1-14 days"},
        {"order": 6, "title": "Attend Visa Interview", "description": "Appear for an in-person interview at the embassy.", "estimated_time": "15-30 minutes"},
    ],
    "GB": [
        {"order": 2, "title": "Complete Online Application", "description": "Fill out the UK visa application online at gov.uk.", "estimated_time": "1-2 hours"},
        {"order": 3, "title": "Pay IHS & Visa Fee", "description": "Pay the Immigration Health Surcharge (IHS) and visa fee.", "estimated_time": "1 day"},
        {"order": 5, "title": "Book VFS Appointment", "description": "Schedule an appointment at a VFS Global centre.", "estimated_time": "1-7 days"},
        {"order": 6, "title": "Attend VFS Centre", "description": "Submit documents and provide biometrics at the visa application centre.", "estimated_time": "1-2 hours"},
    ],
    "CA": [
        {"order": 2, "title": "Create GCKey Account", "description": "Register on the IRCC online portal.", "estimated_time": "30 minutes"},
        {"order": 3, "title": "Pay Application Fees", "description": "Pay visa fees through the IRCC portal.", "estimated_time": "1 day"},
        {"order": 4, "title": "Submit Biometrics", "description": "Provide biometrics at a VAC within 30 days of notification.", "estimated_time": "1 day"},
    ],
}

# ---------------------------------------------------------------------------
# Country-specific warnings
# ---------------------------------------------------------------------------

_COUNTRY_WARNINGS: list[dict] = [
    {"message": "Visa processing times can vary. Apply well in advance of your travel date.", "severity": WarningSeverity.INFO, "category": "timing"},
    {"message": "Do not book non-refundable flights until your visa is approved.", "severity": WarningSeverity.WARNING, "category": "travel_planning"},
    {"message": "Ensure your passport has at least 6 months validity beyond your planned stay.", "severity": WarningSeverity.WARNING, "category": "documents"},
]

_SHORT_STAY_WARNING: dict = {
    "message": "For stays under 90 days, you may be eligible for visa-free entry or visa on arrival. Check if your nationality qualifies.",
    "severity": WarningSeverity.INFO,
    "category": "eligibility",
}

_LONG_STAY_WARNING: dict = {
    "message": "Long stays (90+ days) typically require additional documentation and may need medical examinations.",
    "severity": WarningSeverity.WARNING,
    "category": "requirements",
}

_STUDENT_VISA_WARNING: dict = {
    "message": "Student visa holders are typically limited in work hours. Check allowed working hours for your destination.",
    "severity": WarningSeverity.WARNING,
    "category": "work_restrictions",
}

_WORK_VISA_WARNING: dict = {
    "message": "Work visas often require employer sponsorship. Ensure your employer has completed any necessary pre-approval processes.",
    "severity": WarningSeverity.WARNING,
    "category": "employer_sponsorship",
}

_EU_SCHENGEN_INFO: dict = {
    "message": "If visiting a Schengen Area country, your visa may allow travel to other Schengen states. Verify specific conditions.",
    "severity": WarningSeverity.INFO,
    "category": "travel_flexibility",
}

_SCHENGEN_COUNTRIES = {"AT", "BE", "HR", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IS", "IT", "LV", "LI", "LT", "LU", "MT", "NL", "NO", "PL", "PT", "SK", "SI", "ES", "SE", "CH"}

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def _normalise_code(code: str) -> str:
    """Uppercase and handle common 3-letter codes."""
    code = code.strip().upper()
    mapping = {"USA": "US", "GBR": "GB", "CAN": "CA", "DEU": "DE", "FRA": "FR", "AUS": "AU", "JPN": "JP", "IND": "IN", "CHN": "CN", "BRA": "BR", "MEX": "MX", "NGA": "NG", "ZAF": "ZA", "ARE": "AE", "SGP": "SG", "KOR": "KR", "ITA": "IT", "ESP": "ES", "NLD": "NL", "SWE": "SE", "CHE": "CH", "PRT": "PT", "IRL": "IE", "NZL": "NZ", "THA": "TH", "PHL": "PH", "MYS": "MY", "IDN": "ID", "VNM": "VN", "EGY": "EG", "KEN": "KE", "GHA": "GH", "PAK": "PK", "BGD": "BD", "LKA": "LK", "NPL": "NP", "RUS": "RU", "TUR": "TR", "POL": "PL", "AUT": "AT", "BEL": "BE", "DNK": "DK", "FIN": "FI", "NOR": "NO"}
    return mapping.get(code, code)


def _resolve_visa_key(visa_type: str) -> str:
    """Map freeform visa type input to a canonical key."""
    lower = visa_type.lower().strip()
    for key, aliases in _VISA_TYPE_KEYS.items():
        if lower == key or lower in aliases:
            return key
    if "student" in lower or "study" in lower:
        return "student"
    if "work" in lower or "employ" in lower:
        return "work"
    if "business" in lower:
        return "business"
    if "tour" in lower or "visit" in lower:
        return "tourist"
    if "transit" in lower:
        return "transit"
    if "medic" in lower or "health" in lower:
        return "medical"
    if "famil" in lower or "spouse" in lower:
        return "family"
    return "tourist"


def _get_required_docs(dest: str, visa_key: str) -> list[dict]:
    """Return required document list for a destination + visa key pair."""
    exact = _REQUIRED_DOCS.get((dest, visa_key))
    if exact:
        return exact
    generic = _REQUIRED_DOCS.get((dest, "tourist"))
    return generic if generic else list(_GENERIC_REQUIRED_DOCS)


def _get_optional_docs(visa_key: str) -> list[dict]:
    """Return optional documents relevant to the visa type."""
    base = list(_OPTIONAL_DOCS_BY_VISA.get(visa_key, []))
    base.extend([
        {"name": "Sponsorship Letter", "description": "If someone is sponsoring your trip", "category": "Financial", "tips": ["Include sponsor's financial details"]},
        {"name": "No Objection Certificate (NOC)", "description": "From employer or institution confirming no objection to travel", "category": "Supporting", "tips": []},
    ])
    return base


def _get_warnings(
    dest: str,
    nationality: str,
    visa_key: str,
    duration: int,
) -> list[dict]:
    """Build personalised warnings."""
    warnings: list[dict] = []
    warnings.extend(list(_COUNTRY_WARNINGS))

    nat = _normalise_code(nationality)

    if dest in _SCHENGEN_COUNTRIES or dest == "EU":
        warnings.append(dict(_EU_SCHENGEN_INFO))

    if nat == dest:
        warnings.append({
            "message": "You appear to be applying for a visa in your own country. Please verify if a visa is required for domestic travel.",
            "severity": WarningSeverity.CRITICAL,
            "category": "eligibility",
        })

    if duration <= _SHORT_STAY_DAYS:
        warnings.append(dict(_SHORT_STAY_WARNING))
    elif duration >= _LONG_STAY_DAYS:
        warnings.append(dict(_LONG_STAY_WARNING))

    if visa_key == "student":
        warnings.append(dict(_STUDENT_VISA_WARNING))
    elif visa_key == "work":
        warnings.append(dict(_WORK_VISA_WARNING))

    if duration > 90 and dest not in {"US", "CA", "AU", "GB", "NZ"}:
        warnings.append({
            "message": "Stays exceeding 90 days in this destination may require a residence permit in addition to or instead of a standard visa.",
            "severity": WarningSeverity.WARNING,
            "category": "requirements",
        })

    return warnings


def _get_application_steps(dest: str, visa_key: str) -> list[dict]:
    """Build ordered application steps, merging country-specific instructions."""
    steps: list[dict] = list(_BASE_STEPS)
    overrides = _COUNTRY_SPECIFIC_STEPS.get(dest, [])

    for override in overrides:
        idx = next((i for i, s in enumerate(steps) if s["order"] == override["order"]), None)
        if idx is not None:
            steps[idx] = override
        else:
            steps.append(override)

    steps.sort(key=lambda s: s["order"])
    return steps


def generate_checklist(request: ChecklistRequest) -> ChecklistData:
    """Generate a personalised visa checklist based on the user profile."""
    dest = _normalise_code(request.destination_country)
    nationality = _normalise_code(request.nationality)
    visa_key = _resolve_visa_key(request.visa_type)
    duration = request.duration_days

    dest_name = _COUNTRY_NAMES.get(dest, dest)
    nat_name = _COUNTRY_NAMES.get(nationality, nationality)
    visa_label = _VISA_TYPE_LABELS.get(visa_key, request.visa_type.title())

    raw_required = _get_required_docs(dest, visa_key)
    required_docs = [
        ChecklistDocument(
            name=d["name"],
            description=d.get("description", ""),
            category=d.get("category", "General"),
            status=DocumentStatus.REQUIRED,
            tips=d.get("tips", []),
        )
        for d in raw_required
    ]

    raw_optional = _get_optional_docs(visa_key)
    optional_docs = [
        ChecklistDocument(
            name=d["name"],
            description=d.get("description", ""),
            category=d.get("category", "General"),
            status=DocumentStatus.OPTIONAL,
            tips=d.get("tips", []),
        )
        for d in raw_optional
    ]

    warnings = [
        ChecklistWarning(
            message=w["message"],
            severity=w["severity"],
            category=w.get("category", "general"),
        )
        for w in _get_warnings(dest, nationality, visa_key, duration)
    ]

    raw_steps = _get_application_steps(dest, visa_key)
    application_steps = [
        ChecklistApplicationStep(
            order=s["order"],
            title=s["title"],
            description=s["description"],
            estimated_time=s.get("estimated_time", ""),
        )
        for s in raw_steps
    ]

    if visa_key in ("student", "work"):
        est_processing = "4-12 weeks"
        est_cost = "$150-$500"
    elif visa_key in ("business",):
        est_processing = "2-6 weeks"
        est_cost = "$100-$300"
    else:
        est_processing = "2-4 weeks"
        est_cost = "$50-$200"

    return ChecklistData(
        profile_summary={
            "nationality": nat_name,
            "nationality_code": nationality,
            "destination": dest_name,
            "destination_code": dest,
            "visa_type": visa_label,
            "visa_key": visa_key,
            "travel_purpose": request.travel_purpose,
            "duration_days": duration,
            "duration_label": f"{duration} day{'s' if duration != 1 else ''}",
            "stay_category": "short_stay" if duration <= _SHORT_STAY_DAYS else "long_stay",
        },
        required_documents=required_docs,
        optional_documents=optional_docs,
        warnings=warnings,
        application_steps=application_steps,
        estimated_processing_time=est_processing,
        estimated_cost=est_cost,
    )
