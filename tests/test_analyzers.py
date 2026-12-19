"""Дымовые тесты для WeatherReport."""

import unittest

from weathercli.analyzers import WeatherReport
from weathercli.factories import create_celsius_to_fahrenheit, create_rainfall_filter


class TestWeatherReport(unittest.TestCase):
    """Проверка класса WeatherReport."""

    def test_report_call_len_str_history(self) -> None:
        report = WeatherReport([0.0, 2.0, 10.0, 20.0])
        self.assertEqual(len(report), 4)
        report(create_rainfall_filter(5.0))(create_celsius_to_fahrenheit())
        self.assertEqual(len(report), 2)
        self.assertEqual(report.data, [50.0, 68.0])
        self.assertEqual(len(report.history()), 2)
        self.assertIn("WeatherReport(", str(report))


if __name__ == "__main__":
    unittest.main()