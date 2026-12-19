"""Фабрики преобразователей погоды на замыканиях (Задание 1 ЛР 8)."""

from typing import Callable

Transformer = Callable[[list[float]], list[float]]


def create_celsius_to_fahrenheit() -> Transformer:
    """Возвращает функцию перевода значений температуры из °C в °F: F = C * 9/5 + 32."""
    def converter(values: list[float]) -> list[float]:
        return [value * 9 / 5 + 32 for value in values]

    converter.__name__ = "celsius_to_fahrenheit"
    return converter


def create_rainfall_filter(min_mm: float) -> Transformer:
    """Возвращает функцию, оставляющую значения осадков >= min_mm."""
    def rainfall_filter(values: list[float]) -> list[float]:
        return [value for value in values if value >= min_mm]

    rainfall_filter.__name__ = f"rainfall_filter(min_mm={min_mm})"
    return rainfall_filter


def create_pressure_normalizer(reference: float) -> Transformer:
    """Возвращает функцию нормализации давления относительно эталона reference."""
    def pressure_normalizer(values: list[float]) -> list[float]:
        return [round(value - reference, 4) for value in values]

    pressure_normalizer.__name__ = f"pressure_normalizer(ref={reference})"
    return pressure_normalizer


def create_pipeline(transformers: list[Transformer]) -> Transformer:
    """Возвращает функцию, применяющую список преобразователей последовательно слева направо."""
    steps = list(transformers)

    def pipeline(data: list[float]) -> list[float]:
        current = list(data)
        for transformer in steps:
            current = transformer(current)
        return current

    pipeline.__name__ = "weather_pipeline"
    return pipeline