from httpx import AsyncClient


async def test_task_full_lifespan(client: AsyncClient):
    assignee1_register_data = (
        await client.post(
            "/accounts/register",
            json={
                "name": "Bob",
                "surname": "Bobov",
                "username": "Assignee1",
                "plain_password": "some-password1",
            },
        )
    ).json()
    assignee2_register_data = (
        await client.post(
            "/accounts/register",
            json={
                "name": "Lev",
                "surname": "Levov",
                "username": "Assignee2",
                "plain_password": "some-password2",
            },
        )
    ).json()

    assignee1_account_id = (
        await client.get(
            "/auth/me",
            headers={
                "Authorization": f"Bearer {assignee1_register_data['access_token']}"
            },
        )
    ).json()["id"]
    assignee2_account_id = (
        await client.get(
            "/auth/me",
            headers={
                "Authorization": f"Bearer {assignee2_register_data['access_token']}"
            },
        )
    ).json()["id"]

    register_response = await client.post(
        "/accounts/register",
        json={
            "name": "Alexey",
            "surname": "surname",
            "username": "Alexey",
            "plain_password": "alexey2027",
        },
    )

    assert register_response.status_code == 201

    register_data = register_response.json()

    assert "access_token" in register_data
    assert "refresh_token" in register_data

    auth_headers = {"Authorization": f"Bearer {register_data['access_token']}"}

    create_task_response = await client.post(
        "/tasks/",
        json={
            "title": "Write e2e test for task's full lifespan asdjasodijsad",
            "task_type": "task",
        },
        headers=auth_headers,
    )

    assert create_task_response.status_code == 201

    create_task_data = create_task_response.json()

    assert "id" in create_task_data
    assert "title" in create_task_data
    assert "description" in create_task_data
    assert "task_type" in create_task_data
    assert "status" in create_task_data
    assert "owner_account_id" in create_task_data
    assert "created_at" in create_task_data
    assert "assignees" in create_task_data

    update_task_response = await client.patch(
        f"/tasks/{create_task_data['id']}/info",
        json={"title": "Write e2e test for task's full lifespan"},
        headers=auth_headers,
    )

    assert update_task_response.status_code == 200

    update_task_data = update_task_response.json()

    assert "id" in update_task_data
    assert "title" in update_task_data
    assert "description" in update_task_data
    assert "task_type" in update_task_data
    assert "status" in update_task_data
    assert "owner_account_id" in update_task_data
    assert "created_at" in update_task_data
    assert "assignees" in update_task_data

    assert update_task_data["title"] == ("Write e2e test for task's full lifespan")
    assert update_task_data["id"] == create_task_data["id"]

    task_id = create_task_data["id"]

    assign_user_response = await client.post(
        f"/tasks/{task_id}/assignees",
        json={"account_ids": [assignee1_account_id]},
        headers=auth_headers,
    )

    assert assign_user_response.status_code == 201

    change_status_response = await client.patch(
        f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=auth_headers
    )

    change_status_data = change_status_response.json()

    assert "id" in change_status_data
    assert "title" in change_status_data
    assert "description" in change_status_data
    assert "task_type" in change_status_data
    assert "status" in change_status_data
    assert "owner_account_id" in change_status_data
    assert "created_at" in change_status_data
    assert "assignees" in change_status_data

    assert change_status_response.status_code == 200
    assert change_status_data["status"] == "in_progress"

    unassign_user_response = await client.delete(
        f"/tasks/{task_id}/assignees/{assignee1_account_id}",
        headers=auth_headers,
    )

    assert unassign_user_response.status_code == 200

    assign_new_user_response = await client.post(
        f"/tasks/{task_id}/assignees",
        json={"account_ids": [assignee2_account_id]},
        headers=auth_headers,
    )

    assert assign_new_user_response.status_code == 201

    final_change_status_response = await client.patch(
        f"/tasks/{task_id}/status", json={"status": "done"}, headers=auth_headers
    )

    final_change_status_data = final_change_status_response.json()

    assert "id" in final_change_status_data
    assert "title" in final_change_status_data
    assert "description" in final_change_status_data
    assert "task_type" in final_change_status_data
    assert "status" in final_change_status_data
    assert "owner_account_id" in final_change_status_data
    assert "created_at" in final_change_status_data
    assert "assignees" in final_change_status_data

    assert final_change_status_response.status_code == 200
    assert final_change_status_data["status"] == "done"
    assert final_change_status_data["id"] == task_id
