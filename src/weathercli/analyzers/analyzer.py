"""Реализация класса WeatherReport (Задание 3 ЛР 8)."""

from typing import Callable

Transformer = Callable[[list[float]], list[float]]


class WeatherReport:
    """Хранит числовые метеоданные и применяет к ним преобразователи."""

    def __init__(self, data: list[float]) -> None:
        self._data: list[float] = list(data)
        self._history: list[str] = []

    @property
    def data(self) -> list[float]:
        """Возвращает копию текущих значений."""
        return list(self._data)

    def __call__(self, transformer: Transformer) -> "WeatherReport":
        """Применяет преобразователь и сохраняет имя операции в истории."""
        self._data = transformer(self._data)
        name = getattr(transformer, "__name__", str(transformer))
        self._history.append(name)
        return self

    def __len__(self) -> int:
        """Возвращает количество элементов в отчёте."""
        return len(self._data)

    def __str__(self) -> str:
        """Возвращает строковое представление отчёта."""
        preview = self._data[:5]
        suffix = "..." if len(self._data) > 5 else ""
        return f"WeatherReport(data={preview}{suffix}, count={len(self)})"

    def history(self) -> list[str]:
        """Возвращает список применённых преобразований."""
        return list(self._history)