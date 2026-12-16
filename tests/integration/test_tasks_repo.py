from datetime import date, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Account, Task, TaskStatus, TaskType
from app.db.repositories.task import TasksRepository
from app.dtos.task import (
    TaskChangeStatusDTO,
    TaskCreateDTO,
    TaskInfoUpdateDTO,
    TaskSearchQueryDTO,
)


class TestTasksRepository:
    async def test_repo_gets_task_by_id(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task1 = Task(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account.id,
            status=TaskStatus.CANCELLED,
        )
        new_task2 = Task(
            title="test-title2",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.IN_PROGRESS,
        )
        db_session.add_all([new_task1, new_task2])
        await db_session.flush()
        await db_session.refresh(new_task1, ["id"])
        new_task1_id = new_task1.id

        db_task = await repo.get_task_by_id(new_task1_id)

        assert db_task is not None
        assert (db_task.id, db_task.title) == (new_task1.id, new_task1.title)

    async def test_repo_cannot_get_nonexistent_task_by_id(
        self, db_session: AsyncSession
    ):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task1 = Task(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account.id,
            status=TaskStatus.CANCELLED,
        )
        new_task2 = Task(
            title="test-title2",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.IN_PROGRESS,
        )
        db_session.add_all([new_task1, new_task2])
        await db_session.flush()
        await db_session.refresh(new_task1, ["id"])
        new_task1_id = new_task1.id

        db_task = await repo.get_task_by_id(new_task1_id + 999)

        assert db_task is None

    async def test_repo_searches_tasks_by_task_type(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task1 = Task(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account.id,
            status=TaskStatus.CANCELLED,
        )
        new_task2 = Task(
            title="test-title2",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.IN_PROGRESS,
        )
        db_session.add_all([new_task1, new_task2])
        await db_session.flush()
        await db_session.refresh(new_task1, ["id"])

        search_query = TaskSearchQueryDTO(
            task_type=TaskType.BUG,
        )
        db_tasks = await repo.search_tasks(search_query)

        assert len(db_tasks) == 1
        assert (db_tasks[0].id, db_tasks[0].title) == (new_task1.id, new_task1.title)

    async def test_repo_searches_tasks_by_created_at(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task1 = Task(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account.id,
            status=TaskStatus.CANCELLED,
        )
        new_task2 = Task(
            title="test-title2",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.IN_PROGRESS,
        )
        db_session.add_all([new_task1, new_task2])
        await db_session.flush()
        await db_session.refresh(new_task1, ["id"])

        search_query = TaskSearchQueryDTO(
            created_at=date(year=2026, month=12, day=15),
        )
        db_tasks = await repo.search_tasks(search_query)

        assert len(db_tasks) == 1
        assert (db_tasks[0].id, db_tasks[0].title) == (new_task2.id, new_task2.title)

    async def test_repo_searches_tasks_by_owner_id(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        db_session.add_all([new_account1, new_account2])
        await db_session.flush()
        await db_session.refresh(new_account1, ["id"])
        await db_session.refresh(new_account2, ["id"])

        new_task1 = Task(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account1.id,
            status=TaskStatus.CANCELLED,
        )
        new_task2 = Task(
            title="test-title2",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
            owner_account_id=new_account2.id,
            status=TaskStatus.IN_PROGRESS,
        )
        db_session.add_all([new_task1, new_task2])
        await db_session.flush()
        await db_session.refresh(new_task1, ["id"])

        search_query = TaskSearchQueryDTO(
            owner_id=new_account1.id,
        )
        db_tasks = await repo.search_tasks(search_query)

        assert len(db_tasks) == 1
        assert (db_tasks[0].id, db_tasks[0].title) == (new_task1.id, new_task1.title)

    async def test_repo_searches_tasks_by_status(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task1 = Task(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account.id,
            status=TaskStatus.CANCELLED,
        )
        new_task2 = Task(
            title="test-title2",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.IN_PROGRESS,
        )
        db_session.add_all([new_task1, new_task2])
        await db_session.flush()
        await db_session.refresh(new_task1, ["id"])

        search_query = TaskSearchQueryDTO(
            status=TaskStatus.CANCELLED,
        )
        db_tasks = await repo.search_tasks(search_query)

        assert len(db_tasks) == 1
        assert (db_tasks[0].id, db_tasks[0].title) == (new_task1.id, new_task1.title)

    async def test_repo_paginates_tasks(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_tasks = []
        for i in range(30):
            new_tasks.append(
                Task(
                    title=f"test-title{i}",
                    created_at=datetime(year=2026, month=10, day=1) + timedelta(days=i),
                    task_type=TaskType.TASK,
                    owner_account_id=new_account.id,
                    status=TaskStatus.IN_PROGRESS,
                )
            )
        db_session.add_all(new_tasks)
        await db_session.flush()
        for new_task in new_tasks:
            await db_session.refresh(new_task, ["id"])

        search_query = TaskSearchQueryDTO(
            page=2,
            limit=10,
        )
        db_tasks = await repo.search_tasks(search_query)

        assert len(db_tasks) == 10
        assert {db_task.id for db_task in db_tasks} == {
            new_task.id for new_task in new_tasks[10:20]
        }

    async def test_repo_searches_tasks_by_task_type_and_status(
        self, db_session: AsyncSession
    ):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task1 = Task(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account.id,
            status=TaskStatus.CANCELLED,
        )
        new_task2 = Task(
            title="test-title2",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.IN_PROGRESS,
        )
        new_task3 = Task(
            title="test-title3",
            created_at=datetime(year=2026, month=12, day=16),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.TODO,
        )
        db_session.add_all([new_task1, new_task2, new_task3])
        await db_session.flush()
        await db_session.refresh(new_task3, ["id"])

        search_query = TaskSearchQueryDTO(
            task_type=TaskType.TASK,
            status=TaskStatus.TODO,
        )
        db_tasks = await repo.search_tasks(search_query)

        assert len(db_tasks) == 1
        assert (db_tasks[0].id, db_tasks[0].title) == (new_task3.id, new_task3.title)

    async def test_repo_searches_tasks_by_owner_id_and_created_at(
        self, db_session: AsyncSession
    ):
        repo = TasksRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        db_session.add_all([new_account1, new_account2])
        await db_session.flush()
        await db_session.refresh(new_account1, ["id"])
        await db_session.refresh(new_account2, ["id"])

        new_task1 = Task(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account1.id,
            status=TaskStatus.CANCELLED,
        )
        new_task2 = Task(
            title="test-title2",
            created_at=datetime(year=2026, month=11, day=1),
            task_type=TaskType.BUG,
            owner_account_id=new_account1.id,
            status=TaskStatus.CANCELLED,
        )
        new_task3 = Task(
            title="test-title3",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
            owner_account_id=new_account2.id,
            status=TaskStatus.IN_PROGRESS,
        )
        db_session.add_all([new_task1, new_task2, new_task3])
        await db_session.flush()
        await db_session.refresh(new_task2, ["id"])

        search_query = TaskSearchQueryDTO(
            owner_id=new_account1.id,
            created_at=date(year=2026, month=11, day=1),
        )
        db_tasks = await repo.search_tasks(search_query)

        assert len(db_tasks) == 1
        assert (db_tasks[0].id, db_tasks[0].title) == (new_task2.id, new_task2.title)

    async def test_repo_creates_task(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task_dto = TaskCreateDTO(
            title="test-title1",
            created_at=datetime(year=2026, month=12, day=15),
            task_type=TaskType.TASK,
        )
        new_task = repo.create_task(new_account.id, new_task_dto)
        await db_session.flush()
        await db_session.refresh(new_task, ["id"])

        db_task = await db_session.get(Task, new_task.id)

        assert db_task is not None
        assert (db_task.id, db_task.title) == (new_task.id, new_task.title)

    async def test_repo_updates_task_info(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task = Task(
            title="test-title",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.TODO,
        )
        db_session.add(new_task)
        await db_session.flush()
        await db_session.refresh(new_task, ["id"])

        updates = TaskInfoUpdateDTO(
            title="new-test-title",
            description="new-description",
            task_type=TaskType.BUG,
        )
        repo.update_task_info(new_task, updates)
        await db_session.flush()

        updated_task = await db_session.get(Task, new_task.id)

        assert updated_task is not None
        assert (
            updated_task.id,
            updated_task.title,
            updated_task.description,
            updated_task.task_type,
        ) == (new_task.id, updates.title, updates.description, updates.task_type)

    async def test_repo_updates_task_status(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task = Task(
            title="test-title",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.TODO,
        )
        db_session.add(new_task)
        await db_session.flush()
        await db_session.refresh(new_task, ["id"])

        updates = TaskChangeStatusDTO(
            status=TaskStatus.IN_PROGRESS,
        )
        repo.change_task_status(new_task, updates)
        await db_session.flush()

        updated_task = await db_session.get(Task, new_task.id)

        assert updated_task is not None
        assert (
            updated_task.id,
            updated_task.status,
        ) == (new_task.id, updates.status)

    async def test_repo_assigns_users_to_task(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        new_account3 = Account(
            name="test-name3",
            surname="test_surname3",
            username="test-username3",
            password_hash="some-password-hash3",
        )
        db_session.add_all([new_account1, new_account2, new_account3])
        await db_session.flush()
        await db_session.refresh(new_account1)
        await db_session.refresh(new_account2)
        await db_session.refresh(new_account3)

        new_task = Task(
            title="test-title",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.TASK,
            owner_account_id=new_account1.id,
            status=TaskStatus.TODO,
        )
        db_session.add(new_task)
        await db_session.flush()
        await db_session.refresh(new_task)

        repo.assign_users_to_task(new_task, [new_account2, new_account3])
        await db_session.flush()
        await db_session.refresh(new_task, ["assignees"])

        assert len(new_task.assignees) == 2
        assert set(new_task.assignees) == {new_account2, new_account3}

    async def test_repo_cannot_assign_same_user_to_task_twice(
        self, db_session: AsyncSession
    ):
        repo = TasksRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        new_account3 = Account(
            name="test-name3",
            surname="test_surname3",
            username="test-username3",
            password_hash="some-password-hash3",
        )
        db_session.add_all([new_account1, new_account2, new_account3])
        await db_session.flush()
        await db_session.refresh(new_account1)
        await db_session.refresh(new_account2)
        await db_session.refresh(new_account3)

        new_task = Task(
            title="test-title",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.TASK,
            owner_account_id=new_account1.id,
            status=TaskStatus.TODO,
        )
        db_session.add(new_task)
        await db_session.flush()
        await db_session.refresh(new_task)
        new_task.assignees.append(new_account2)

        repo.assign_users_to_task(new_task, [new_account2])
        await db_session.flush()
        await db_session.refresh(new_task, ["assignees"])

        assert len(new_task.assignees) == 1
        assert set(new_task.assignees) == {new_account2}

    async def test_repo_unassigns_user_from_task(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        new_account3 = Account(
            name="test-name3",
            surname="test_surname3",
            username="test-username3",
            password_hash="some-password-hash3",
        )
        db_session.add_all([new_account1, new_account2, new_account3])
        await db_session.flush()
        await db_session.refresh(new_account1)
        await db_session.refresh(new_account2)
        await db_session.refresh(new_account3)

        new_task = Task(
            title="test-title",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.TASK,
            owner_account_id=new_account1.id,
            status=TaskStatus.TODO,
        )
        db_session.add(new_task)
        await db_session.flush()
        await db_session.refresh(new_task)
        new_task.assignees.extend([new_account2, new_account3])

        repo.unassign_user_from_task(new_task, new_account2)
        await db_session.flush()
        await db_session.refresh(new_task, ["assignees"])

        assert len(new_task.assignees) == 1
        assert set(new_task.assignees) == {new_account3}

    async def test_repo_deletes_task(self, db_session: AsyncSession):
        repo = TasksRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        new_task = Task(
            title="test-title",
            created_at=datetime(year=2026, month=12, day=1),
            task_type=TaskType.TASK,
            owner_account_id=new_account.id,
            status=TaskStatus.TODO,
        )
        db_session.add(new_task)
        await db_session.flush()
        await db_session.refresh(new_task, ["id"])
        new_task_id = new_task.id

        await repo.delete_task(new_task)
        await db_session.flush()

        deleted_task = await db_session.get(Task, new_task_id)

        assert deleted_task is None
