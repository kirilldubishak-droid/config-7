"""Тесты YAML-вывода и интерфейса командной строки."""

import unittest

from tool import translate
from yaml_emit import dump


def doc(text):
    """Прогнать текст через транслятор целиком."""
    return translate(text)


class TestYaml(unittest.TestCase):
    """Формат выходного YAML."""

    def test_quotes(self):
        """Строки со знаками берутся в кавычки."""
        self.assertIn('"a: b"', dump({"k": "a: b"}))

    def test_nested(self):
        """Вложенные списки имеют отступ."""
        text = dump({"a": [[1.5]]})
        self.assertIn("-\n    - 1.5", text)


class TestTool(unittest.TestCase):
    """Сквозные прогоны через translate."""

    def test_empty(self):
        """Пустой ввод даёт пустые разделы."""
        self.assertEqual(doc(""), "constants:\nresults:\n")

    def test_two_domains(self):
        """Смешанный текст двух областей преобразуется."""
        text = ('def Limit := 0.5;\n'
                '! настройки игры\n'
                'def Mode := "аркада";\n'
                '[Limit];\n[Mode];\n')
        out = doc(text)
        self.assertIn("Limit: 0.5", out)
        self.assertIn("аркада", out)


if __name__ == "__main__":
    unittest.main()
