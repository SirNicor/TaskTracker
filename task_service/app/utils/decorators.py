"""Пользовательские декораторы и утилиты."""
from __future__ import annotations

import functools
import logging
import time
from typing import Any, Callable

logger = logging.getLogger(__name__)


def log_call(func: Callable) -> Callable:
    """Декоратор: логирует вызов функции.

    Демонстрирует использование functools.wraps для сохранения
    метаданных оборачиваемой функции.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов %s(args=%s, kwargs=%s)", func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("Завершён %s -> %s", func.__name__, type(result).__name__)
        return result

    return wrapper


def timer(func: Callable) -> Callable:
    """Декоратор: замеряет время выполнения функции.

    Показывает, как декораторы работают с functools.wraps.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            elapsed = time.perf_counter() - start
            logger.info("%s выполнен за %.4f сек", func.__name__, elapsed)

    return wrapper
