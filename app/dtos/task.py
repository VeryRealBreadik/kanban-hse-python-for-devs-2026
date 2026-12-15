from pydantic import BaseModel, Field
from datetime import date

from app.db.models import TaskStatus, TaskType


class TaskSearchQueryDTO(BaseModel):
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=10, ge=1, le=200)
    task_type: TaskType | None = None
    created_at: date | None = None
    owner_id: int | None = None
    status: TaskStatus | None = None


class TaskCreateDTO(BaseModel): ...


class TaskUpdateDTO(BaseModel): ...
