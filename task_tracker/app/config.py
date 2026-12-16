from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Config:
    postgres_host: str
    postgres_port: int
    postgres_user: str
    postgres_password: str
    postgres_db: str
    secret_key: str
    access_token_expire_minutes: int = 60
    pbkdf2_iterations: int = 120_000

    @classmethod
    def from_env(cls) -> Config:
        load_dotenv()
        secret = os.getenv("SECRET_KEY", "")
        if len(secret) < 32:
            raise ConfigError(
                "SECRET_KEY не задан или короче 32 символов. Сгенерируйте:\n"
                '  python -c "import secrets; print(secrets.token_urlsafe(48))"\n'
                "и запишите в .env"
            )
        if secret.startswith("change-me"):
            raise ConfigError("SECRET_KEY — placeholder из .env.example. Замените на случайную строку.")
        try:
            port = int(os.getenv("POSTGRES_PORT", "5432"))
            expire = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
            iterations = int(os.getenv("PBKDF2_ITERATIONS", "120000"))
        except ValueError as exc:
            raise ConfigError(f"Некорректное число в переменных окружения: {exc}") from exc
        if expire <= 0:
            raise ConfigError("ACCESS_TOKEN_EXPIRE_MINUTES должен быть > 0")
        if iterations < 10_000:
            raise ConfigError("PBKDF2_ITERATIONS слишком мал (минимум 10000)")
        return cls(
            postgres_host=os.getenv("POSTGRES_HOST", "localhost"),
            postgres_port=port,
            postgres_user=os.getenv("POSTGRES_USER", "postgres"),
            postgres_password=os.getenv("POSTGRES_PASSWORD", "postgres"),
            postgres_db=os.getenv("POSTGRES_DB", "task_tracker"),
            secret_key=secret,
            access_token_expire_minutes=expire,
            pbkdf2_iterations=iterations,
        )

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )