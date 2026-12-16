from datetime import datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Account, Task
from app.dtos.task import (
    TaskChangeStatusDTO,
    TaskCreateDTO,
    TaskInfoUpdateDTO,
    TaskSearchQueryDTO,
)


class TasksRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_task_by_id(self, id: int) -> Task | None:
        return await self.session.get(Task, id)

    async def search_tasks(self, search_query: TaskSearchQueryDTO) -> list[Task]:
        stmt = select(Task)
        if search_query.task_type is not None:
            stmt = stmt.where(Task.task_type == search_query.task_type)
        if search_query.created_at is not None:
            start = datetime.combine(search_query.created_at, time.min)
            end = start + timedelta(days=1)
            stmt = stmt.where(
                Task.created_at >= start,
                Task.created_at < end,
            )
        if search_query.owner_id is not None:
            stmt = stmt.where(Task.owner_account_id == search_query.owner_id)
        if search_query.status is not None:
            stmt = stmt.where(Task.status == search_query.status)
        stmt = (
            stmt.order_by(Task.created_at.desc(), Task.id.desc())
            .limit(search_query.limit)
            .offset((search_query.page - 1) * search_query.limit)
        )
        return (await self.session.execute(stmt)).scalars().all()

    def create_task(self, created_by_id: int, new_task: TaskCreateDTO) -> Task:
        new_db_task = Task(
            title=new_task.title,
            description=new_task.description,
            task_type=new_task.task_type,
            owner_account_id=created_by_id,
        )
        self.session.add(new_db_task)
        return new_db_task

    def update_task_info(self, task: Task, updates: TaskInfoUpdateDTO) -> Task:
        values = updates.model_dump(exclude_unset=True)
        for key, value in values.items():
            setattr(task, key, value)
        self.session.add(task)
        return task

    def change_task_status(self, task: Task, updates: TaskChangeStatusDTO) -> Task:
        task.status = updates.status
        self.session.add(task)
        return task

    def assign_users_to_task(self, task: Task, accounts: list[Account]) -> None:
        task.assignees.extend(
            account for account in accounts if account not in task.assignees
        )

    def unassign_user_from_task(self, task: Task, account: Account) -> None:
        task.assignees.remove(account)

    async def delete_task(self, task: Task) -> None:
        await self.session.delete(task)
