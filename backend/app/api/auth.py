from fastapi import APIRouter, Header
from pydantic import BaseModel, Field

from ..services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str = Field(..., min_length=1, max_length=100)


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class AuthResponse(BaseModel):
    success: bool = True
    data: dict


@router.post("/register", response_model=AuthResponse)
def register(body: RegisterRequest):
    try:
        user = auth_service.register_user(body.email, body.password, body.full_name)
        token = auth_service.create_token(user["id"], user["email"])
        return AuthResponse(data={"user": user, "token": token})
    except ValueError as e:
        from ..utils.errors import AppError
        raise AppError(status_code=409, detail=str(e))


@router.post("/login", response_model=AuthResponse)
def login(body: LoginRequest):
    user = auth_service.authenticate_user(body.email, body.password)
    if user is None:
        from ..utils.errors import AppError
        raise AppError(status_code=401, detail="Invalid email or password")
    token = auth_service.create_token(user["id"], user["email"])
    return AuthResponse(data={"user": user, "token": token})


@router.get("/me", response_model=AuthResponse)
def get_me(authorization: str = Header(default="")):
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        from ..utils.errors import AppError
        raise AppError(status_code=401, detail="Not authenticated")
    user = auth_service.get_current_user(token)
    if user is None:
        from ..utils.errors import AppError
        raise AppError(status_code=401, detail="Invalid or expired token")
    return AuthResponse(data={"user": user})
