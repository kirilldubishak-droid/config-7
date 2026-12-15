"""Точка входа: stdin на учебном языке в YAML на stdout."""

import sys

from cfgparse import ConfigError, parse
from model import evaluate
from yaml_emit import dump


def translate(text):
    """Преобразовать текст конфигурации в текст YAML."""
    constants, results = evaluate(parse(text))
    return dump({"results": results, "constants": constants})


def main(argv=None):
    """Прочитать ввод, вывести YAML или сообщение об ошибке."""
    del argv
    try:
        return dump_and_print(sys.stdin.read())
    except ConfigError as err:
        print("ошибка: %s" % err, file=sys.stderr)
        return 1


def dump_and_print(text):
    """Напечатать YAML и вернуть код успеха."""
    sys.stdout.write(translate(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
