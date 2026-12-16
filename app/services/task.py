from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.account import AccountsRepository
from app.db.repositories.task import TasksRepository
from app.dtos.task import (
    TaskChangeStatusDTO,
    TaskCreateDTO,
    TaskInfoUpdateDTO,
)
from app.exceptions import (
    AccountNotAssignedToTaskError,
    AccountNotFoundError,
    InsufficientPermissionsError,
    TaskNotFoundError,
)
from app.schemas.account import AccountResponseSchema
from app.schemas.task import (
    TaskAssignUsersSchema,
    TaskChangeStatusSchema,
    TaskCreateSchema,
    TaskInfoUpdateSchema,
    TaskResponseSchema,
    TaskSearchQuerySchema,
)


class TasksService:
    def __init__(
        self,
        session: AsyncSession,
        tasks_repo: TasksRepository,
        accounts_repo: AccountsRepository,
    ):
        self.session = session
        self.tasks_repo = tasks_repo
        self.accounts_repo = accounts_repo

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
                assignees=[
                    AccountResponseSchema(
                        id=assignee.id,
                        name=assignee.name,
                        surname=assignee.surname,
                        username=assignee.username,
                    )
                    for assignee in task.assignees
                ],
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
        return TaskResponseSchema(
            id=new_db_task.id,
            title=new_db_task.title,
            description=new_db_task.description,
            task_type=new_db_task.task_type,
            status=new_db_task.status,
            owner_account_id=new_db_task.owner_account_id,
            created_at=new_db_task.created_at,
            assignees=[
                AccountResponseSchema(
                    id=assignee.id,
                    name=assignee.name,
                    surname=assignee.surname,
                    username=assignee.username,
                )
                for assignee in new_db_task.assignees
            ],
        )

    async def update_task_info(
        self, requested_by_id: int, task_id: int, updates: TaskInfoUpdateSchema
    ) -> TaskResponseSchema:
        task = await self.tasks_repo.get_task_by_id(task_id)
        if task is None:  # Проверка, существует ли задача
            raise TaskNotFoundError("Task with this id does not exist.")
        if task.owner_account_id != requested_by_id:  # Проверка, является ли
            # пользователь, модифицирующий основную информацию о задаче - её владельцем
            raise InsufficientPermissionsError(
                "Only task's owner can modify its information."
            )

        updates_dto = TaskInfoUpdateDTO.model_validate(
            updates.model_dump(exclude_unset=True)
        )
        updated_task = self.tasks_repo.update_task_info(task, updates_dto)
        await self.session.commit()
        await self.session.refresh(updated_task)
        return TaskResponseSchema(
            id=updated_task.id,
            title=updated_task.title,
            description=updated_task.description,
            task_type=updated_task.task_type,
            status=updated_task.status,
            owner_account_id=updated_task.owner_account_id,
            created_at=updated_task.created_at,
            assignees=[
                AccountResponseSchema(
                    id=assignee.id,
                    name=assignee.name,
                    surname=assignee.surname,
                    username=assignee.username,
                )
                for assignee in updated_task.assignees
            ],
        )

    async def change_task_status(
        self, requested_by_id: int, task_id: int, updates: TaskChangeStatusSchema
    ) -> TaskResponseSchema:
        task = await self.tasks_repo.get_task_by_id(task_id)
        if task is None:  # Проверка, существует ли задача
            raise TaskNotFoundError("Task with this id does not exist.")
        if task.owner_account_id != requested_by_id and requested_by_id not in [
            assignee.id for assignee in task.assignees
        ]:  # Проверка, является ли пользователь, модифицирующий статус задачи,
            # её владельцем или одним из исполнителей
            raise InsufficientPermissionsError(
                "Only task's owner or assignees can modify its information."
            )

        updates_dto = TaskChangeStatusDTO(status=updates.status)
        updated_task = self.tasks_repo.change_task_status(task, updates_dto)
        await self.session.commit()
        await self.session.refresh(updated_task)
        return TaskResponseSchema(
            id=updated_task.id,
            title=updated_task.title,
            description=updated_task.description,
            task_type=updated_task.task_type,
            status=updated_task.status,
            owner_account_id=updated_task.owner_account_id,
            created_at=updated_task.created_at,
            assignees=[
                AccountResponseSchema(
                    id=assignee.id,
                    name=assignee.name,
                    surname=assignee.surname,
                    username=assignee.username,
                )
                for assignee in updated_task.assignees
            ],
        )

    async def assign_users_to_task(
        self, requested_by_id: int, task_id: int, updates: TaskAssignUsersSchema
    ) -> TaskResponseSchema:  # Метод для назначения исполнителей к задаче.
        # Метод успешно выполняет свою работу, если хотя бы один из введённых
        # id соответствует существующему аккаунту
        task = await self.tasks_repo.get_task_by_id(task_id)
        if task is None:  # Проверка, существует ли задача
            raise TaskNotFoundError("Task with this id does not exist.")
        if task.owner_account_id != requested_by_id:  # Проверка, является ли
            # пользователь, назначающий исполнителя, её владельцем
            raise InsufficientPermissionsError(
                "Only task's owner can assign users to it."
            )

        accounts = await self.accounts_repo.get_accounts_by_ids(updates.account_ids)
        if len(accounts) == 0:  # Проверка, существует ли хотя бы один
            # пользователь с одним из введённых id
            raise AccountNotFoundError("No accounts were found to assign to the task.")

        self.tasks_repo.assign_users_to_task(task, accounts)
        await self.session.commit()
        await self.session.refresh(task)
        return TaskResponseSchema(
            id=task.id,
            title=task.title,
            description=task.description,
            task_type=task.task_type,
            status=task.status,
            owner_account_id=task.owner_account_id,
            created_at=task.created_at,
            assignees=[
                AccountResponseSchema(
                    id=assignee.id,
                    name=assignee.name,
                    surname=assignee.surname,
                    username=assignee.username,
                )
                for assignee in task.assignees
            ],
        )

    async def unassign_user_from_task(
        self, requested_by_id: int, task_id: int, account_id: int
    ) -> TaskResponseSchema:
        task = await self.tasks_repo.get_task_by_id(task_id)
        if task is None:
            raise TaskNotFoundError("Task with this id does not exist.")
        if task.owner_account_id != requested_by_id:
            raise InsufficientPermissionsError(
                "Only task's owner can unassign users from it."
            )

        account = await self.accounts_repo.get_account_by_id(account_id)
        if account is None:  # Проверка, существует ли аккаунт
            raise AccountNotFoundError("Account with this id does not exist")
        if account not in task.assignees:  # Проверка, назначен ли аккаунт,
            # которого снимают с задачи, на саму задачу
            raise AccountNotAssignedToTaskError(
                "Account with this id is not assigned to the task."
            )

        self.tasks_repo.unassign_user_from_task(task, account)
        await self.session.commit()
        await self.session.refresh(task)
        return TaskResponseSchema(
            id=task.id,
            title=task.title,
            description=task.description,
            task_type=task.task_type,
            status=task.status,
            owner_account_id=task.owner_account_id,
            created_at=task.created_at,
            assignees=[
                AccountResponseSchema(
                    id=assignee.id,
                    name=assignee.name,
                    surname=assignee.surname,
                    username=assignee.username,
                )
                for assignee in task.assignees
            ],
        )

    async def delete_task(self, requested_by_id: int, task_id: int) -> None:
        task = await self.tasks_repo.get_task_by_id(task_id)
        if task is None:  # Проверка, существует ли задача
            raise TaskNotFoundError("Task with this id does not exist.")
        if task.owner_account_id != requested_by_id:  # Проверка, является ли
            # пользователь, удаляющий задачу, её владельцем
            raise InsufficientPermissionsError("Only task's owner can delete it.")

        await self.tasks_repo.delete_task(task)
        await self.session.commit()
