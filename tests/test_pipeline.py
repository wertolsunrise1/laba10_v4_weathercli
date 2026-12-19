"""Дымовые тесты для WeatherPipeline."""

import unittest

from weathercli.factories import create_celsius_to_fahrenheit, create_rainfall_filter
from weathercli.pipeline import WeatherPipeline


class TestWeatherPipeline(unittest.TestCase):
    """Проверка класса WeatherPipeline."""

    def test_pipeline_process_len_iter(self) -> None:
        steps = [create_rainfall_filter(1.5), create_celsius_to_fahrenheit()]
        pipe = WeatherPipeline(steps, verbose=False)
        self.assertEqual(len(pipe), 2)
        self.assertEqual(list(pipe), steps)
        self.assertEqual(pipe.process([0.5, 2.0, 10.0]), [35.6, 50.0])


if __name__ == "__main__":
    unittest.main()