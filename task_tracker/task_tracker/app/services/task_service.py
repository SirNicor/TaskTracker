from __future__ import annotations

from app.decorators import log_execution_time
from app.exceptions import TaskNotFoundError
from app.repositories.base import TaskRepository
from app.schemas.task import TaskCreate, TaskListResponse, TaskResponse, TaskStatus, TaskUpdate


class TaskService:
    def __init__(self, tasks: TaskRepository) -> None:
        self._tasks = tasks

    def create_task(self, owner_id: int, data: TaskCreate) -> TaskResponse:
        task = self._tasks.create(owner_id, data.title, data.description, data.status)
        return TaskResponse.model_validate(task)

    def get_task(self, task_id: int, owner_id: int) -> TaskResponse:
        task = self._tasks.get_by_id(task_id, owner_id)
        if task is None:
            raise TaskNotFoundError()
        return TaskResponse.model_validate(task)

    @log_execution_time
    def list_tasks(self, owner_id: int, status: TaskStatus | None, search: str | None, limit: int, offset: int) -> TaskListResponse:
        search = (search or "").strip() or None
        tasks = self._tasks.list(owner_id, status, search, limit, offset)
        total = self._tasks.count(owner_id, status, search)
        return TaskListResponse(
            tasks=[TaskResponse.model_validate(t) for t in tasks],
            total=total,
            limit=limit,
            offset=offset,
        )

    def update_task(self, task_id: int, owner_id: int, data: TaskUpdate) -> TaskResponse:
        description = data.description
        if description is None and "description" in data.model_fields_set:
            description = ""
        task = self._tasks.update(task_id, owner_id, data.title, description, data.status)
        if task is None:
            raise TaskNotFoundError()
        return TaskResponse.model_validate(task)

    def delete_task(self, task_id: int, owner_id: int) -> None:
        if not self._tasks.delete(task_id, owner_id):
            raise TaskNotFoundError()