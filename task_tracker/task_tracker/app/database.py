from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Iterator

from peewee import InterfaceError, OperationalError, PostgresqlDatabase, ProgrammingError

from app.config import Config
from app.exceptions import DatabaseUnavailableError

logger = logging.getLogger(__name__)

_DB_ERRORS = (OperationalError, InterfaceError, ProgrammingError)


def create_database(config: Config) -> PostgresqlDatabase:
    return PostgresqlDatabase(
        config.postgres_db,
        user=config.postgres_user,
        password=config.postgres_password,
        host=config.postgres_host,
        port=config.postgres_port,
        connect_params={"connect_timeout": 5},
    )


@contextmanager
def db_connection(db: PostgresqlDatabase) -> Iterator[PostgresqlDatabase]:
    try:
        db.connect(reuse_if_open=True)
    except _DB_ERRORS as exc:
        logger.error("Нет соединения с БД: %s", exc)
        raise DatabaseUnavailableError() from exc
    try:
        yield db
    except _DB_ERRORS as exc:
        logger.error("Сбой БД во время запроса: %s", exc)
        raise DatabaseUnavailableError() from exc
    finally:
        if not db.is_closed():
            db.close()


@contextmanager
def db_transaction(db: PostgresqlDatabase) -> Iterator[None]:
    with db_connection(db):
        with db.atomic():
            yield