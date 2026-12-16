from __future__ import annotations

from peewee import PostgresqlDatabase, fn

from app.database import db_connection, db_transaction
from app.models.task import Task
from app.models.user import utc_now
from app.repositories.base import TaskRepository
from app.schemas.task import TaskStatus


class PeeweeTaskRepository(TaskRepository):
    def __init__(self, db: PostgresqlDatabase) -> None:
        self._db = db

    @staticmethod
    def _conditions(owner_id: int, status: TaskStatus | None, search: str | None) -> tuple:
        conditions = [Task.user_id == owner_id]
        if status is not None:
            conditions.append(Task.status == status.value)
        if search:
            needle = search.lower()
            conditions.append(
                (fn.STRPOS(fn.LOWER(Task.title), needle) > 0)
                | (fn.STRPOS(fn.LOWER(fn.COALESCE(Task.description, "")), needle) > 0)
            )
        return tuple(conditions)

    def create(self, owner_id: int, title: str, description: str | None, status: TaskStatus) -> Task:
        with db_transaction(self._db):
            return Task.create(user=owner_id, title=title, description=description, status=status.value)

    def get_by_id(self, task_id: int, owner_id: int) -> Task | None:
        with db_connection(self._db):
            return Task.get_or_none((Task.id == task_id) & (Task.user_id == owner_id))

    def list(self, owner_id: int, status: TaskStatus | None, search: str | None, limit: int, offset: int) -> list[Task]:
        with db_connection(self._db):
            query = (
                Task.select()
                .where(*self._conditions(owner_id, status, search))
                .order_by(Task.created_at.desc(), Task.id.desc())
                .limit(limit)
                .offset(offset)
            )
            return list(query)

    def count(self, owner_id: int, status: TaskStatus | None, search: str | None) -> int:
        with db_connection(self._db):
            return (
                Task.select(fn.COUNT(Task.id))
                .where(*self._conditions(owner_id, status, search))
                .scalar()
            )

    def update(self, task_id: int, owner_id: int, title: str | None, description: str | None, status: TaskStatus | None) -> Task | None:
        values: dict = {}
        if title is not None:
            values["title"] = title
        if description is not None:
            values["description"] = description
        if status is not None:
            values["status"] = status.value
        with db_transaction(self._db):
            if not values:
                return Task.get_or_none((Task.id == task_id) & (Task.user_id == owner_id))
            values["updated_at"] = utc_now()
            rows = list(
                Task.update(values)
                .where(Task.id == task_id, Task.user_id == owner_id)
                .returning(Task)
                .execute()
            )
            return rows[0] if rows else None

    def delete(self, task_id: int, owner_id: int) -> bool:
        with db_transaction(self._db):
            return Task.delete().where(Task.id == task_id, Task.user_id == owner_id).execute() > 0