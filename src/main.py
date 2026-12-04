"""Точка входа: читает конфигурацию из stdin, печатает YAML в stdout."""
import sys

from src.emitter import to_yaml
from src.parser import ConfigLangError, parse

EXIT_OK = 0
EXIT_ERROR = 1


def _reconfigure(stream):
    """Переключить поток на UTF-8, если поток это поддерживает."""
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")


def main():
    """Прочитать stdin, разобрать конфигурацию и вывести YAML.

    При синтаксической или семантической ошибке сообщение печатается
    в stderr, а функция возвращает ненулевой код завершения.
    """
    _reconfigure(sys.stdin)
    _reconfigure(sys.stdout)
    try:
        config = parse(sys.stdin.read())
    except ConfigLangError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    sys.stdout.write(to_yaml(config))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
