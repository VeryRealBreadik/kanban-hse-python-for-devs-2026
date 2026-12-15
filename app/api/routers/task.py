from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_current_user, get_tasks_service
from app.db.models import Account
from app.schemas.task import (
    TaskCreateSchema,
    TaskResponseSchema,
    TaskSearchQuerySchema,
    TaskUpdateSchema,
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
) -> list[TaskResponseSchema]: ...


@router.post("/", response_model=TaskResponseSchema, status_code=201)
async def create_task(
    new_task: TaskCreateSchema,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
) -> TaskResponseSchema: ...


@router.patch("/", response_model=TaskResponseSchema, status_code=200)
async def update_task(
    updates: TaskUpdateSchema,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
) -> TaskResponseSchema: ...


@router.delete("/{id}", status_code=204)
async def delete_task(
    id: int,
    current_user: Account = Depends(get_current_user),
    tasks_service: TasksService = Depends(get_tasks_service),
): ...
