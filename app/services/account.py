from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_token_pair, get_password_hash
from app.db.repositories.account import AccountsRepository
from app.dtos.account import AccountCreateDTO, AccountUpdatePasswordDTO
from app.exceptions import (
    AccountNotFoundError,
    DuplicateAccountUsernameError,
)
from app.schemas.account import AccountCreateSchema, AccountUpdatePasswordSchema
from app.schemas.auth import TokenPairResponseSchema


class AccountsService:
    def __init__(self, session: AsyncSession, accounts_repo: AccountsRepository):
        self.session = session
        self.accounts_repo = accounts_repo

    async def register(
        self, new_account: AccountCreateSchema
    ) -> TokenPairResponseSchema:
        existing_account = await self.accounts_repo.get_account_by_username(
            new_account.username
        )
        if existing_account is not None:  # Проверка, существует ли уже
            # аккаунт с введённым юзернеймом
            raise DuplicateAccountUsernameError(
                "Account with this username already exists."
            )

        new_account_dto = AccountCreateDTO(
            name=new_account.name,
            surname=new_account.surname,
            username=new_account.username,
            password_hash=get_password_hash(
                new_account.plain_password.get_secret_value()
            ),
        )
        new_account = self.accounts_repo.create_account(new_account_dto)
        await self.session.commit()
        await self.session.refresh(new_account, ["id"])

        token_pair = create_token_pair(new_account.id)
        return TokenPairResponseSchema.model_validate(token_pair.model_dump())

    async def update_password(
        self,
        requested_by_id: int,
        new_password: AccountUpdatePasswordSchema,
    ) -> None:
        account = await self.accounts_repo.get_account_by_id(requested_by_id)
        if account is None:  # Проверка, существует ли аккаунт
            raise AccountNotFoundError("Account with this id does not exist.")

        updates = AccountUpdatePasswordDTO(
            password_hash=get_password_hash(
                new_password.plain_password.get_secret_value()
            ),
        )
        self.accounts_repo.update_account_password(account, updates)
        await self.session.commit()
