from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_auth_service, get_current_user
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserResponse
from app.services.auth_service import AuthResult, AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])
me_router = APIRouter(tags=["auth"])


def _to_token_response(result: AuthResult) -> TokenResponse:
    return TokenResponse(
        access_token=result.access_token,
        expires_in=result.expires_in,
        user=UserResponse.model_validate(result.user),
    )


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(data: RegisterRequest, service: AuthService = Depends(get_auth_service)) -> TokenResponse:
    return _to_token_response(service.register(data.username, data.password))


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, service: AuthService = Depends(get_auth_service)) -> TokenResponse:
    return _to_token_response(service.login(data.username, data.password))


@me_router.get("/api/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user