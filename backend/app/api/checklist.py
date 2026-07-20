from fastapi import APIRouter

from ..models.visa import ChecklistRequest, ChecklistResponse
from ..services import checklist_generator

router = APIRouter(prefix="/api", tags=["checklist"])


@router.post("/generate-checklist", response_model=ChecklistResponse)
def generate_checklist(body: ChecklistRequest):
    data = checklist_generator.generate_checklist(body)
    return ChecklistResponse(data=data)
