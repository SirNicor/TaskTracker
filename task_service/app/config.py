"""Конфигурация приложения."""
from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass
class Config:
    """Конфигурация проекта.

    Использует dataclass для простоты и наглядности.
    """

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "task_user"
    postgres_password: str = "task_pass"
    postgres_db: str = "task_db"

    @classmethod
    def from_env(cls) -> Config:
        """Создаёт конфигурацию из переменных окружения."""
        return cls(
            postgres_host=os.getenv("POSTGRES_HOST", "localhost"),
            postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
            postgres_user=os.getenv("POSTGRES_USER", "task_user"),
            postgres_password=os.getenv("POSTGRES_PASSWORD", "task_pass"),
            postgres_db=os.getenv("POSTGRES_DB", "task_db"),
        )

    @property
    def database_url(self) -> str:
        """Формирует строку подключения к PostgreSQL."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @staticmethod
    def validate_status(status: str) -> bool:
        """Проверяет, что статус допустим."""
        return status in ("todo", "in_progress", "done")
