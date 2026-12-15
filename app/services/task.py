from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.task import TasksRepository


class TasksService:
    def __init__(self, session: AsyncSession, tasks_repo: TasksRepository):
        self.session = session
        self.tasks_repo = tasks_repo
