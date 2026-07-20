from __future__ import annotations

import re
from typing import Any

from ..models.document import AnalyzedField, DocumentAnalysisResult

# ── Requirement definitions per document type ───────────────────────────

_FieldDef = dict[str, Any]

_REQUIREMENTS: dict[str, dict[str, Any]] = {
    "passport": {
        "label": "Passport",
        "fields": [
            {
                "name": "full_name",
                "label": "Full Name",
                "pattern": r"[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+",
                "required": True,
                "severity": "invalid",
                "hint": "Full name as it appears on the passport bio-data page",
            },
            {
                "name": "passport_number",
                "label": "Passport Number",
                "pattern": r"[A-Z]{1,2}\d{6,9}",
                "required": True,
                "severity": "invalid",
                "hint": "Alphanumeric passport number (e.g. AB1234567)",
            },
            {
                "name": "nationality",
                "label": "Nationality",
                "pattern": r"[A-Z][a-z]+",
                "required": True,
                "severity": "invalid",
                "hint": "Country of citizenship",
            },
            {
                "name": "date_of_birth",
                "label": "Date of Birth",
                "pattern": r"\d{2}[/-]\d{2}[/-]\d{4}",
                "required": True,
                "severity": "invalid",
                "hint": "Date in DD/MM/YYYY or DD-MM-YYYY format",
            },
            {
                "name": "issue_date",
                "label": "Issue Date",
                "pattern": r"\d{2}[/-]\d{2}[/-]\d{4}",
                "required": True,
                "severity": "invalid",
                "hint": "Date the passport was issued",
            },
            {
                "name": "expiry_date",
                "label": "Expiry Date",
                "pattern": r"\d{2}[/-]\d{2}[/-]\d{4}",
                "required": True,
                "severity": "invalid",
                "hint": "Passport expiry date — must have 6+ months validity",
            },
        ],
        "validity_checks": [
            {
                "name": "remaining_validity",
                "label": "Remaining Validity (6+ months)",
                "check": lambda v: True,
                "default_status": "warning",
                "warning_msg": "Could not verify remaining validity. Ensure at least 6 months remain.",
            },
            {
                "name": "blank_pages",
                "label": "Blank Pages (2+)",
                "default_status": "warning",
                "warning_msg": "Could not verify blank pages. Ensure at least 2 blank pages are available.",
            },
            {
                "name": "age_limit",
                "label": "Age Limit (< 10 years since issue)",
                "default_status": "warning",
                "warning_msg": "Could not verify passport age. Ensure the passport was issued less than 10 years ago.",
            },
        ],
    },
    "bank_statement": {
        "label": "Bank Statement",
        "fields": [
            {
                "name": "account_holder",
                "label": "Account Holder Name",
                "pattern": r"[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+",
                "required": True,
                "severity": "invalid",
                "hint": "Name matching the visa applicant",
            },
            {
                "name": "bank_name",
                "label": "Bank Name",
                "pattern": r"[A-Za-z\s]+",
                "required": True,
                "severity": "invalid",
                "hint": "Issuing bank name",
            },
            {
                "name": "statement_period",
                "label": "Statement Period",
                "pattern": r"\d{2}[/-]\d{2}[/-]\d{4}",
                "required": True,
                "severity": "invalid",
                "hint": "Must cover the last 3–6 months",
            },
            {
                "name": "ending_balance",
                "label": "Ending Balance",
                "pattern": r"\d+(?:[.,]\d+)?",
                "required": True,
                "severity": "invalid",
                "hint": "Current or closing balance",
            },
        ],
        "validity_checks": [
            {
                "name": "sufficient_balance",
                "label": "Sufficient Balance for Trip",
                "check": lambda v: _parse_amount(v.get("ending_balance", "0")) >= 1500 if v.get("ending_balance") else False,
                "default_status": "warning",
                "warning_msg": "Could not verify sufficient balance. Ensure funds cover the full trip.",
            },
            {
                "name": "regular_income",
                "label": "Regular Income Deposits",
                "default_status": "warning",
                "warning_msg": "Look for regular salary/income deposits each month. Large unexplained deposits may raise questions.",
            },
            {
                "name": "official_stamp",
                "label": "Official Bank Stamp / Letterhead",
                "default_status": "warning",
                "warning_msg": "Statement must be on official bank letterhead or stamped. Digital statements should include a QR code or verification link.",
            },
        ],
    },
    "invitation_letter": {
        "label": "Invitation Letter",
        "fields": [
            {
                "name": "host_name",
                "label": "Host Full Name",
                "pattern": r"[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+",
                "required": True,
                "severity": "invalid",
                "hint": "Full name of the host inviting the visitor",
            },
            {
                "name": "host_address",
                "label": "Host Address",
                "required": True,
                "severity": "invalid",
                "hint": "Complete residential address of the host",
                "no_pattern": True,
            },
            {
                "name": "purpose_of_visit",
                "label": "Purpose of Visit",
                "required": True,
                "severity": "invalid",
                "hint": "Clearly state why the visitor is coming",
                "no_pattern": True,
            },
            {
                "name": "duration_of_visit",
                "label": "Duration of Visit",
                "pattern": r"\d+\s+(day|week|month|year)s?",
                "required": True,
                "severity": "invalid",
                "hint": "How long the visitor will stay",
            },
            {
                "name": "host_signature",
                "label": "Host Signature & Date",
                "required": True,
                "severity": "invalid",
                "hint": "Must be signed and dated by the host",
                "no_pattern": True,
            },
        ],
        "validity_checks": [
            {
                "name": "host_immigration_status",
                "label": "Host Immigration / Citizenship Status",
                "default_status": "warning",
                "warning_msg": "Include the host's immigration status (citizen, permanent resident, visa holder) as proof of legal stay.",
            },
            {
                "name": "host_contact",
                "label": "Host Contact Information",
                "default_status": "warning",
                "warning_msg": "Include the host's phone number and email for embassy verification.",
            },
        ],
    },
    "employment_letter": {
        "label": "Employment Letter",
        "fields": [
            {
                "name": "employee_name",
                "label": "Employee Name",
                "pattern": r"[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+",
                "required": True,
                "severity": "invalid",
                "hint": "Full name of the employee",
            },
            {
                "name": "job_title",
                "label": "Job Title",
                "pattern": r"[A-Za-z\s]+",
                "required": True,
                "severity": "invalid",
                "hint": "Current position held",
            },
            {
                "name": "salary",
                "label": "Salary / Compensation",
                "pattern": r"\d+(?:[.,]\d+)?",
                "required": True,
                "severity": "invalid",
                "hint": "Annual or monthly salary",
            },
            {
                "name": "leave_approval",
                "label": "Leave Approval Statement",
                "required": True,
                "severity": "invalid",
                "hint": "Explicit statement that leave is approved for the travel period",
                "no_pattern": True,
            },
            {
                "name": "employer_contact",
                "label": "Employer Contact Details",
                "required": True,
                "severity": "invalid",
                "hint": "Company address, phone, and email for verification",
                "no_pattern": True,
            },
        ],
        "validity_checks": [
            {
                "name": "company_letterhead",
                "label": "Company Letterhead",
                "default_status": "warning",
                "warning_msg": "Letter must be on official company letterhead with the company logo or stamp.",
            },
            {
                "name": "signature",
                "label": "Manager / HR Signature",
                "default_status": "warning",
                "warning_msg": "Must be signed by the manager or HR representative with their printed name and title.",
            },
            {
                "name": "salary_adequacy",
                "label": "Salary Adequacy",
                "check": lambda v: _parse_amount(v.get("salary", "0")) >= 20000 if v.get("salary") else False,
                "default_status": "warning",
                "warning_msg": "Ensure the stated salary is sufficient for the travel purpose.",
            },
        ],
    },
    "travel_insurance": {
        "label": "Travel Insurance",
        "fields": [
            {
                "name": "provider_name",
                "label": "Insurance Provider",
                "pattern": r"[A-Za-z\s]+",
                "required": True,
                "severity": "invalid",
                "hint": "Name of the insurance company",
            },
            {
                "name": "coverage_amount",
                "label": "Coverage Amount",
                "pattern": r"\d+(?:[.,]\d+)?",
                "required": True,
                "severity": "invalid",
                "hint": "Minimum €30,000 for Schengen — varies by country",
            },
            {
                "name": "coverage_dates",
                "label": "Coverage Dates",
                "pattern": r"\d{2}[/-]\d{2}[/-]\d{4}",
                "required": True,
                "severity": "invalid",
                "hint": "Policy start and end dates covering the entire stay",
            },
            {
                "name": "policy_number",
                "label": "Policy Number",
                "pattern": r"[A-Za-z0-9-]+",
                "required": True,
                "severity": "invalid",
                "hint": "Unique policy identification number",
            },
        ],
        "validity_checks": [
            {
                "name": "medical_coverage",
                "label": "Medical Emergency Coverage",
                "default_status": "warning",
                "warning_msg": "Policy must explicitly cover medical emergencies, hospitalization, and doctor visits.",
            },
            {
                "name": "repatriation",
                "label": "Repatriation Coverage",
                "default_status": "warning",
                "warning_msg": "Policy must cover repatriation of remains and emergency evacuation.",
            },
            {
                "name": "coverage_sufficient",
                "label": "Minimum Coverage Threshold (€30,000)",
                "check": lambda v: _parse_amount(v.get("coverage_amount", "0")) >= 30000 if v.get("coverage_amount") else False,
                "default_status": "warning",
                "warning_msg": "Schengen requires minimum €30,000 coverage. Other destinations may have different requirements.",
            },
        ],
    },
}


