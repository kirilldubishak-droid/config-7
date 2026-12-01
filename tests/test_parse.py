"""Тесты грамматики: разбор без вычисления значений."""

import unittest

from cfgparse import ConfigError, parse


class TestParse(unittest.TestCase):
    """Дерево строится для всех конструкций языка."""

    def test_all_constructs(self):
        """Комментарии, число, строка, массив, имя и ссылка."""
        text = ("! строка\n{ блок }\n"
                'def A := << 1.5, "x", [B] >>;\n'
                "def B := -2.0;\n[A];\n")
        tree = parse(text)
        self.assertEqual(tree.data, "start")

    def test_broken_bracket(self):
        """Незакрытая скобка даёт ошибку с текстом."""
        with self.assertRaises(ConfigError):
            parse("def A := << 1.5;\n")

    def test_empty_ok(self):
        """Пустой ввод разбирается в пустое дерево."""
        self.assertEqual(parse("").children, [])


if __name__ == "__main__":
    unittest.main()
