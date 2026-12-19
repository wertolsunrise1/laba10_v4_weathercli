"""Пакет weathercli для обработки и анализа показаний метеостанции (Вариант 4 / Closure_4)."""

from weathercli.analyzers import WeatherReport
from weathercli.pipeline import WeatherPipeline

__version__ = "1.0.0"
__all__ = ["WeatherReport", "WeatherPipeline", "__version__"]