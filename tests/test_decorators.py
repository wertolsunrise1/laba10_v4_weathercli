"""Дымовые тесты для декораторов log_calls, count_calls и retry."""

import unittest

from weathercli.decorators import count_calls, log_calls, retry


class TestDecorators(unittest.TestCase):
    """Проверка декораторов."""

    def test_count_calls(self) -> None:
        @count_calls
        def fn(x: list[float]) -> list[float]:
            return x

        fn([1.0])
        fn([2.0])
        self.assertEqual(fn.call_count, 2)

    def test_log_calls_preserves_result(self) -> None:
        @log_calls
        def add_one(values: list[float]) -> list[float]:
            return [v + 1 for v in values]

        self.assertEqual(add_one([1.0, 2.0]), [2.0, 3.0])

    def test_retry_succeeds_on_second_attempt(self) -> None:
        state = {"tries": 0}

        @retry(times=3)
        def unstable() -> float:
            state["tries"] += 1
            if state["tries"] < 2:
                raise ConnectionError("сбой")
            return 19.5

        self.assertEqual(unstable(), 19.5)
        self.assertEqual(state["tries"], 2)


if __name__ == "__main__":
    unittest.main()