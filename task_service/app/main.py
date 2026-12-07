"""Главный модуль приложения FastAPI."""
from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.api.tasks import router as tasks_router
from app.utils.decorators import log_call

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Фабрика приложения FastAPI."""
    app = FastAPI(
        title="Мини-планировщик задач",
        description="Учебный REST API сервис",
        version="1.0.0",
    )

    # Подключаем роутер задач
    app.include_router(tasks_router)

    # Статические файлы (фронтенд)
    static_dir = Path(__file__).resolve().parent.parent / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/health")
    @log_call
    def health_check() -> dict[str, str]:
        """Проверка работоспособности сервиса."""
        return {"status": "ok"}

    @app.get("/")
    def serve_index() -> FileResponse:
        """Главная страница — отдаём index.html."""
        index_path = static_dir / "index.html"
        return FileResponse(str(index_path))

    logger.info("Приложение инициализировано")
    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
