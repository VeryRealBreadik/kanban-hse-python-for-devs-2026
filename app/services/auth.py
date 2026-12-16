from jwt import InvalidTokenError
from sqlalchemy.ext.asyncio import AsyncSession
from argon2.exceptions import VerifyMismatchError

from app.core.security import create_token_pair, decode_token, verify_password
from app.db.repositories.account import AccountsRepository
from app.exceptions import (
    AccountNotFoundError,
    InvalidAccountPasswordError,
    InvalidRefreshTokenError,
)
from app.schemas.account import AccountResponseSchema
from app.schemas.auth import (
    AccountLoginSchema,
    TokenPairResponseSchema,
    TokenRefreshSchema,
)


class AuthService:
    def __init__(self, session: AsyncSession, accounts_repo: AccountsRepository):
        self.session = session
        self.accounts_repo = accounts_repo

    async def login(self, login_form: AccountLoginSchema) -> TokenPairResponseSchema:
        account = await self.accounts_repo.get_account_by_username(login_form.username)
        if account is None:  # Проверка, существует ли аккаунт
            raise AccountNotFoundError("Account with this id does not exist.")

        try:  # Попытка сверки введённого пароля с хранимым в бд хэшем
            verify_password(
                account.password_hash, login_form.plain_password.get_secret_value()
            )
        except VerifyMismatchError:
            raise InvalidAccountPasswordError("Password is invalid.")

        token_pair = create_token_pair(account.id)
        return TokenPairResponseSchema.model_validate(token_pair.model_dump())

    async def refresh(
        self, refresh_token: TokenRefreshSchema
    ) -> TokenPairResponseSchema:
        try:  # Попытка декодирования токена
            account_id = decode_token(refresh_token.refresh_token)
        except InvalidTokenError:
            raise InvalidRefreshTokenError("Invalid refresh token was provided.")

        token_pair = create_token_pair(account_id)
        return TokenPairResponseSchema.model_validate(token_pair.model_dump())

    async def me(self, requested_by_id: int) -> AccountResponseSchema:
        account = await self.accounts_repo.get_account_by_id(requested_by_id)
        if account is None:  # Проверка, существует ли аккаунт
            raise AccountNotFoundError("Account with this id does not exist.")

        return AccountResponseSchema(
            id=account.id,
            name=account.name,
            surname=account.surname,
            username=account.username,
        )
