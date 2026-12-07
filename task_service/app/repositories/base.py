"""Абстрактный репозиторий задач."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate


class TaskRepository(ABC):
    """Абстрактный репозиторий.

    Принцип Dependency Inversion (D из SOLID):
    сервис зависит от этой абстракции, а не от конкретной реализации.
    """

    @abstractmethod
    def create(self, data: TaskCreate) -> TaskResponse:
        """Создаёт новую задачу."""
        ...

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[TaskResponse]:
        """Получает задачу по ID."""
        ...

    @abstractmethod
    def list(
        self,
        status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[TaskResponse]:
        """Возвращает список задач с фильтрацией."""
        ...

    @abstractmethod
    def update(self, task_id: int, data: TaskUpdate) -> Optional[TaskResponse]:
        """Обновляет задачу. Возвращает None, если не найдена."""
        ...

    @abstractmethod
    def delete(self, task_id: int) -> bool:
        """Удаляет задачу. Возвращает True, если удалена."""
        ...
