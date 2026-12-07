"""Инициализация базы данных через Peewee."""
from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Generator

from peewee import PostgresqlDatabase

from app.config import Config

logger = logging.getLogger(__name__)


def create_database(config: Config) -> PostgresqlDatabase:
    """Создаёт и настраивает объект базы данных."""
    db = PostgresqlDatabase(
        config.postgres_db,
        user=config.postgres_user,
        password=config.postgres_password,
        host=config.postgres_host,
        port=config.postgres_port,
    )
    return db


@contextmanager
def db_transaction(db: PostgresqlDatabase) -> Generator[None, None, None]:
    """Контекстный менеджер для управления транзакцией.

    Пример использования:
        with db_transaction(db):
            TaskModel.create(title="Новая задача")

    Гарантирует, что транзакция будет либо закоммичена,
    либо откатана при возникновении ошибки.
    """
    db.connect(reuse_if_open=True)
    try:
        with db.atomic():
            yield
    except Exception:
        logger.exception("Транзакция откатлена из-за ошибки")
        raise
