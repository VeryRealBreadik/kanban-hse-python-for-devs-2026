from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.task import TasksRepository
from app.dtos.task import TaskChangeStatusDTO, TaskCreateDTO, TaskInfoUpdateDTO
from app.exceptions import InsufficientPermissionsError
from app.schemas.task import (
    TaskChangeStatusSchema,
    TaskCreateSchema,
    TaskInfoUpdateSchema,
    TaskResponseSchema,
    TaskSearchQuerySchema,
)


class TasksService:
    def __init__(self, session: AsyncSession, tasks_repo: TasksRepository):
        self.session = session
        self.tasks_repo = tasks_repo

    async def search_tasks(
        self, search_query: TaskSearchQuerySchema
    ) -> list[TaskResponseSchema]:
        tasks = await self.tasks_repo.search_tasks(search_query)
        return [
            TaskResponseSchema(
                id=task.id,
                title=task.title,
                description=task.description,
                task_type=task.task_type,
                status=task.status,
                owner_account_id=task.owner_account_id,
                created_at=task.created_at,
            )
            for task in tasks
        ]

    async def create_task(
        self, requested_by_id: int, new_task: TaskCreateSchema
    ) -> TaskResponseSchema:
        new_task_dto = TaskCreateDTO.model_validate(
            new_task.model_dump(exclude_unset=True)
        )
        new_db_task = self.tasks_repo.create_task(requested_by_id, new_task_dto)
        await self.session.commit()
        await self.session.refresh(new_db_task)
        return new_db_task

    async def update_task_info(
        self, requested_by_id: int, task_id: int, updates: TaskInfoUpdateSchema
    ) -> TaskResponseSchema:
        task = await self.tasks_repo.get_task_by_id(task_id)
        if task.owner_account_id != requested_by_id:
            raise InsufficientPermissionsError(
                "Only task's owner can modify its information."
            )

        updates_dto = TaskInfoUpdateDTO.model_validate(
            updates.model_dump(exclude_unset=True)
        )
        updated_task = self.tasks_repo.update_task_info(task, updates_dto)
        await self.session.commit()
        await self.session.refresh(updated_task)
        return updated_task

    async def change_task_status(
        self, requested_by_id: int, task_id: int, updates: TaskChangeStatusSchema
    ) -> TaskResponseSchema:
        task = await self.tasks_repo.get_task_by_id(task_id)
        await self.session.refresh(task, ["assignees"])
        if (
            task.owner_account_id != requested_by_id
            and requested_by_id not in task.assignees
        ):
            raise InsufficientPermissionsError(
                "Only task's owner or assignees can modify its information."
            )

        updates_dto = TaskChangeStatusDTO(status=updates.status)
        updated_task = self.tasks_repo.change_task_status(task, updates_dto)
        await self.session.commit()
        await self.session.refresh(updated_task)
        return updated_task

    async def delete_task(self, requested_by_id: int, task_id: int) -> None:
        task = await self.tasks_repo.get_task_by_id(task_id)
        if task.owner_account_id != requested_by_id:
            raise InsufficientPermissionsError("Only task's owner can delete it.")

        await self.tasks_repo.delete_task(task)
        await self.session.commit()
