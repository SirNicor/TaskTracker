"""Инициализация базы данных через Peewee."""
from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Generator

from peewee import PostgresqlDatabase

from app.config import Config

logger = logging.getLogger(__name__)


def create_database(config: Config) -> PostgresqlDatabase:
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
    db.connect(reuse_if_open=True)
    try:
        with db.atomic():
            yield
    except Exception:
        logger.exception("Транзакция откатлена из-за ошибки")
        raise
