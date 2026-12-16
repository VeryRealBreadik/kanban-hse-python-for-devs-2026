from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_current_user, get_tasks_service
from app.db.models import Account
from app.schemas.task import (
    TaskAssignUsersSchema,
    TaskChangeStatusSchema,
    TaskCreateSchema,
    TaskResponseSchema,
    TaskSearchQuerySchema,
    TaskInfoUpdateSchema,
    TaskUnassignUserSchema,
)
from app.services.task import TasksService


router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
)


@router.get("/", response_model=list[TaskResponseSchema], status_code=200)
async def search_tasks(
    search_query: TaskSearchQuerySchema = Query(),
    tasks_service: TasksService = Depends(get_tasks_service),
) -> list[TaskResponseSchema]:
    return await tasks_service.search_tasks(search_query)


@router.post("/", response_model=TaskResponseSchema, status_code=201)
async def create_task(
    new_task: TaskCreateSchema,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
) -> TaskResponseSchema:
    return await tasks_service.create_task(current_user.id, new_task)


@router.patch("/{id}/info", response_model=TaskResponseSchema, status_code=200)
async def update_task_info(
    id: int,
    updates: TaskInfoUpdateSchema,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
) -> TaskResponseSchema:
    return await tasks_service.update_task_info(current_user.id, id, updates)


@router.patch("/{id}/status", response_model=TaskResponseSchema, status_code=200)
async def change_task_status(
    id: int,
    updates: TaskChangeStatusSchema,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
) -> TaskResponseSchema:
    return await tasks_service.change_task_status(current_user.id, id, updates)


@router.post("/{id}/assignees", response_model=TaskResponseSchema, status_code=201)
async def assign_users_to_task(
    id: int,
    updates: TaskAssignUsersSchema,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
) -> TaskResponseSchema:
    return await tasks_service.assign_users_to_task(current_user.id, id, updates)


@router.delete("/{id}/assignees", response_model=TaskResponseSchema, status_code=200)
async def unassign_user_from_task(
    id: int,
    updates: TaskUnassignUserSchema,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
) -> TaskResponseSchema:
    return await tasks_service.unassign_user_from_task(current_user.id, id, updates)


@router.delete("/{id}", status_code=204)
async def delete_task(
    id: int,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
):
    await tasks_service.delete_task(current_user.id, id)
