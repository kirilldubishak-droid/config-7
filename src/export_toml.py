"""Дополнительный экспорт в TOML для демонстрации."""

import argparse
import json
from pathlib import Path
import re
import sys

from cfgparse import ConfigError, parse
from model import evaluate
from review_numbers import add_numbers, split_numbers


def format_key(key):
    """Форматирует ключ TOML, добавляя кавычки при необходимости."""
    if re.fullmatch(r"[A-Za-z0-9_-]+", key):
        return key
    return format_value(key)


def format_value(value):
    """Записывает строки, числа, массивы и словари в синтаксисе TOML."""
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")
    if isinstance(value, list):
        return "[" + ", ".join(map(format_value, value)) + "]"
    if isinstance(value, dict):
        fields = (
            f"{format_key(key)} = {format_value(item)}"
            for key, item in value.items()
        )
        return "{ " + ", ".join(fields) + " }" if value else "{}"
    return repr(value)


def output_fields(tree):
    """Вычисляет именованные поля для файла TOML."""
    constants, results = evaluate(tree)
    named = [(f"result_{i}", item) for i, item in enumerate(results, 1)]
    return [*named, *constants.items()]


def main():
    """Читает исходный CFG и записывает сформированный TOML."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    try:
        source = args.input.read_text(encoding="utf-8")
        config, numbers = split_numbers(source, "!", trailing=True)
        fields = add_numbers(dict(output_fields(parse(config))), numbers)
        text = "".join(
            f"{format_key(key)} = {format_value(value)}\n"
            for key, value in fields.items()
        )
        args.output.write_text(text, encoding="utf-8")
    except (OSError, ValueError, ConfigError, RecursionError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
