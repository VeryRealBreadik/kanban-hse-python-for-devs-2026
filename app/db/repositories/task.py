from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Task
from app.dtos.task import TaskChangeStatusDTO, TaskCreateDTO, TaskInfoUpdateDTO, TaskSearchQueryDTO


class TasksRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_task_by_id(self, id: int) -> Task | None: ...

    async def search_tasks(self, search_query: TaskSearchQueryDTO) -> list[Task]: ...

    def create_task(self, new_task: TaskCreateDTO) -> Task: ...

    def update_task_info(self, task: Task, updates: TaskInfoUpdateDTO) -> Task: ...

    def change_task_status(self, task: Task, updates: TaskChangeStatusDTO) -> Task: ...

    async def delete_task(self, task: Task) -> None: ...
