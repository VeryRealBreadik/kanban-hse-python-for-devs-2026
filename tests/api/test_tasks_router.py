from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.db.models import Account, Task


class TestTasksRouter:
    async def test_router_returns_tasks(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task = response.json()

        response = await client.get("/tasks/")

        assert response.status_code == 200

        data = response.json()

        assert task in data

    async def test_router_returns_empty_list_when_no_tasks_exist(
        self,
        client: AsyncClient,
    ):
        response = await client.get("/tasks/")

        assert response.status_code == 200
        assert response.json() == []

    async def test_router_creates_task(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        data = response.json()

        assert "id" in data
        assert "status" in data
        assert "created_at" in data
        assert data["title"] == "test-title"
        assert data["description"] == "test-description"
        assert data["task_type"] == "bug"
        assert data["assignees"] == []

        stmt = select(Task).where(Task.id == data["id"])
        db_task = (await db_session.execute(stmt)).unique().scalar_one_or_none()

        assert db_task is not None
        assert db_task.title == "test-title"
        assert db_task.description == "test-description"
        assert db_task.owner_account_id == data["owner_account_id"]

    async def test_router_cannot_create_task_when_user_unauthorized(
        self,
        client: AsyncClient,
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
        )

        assert response.status_code == 401

    async def test_router_updates_task_info(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        response = await client.patch(
            f"/tasks/{task_id}/info",
            json={
                "title": "new-test-title",
                "description": "new-test-description",
            },
            headers=auth_headers,
        )

        assert response.status_code == 200

        data = response.json()

        assert data["title"] == "new-test-title"
        assert data["description"] == "new-test-description"

    async def test_router_cannot_update_task_info_when_user_unauthorized(
        self,
        client: AsyncClient,
    ):
        response = await client.patch(
            "/tasks/1/info",
            json={
                "title": "new-test-title",
            },
        )

        assert response.status_code == 401

    async def test_router_cannot_update_task_info_when_user_is_not_owner(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()

        response = await client.post(
            "/auth/login",
            json={
                "username": "other-test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 200

        other_auth_headers = {
            "Authorization": f"Bearer {response.json()['access_token']}",
        }

        response = await client.patch(
            f"/tasks/{task_id}/info",
            json={
                "title": "new-test-title",
            },
            headers=other_auth_headers,
        )

        assert response.status_code == 403

    async def test_router_cannot_update_nonexistent_task_info(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.patch(
            "/tasks/2147483647/info",
            json={
                "title": "new-test-title",
            },
            headers=auth_headers,
        )

        assert response.status_code == 404

    async def test_router_changes_task_status(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task = response.json()

        assert task["status"] != "in_progress"

        response = await client.patch(
            f"/tasks/{task['id']}/status",
            json={
                "status": "in_progress",
            },
            headers=auth_headers,
        )

        assert response.status_code == 200

        data = response.json()

        assert data["status"] == "in_progress"

    async def test_router_changes_task_status_when_user_is_assignee(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task = response.json()

        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()
        await db_session.refresh(account)

        account_id = account.id

        response = await client.post(
            "/auth/login",
            json={
                "username": "other-test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 200

        other_auth_headers = {
            "Authorization": f"Bearer {response.json()['access_token']}",
        }

        response = await client.post(
            f"/tasks/{task['id']}/assignees",
            json={
                "account_ids": [account_id],
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        assert task["status"] != "in_progress"

        response = await client.patch(
            f"/tasks/{task['id']}/status",
            json={
                "status": "in_progress",
            },
            headers=other_auth_headers,
        )

        assert response.status_code == 200
        assert response.json()["status"] == "in_progress"

    async def test_router_cannot_change_task_status_when_user_unauthorized(
        self,
        client: AsyncClient,
    ):
        response = await client.patch(
            "/tasks/1/status",
            json={
                "status": "in_progress",
            },
        )

        assert response.status_code == 401

    async def test_router_cannot_change_task_status_when_user_is_not_owner_or_assignee(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()

        response = await client.post(
            "/auth/login",
            json={
                "username": "other-test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 200

        other_auth_headers = {
            "Authorization": f"Bearer {response.json()['access_token']}",
        }

        response = await client.patch(
            f"/tasks/{task_id}/status",
            json={
                "status": "in_progress",
            },
            headers=other_auth_headers,
        )

        assert response.status_code == 403

    async def test_router_cannot_change_nonexistent_task_status(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.patch(
            "/tasks/2147483647/status",
            json={
                "status": "in_progress",
            },
            headers=auth_headers,
        )

        assert response.status_code == 404

    async def test_router_assigns_users_to_task(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        first_account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(first_account)
        await db_session.commit()
        await db_session.refresh(first_account)

        first_account_id = first_account.id

        second_account = Account(
            name="test-name",
            surname="test-surname",
            username="second-other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(second_account)
        await db_session.commit()
        await db_session.refresh(second_account)

        second_account_id = second_account.id

        response = await client.post(
            f"/tasks/{task_id}/assignees",
            json={
                "account_ids": [first_account_id, second_account_id],
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        data = response.json()

        assert len(data["assignees"]) == 2

        account_ids = [assignee["id"] for assignee in data["assignees"]]

        assert first_account_id in account_ids
        assert second_account_id in account_ids

    async def test_router_cannot_assign_users_when_user_unauthorized(
        self,
        client: AsyncClient,
    ):
        response = await client.post(
            "/tasks/1/assignees",
            json={
                "account_ids": [1],
            },
        )

        assert response.status_code == 401

    async def test_router_cannot_assign_users_when_user_is_not_owner(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()
        await db_session.refresh(account)

        account_id = account.id

        response = await client.post(
            "/auth/login",
            json={
                "username": "other-test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 200

        other_auth_headers = {
            "Authorization": f"Bearer {response.json()['access_token']}",
        }

        response = await client.post(
            f"/tasks/{task_id}/assignees",
            json={
                "account_ids": [account_id],
            },
            headers=other_auth_headers,
        )

        assert response.status_code == 403

    async def test_router_cannot_assign_users_to_nonexistent_task(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()
        await db_session.refresh(account)

        account_id = account.id

        response = await client.post(
            "/tasks/2147483647/assignees",
            json={
                "account_ids": [account_id],
            },
            headers=auth_headers,
        )

        assert response.status_code == 404

    async def test_router_cannot_assign_nonexistent_users_to_task(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        response = await client.post(
            f"/tasks/{task_id}/assignees",
            json={
                "account_ids": [2147483647],
            },
            headers=auth_headers,
        )

        assert response.status_code == 404

    async def test_router_unassigns_user_from_task(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()
        await db_session.refresh(account)

        account_id = account.id

        response = await client.post(
            f"/tasks/{task_id}/assignees",
            json={
                "account_ids": [account_id],
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        response = await client.delete(
            f"/tasks/{task_id}/assignees/{account_id}",
            headers=auth_headers,
        )

        assert response.status_code == 200

        data = response.json()

        assert data["assignees"] == []

    async def test_router_cannot_unassign_user_when_user_unauthorized(
        self,
        client: AsyncClient,
    ):
        response = await client.delete(
            "/tasks/1/assignees/1",
        )

        assert response.status_code == 401

    async def test_router_cannot_unassign_user_when_user_is_not_owner(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()
        await db_session.refresh(account)

        account_id = account.id

        response = await client.post(
            "/auth/login",
            json={
                "username": "other-test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 200

        other_auth_headers = {
            "Authorization": f"Bearer {response.json()['access_token']}",
        }

        response = await client.post(
            f"/tasks/{task_id}/assignees",
            json={
                "account_ids": [account_id],
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        response = await client.delete(
            f"/tasks/{task_id}/assignees/{account_id}",
            headers=other_auth_headers,
        )

        assert response.status_code == 403

    async def test_router_cannot_unassign_user_from_nonexistent_task(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()
        await db_session.refresh(account)

        account_id = account.id

        response = await client.delete(
            f"/tasks/2147483647/assignees/{account_id}",
            headers=auth_headers,
        )

        assert response.status_code == 404

    async def test_router_cannot_unassign_nonexistent_user_from_task(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        response = await client.delete(
            f"/tasks/{task_id}/assignees/2147483647",
            headers=auth_headers,
        )

        assert response.status_code == 404

    async def test_router_cannot_unassign_user_not_assigned_to_task(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()
        await db_session.refresh(account)

        account_id = account.id

        response = await client.delete(
            f"/tasks/{task_id}/assignees/{account_id}",
            headers=auth_headers,
        )

        assert response.status_code == 404

    async def test_router_deletes_task(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        response = await client.delete(
            f"/tasks/{task_id}",
            headers=auth_headers,
        )

        assert response.status_code == 204

        stmt = select(Task.id).where(Task.id == task_id)
        db_task_id = (await db_session.execute(stmt)).scalar_one_or_none()

        assert db_task_id is None

    async def test_router_cannot_delete_task_when_user_unauthorized(
        self,
        client: AsyncClient,
    ):
        response = await client.delete(
            "/tasks/1",
        )

        assert response.status_code == 401

    async def test_router_cannot_delete_task_when_user_is_not_owner(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        auth_headers: dict[str, str],
    ):
        response = await client.post(
            "/tasks/",
            json={
                "title": "test-title",
                "description": "test-description",
                "task_type": "bug",
            },
            headers=auth_headers,
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        account = Account(
            name="test-name",
            surname="test-surname",
            username="other-test-username",
            password_hash=get_password_hash("test-password"),
        )
        db_session.add(account)
        await db_session.commit()

        response = await client.post(
            "/auth/login",
            json={
                "username": "other-test-username",
                "plain_password": "test-password",
            },
        )

        assert response.status_code == 200

        other_auth_headers = {
            "Authorization": f"Bearer {response.json()['access_token']}",
        }

        response = await client.delete(
            f"/tasks/{task_id}",
            headers=other_auth_headers,
        )

        assert response.status_code == 403

    async def test_router_cannot_delete_nonexistent_task(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ):
        response = await client.delete(
            "/tasks/2147483647",
            headers=auth_headers,
        )

        assert response.status_code == 404
