"""Синтаксический разбор и вычисление учебного конфигурационного языка.

Разбор выполняется специализированным инструментом синтаксического
разбора — библиотекой lark по грамматике в нотации, близкой к EBNF.
"""
from copy import deepcopy
from dataclasses import dataclass

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput


class ConfigLangError(Exception):
    """Ошибка разбора или вычисления конфигурации."""


@dataclass(frozen=True)
class ConstRef:
    """Ссылка на константу вида ^[имя] до её вычисления."""

    name: str


GRAMMAR = r"""
start: stmt+
stmt: const_decl
const_decl: NAME "<-" value ";"
value: number | string | array | const_ref
number: NUMBER
string: STRING
array: "(" [value ("," value)*] ")"
const_ref: "^[" NAME "]"

NUMBER: /0[oO][0-7]+/
STRING: /"[^"\n]*"/
NAME: /[a-zA-Z][_a-zA-Z0-9]*/
COMMENT.2: /NB\.[^\n]*/

%ignore COMMENT
%ignore /[ \t\r\n]+/
"""

_parser = Lark(GRAMMAR, parser="lalr", maybe_placeholders=False)


class _TreeToValues(Transformer):
    """Преобразование дерева разбора в значения Python."""

    def start(self, items):
        return items

    def stmt(self, items):
        return items[0]

    def const_decl(self, items):
        return items[0].value, items[1]

    def value(self, items):
        return items[0]

    def number(self, items):
        return int(items[0].value, 8)

    def string(self, items):
        return items[0].value[1:-1]

    def array(self, items):
        return list(items)

    def const_ref(self, items):
        return ConstRef(items[0].value)


def _describe(exc):
    """Сформировать читаемое сообщение об ошибке разбора lark."""
    line = getattr(exc, "line", None)
    column = getattr(exc, "column", None)
    if line is not None and column is not None:
        return f"синтаксическая ошибка в строке {line}, колонке {column}"
    return "синтаксическая ошибка во входном тексте"


def _resolve(value, env):
    """Рекурсивно заменить ссылки ConstRef на значения из окружения."""
    if isinstance(value, ConstRef):
        if value.name not in env:
            raise ConfigLangError(
                f"константа «{value.name}» не определена на момент "
                "использования"
            )
        return deepcopy(env[value.name])
    if isinstance(value, list):
        return [_resolve(item, env) for item in value]
    return value


def parse(text):
    """Разобрать текст и вернуть словарь «имя -> значение».

    Константы вычисляются в порядке объявления; ссылаться можно
    только на ранее объявленные константы. При любой ошибке
    выбрасывается ConfigLangError.
    """
    try:
        tree = _parser.parse(text)
    except UnexpectedInput as exc:
        raise ConfigLangError(_describe(exc)) from exc
    env = {}
    for name, value in _TreeToValues().transform(tree):
        if name in env:
            raise ConfigLangError(
                f"константа «{name}» объявлена повторно"
            )
        env[name] = _resolve(value, env)
    return env
