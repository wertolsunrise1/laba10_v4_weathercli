"""CLI-утилита weather-cli на базе ЛР № 8 (Вариант 4 / Closure_4)."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from weathercli import WeatherPipeline, WeatherReport, __version__  # noqa: E402
from weathercli.decorators import count_calls, log_calls  # noqa: E402
from weathercli.factories import (  # noqa: E402
    Transformer,
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)

DEFAULT_OUTPUT = Path("data") / "output.txt"
DEFAULT_LOG = Path("data") / "app.log"


class DataFormatError(ValueError):
    """Ошибка формата входного файла с показаниями."""


def write_log(level: str, message: str, log_path: Path = DEFAULT_LOG) -> None:
    """Дописывает строку в журнал работы в формате [YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {message}\n"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(line)
    except OSError as exc:
        print(f"Предупреждение: не удалось записать в лог {log_path}: {exc}", file=sys.stderr)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="weather-cli",
        description="CLI-утилита для обработки и анализа показаний метеостанции (Closure_4).",
        epilog=(
            "Примеры запуска:\n"
            "  python main.py -i data/input.txt -o data/output.txt --mode process --min-mm 2.0 --to-fahrenheit -v\n"
            "  python main.py -i data/input.txt --mode analyze --reference 1013.25\n"
            "  python main.py -i data/input.txt --mode stats\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Путь к входному .txt файлу (по одному числу на строку).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Путь к выходному файлу (по умолчанию: {DEFAULT_OUTPUT}).",
    )
    parser.add_argument(
        "-m",
        "--mode",
        type=str,
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы: process, analyze или stats.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Подробный вывод промежуточных шагов обработки.",
    )
    parser.add_argument(
        "--min-mm",
        type=float,
        default=None,
        help="Минимальное значение осадков (мм) для create_rainfall_filter(min_mm).",
    )
    parser.add_argument(
        "--reference",
        type=float,
        default=None,
        help="Эталонное давление для create_pressure_normalizer(reference).",
    )
    parser.add_argument(
        "--to-fahrenheit",
        action="store_true",
        help="Перевести значения из °C в °F через create_celsius_to_fahrenheit().",
    )
    return parser.parse_args(argv)


def load_data(input_path: Path) -> list[float]:
    """Загружает список чисел из текстового файла."""
    if not input_path.exists():
        raise FileNotFoundError(f"Файл не найден: {input_path}")
    if input_path.is_dir():
        raise IsADirectoryError(f"Указанный путь является директорией, а не файлом: {input_path}")

    raw_text = input_path.read_text(encoding="utf-8")
    if not raw_text.strip():
        return []

    values: list[float] = []
    for line_num, line in enumerate(raw_text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        try:
            values.append(float(stripped))
        except ValueError as exc:
            raise DataFormatError(
                f"Некорректное число в файле {input_path}, строка {line_num}: '{stripped}'"
            ) from exc
    return values


def save_data(output_path: Path, values: list[float]) -> None:
    """Сохраняет обработанные числа в файл."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(f"{val:g}" for val in values)
    if text:
        text += "\n"
    output_path.write_text(text, encoding="utf-8")


def build_transformers(args: argparse.Namespace) -> list[Transformer]:
    """Собирает список преобразователей из аргументов CLI."""
    transformers: list[Transformer] = []
    if args.min_mm is not None:
        transformers.append(create_rainfall_filter(args.min_mm))
    if args.reference is not None:
        transformers.append(create_pressure_normalizer(args.reference))
    if args.to_fahrenheit:
        transformers.append(create_celsius_to_fahrenheit())

    if args.verbose:
        transformers = [log_calls(step) for step in transformers]
    return transformers


def mode_process(data: list[float], args: argparse.Namespace) -> list[float]:
    """Режим process: прогоняет данные через WeatherPipeline."""
    transformers = build_transformers(args)
    if not transformers:
        msg = "Предупреждение: преобразователи не заданы, возвращаю исходные данные без изменений."
        print(msg)
        write_log("WARNING", msg)
        return list(data)

    pipeline = WeatherPipeline(transformers, verbose=args.verbose)
    current = list(data)
    for step in pipeline:
        name = getattr(step, "__name__", str(step))
        current = step(current)
        if args.verbose:
            print(f"[PIPELINE] Шаг '{name}' -> {current}")
        write_log("INFO", f"Применён преобразователь '{name}': элементов={len(current)}")
    return current


def mode_analyze(data: list[float], args: argparse.Namespace) -> list[float]:
    """Режим analyze: применяет преобразователи через WeatherReport и выводит историю."""
    transformers = build_transformers(args)
    report = WeatherReport(data)
    if not transformers:
        msg = "Предупреждение: преобразователи не заданы, возвращаю исходные данные."
        print(msg)
        write_log("WARNING", msg)
    else:
        for step in transformers:
            name = getattr(step, "__name__", str(step))
            report(step)
            write_log("INFO", f"WeatherReport применил '{name}': элементов={len(report)}")

    print(f"Отчёт: {report}")
    print(f"История операций: {report.history()}")
    return report.data


def mode_stats(data: list[float]) -> None:
    """Режим stats: выводит сводную статистику по показаниям метеостанции."""
    @count_calls
    def compute_stats(values: list[float]) -> dict[str, float | int | None]:
        count = len(values)
        if count == 0:
            return {
                "count": 0,
                "unique": 0,
                "min": None,
                "max": None,
                "avg": None,
                "range": None,
            }
        min_v = min(values)
        max_v = max(values)
        return {
            "count": count,
            "unique": len(set(values)),
            "min": round(min_v, 4),
            "max": round(max_v, 4),
            "avg": round(sum(values) / count, 4),
            "range": round(max_v - min_v, 4),
        }

    report = WeatherReport(data)
    stats = compute_stats(report.data)
    write_log("INFO", f"Сформирована статистика по {len(report)} записям (вызовов: {compute_stats.call_count})")
    print("=== Статистика показаний метеостанции ===")
    print(f"Количество записей:   {stats['count']}")
    print(f"Уникальных значений:  {stats['unique']}")
    if stats["count"] == 0:
        print("Файл пуст — числовые показатели отсутствуют.")
    else:
        print(f"Минимум:              {stats['min']}")
        print(f"Максимум:             {stats['max']}")
        print(f"Среднее:              {stats['avg']}")
        print(f"Размах (max - min):   {stats['range']}")


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-утилиты."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск weather-cli v{__version__}")
    write_log(
        "INFO",
        f"Аргументы: input={args.input}, output={args.output}, mode={args.mode}, "
        f"verbose={args.verbose}, min_mm={args.min_mm}, reference={args.reference}, "
        f"to_fahrenheit={args.to_fahrenheit}",
    )

    try:
        data = load_data(args.input)
    except FileNotFoundError as exc:
        msg = f"Ошибка: {exc}"
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        return 1
    except IsADirectoryError as exc:
        msg = f"Ошибка: {exc}"
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        return 1
    except PermissionError:
        msg = f"Ошибка: нет прав на чтение файла {args.input}"
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        return 1
    except UnicodeDecodeError:
        msg = f"Ошибка: некорректная кодировка UTF-8 в файле {args.input}"
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        return 3
    except DataFormatError as exc:
        msg = f"Ошибка формата данных: {exc}"
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        return 3

    if not data:
        warn = f"Предупреждение: файл {args.input} пуст (0 значений). Продолжаю работу."
        print(warn)
        write_log("WARNING", warn)
    else:
        write_log("INFO", f"Загружен файл: {args.input} ({len(data)} значений)")

    if args.mode == "stats":
        mode_stats(data)
        write_log("INFO", "Завершение работы (код 0)")
        return 0

    if args.mode == "analyze":
        result = mode_analyze(data, args)
    else:
        result = mode_process(data, args)

    try:
        save_data(args.output, result)
    except PermissionError:
        msg = f"Ошибка: нет прав на запись в {args.output}"
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        return 2
    except OSError as exc:
        msg = f"Ошибка записи в файл {args.output}: {exc}"
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        return 2

    write_log("INFO", f"Результат записан в {args.output} ({len(result)} значений)")
    print(f"Готово! Записей на входе: {len(data)}, на выходе: {len(result)}. Файл: {args.output}")
    write_log("INFO", "Завершение работы (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())