
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate


class TaskRepository(ABC):

    @abstractmethod
    def create(self, data: TaskCreate) -> TaskResponse:
        ...

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[TaskResponse]:
        ...

    @abstractmethod
    def list(
        self,
        status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[TaskResponse]:
        ...

    @abstractmethod
    def update(self, task_id: int, data: TaskUpdate) -> Optional[TaskResponse]:
        ...

    @abstractmethod
    def delete(self, task_id: int) -> bool:
        ...
