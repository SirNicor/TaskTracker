"""Реализация репозитория задач через Peewee."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from peewee import PostgresqlDatabase

from app.database import db_transaction
from app.models.task import TaskModel
from app.repositories.base import TaskRepository
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate

logger = logging.getLogger(__name__)


class PeeweeTaskRepository(TaskRepository):
    """Репозиторий задач на основе Peewee ORM.

    Принцип Open/Closed (O из SOLID):
    можно добавить новую реализацию (например, для другой БД),
    не меняя сервис.
    """

    def __init__(self, db: PostgresqlDatabase) -> None:
        self._db = db

    def create(self, data: TaskCreate) -> TaskResponse:
        """Создаёт задачу в базе данных."""
        with db_transaction(self._db):
            task = TaskModel.create(
                title=data.title,
                description=data.description,
                status=data.status.value,
            )
        logger.info("Создана задача id=%s title='%s'", task.id, task.title)
        return self._to_response(task)

    def get_by_id(self, task_id: int) -> Optional[TaskResponse]:
        """Получает задачу по идентификатору."""
        try:
            task = TaskModel.get_by_id(task_id)
            return self._to_response(task)
        except TaskModel.DoesNotExist:
            return None

    def list(
        self,
        status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[TaskResponse]:
        """Возвращает список задач с опциональной фильтрацией."""
        query = TaskModel.select()

        if status:
            query = query.where(TaskModel.status == status)

        if search:
            query = query.where(
                TaskModel.title.contains(search) | TaskModel.description.contains(search)
            )

        query = query.order_by(TaskModel.created_at.desc())
        return [self._to_response(t) for t in query]

    def update(self, task_id: int, data: TaskUpdate) -> Optional[TaskResponse]:
        """Обновляет задачу частично."""
        with db_transaction(self._db):
            try:
                task = TaskModel.get_by_id(task_id)
            except TaskModel.DoesNotExist:
                return None

            update_data = data.model_dump(exclude_unset=True)
            if "status" in update_data:
                update_data["status"] = update_data["status"].value

            update_data["updated_at"] = datetime.utcnow()

            TaskModel.update(**update_data).where(TaskModel.id == task_id).execute()

        logger.info("Обновлена задача id=%s", task_id)
        return self.get_by_id(task_id)

    def delete(self, task_id: int) -> bool:
        """Удаляет задачу по ID."""
        with db_transaction(self._db):
            deleted = TaskModel.delete().where(TaskModel.id == task_id).execute()
        if deleted:
            logger.info("Удалена задача id=%s", task_id)
        return deleted > 0

    @staticmethod
    def _to_response(task: TaskModel) -> TaskResponse:
        """Преобразует Peewee-модель в Pydantic-схему ответа."""
        return TaskResponse(
            id=task.id,
            title=task.title,
            description=task.description,
            status=task.status,
            created_at=task.created_at,
            updated_at=task.updated_at,
        )
