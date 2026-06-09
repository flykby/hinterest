"""Миксины CBV: общий контекст и проверка автора (РГЗ)."""

from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied

from pins.models import Board


class PinAuthorRequiredMixin(UserPassesTestMixin):
    """Редактировать/удалять пин может только автор или staff."""

    def test_func(self):
        pin = self.get_object()
        user = self.request.user
        if user.is_staff:
            return True
        return pin.author_id is not None and pin.author_id == user.pk

    def handle_no_permission(self):
        raise PermissionDenied("Редактировать пин может только его автор.")


class HinterestMixin:
    """Общие заголовки и навигация для всех представлений."""

    page_title = None
    page_subtitle = None
    board_selected = ""
    tag_selected = ""
    paginate_by = 6
    pagination_window = 2

    def get_mixin_context(self, context=None, **kwargs):
        ctx = dict(context or {})
        if self.page_title:
            ctx["page_title"] = self.page_title
        if self.page_subtitle:
            ctx["page_subtitle"] = self.page_subtitle
        ctx.setdefault("board_selected", self.board_selected)
        ctx.setdefault("tag_selected", self.tag_selected)
        ctx["boards"] = dict(Board.objects.values_list("slug", "title"))
        ctx.update(kwargs)
        return ctx

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context)

    def get_page_range(self, page_obj):
        """Номера страниц вокруг текущей (ограниченное окно)."""
        if not page_obj or page_obj.paginator.num_pages <= 1:
            return []
        current = page_obj.number
        window = self.pagination_window
        start = max(1, current - window)
        end = min(page_obj.paginator.num_pages, current + window)
        return range(start, end + 1)

    def add_pagination_context(self, context):
        page_obj = context.get("page_obj")
        if page_obj:
            context["page_range"] = self.get_page_range(page_obj)
        return context
