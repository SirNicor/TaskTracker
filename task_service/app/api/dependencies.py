"""Зависимости FastAPI."""
from __future__ import annotations

from functools import lru_cache

from app.config import Config
from app.database import create_database
from app.models.task import TaskModel
from app.repositories.task_repository import PeeweeTaskRepository
from app.services.task_service import TaskService


@lru_cache
def get_config() -> Config:
    """Возвращает конфигурацию (кешируется)."""
    return Config.from_env()


@lru_cache
def get_database():
    """Создаёт и кеширует объект базы данных."""
    config = get_config()
    db = create_database(config)
    # Привязываем БД к модели Peewee
    TaskModel.bind(db)
    return db


def get_task_service() -> TaskService:
    """Создаёт сервис задач с репозиторием.

    Фабрика зависимостей: собирает слои вместе.
    """
    db = get_database()
    repository = PeeweeTaskRepository(db)
    return TaskService(repository)
