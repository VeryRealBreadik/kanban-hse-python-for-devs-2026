from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.db.models import Account


class TestAuthRouter:
    async def test_router_logins_user(
        self, client: AsyncClient, db_session: AsyncSession
    ):
        db_session.add(
            Account(
                name="test-name",
                surname="test-surname",
                username="test-username",
                password_hash=get_password_hash("test-password"),
            )
        )
        await db_session.commit()

        response = await client.post(
            "/auth/login",
            json={
                "username": "test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert "access_token" in data
        assert "refresh_token" in data

    async def test_router_cannot_login_user_with_invalid_password(
        self, client: AsyncClient, db_session: AsyncSession
    ):
        db_session.add(
            Account(
                name="test-name",
                surname="test-surname",
                username="test-username",
                password_hash=get_password_hash("test-password"),
            )
        )
        await db_session.commit()

        response = await client.post(
            "/auth/login",
            json={
                "username": "test-username",
                "plain_password": "invalid-password",
            },
        )

        assert response.status_code == 401

    async def test_router_cannot_login_user_with_nonexistent_username(
        self, client: AsyncClient, db_session: AsyncSession
    ):
        db_session.add(
            Account(
                name="test-name",
                surname="test-surname",
                username="test-username",
                password_hash=get_password_hash("test-password"),
            )
        )
        await db_session.commit()

        response = await client.post(
            "/auth/login",
            json={
                "username": "invalid-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 404

    async def test_router_refreshes_token(
        self,
        client: AsyncClient,
        refresh_token: str,
    ):
        response = await client.post(
            "/auth/refresh",
            json={
                "refresh_token": refresh_token,
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert "access_token" in data
        assert "refresh_token" in data

    async def test_router_cannot_refresh_invalid_token(
        self,
        client: AsyncClient,
        refresh_token: str,
    ):
        response = await client.post(
            "/auth/refresh",
            json={
                "refresh_token": "invalid-token",
            },
        )

        assert response.status_code == 401

    async def test_router_returns_current_account_info(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.get(
            "/auth/me",
            headers=auth_headers,
        )

        assert response.status_code == 200

        data = response.json()

        assert "name" in data
        assert "surname" in data
        assert "username" in data

    async def test_router_cannot_return_current_account_info_when_unauthorized(
        self,
        client: AsyncClient,
    ):
        response = await client.get(
            "/auth/me",
        )

        assert response.status_code == 401
