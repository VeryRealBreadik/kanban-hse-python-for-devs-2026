from typing import AsyncGenerator, Generator
import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine

from app.core.config import config as app_config


@pytest.fixture(scope="session")
def migrated_db() -> Generator[str, None, None]:
    sync_database_url = app_config.database.sync_url
    async_database_url = app_config.database.async_url
    config = Config("alembic.ini")
    config.set_main_option(
        "sqlalchemy.url", sync_database_url.replace("%", "%%")
    )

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
    async with engine.connect() as connection:
        transaction = await connection.begin()

        async with AsyncSession(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        ) as session:
            yield session

        await transaction.rollback()
