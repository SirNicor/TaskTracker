from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import auth, health, tasks
from app.config import Config
from app.database import create_database
from app.exceptions import (
    DatabaseUnavailableError,
    InvalidCredentialsError,
    TaskNotFoundError,
    TokenInvalidError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.logging_config import setup_logging
from app.models.task import Task
from app.models.user import User
from app.repositories.task_repository import PeeweeTaskRepository
from app.repositories.user_repository import PeeweeUserRepository
from app.services.auth_service import AuthService
from app.services.task_service import TaskService

logger = logging.getLogger(__name__)
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def _register_exception_handlers(app: FastAPI) -> None:
    def json_error(status_code: int, detail: str, headers: dict | None = None) -> JSONResponse:
        return JSONResponse(status_code=status_code, content={"detail": detail}, headers=headers)

    @app.exception_handler(TokenInvalidError)
    async def token_invalid(request: Request, exc: TokenInvalidError) -> JSONResponse:
        return json_error(401, str(exc), {"WWW-Authenticate": "Bearer"})

    @app.exception_handler(InvalidCredentialsError)
    async def invalid_credentials(request: Request, exc: InvalidCredentialsError) -> JSONResponse:
        return json_error(401, str(exc), {"WWW-Authenticate": "Bearer"})

    @app.exception_handler(UserAlreadyExistsError)
    async def user_exists(request: Request, exc: UserAlreadyExistsError) -> JSONResponse:
        return json_error(409, str(exc))

    @app.exception_handler(TaskNotFoundError)
    async def task_not_found(request: Request, exc: TaskNotFoundError) -> JSONResponse:
        return json_error(404, str(exc))

    @app.exception_handler(UserNotFoundError)
    async def user_not_found(request: Request, exc: UserNotFoundError) -> JSONResponse:
        return json_error(404, str(exc))

    @app.exception_handler(DatabaseUnavailableError)
    async def db_unavailable(request: Request, exc: DatabaseUnavailableError) -> JSONResponse:
        logger.error("БД недоступна: %s %s", request.method, request.url.path)
        return json_error(503, str(exc))

    @app.exception_handler(Exception)
    async def unhandled(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Непредвиденная ошибка: %s %s", request.method, request.url.path)
        return json_error(500, "Внутренняя ошибка сервера")


def create_app() -> FastAPI:
    setup_logging()
    config = Config.from_env()
    db = create_database(config)
    User.bind(db)
    Task.bind(db)

    user_repository = PeeweeUserRepository(db)
    task_repository = PeeweeTaskRepository(db)

    app = FastAPI(title="TaskTracker", description="Учебный многопользовательский планировщик задач", version="2.0.0")
    app.state.config = config
    app.state.db = db
    app.state.user_repository = user_repository
    app.state.auth_service = AuthService(user_repository, config)
    app.state.task_service = TaskService(task_repository)

    _register_exception_handlers(app)
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(auth.me_router)
    app.include_router(tasks.router)

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

        @app.get("/", include_in_schema=False)
        def index() -> FileResponse:
            return FileResponse(STATIC_DIR / "index.html")

    logger.info("Приложение инициализировано")
    return app


app = create_app()