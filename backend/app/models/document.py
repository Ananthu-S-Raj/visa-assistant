from datetime import datetime

from pydantic import BaseModel, Field


class DocumentChecklistItem(BaseModel):
    id: str
    name: str
    category: str
    required: bool = True
    uploaded: bool = False
    file_name: str | None = None
    uploaded_at: datetime | None = None


class DocumentChecklistRequest(BaseModel):
    visa_type: str | None = None
    country: str | None = None


class DocumentChecklistResponse(BaseModel):
    success: bool = True
    data: list[DocumentChecklistItem]


class DocumentAnalysisRequest(BaseModel):
    document_id: str = Field(..., min_length=1)
    file_name: str = Field(..., min_length=1)
    file_content_b64: str | None = None


class UploadedDocument(BaseModel):
    id: str
    name: str
    category: str
    required: bool
    uploaded: bool = True
    file_name: str
    uploaded_at: datetime


class DocumentAnalysisResponse(BaseModel):
    success: bool = True
    data: UploadedDocument


# ── Deep document analysis models ───────────────────────────────────────


class AnalyzedField(BaseModel):
    name: str
    value: str | None = None
    status: str = Field(..., pattern="^(valid|missing|invalid|warning)$")
    message: str | None = None


class DocumentAnalysisResult(BaseModel):
    document_type: str
    status: str = Field(..., pattern="^(complete|incomplete|invalid)$")
    fields: list[AnalyzedField]
    missing_fields: list[str]
    recommendations: list[str]
    confidence: float = Field(ge=0.0, le=1.0)


class AnalyzeDocumentRequest(BaseModel):
    document_type: str = Field(
        ...,
        pattern="^(passport|bank_statement|invitation_letter|employment_letter|travel_insurance)$",
    )
    file_name: str = Field(..., min_length=1)
    content: str | None = Field(None, description="Extracted text from the document")


class AnalyzeDocumentResponse(BaseModel):
    success: bool = True
    data: DocumentAnalysisResult
