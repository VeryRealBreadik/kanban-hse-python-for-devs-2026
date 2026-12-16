from datetime import date, datetime

from pydantic import BaseModel, Field

from app.db.models import TaskStatus, TaskType
from app.schemas.account import AccountResponseSchema


class TaskResponseSchema(BaseModel):
    id: int
    title: str = Field(min_length=4, max_length=200)
    description: str | None = None
    task_type: TaskType
    status: TaskStatus
    owner_account_id: int
    created_at: datetime

    assignees: list[AccountResponseSchema]


class TaskSearchQuerySchema(BaseModel):
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=10, ge=1, le=200)
    task_type: TaskType | None = None
    created_at: date | None = None
    owner_id: int | None = None
    status: TaskStatus | None = None


class TaskCreateSchema(BaseModel):
    title: str = Field(min_length=4, max_length=200)
    description: str | None = None
    task_type: TaskType = TaskType.TASK


class TaskInfoUpdateSchema(BaseModel):
    title: str | None = Field(default=None, min_length=4, max_length=200)
    description: str | None = None
    task_type: TaskType | None = None


class TaskChangeStatusSchema(BaseModel):
    status: TaskStatus


class TaskAssignUsersSchema(BaseModel):
    account_ids: list[int]


class TaskUnassignUserSchema(BaseModel):
    account_id: int
