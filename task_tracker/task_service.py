
from __future__ import annotations

import logging
from typing import Optional

from app.repositories.base import TaskRepository
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate

logger = logging.getLogger(__name__)


class TaskNotFoundError(Exception):

    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Задача с id={task_id} не найдена")


class TaskService:

    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    def create_task(self, data: TaskCreate) -> TaskResponse:
        return self._repository.create(data)

    def get_task(self, task_id: int) -> TaskResponse:
        task = self._repository.get_by_id(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def list_tasks(
        self,
        status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[TaskResponse]:
        return self._repository.list(status=status, search=search)

    def update_task(self, task_id: int, data: TaskUpdate) -> TaskResponse:
        task = self._repository.update(task_id, data)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def delete_task(self, task_id: int) -> None:
        deleted = self._repository.delete(task_id)
        if not deleted:
            raise TaskNotFoundError(task_id)
