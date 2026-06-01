"""Справочник досок из БД (для views и шаблонных тегов)."""

from pins.models import Board


def board_labels():
    """Словарь slug → название доски."""
    return dict(Board.objects.values_list("slug", "title"))


def ensure_boards():
    """Создать доски по умолчанию, если таблица пуста."""
    defaults = {
        "ideas": "Идеи для дома",
        "food": "Еда",
        "travel": "Путешествия",
    }
    for slug, title in defaults.items():
        Board.objects.get_or_create(slug=slug, defaults={"title": title})