def _parse_amount(text: str) -> float:
    cleaned = re.sub(r"[^\d.,]", "", text)
    cleaned = cleaned.replace(",", "")
    try:
        return float(cleaned)
    except (ValueError, TypeError):
        return 0.0


def _extract_field_value(content: str, field: _FieldDef) -> str | None:
    if field.get("no_pattern"):
        return None
    pattern = field["pattern"]
    if match := re.search(pattern, content):
        return match.group(0)
    return None


# ── Public API ──────────────────────────────────────────────────────────


def extract_information(document_type: str, content: str) -> dict[str, str | None]:
    cfg = _REQUIREMENTS.get(document_type)
    if not cfg:
        return {}

    result: dict[str, str | None] = {}
    for field in cfg["fields"]:
        if content:
            result[field["name"]] = _extract_field_value(content, field)
        else:
            result[field["name"]] = None
    return result


def check_requirements(
    document_type: str,
    extracted: dict[str, str | None],
) -> list[AnalyzedField]:
    cfg = _REQUIREMENTS.get(document_type)
    if not cfg:
        return []

    results: list[AnalyzedField] = []

    for field in cfg["fields"]:
        value = extracted.get(field["name"])
        if value:
            results.append(
                AnalyzedField(
                    name=field["label"],
                    value=value,
                    status="valid",
                    message=f"Found: {value}",
                )
            )
        elif field["required"]:
            results.append(
                AnalyzedField(
                    name=field["label"],
                    value=None,
                    status=field["severity"],
                    message=field["hint"],
                )
            )

    for check in cfg["validity_checks"]:
        check_fn = check.get("check")
        if check_fn and all(extracted.values()):
            try:
                passed = check_fn(extracted)
                if passed:
                    results.append(
                        AnalyzedField(
                            name=check["label"],
                            value="✓",
                            status="valid",
                            message="Meets requirement.",
                        )
                    )
                    continue
            except Exception:
                pass
        results.append(
            AnalyzedField(
                name=check["label"],
                value=None,
                status="warning",
                message=check["warning_msg"],
            )
        )

    return results


