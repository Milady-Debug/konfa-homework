"""Генерация YAML-представления вычисленной конфигурации."""
import yaml


def to_yaml(config):
    """Преобразовать словарь конфигурации в текст YAML.

    Порядок ключей соответствует порядку объявления констант,
    кириллица выводится без экранирования.
    """
    return yaml.safe_dump(config, allow_unicode=True, sort_keys=False)
