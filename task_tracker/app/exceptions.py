from __future__ import annotations


class AppError(Exception):
    default_message = "Ошибка приложения"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.default_message)


class UserAlreadyExistsError(AppError):
    default_message = "Имя пользователя уже занято"


class InvalidCredentialsError(AppError):
    default_message = "Неверное имя пользователя или пароль"


class TokenInvalidError(AppError):
    default_message = "Недействительный токен"


class TokenExpiredError(TokenInvalidError):
    default_message = "Срок действия токена истёк"


class UserNotFoundError(AppError):
    default_message = "Пользователь не найден"


class TaskNotFoundError(AppError):
    default_message = "Задача не найдена"


class DatabaseUnavailableError(AppError):
    default_message = "База данных недоступна или не инициализирована (выполните db/init.sql)"