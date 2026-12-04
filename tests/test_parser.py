"""Тесты разбора и вычисления учебного конфигурационного языка."""
import unittest

from src.parser import ConfigLangError, parse


class TestNumbers(unittest.TestCase):
    """Восьмеричные числа вида 0[oO][0-7]+."""

    def test_octal_number(self):
        self.assertEqual(parse("port <- 0o777;"), {"port": 0o777})

    def test_octal_number_capital_o(self):
        self.assertEqual(parse("mask <- 0O17;"), {"mask": 0o17})

    def test_decimal_number_rejected(self):
        with self.assertRaises(ConfigLangError):
            parse("port <- 123;")

    def test_digit_out_of_octal_range_rejected(self):
        with self.assertRaises(ConfigLangError):
            parse("port <- 0o89;")


class TestStrings(unittest.TestCase):
    """Строки в двойных кавычках."""

    def test_simple_string(self):
        self.assertEqual(parse('name <- "hello";'), {"name": "hello"})

    def test_unicode_string(self):
        config = parse('title <- "Это строка";')
        self.assertEqual(config, {"title": "Это строка"})

    def test_empty_string(self):
        self.assertEqual(parse('s <- "";'), {"s": ""})


class TestArrays(unittest.TestCase):
    """Массивы ( значение, значение, ... ), включая вложенные."""

    def test_array_of_numbers(self):
        config = parse("list <- (0o1, 0o2, 0o3);")
        self.assertEqual(config, {"list": [1, 2, 3]})

    def test_array_of_strings(self):
        config = parse('hosts <- ("a", "b");')
        self.assertEqual(config, {"hosts": ["a", "b"]})

    def test_nested_array(self):
        config = parse("m <- (0o1, (0o2, (0o3, 0o4)));")
        self.assertEqual(config, {"m": [1, [2, [3, 4]]]})

    def test_mixed_array(self):
        config = parse('mix <- (0o7, "x", ());')
        self.assertEqual(config, {"mix": [7, "x", []]})

    def test_empty_array(self):
        self.assertEqual(parse("empty <- ();"), {"empty": []})


class TestComments(unittest.TestCase):
    """Однострочные комментарии NB. ..."""

    def test_comment_line_ignored(self):
        config = parse("NB. комментарий\nx <- 0o1;")
        self.assertEqual(config, {"x": 1})

    def test_trailing_comment_ignored(self):
        config = parse("x <- 0o1; NB. пояснение")
        self.assertEqual(config, {"x": 1})


class TestConstants(unittest.TestCase):
    """Объявление констант и их вычисление через ^[имя]."""

    def test_const_ref(self):
        config = parse("a <- 0o1;\nb <- ^[a];")
        self.assertEqual(config, {"a": 1, "b": 1})

    def test_const_ref_inside_array(self):
        config = parse('h <- "x";\npair <- (^[h], 0o2);')
        self.assertEqual(config, {"h": "x", "pair": ["x", 2]})

    def test_const_ref_to_nested_array(self):
        config = parse("a <- (0o1, 0o2);\nb <- (^[a], 0o3);")
        self.assertEqual(config, {"a": [1, 2], "b": [[1, 2], 3]})

    def test_undefined_const_rejected(self):
        with self.assertRaises(ConfigLangError):
            parse("b <- ^[missing];")

    def test_forward_ref_rejected(self):
        with self.assertRaises(ConfigLangError):
            parse("b <- ^[a];\na <- 0o1;")

    def test_duplicate_const_rejected(self):
        with self.assertRaises(ConfigLangError):
            parse("a <- 0o1;\na <- 0o2;")


class TestNames(unittest.TestCase):
    """Имена вида [a-zA-Z][_a-zA-Z0-9]*."""

    def test_name_with_underscore_and_digits(self):
        config = parse("a_b9 <- 0o1;")
        self.assertEqual(config, {"a_b9": 1})

    def test_name_starting_with_underscore_rejected(self):
        with self.assertRaises(ConfigLangError):
            parse("_a <- 0o1;")

    def test_name_starting_with_digit_rejected(self):
        with self.assertRaises(ConfigLangError):
            parse("9a <- 0o1;")


class TestSyntaxErrors(unittest.TestCase):
    """Синтаксические ошибки должны давать ConfigLangError."""

    def test_missing_semicolon(self):
        with self.assertRaises(ConfigLangError):
            parse("x <- 0o1")

    def test_missing_arrow(self):
        with self.assertRaises(ConfigLangError):
            parse("x = 0o1;")

    def test_unclosed_array(self):
        with self.assertRaises(ConfigLangError):
            parse("x <- (0o1, 0o2;")

    def test_empty_input_rejected(self):
        with self.assertRaises(ConfigLangError):
            parse("NB. только комментарий\n")

    def test_error_mentions_position(self):
        with self.assertRaises(ConfigLangError) as ctx:
            parse("x <- 0o1;\ny <- 123;")
        self.assertIn("строке 2", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
