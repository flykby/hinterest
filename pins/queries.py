"""
Сложные ORM-запросы для лабораторной работы №8.
Используются во views и в shell для отчёта.
"""
from django.db.models import Avg, Case, CharField, Count, Exists, F, OuterRef, Prefetch, Q, Sum, Value, When
from django.db.models.functions import Concat, Length

from pins.models import Board, Pin, Tag


def published_pins_qs():
    """Опубликованные пины с подгрузкой FK и M2M."""
    return Pin.published.select_related("board", "author").prefetch_related("tags")


def boards_with_counts():
    """Доски, у которых есть хотя бы один пин (annotate + filter)."""
    return (
        Board.objects.annotate(total=Count("pins"))
        .filter(total__gt=0)
        .order_by("title")
    )


def tags_with_counts():
    """Теги, привязанные хотя бы к одному пину."""
    return Tag.objects.annotate(total=Count("pins")).filter(total__gt=0).order_by("-total", "name")


def pin_stats():
    """Агрегаты по опубликованным пинам."""
    return Pin.published.aggregate(
        total_likes=Sum("likes"),
        avg_likes=Avg("likes"),
        pin_count=Count("id"),
    )


def popular_pins(min_likes=5):
    """Q + Length: популярные пины или с длинным заголовком."""
    return (
        Pin.published.annotate(title_len=Length("title"))
        .filter(Q(likes__gte=min_likes) | Q(title_len__gt=15))
        .select_related("board")
    )


def pins_by_tag_slug(tag_slug: str):
    return published_pins_qs().filter(tags__slug=tag_slug).distinct()


def board_stats():
    """Группировка: число пинов и сумма лайков по доскам."""
    return (
        Pin.published.values("board__slug", "board__title")
        .annotate(pins_count=Count("id"), likes_sum=Sum("likes"))
        .order_by("-likes_sum")
    )


def pins_with_line_annotation(limit=5):
    """Value + Concat: строка «доска — заголовок»."""
    return (
        Pin.published.annotate(
            line=Concat(
                "board__title",
                Value(" — "),
                "title",
                output_field=CharField(),
            ),
            title_len=Length("title"),
        )
        .values("id", "line", "title_len", "likes")[:limit]
    )


def pins_outcome_annotation(limit=10):
    """Case / When: популярный / обычный."""
    return (
        Pin.published.annotate(
            outcome=Case(
                When(likes__gte=10, then=Value("popular")),
                default=Value("normal"),
                output_field=CharField(),
            )
        )
        .values("id", "title", "likes", "outcome")[:limit]
    )


def boards_with_popular_pin():
    """Exists / OuterRef: доски, где есть пин с 10+ лайками."""
    popular = Pin.published.filter(board_id=OuterRef("pk"), likes__gte=10)
    return Board.objects.annotate(has_popular=Exists(popular)).filter(has_popular=True)


def boards_with_recent_pins(limit=3):
    """Prefetch обратной связи pins."""
    recent = Pin.published.order_by("-created_at")
    return Board.objects.prefetch_related(Prefetch("pins", queryset=recent))[:limit]


def increment_likes(pin_id: int) -> int:
    """F: атомарное увеличение лайков на стороне БД."""
    Pin.objects.filter(pk=pin_id).update(likes=F("likes") + 1)
    return Pin.objects.values_list("likes", flat=True).get(pk=pin_id)


def increment_dislikes(pin_id: int) -> int:
    """F: атомарное увеличение дизлайков на стороне БД."""
    Pin.objects.filter(pk=pin_id).update(dislikes=F("dislikes") + 1)
    return Pin.objects.values_list("dislikes", flat=True).get(pk=pin_id)
