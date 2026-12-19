"""Декораторы для метеорологических функций (Задание 2 ЛР 8)."""

import functools
from typing import Any, Callable, TypeVar

FuncType = TypeVar("FuncType", bound=Callable[..., Any])


def log_calls(func: FuncType) -> FuncType:
    """Логирует имя функции, аргументы и возвращаемый результат."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"[LOG] Вызов '{func.__name__}' с args={args}, kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result!r}")
        return result

    return wrapper  # type: ignore[return-value]


def count_calls(func: FuncType) -> FuncType:
    """Считает количество вызовов функции и сохраняет его в атрибуте call_count."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def retry(times: int = 3) -> Callable[[FuncType], FuncType]:
    """Декоратор с параметром: повторяет вызов при исключении до times раз."""
    def decorator(func: FuncType) -> FuncType:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001
                    last_exception = exc
                    print(f"[RETRY] Попытка {attempt}/{times} для '{func.__name__}' не удалась: {exc}")
            assert last_exception is not None
            raise last_exception

        return wrapper  # type: ignore[return-value]

    return decorator