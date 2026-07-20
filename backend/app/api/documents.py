from fastapi import APIRouter, UploadFile, File, Query

from ..models.document import (
    AnalyzeDocumentRequest,
    AnalyzeDocumentResponse,
    DocumentAnalysisResponse,
    DocumentChecklistResponse,
)
from ..services import document_analyzer, document_service
from ..utils.errors import AppError

router = APIRouter(prefix="/api/documents", tags=["documents"])

MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB


@router.get("/checklist", response_model=DocumentChecklistResponse)
def get_checklist(visa_type: str | None = None):
    items = document_service.get_checklist(visa_type)
    return DocumentChecklistResponse(data=items)


@router.post("/upload", response_model=DocumentAnalysisResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_id: str = Query(..., min_length=1),
):
    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE:
        raise AppError(status_code=413, detail=f"File too large. Maximum size is {MAX_UPLOAD_SIZE // (1024 * 1024)} MB.")

    result = document_service.upload_document(
        document_id=document_id,
        file_name=file.filename or "unknown",
        file_content=content,
    )
    return DocumentAnalysisResponse(data=result)


@router.patch("/{document_id}/complete")
def toggle_complete(document_id: str):
    item = document_service.mark_document_complete(document_id)
    if item is None:
        from ..utils.errors import NotFoundError
        raise NotFoundError(f"Document {document_id} not found")
    return {"success": True, "data": item.model_dump()}


@router.post("/analyze", response_model=AnalyzeDocumentResponse)
def analyze_document(body: AnalyzeDocumentRequest):
    result = document_analyzer.analyze(
        document_type=body.document_type,
        file_name=body.file_name,
        content=body.content,
    )
    return AnalyzeDocumentResponse(data=result)
