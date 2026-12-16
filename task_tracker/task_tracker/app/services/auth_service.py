from __future__ import annotations

import logging
from dataclasses import dataclass

from app.config import Config
from app.exceptions import InvalidCredentialsError
from app.models.user import User
from app.repositories.base import UserRepository
from app.security import create_access_token, hash_password, verify_password

logger = logging.getLogger(__name__)

_DUMMY_PASSWORD_HASH = "pbkdf2_sha256$120000$" + "00" * 16 + "$" + "00" * 32


@dataclass
class AuthResult:
    user: User
    access_token: str
    expires_in: int


class AuthService:
    def __init__(self, users: UserRepository, config: Config) -> None:
        self._users = users
        self._config = config

    def register(self, username: str, password: str) -> AuthResult:
        password_hash = hash_password(password, self._config.pbkdf2_iterations)
        user = self._users.create(username, password_hash)
        logger.info("Зарегистрирован пользователь id=%s", user.id)
        return self._issue_token(user)

    def login(self, username: str, password: str) -> AuthResult:
        user = self._users.get_by_username(username)
        if user is None:
            verify_password(password, _DUMMY_PASSWORD_HASH)
            logger.info("Неудачный вход: неизвестный username=%s", username)
            raise InvalidCredentialsError()
        if not verify_password(password, user.password_hash):
            logger.info("Неудачный вход: неверный пароль, username=%s", username)
            raise InvalidCredentialsError()
        return self._issue_token(user)

    def _issue_token(self, user: User) -> AuthResult:
        minutes = self._config.access_token_expire_minutes
        token = create_access_token(user.id, self._config.secret_key, minutes)
        return AuthResult(user=user, access_token=token, expires_in=minutes * 60)