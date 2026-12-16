from typing import AsyncGenerator, Generator
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine

from app.api.dependencies import get_session
from app.core.config import config as app_config
from app.api.fastapi import app as fastapi_app
from app.core.security import get_password_hash
from app.db.models import Account


@pytest.fixture(scope="session")
def migrated_db() -> Generator[str, None, None]:  # Фикстура для применения
    # миграций alembic на тестовой бд
    sync_database_url = app_config.database.sync_url
    async_database_url = app_config.database.async_url
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", sync_database_url.replace("%", "%%"))

    command.upgrade(config, "head")

    yield async_database_url


@pytest_asyncio.fixture
async def engine(migrated_db: str) -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(migrated_db)

    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def db_session(engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    # Фикстура для получения готовой сессии для тестов. Все изменения в конце
    # каждого теста - удаляются
    async with engine.connect() as connection:
        transaction = await connection.begin()

        async with AsyncSession(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        ) as session:
            yield session

        await transaction.rollback()


@pytest_asyncio.fixture
async def app(db_session: AsyncSession) -> AsyncGenerator[FastAPI, None]:
    # Фикстура для подмены обычной сессии на тестовую
    async def override_get_session():
        yield db_session

    fastapi_app.dependency_overrides[get_session] = override_get_session

    try:
        yield fastapi_app
    finally:
        fastapi_app.dependency_overrides.pop(get_session, None)


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    # Фикстура для получения готового клиента для тестирования API
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://127.0.0.1:8080/api/v1",
    ) as client:
        yield client


@pytest_asyncio.fixture
async def account(db_session: AsyncSession) -> Account:
    account = Account(
        name="test-name",
        surname="test-surname",
        username="test-username",
        password_hash=get_password_hash("test-password-123"),
    )

    db_session.add(account)
    await db_session.commit()
    await db_session.refresh(account)

    return account


@pytest_asyncio.fixture
async def tokens(
    client: AsyncClient,
    account: Account,
) -> dict[str, str]:
    response = await client.post(
        "/auth/login",
        json={
            "username": account.username,
            "plain_password": "test-password-123",
        },
    )

    assert response.status_code == 200, response.text

    return response.json()


@pytest.fixture
def access_token(tokens: dict[str, str]) -> str:
    return tokens["access_token"]


@pytest.fixture
def refresh_token(tokens: dict[str, str]) -> str:
    return tokens["refresh_token"]


@pytest.fixture
def auth_headers(access_token: str) -> dict[str, str]:  # Фикстура для получения
    # рабочих хедеров для доступа к защищённым эндпоинтам
    return {"Authorization": f"Bearer {access_token}"}
