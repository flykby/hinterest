"""Пользовательские теги и фильтры шаблонов (лабораторная работа №6)."""
from django import template

from pins.boards import BOARD_LABELS

register = template.Library()


@register.filter
def likes_display(value):
    """Форматирует число лайков для карточки пина."""
    if value is None:
        return "0 лайков"
    n = int(value)
    if n % 10 == 1 and n % 100 != 11:
        word = "лайк"
    elif 2 <= n % 10 <= 4 and (n % 100 < 10 or n % 100 >= 20):
        word = "лайка"
    else:
        word = "лайков"
    return f"❤ {n} {word}"


@register.simple_tag
def site_name():
    """Короткое имя сайта (simple_tag)."""
    return "Hinterest"


@register.inclusion_tag("pins/tags/board_nav.html")
def board_nav(board_selected=""):
    """Боковая навигация по доскам (inclusion_tag)."""
    return {
        "boards": BOARD_LABELS,
        "board_selected": board_selected or "",
    }


@register.inclusion_tag("pins/tags/pin_meta.html")
def pin_meta(pin):
    """Строка метаданных пина под заголовком."""
    slug = pin.get("board_slug", "")
    return {
        "pin": pin,
        "board_title": BOARD_LABELS.get(slug, slug),
    }
