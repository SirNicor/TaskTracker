from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskStatus


class UserRepository(ABC):
    @abstractmethod
    def create(self, username: str, password_hash: str) -> User: ...

    @abstractmethod
    def get_by_id(self, user_id: int) -> User | None: ...

    @abstractmethod
    def get_by_username(self, username: str) -> User | None: ...


class TaskRepository(ABC):
    @abstractmethod
    def create(self, owner_id: int, title: str, description: str | None, status: TaskStatus) -> Task: ...

    @abstractmethod
    def get_by_id(self, task_id: int, owner_id: int) -> Task | None: ...

    @abstractmethod
    def list(self, owner_id: int, status: TaskStatus | None, search: str | None, limit: int, offset: int) -> list[Task]: ...

    @abstractmethod
    def count(self, owner_id: int, status: TaskStatus | None, search: str | None) -> int: ...

    @abstractmethod
    def update(self, task_id: int, owner_id: int, title: str | None, description: str | None, status: TaskStatus | None) -> Task | None: ...

    @abstractmethod
    def delete(self, task_id: int, owner_id: int) -> bool: ...