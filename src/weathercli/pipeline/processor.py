"""Реализация класса WeatherPipeline (Задание 4 ЛР 8)."""

from typing import Callable, Iterator

Transformer = Callable[[list[float]], list[float]]


class WeatherPipeline:
    """Последовательно применяет преобразователи к данным."""

    def __init__(self, transformers: list[Transformer], verbose: bool = False) -> None:
        self._transformers: list[Transformer] = list(transformers)
        self._verbose = verbose

    def process(self, data: list[float]) -> list[float]:
        """Последовательно пропускает данные через все преобразователи."""
        current = list(data)
        for transformer in self._transformers:
            name = getattr(transformer, "__name__", str(transformer))
            current = transformer(current)
            if self._verbose:
                print(f"[PIPELINE] Шаг '{name}' -> {current}")
        return current

    def __len__(self) -> int:
        """Возвращает число шагов в конвейере."""
        return len(self._transformers)

    def __iter__(self) -> Iterator[Transformer]:
        """Позволяет итерироваться по преобразователям в конвейере."""
        return iter(self._transformers)