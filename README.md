# laba10_v4_weathercli

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

Консольная утилита для обработки и анализа показаний метеостанции, полученная рефакторингом лабораторной работы № 8 в модульный пакет с CLI-интерфейсом на базе `argparse`.

Репозиторий: `https://github.com/wertolsunrise1/laba10_v4_weathercli`

## Вариант и предметная область

* Вариант: 4 (`Closure_4`)
* Предметная область: показания метеостанции (`list[float]`)

## Обоснование формата входных данных

Выбран формат `.txt` (по одному числу на строку), так как показания метеостанции в этом варианте представляют собой плоский числовой список без сложных вложенных полей.

## Структура проекта

```text
weather-cli/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── main.py
├── data/
│   └── input.txt
├── examples/
│   └── demo_usage.sh
├── src/
│   └── weathercli/
│       ├── __init__.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── __init__.py
    ├── test_analyzers.py
    ├── test_decorators.py
    ├── test_factories.py
    └── test_pipeline.py
```

## Установка и требования

* Python 3.10+ (внешние библиотеки не требуются).
* Клонирование репозитория: `git clone https://github.com/wertolsunrise1/laba10_v4_weathercli.git && cd laba10_v4_weathercli`.

## Примеры запуска

```bash
python main.py --help
python main.py -i data/input.txt -o data/output.txt --mode process --min-mm 2.0 --to-fahrenheit -v
python main.py -i data/input.txt --mode analyze --reference 1013.25
python main.py -i data/input.txt --mode stats
```

В режиме `stats` выводятся: количество записей, число уникальных значений, минимум, максимум, среднее и размах (`max - min`).

## Формат входного файла

```text
2
4
5
```

## Таблица аргументов CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--input` | `-i` | `Path` | Да | — | Путь к входному `.txt` файлу |
| `--output` | `-o` | `Path` | Нет | `data/output.txt` | Путь к выходному файлу |
| `--mode` | `-m` | `str` | Нет | `process` | Режим работы: `process`, `analyze`, `stats` |
| `--verbose` | `-v` | флаг | Нет | `False` | Подробный вывод шагов обработки |
| `--min-mm` | — | `float` | Нет | `None` | Фильтр осадков (`>= min_mm`) |
| `--reference` | — | `float` | Нет | `None` | Эталон для нормализации давления |
| `--to-fahrenheit` | — | флаг | Нет | `False` | Перевод значений из `°C` в `°F` |

## Запуск тестов

```bash
python -m unittest discover tests -v
```

## Автор и группа

* Автор: Михаил Вэй
* Группа: ИКНТ ИТ-7
