from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class VisaCountry(BaseModel):
    code: str
    name: str
    flag: str


class VisaType(BaseModel):
    id: str
    name: str
    description: str
    processing_time: str
    fee: str


class VisaRequirement(BaseModel):
    category: str
    items: list[str]


class VisaRequirementsResponse(BaseModel):
    success: bool = True
    data: list[VisaRequirement]


class VisaApplication(BaseModel):
    id: str
    country: str
    visa_type: str
    status: str
    submitted_at: datetime
    last_updated: datetime
    timeline: list["TimelineEvent"] = []


class TimelineEvent(BaseModel):
    id: str
    status: str
    title: str
    description: str
    date: datetime
    completed: bool


class ApplicationTrackerRequest(BaseModel):
    country: str = Field(..., min_length=1)
    visa_type: str = Field(..., min_length=1)


class UpdateStatusRequest(BaseModel):
    status: str = Field(..., min_length=1)


class ApplicationTrackerResponse(BaseModel):
    success: bool = True
    data: VisaApplication | list[VisaApplication]


# --- Checklist Generator Models ---


class DocumentStatus(str, Enum):
    REQUIRED = "required"
    OPTIONAL = "optional"
    CONDITIONAL = "conditional"


class WarningSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class ChecklistRequest(BaseModel):
    nationality: str = Field(..., min_length=2, max_length=3, description="ISO 3166-1 alpha-2 or alpha-3 country code")
    destination_country: str = Field(..., min_length=2, max_length=3, description="ISO 3166-1 alpha-2 or alpha-3 country code")
    visa_type: str = Field(..., min_length=1, description="Visa type identifier (e.g. 'tourist', 'business', 'student', 'work')")
    travel_purpose: str = Field(..., min_length=1, description="Detailed purpose of travel")
    duration_days: int = Field(..., ge=1, le=3650, description="Planned stay duration in days")


class ChecklistDocument(BaseModel):
    name: str
    description: str = ""
    category: str
    status: DocumentStatus
    tips: list[str] = []


class ChecklistWarning(BaseModel):
    message: str
    severity: WarningSeverity
    category: str = "general"


class ChecklistApplicationStep(BaseModel):
    order: int
    title: str
    description: str
    estimated_time: str = ""


class ChecklistData(BaseModel):
    profile_summary: dict
    required_documents: list[ChecklistDocument]
    optional_documents: list[ChecklistDocument]
    warnings: list[ChecklistWarning]
    application_steps: list[ChecklistApplicationStep]
    estimated_processing_time: str = ""
    estimated_cost: str = ""


class ChecklistResponse(BaseModel):
    success: bool = True
    data: ChecklistData
