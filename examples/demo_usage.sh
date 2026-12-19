#!/usr/bin/env bash
set -e

python main.py --help
python main.py -i data/input.txt -o data/output.txt --mode process --min-mm 2.0 --to-fahrenheit -v
python main.py -i data/input.txt --mode analyze --reference 1013.25
python main.py -i data/input.txt --mode stats