def detect_missing_information(
    document_type: str,
    extracted: dict[str, str | None],
) -> list[str]:
    cfg = _REQUIREMENTS.get(document_type)
    if not cfg:
        return []

    missing: list[str] = []
    for field in cfg["fields"]:
        if field["required"] and not extracted.get(field["name"]):
            missing.append(field["label"])

    # Also check validity warnings
    for check in cfg["validity_checks"]:
        check_fn = check.get("check")
        if check_fn and all(extracted.values()):
            try:
                if check_fn(extracted):
                    continue
            except Exception:
                pass
        missing.append(check["label"])

    return missing


def generate_feedback(
    document_type: str,
    fields: list[AnalyzedField],
    missing: list[str],
) -> list[str]:
    cfg = _REQUIREMENTS.get(document_type)
    label = cfg["label"] if cfg else document_type.replace("_", " ").title()

    recommendations: list[str] = []

    invalid = [f for f in fields if f.status == "invalid"]
    warnings = [f for f in fields if f.status == "warning"]

    if not fields:
        recommendations.append(
            f"No content was provided for analysis. Please submit the extracted "
            f"text from your {label}."
        )
        return recommendations

    if invalid:
        recommendations.append(
            f"The following required {len(invalid)} field(s) could not be detected: "
            f"{', '.join(f.name for f in invalid)}. "
            f"Please ensure your {label} includes all required information."
        )

    if warnings:
        recommendations.append(
            f"Review the following {len(warnings)} item(s) to avoid application delays: "
            f"{', '.join(w.name for w in warnings)}."
        )

    if not recommendations:
        recommendations.append(
            f"Your {label} appears to meet all basic requirements. "
            f"Ensure the document is in PDF format, clearly legible, "
            f"and translated if not in the official language of the destination country."
        )

    recommendations.append(
        f"Upload a high-resolution scan (300 DPI or higher) in colour."
    )

    # Document-type-specific final recommendations
    doc_specific: dict[str, list[str]] = {
        "passport": [
            "Make sure your passport has at least 6 months of remaining validity.",
            "Keep photocopies of the bio-data page and all stamped/visa pages.",
        ],
        "bank_statement": [
            "Ensure the statement is dated within the last 30 days.",
            "If self-employed, supplement with business bank statements and tax returns.",
        ],
        "invitation_letter": [
            "Have the host sign the letter in blue or black ink.",
            "If staying with the host, include proof of their accommodation (e.g. rental agreement).",
        ],
        "employment_letter": [
            "Request the letter on official company letterhead with a wet signature.",
            "If you are self-employed, provide business registration and a letter from your accountant.",
        ],
        "travel_insurance": [
            "Print the policy certificate and keep a copy with your travel documents.",
            "Verify the insurer is recognised by the embassy of your destination.",
        ],
    }
    recommendations.extend(doc_specific.get(document_type, []))

    return recommendations


def analyze(document_type: str, file_name: str, content: str | None = None) -> DocumentAnalysisResult:
    cfg = _REQUIREMENTS.get(document_type)
    label = cfg["label"] if cfg else document_type.replace("_", " ").title()

    extracted = extract_information(document_type, content or "")

    fields = check_requirements(document_type, extracted)
    missing = detect_missing_information(document_type, extracted)
    recommendations = generate_feedback(document_type, fields, missing)

    # Determine overall status
    has_invalid = any(f.status == "invalid" for f in fields)
    has_warning = any(f.status == "warning" for f in fields)

    if has_invalid:
        overall_status = "incomplete"
        confidence = 0.4
    elif has_warning:
        overall_status = "incomplete"
        confidence = 0.7
    elif not content:
        overall_status = "incomplete"
        confidence = 0.3
    else:
        overall_status = "complete"
        confidence = 0.9

    return DocumentAnalysisResult(
        document_type=label,
        status=overall_status,
        fields=fields,
        missing_fields=missing,
        recommendations=recommendations,
        confidence=confidence,
    )
