"""Тесты разбора: комментарии, числа, строки, массивы, имена."""

import unittest

from cfgparse import ConfigError, parse
from model import evaluate


def run(text):
    """Разобрать и вычислить текст, вернуть константы и итоги."""
    return evaluate(parse(text))


class TestComments(unittest.TestCase):
    """Комментарии не влияют на результат."""

    def test_line_comment(self):
        """Однострочный комментарий пропускается."""
        consts, out = run("! мусор\ndef A := 1.5;\n[A];\n")
        self.assertEqual(consts, {"A": 1.5})
        self.assertEqual(out, [1.5])

    def test_block_comment(self):
        """Многострочный комментарий пропускается."""
        consts, out = run("{ мусор\nтут }\ndef A := 1.5;\n[A];\n")
        self.assertEqual(out, [1.5])


class TestValues(unittest.TestCase):
    """Числа, строки и имена разбираются верно."""

    def test_number_sign(self):
        """Числа со знаком и нулевой дробью."""
        consts, _ = run("def A := -0.5;\ndef B := +2.0;\n")
        self.assertEqual(consts, {"A": -0.5, "B": 2.0})

    def test_string_escape(self):
        """Побеги внутри строк раскрываются."""
        _, out = run('def S := "a\\"b";\n[S];\n')
        self.assertEqual(out, ['a"b'])

    def test_bad_number(self):
        """Целое без точки отвергается грамматикой."""
        with self.assertRaises(ConfigError):
            run("def A := 1;\n")


class TestArrays(unittest.TestCase):
    """Массивы и их вложенность."""

    def test_empty(self):
        """Пустой массив разрешён."""
        _, out = run("def E := << >>;\n[E];\n")
        self.assertEqual(out, [[]])

    def test_nested(self):
        """Массив внутри массива вычисляется."""
        _, out = run("def M := << 1.5, << 2.5 >> >>;\n[M];\n")
        self.assertEqual(out, [[1.5, [2.5]]])


class TestConsts(unittest.TestCase):
    """Объявления и вычисления констант."""

    def test_forward_ref(self):
        """Ссылка вперёд разрешается двухпроходно."""
        _, out = run("def A := [B];\ndef B := 3.5;\n[A];\n")
        self.assertEqual(out, [3.5])

    def test_unknown_name(self):
        """Неизвестное имя даёт понятную ошибку."""
        with self.assertRaises(ConfigError):
            run("[Нет];\n")

    def test_redefine(self):
        """Повторное объявление запрещено."""
        with self.assertRaises(ConfigError):
            run("def A := 1.5;\ndef A := 2.5;\n")

    def test_cycle(self):
        """Кольцевая ссылка обнаруживается."""
        with self.assertRaises(ConfigError):
            run("def A := [B];\ndef B := [A];\n[A];\n")


if __name__ == "__main__":
    unittest.main()
