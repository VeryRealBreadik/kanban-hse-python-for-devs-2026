from fastapi import APIRouter, Depends

from app.api.dependencies import get_accounts_service
from app.schemas.account import (
    AccountResponseSchema,
    AccountCreateSchema,
    AccountUpdatePasswordSchema,
)
from app.services.account import AccountsService


router = APIRouter(
    prefix="/accounts",
    tags=["accounts"],
)


@router.post("/register", response_model=AccountResponseSchema, status_code=201)
async def register(
    new_account: AccountCreateSchema,
    accounts_service: AccountsService = Depends(get_accounts_service),
) -> AccountResponseSchema: ...


@router.patch("/{id}", response_model=AccountResponseSchema, status_code=200)
async def update_password(
    id: int,
    new_password: AccountUpdatePasswordSchema,
) -> AccountResponseSchema: ...
