from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Account


class TestAccountsRouter:
    async def test_router_registers_user(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
    ):
        response = await client.post(
            "/accounts/register",
            json={
                "name": "test-name",
                "surname": "test-surname",
                "username": "test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 201

        data = response.json()

        assert "access_token" in data
        assert "refresh_token" in data

        stmt = select(Account).where(Account.username == "test-username")
        db_account = (await db_session.execute(stmt)).scalar_one_or_none()

        assert db_account is not None

    async def test_router_cannot_register_user_with_duplicate_username(
        self,
        client: AsyncClient,
    ):
        await client.post(
            "/accounts/register",
            json={
                "name": "test-name",
                "surname": "test-surname",
                "username": "test-username",
                "plain_password": "test-password",
            },
        )
        response = await client.post(
            "/accounts/register",
            json={
                "name": "test-name",
                "surname": "test-surname",
                "username": "test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 409

    async def test_router_updates_account_password(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.patch(
            "/accounts/",
            json={
                "plain_password": "new-test-password",
            },
            headers=auth_headers,
        )

        assert response.status_code == 200

    async def test_router_cannot_update_account_password_when_user_unauthorized(
        self,
        client: AsyncClient,
    ):
        response = await client.patch(
            "/accounts/",
            json={
                "plain_password": "new-test-password",
            },
        )

        assert response.status_code == 401
