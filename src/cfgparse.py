"""Разбор текста учебного конфигурационного языка через Lark."""

import os

from lark import Lark, LexError, UnexpectedInput

GRAMMAR_NAME = "grammar.lark"


class ConfigError(Exception):
    """Ошибка входного текста с понятным сообщением."""


def grammar_path():
    """Путь к файлу грамматики рядом с модулем."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, GRAMMAR_NAME)


def load_parser():
    """Построить Lark-парсер по файлу грамматики."""
    with open(grammar_path(), encoding="utf-8") as handle:
        text = handle.read()
    return Lark(text, parser="lalr", maybe_placeholders=False)


def parse(text):
    """Разобрать текст, вернуть дерево. Ошибки как ConfigError."""
    try:
        return load_parser().parse(text)
    except (LexError, UnexpectedInput) as err:
        lines = str(err).splitlines()
        head = lines[0] if lines else "неожиданный конец ввода"
        raise ConfigError("синтаксическая ошибка: %s" % head) from err
