from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Task
from app.dtos.task import TaskCreateDTO, TaskUpdateDTO, TaskSearchQueryDTO


class TasksRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_task_by_id(self, id: int) -> Task | None: ...

    async def search_tasks(self, search_query: TaskSearchQueryDTO) -> list[Task]: ...

    def create_task(self, new_task: TaskCreateDTO) -> Task: ...

    def update_task(self, task: Task, updates: TaskUpdateDTO) -> Task: ...

    async def delete_task(self, task: Task) -> None: ...
