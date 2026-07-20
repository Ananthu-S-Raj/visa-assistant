from __future__ import annotations

import logging

from ..models.document import DocumentChecklistItem, UploadedDocument
from ..utils.helpers import new_id, utcnow

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# In-memory checklist store
# ---------------------------------------------------------------------------
_CHECKLISTS: dict[str, list[DocumentChecklistItem]] = {}

_BASE_CHECKLIST: list[dict] = [
    {"name": "Valid Passport", "category": "Identity Documents", "required": True},
    {"name": "Passport-size Photographs", "category": "Identity Documents", "required": True},
    {"name": "Visa Application Form", "category": "Application Forms", "required": True},
    {"name": "Travel Itinerary", "category": "Travel Documents", "required": True},
    {"name": "Hotel Reservations", "category": "Travel Documents", "required": True},
    {"name": "Flight Bookings", "category": "Travel Documents", "required": False},
    {"name": "Bank Statements (3-6 months)", "category": "Financial Documents", "required": True},
    {"name": "Employment Letter", "category": "Financial Documents", "required": False},
    {"name": "Tax Returns", "category": "Financial Documents", "required": False},
    {"name": "Travel Insurance", "category": "Insurance", "required": True},
    {"name": "Cover Letter", "category": "Supporting Documents", "required": False},
    {"name": "Invitation Letter", "category": "Supporting Documents", "required": False},
    {"name": "Proof of Accommodation", "category": "Supporting Documents", "required": False},
]

# ---------------------------------------------------------------------------
# Service functions
# ---------------------------------------------------------------------------


def get_checklist(visa_type: str | None = None) -> list[DocumentChecklistItem]:
    key = visa_type or "default"
    if key not in _CHECKLISTS:
        _CHECKLISTS[key] = [
            DocumentChecklistItem(
                id=new_id(),
                name=item["name"],
                category=item["category"],
                required=item["required"],
            )
            for item in _BASE_CHECKLIST
        ]
    return list(_CHECKLISTS[key])


def upload_document(document_id: str, file_name: str, file_content: bytes | None = None) -> UploadedDocument:
    """Mark a checklist item as uploaded.

    Parameters
    ----------
    document_id : str
        ID of the checklist item.
    file_name : str
        Original file name.
    file_content : bytes | None
        Raw file bytes — kept for future full-content analysis.
    """
    logger.info("Upload document_id=%s file=%s size=%s", document_id, file_name, len(file_content) if file_content else 0)

    for items in _CHECKLISTS.values():
        for item in items:
            if item.id == document_id:
                now = utcnow()
                item.uploaded = True
                item.file_name = file_name
                item.uploaded_at = now
                return UploadedDocument(
                    id=item.id,
                    name=item.name,
                    category=item.category,
                    required=item.required,
                    uploaded=True,
                    file_name=file_name,
                    uploaded_at=now,
                )
    return UploadedDocument(
        id=document_id,
        name="Unknown Document",
        category="Other",
        required=False,
        uploaded=True,
        file_name=file_name,
        uploaded_at=utcnow(),
    )


def mark_document_complete(document_id: str) -> DocumentChecklistItem | None:
    for items in _CHECKLISTS.values():
        for item in items:
            if item.id == document_id:
                item.uploaded = not item.uploaded
                logger.info("Toggled document %s to %s", document_id, item.uploaded)
                return item
    return None
