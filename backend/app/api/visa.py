from fastapi import APIRouter

from ..models.visa import (
    ApplicationTrackerRequest,
    ApplicationTrackerResponse,
    UpdateStatusRequest,
    VisaRequirementsResponse,
)
from ..services import visa_service

router = APIRouter(prefix="/api", tags=["visa"])


# --- Countries & types ---


@router.get("/visa/countries")
def get_countries():
    return {
        "success": True,
        "data": [c.model_dump() for c in visa_service.get_countries()],
    }


@router.get("/visa/countries/{country_code}/types")
def get_visa_types(country_code: str):
    types = visa_service.get_visa_types(country_code)
    return {"success": True, "data": [t.model_dump() for t in types]}


@router.get(
    "/visa/countries/{country_code}/types/{visa_type_id}/requirements",
    response_model=VisaRequirementsResponse,
)
def get_requirements(country_code: str, visa_type_id: str):
    reqs = visa_service.get_requirements(country_code, visa_type_id)
    return VisaRequirementsResponse(data=reqs)


# --- Applications ---


@router.get("/applications", response_model=ApplicationTrackerResponse)
def list_applications():
    apps = visa_service.get_applications()
    return ApplicationTrackerResponse(data=apps)


@router.get("/applications/{application_id}", response_model=ApplicationTrackerResponse)
def get_application(application_id: str):
    app = visa_service.get_application(application_id)
    return ApplicationTrackerResponse(data=app)


@router.post("/applications", response_model=ApplicationTrackerResponse)
def create_application(body: ApplicationTrackerRequest):
    app = visa_service.create_application(body.country, body.visa_type)
    return ApplicationTrackerResponse(data=app)


@router.patch("/applications/{application_id}/status", response_model=ApplicationTrackerResponse)
def update_status(application_id: str, body: UpdateStatusRequest):
    app = visa_service.update_application_status(application_id, body.status)
    return ApplicationTrackerResponse(data=app)
