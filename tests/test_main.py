"""Тесты интерфейса командной строки: stdin -> YAML в stdout."""
import io
import unittest
from unittest.mock import patch

import yaml

from src.main import EXIT_ERROR, EXIT_OK, main


def run_main(text):
    """Запустить main() с заданным stdin, вернуть (код, out, err)."""
    out, err = io.StringIO(), io.StringIO()
    stdin = io.StringIO(text)
    with patch("sys.stdin", stdin), patch("sys.stdout", out):
        with patch("sys.stderr", err):
            code = main()
    return code, out.getvalue(), err.getvalue()


class TestMain(unittest.TestCase):
    """Проверка потоков ввода-вывода и кодов завершения."""

    def test_valid_config_prints_yaml(self):
        code, out, err = run_main("port <- 0o777;")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(yaml.safe_load(out), {"port": 0o777})
        self.assertEqual(err, "")

    def test_yaml_is_parseable(self):
        code, out, _ = run_main('a <- (0o1, "x");\nb <- ^[a];')
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(yaml.safe_load(out), {"a": [1, "x"],
                                               "b": [1, "x"]})

    def test_error_goes_to_stderr_with_code_1(self):
        code, out, err = run_main("x <- 123;")
        self.assertEqual(code, EXIT_ERROR)
        self.assertEqual(out, "")
        self.assertIn("Ошибка", err)


if __name__ == "__main__":
    unittest.main()
