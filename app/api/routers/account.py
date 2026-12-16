from fastapi import APIRouter, Depends

from app.api.dependencies import get_accounts_service, get_current_user
from app.db.models import Account
from app.schemas.account import (
    AccountResponseSchema,
    AccountCreateSchema,
    AccountUpdatePasswordSchema,
)
from app.schemas.auth import TokenPairResponseSchema
from app.services.account import AccountsService


router = APIRouter(
    prefix="/accounts",
    tags=["accounts"],
)


@router.post("/register", response_model=TokenPairResponseSchema, status_code=201)
async def register(
    new_account: AccountCreateSchema,
    accounts_service: AccountsService = Depends(get_accounts_service),
) -> AccountResponseSchema:
    return await accounts_service.register(new_account)


@router.patch("/", status_code=200)
async def update_password(
    new_password: AccountUpdatePasswordSchema,
    current_user: Account = Depends(get_current_user),
    accounts_service: AccountsService = Depends(get_accounts_service),
):
    await accounts_service.update_password(current_user.id, new_password)
