
from __future__ import annotations

from functools import lru_cache

from app.config import Config
from app.database import create_database
from app.models.task import TaskModel
from app.repositories.task_repository import PeeweeTaskRepository
from task_tracker.task_service import TaskService


@lru_cache
def get_config() -> Config:
    return Config.from_env()


@lru_cache
def get_database():
    config = get_config()
    db = create_database(config)
    TaskModel.bind(db)
    return db


def get_task_service() -> TaskService:
    db = get_database()
    repository = PeeweeTaskRepository(db)
    return TaskService(repository)
