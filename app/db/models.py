from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func, Enum as SAEnum
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped, relationship


class TaskType(StrEnum):
    TASK = "task"
    BUG = "bug"
    FEATURE = "feature"
    IMPROVEMENT = "improvement"


class TaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


def create_sa_enum(
    enum_class: type[StrEnum],
) -> SAEnum:  # Вспомогательная функция для удобной генерации SAEnum для типа колонки
    return SAEnum(
        enum_class,
        values_callable=lambda enum: [
            item.value for item in enum
        ],  # Используем значения членов enum, вместо них самих
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
    )


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(200), nullable=False)
    username: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)

    owned_tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="owner_account",
        passive_deletes="all",
    )
    assigned_tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="assignees",
        secondary="accounts_tasks_assignments",
        passive_deletes=True,
    )


class AccountsTasksAssignment(
    Base
):  # Вспомогательная таблица для отношения Many-to-Many
    __tablename__ = "accounts_tasks_assignments"

    account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id", ondelete="CASCADE"),
        primary_key=True,
    )
    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    task_type: Mapped[TaskType] = mapped_column(
        create_sa_enum(TaskType),
        nullable=False,
        server_default=TaskType.TASK.value,
    )
    owner_account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    status: Mapped[TaskStatus] = mapped_column(
        create_sa_enum(TaskStatus),
        nullable=False,
        server_default=TaskStatus.TODO.value,
    )

    owner_account: Mapped[Account] = relationship(
        "Account",
        back_populates="owned_tasks",
        passive_deletes=True,
    )
    assignees: Mapped[list[Account]] = relationship(
        "Account",
        back_populates="assigned_tasks",
        secondary="accounts_tasks_assignments",
        passive_deletes=True,
        lazy="selectin",  # Аргумент lazy="selectin" используется для того,
        # чтобы аттрибут assignees был подгружен к тому моменту, как к нему обратятся,
        # чтобы избежать ошибки greenlet
    )
