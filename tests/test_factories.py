"""Дымовые тесты для фабрик из clousure_4."""

import unittest

from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pipeline,
    create_pressure_normalizer,
    create_rainfall_filter,
)


class TestFactories(unittest.TestCase):
    """Проверка фабрик-замыканий."""

    def test_celsius_to_fahrenheit(self) -> None:
        conv = create_celsius_to_fahrenheit()
        self.assertEqual(conv([0, 100]), [32.0, 212.0])
        self.assertEqual(conv([]), [])

    def test_rainfall_filter(self) -> None:
        flt = create_rainfall_filter(5.0)
        self.assertEqual(flt([0.0, 2.4, 5.0, 12.8]), [5.0, 12.8])

    def test_pressure_normalizer_and_pipeline(self) -> None:
        norm = create_pressure_normalizer(1013.25)
        self.assertEqual(norm([1013.25, 1015.5]), [0.0, 2.25])

        pipe = create_pipeline([create_rainfall_filter(2.0), create_celsius_to_fahrenheit()])
        self.assertEqual(pipe([0.0, 10.0]), [50.0])


if __name__ == "__main__":
    unittest.main()