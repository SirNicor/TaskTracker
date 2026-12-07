"""Сервис задач — бизнес-логика."""
from __future__ import annotations

import logging
from typing import Optional

from app.repositories.base import TaskRepository
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate

logger = logging.getLogger(__name__)


class TaskNotFoundError(Exception):
    """Исключение: задача не найдена."""

    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Задача с id={task_id} не найдена")


class TaskService:
    """Сервис задач.

    Принцип Single Responsibility (S из SOLID):
    сервис отвечает только за бизнес-логику,
    не знает ни про HTTP, ни про базу данных напрямую.

    Принцип Dependency Inversion (D из SOLID):
    зависит от абстракции TaskRepository.
    """

    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    def create_task(self, data: TaskCreate) -> TaskResponse:
        """Создаёт новую задачу."""
        return self._repository.create(data)

    def get_task(self, task_id: int) -> TaskResponse:
        """Получает задачу по ID. Выбрасывает TaskNotFoundError."""
        task = self._repository.get_by_id(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def list_tasks(
        self,
        status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[TaskResponse]:
        """Возвращает список задач с фильтрацией."""
        return self._repository.list(status=status, search=search)

    def update_task(self, task_id: int, data: TaskUpdate) -> TaskResponse:
        """Обновляет задачу. Выбрасывает TaskNotFoundError."""
        task = self._repository.update(task_id, data)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def delete_task(self, task_id: int) -> None:
        """Удаляет задачу. Выбрасывает TaskNotFoundError."""
        deleted = self._repository.delete(task_id)
        if not deleted:
            raise TaskNotFoundError(task_id)
