from __future__ import annotations

from peewee import IntegrityError, PostgresqlDatabase

from app.database import db_connection, db_transaction
from app.exceptions import UserAlreadyExistsError
from app.models.user import User
from app.repositories.base import UserRepository


class PeeweeUserRepository(UserRepository):
    def __init__(self, db: PostgresqlDatabase) -> None:
        self._db = db

    def create(self, username: str, password_hash: str) -> User:
        try:
            with db_transaction(self._db):
                return User.create(username=username, password_hash=password_hash)
        except IntegrityError as exc:
            raise UserAlreadyExistsError() from exc

    def get_by_id(self, user_id: int) -> User | None:
        with db_connection(self._db):
            return User.get_or_none(User.id == user_id)

    def get_by_username(self, username: str) -> User | None:
        with db_connection(self._db):
            return User.get_or_none(User.username == username)