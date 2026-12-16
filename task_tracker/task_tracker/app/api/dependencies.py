from __future__ import annotations

from fastapi import Depends, Header, Request
from peewee import PostgresqlDatabase

from app.config import Config
from app.exceptions import TokenInvalidError
from app.models.user import User
from app.repositories.base import UserRepository
from app.security import decode_access_token
from app.services.auth_service import AuthService
from app.services.task_service import TaskService

MAX_AUTH_HEADER_LENGTH = 4096


def get_config(request: Request) -> Config:
    return request.app.state.config


def get_db(request: Request) -> PostgresqlDatabase:
    return request.app.state.db


def get_user_repository(request: Request) -> UserRepository:
    return request.app.state.user_repository


def get_auth_service(request: Request) -> AuthService:
    return request.app.state.auth_service


def get_task_service(request: Request) -> TaskService:
    return request.app.state.task_service


def get_current_user(
    authorization: str | None = Header(default=None),
    config: Config = Depends(get_config),
    users: UserRepository = Depends(get_user_repository),
) -> User:
    if not authorization or len(authorization) > MAX_AUTH_HEADER_LENGTH:
        raise TokenInvalidError("Отсутствует или некорректен заголовок Authorization")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise TokenInvalidError("Ожидается схема Bearer")
    payload = decode_access_token(token.strip(), config.secret_key)
    user = users.get_by_id(payload.sub)
    if user is None:
        raise TokenInvalidError("Пользователь из токена не найден")
    return user