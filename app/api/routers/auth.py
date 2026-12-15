from fastapi import APIRouter, Depends

from app.api.dependencies import get_auth_service, get_current_user
from app.db.models import Account
from app.schemas.account import AccountResponseSchema
from app.schemas.auth import (
    AccountLoginSchema,
    TokenPairResponseSchema,
    TokenRefreshSchema,
)
from app.services.auth import AuthService


router = APIRouter(
    prefix="/auth",
    tags=["auth", "login", "refresh"],
)


@router.post("/login", response_model=TokenPairResponseSchema, status_code=200)
async def login(
    login_form: AccountLoginSchema,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenPairResponseSchema: ...


@router.post("/refresh", response_model=TokenPairResponseSchema, status_code=200)
async def refresh(
    refresh_token: TokenRefreshSchema,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenPairResponseSchema: ...


@router.get("/me", response_model=AccountResponseSchema, status_code=200)
async def me(
    current_user: Account = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
) -> AccountResponseSchema: ...
