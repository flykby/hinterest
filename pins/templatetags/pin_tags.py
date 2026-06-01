"""Пользовательские теги и фильтры шаблонов."""
from django import template

from pins.queries import boards_with_counts, tags_with_counts

register = template.Library()


@register.filter
def likes_display(value):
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
    return "Hinterest"


@register.inclusion_tag("pins/tags/board_nav.html")
def board_nav(board_selected=""):
    """Доски с annotate(Count) — только непустые."""
    return {
        "boards": boards_with_counts(),
        "board_selected": board_selected or "",
    }


@register.inclusion_tag("pins/tags/tag_cloud.html")
def tag_cloud(tag_selected=""):
    """Теги с annotate(Count) — только используемые."""
    return {
        "tags": tags_with_counts(),
        "tag_selected": tag_selected or "",
    }


@register.inclusion_tag("pins/tags/pin_meta.html")
def pin_meta(pin):
    board = pin.board
    return {
        "pin": pin,
        "board_title": board.title if board else "",
    }
