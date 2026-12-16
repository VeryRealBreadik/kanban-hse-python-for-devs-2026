from typing import AsyncGenerator

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.db.models import Account
from app.db.repositories.account import AccountsRepository
from app.db.repositories.task import TasksRepository
from app.services.account import AccountsService
from app.db.session import AsyncSessionMaker
from app.services.task import TasksService
from app.services.auth import AuthService


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionMaker() as session:
        yield session


def get_accounts_repo(
    session: AsyncSession = Depends(get_session),
) -> AccountsRepository:
    return AccountsRepository(session=session)


def get_accounts_service(
    session: AsyncSession = Depends(get_session),
    accounts_repo: AccountsRepository = Depends(get_accounts_repo),
) -> AccountsService:
    return AccountsService(session=session, accounts_repo=accounts_repo)


def get_auth_service(
    session: AsyncSession = Depends(get_session),
    accounts_repo: AccountsRepository = Depends(get_accounts_repo),
) -> AuthService:
    return AuthService(session=session, accounts_repo=accounts_repo)


def get_tasks_repo(session: AsyncSession = Depends(get_session)) -> TasksRepository:
    return TasksRepository(session=session)


def get_tasks_service(
    session: AsyncSession = Depends(get_session),
    tasks_repo: TasksRepository = Depends(get_tasks_repo),
    accounts_repo: AccountsRepository = Depends(get_accounts_repo),
) -> TasksService:
    return TasksService(
        session=session, tasks_repo=tasks_repo, accounts_repo=accounts_repo
    )


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    accounts_repo: AccountsRepository = Depends(get_accounts_repo),
) -> (
    Account
):  # Dependency для получения объекта Account текущего пользователя по предоставленному
    # в headers access token'у
    credentials_exception = HTTPException(
        status_code=401,
        headers={"WWW-Authenticate": "Bearer"},
    )  # Базовая ошибка credentials

    if credentials is None:
        raise credentials_exception

    try:
        account_id = decode_token(credentials.credentials)
    except InvalidTokenError as e:
        raise credentials_exception from e

    account = await accounts_repo.get_account_by_id(account_id)

    if account is None:
        raise credentials_exception

    return account
