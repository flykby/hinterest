"""
Class-Based Views Hinterest (лабораторная работа №11).
"""
from datetime import datetime

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import DetailView, FormView, ListView, RedirectView, TemplateView
from django.views.generic.edit import CreateView, DeleteView, UpdateView

from .boards import ensure_boards
from .forms import FeedbackForm, PinCreateForm
from .mixins import HinterestMixin
from .models import Board, Pin, Tag, UserProfile
from .queries import increment_likes, pin_stats, published_pins_qs


def _author_name(request):
    if request.user.is_authenticated:
        return request.user.username
    return "гость"


class PinQuerysetMixin:
    """Общий queryset опубликованных пинов."""

    def get_queryset(self):
        return published_pins_qs()


class PinListView(HinterestMixin, PinQuerysetMixin, ListView):
    """Главная — ListView + пагинация."""

    model = Pin
    template_name = "pins/home.html"
    context_object_name = "pins"
    page_title = "Лента пинов"
    page_subtitle = "Class-Based View: ListView"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["pin_stats"] = pin_stats()
        context["pins_count"] = self.get_queryset().count()
        return self.add_pagination_context(context)


class PinSearchListView(HinterestMixin, PinQuerysetMixin, ListView):
    model = Pin
    template_name = "pins/search.html"
    context_object_name = "pins"
    page_title = "Поиск"

    def get_queryset(self):
        qs = super().get_queryset()
        self.query = self.request.GET.get("q", "").strip()
        if self.query:
            qs = qs.filter(
                Q(title__icontains=self.query)
                | Q(description__icontains=self.query)
                | Q(tags__name__icontains=self.query)
            ).distinct()
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = getattr(self, "query", "")
        return self.add_pagination_context(context)


class BoardPinListView(HinterestMixin, PinQuerysetMixin, ListView):
    model = Pin
    template_name = "pins/board.html"
    context_object_name = "pins"

    def get_queryset(self):
        self.board_obj = get_object_or_404(Board, slug=self.kwargs["board_slug"])
        return super().get_queryset().filter(board=self.board_obj)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": f"Доска: {self.board_obj.title}",
                "board_selected": self.board_obj.slug,
                "board_slug": self.board_obj.slug,
                "board_title": self.board_obj.title,
            }
        )
        return self.add_pagination_context(context)


class TagPinListView(HinterestMixin, PinQuerysetMixin, ListView):
    model = Pin
    template_name = "pins/tag.html"
    context_object_name = "pins"

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs["tag_slug"])
        return super().get_queryset().filter(tags=self.tag).distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": f"Тег #{self.tag.name}",
                "tag_selected": self.tag.slug,
                "tag": self.tag,
            }
        )
        return self.add_pagination_context(context)


class ArchivePinListView(HinterestMixin, PinQuerysetMixin, ListView):
    model = Pin
    template_name = "pins/archive.html"
    context_object_name = "pins"
    page_title = "Архив"

    def get_queryset(self):
        year = int(self.kwargs["year"])
        if year > datetime.now().year:
            return Pin.objects.none()
        self.year = year
        return super().get_queryset().filter(created_at__year=year)

    def get(self, request, *args, **kwargs):
        year = int(kwargs["year"])
        if year > datetime.now().year:
            return redirect("home")
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["year"] = self.year
        context["page_title"] = f"Архив за {self.year} год"
        return self.add_pagination_context(context)


class PinDetailView(HinterestMixin, DetailView):
    """DetailView — страница пина по слагу."""

    model = Pin
    template_name = "pins/detail.html"
    context_object_name = "pin"
    slug_field = "slug"
    slug_url_kwarg = "pin_slug"

    def get_queryset(self):
        return published_pins_qs()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pin = context["pin"]
        return self.get_mixin_context(
            context,
            page_title=pin.title,
            board_selected=pin.board.slug,
        )


class PinRedirectByIdView(RedirectView):
    """Старый URL /pin/<id>/ → слаг."""

    permanent = False
    pattern_name = "pin_by_slug"
    query_string = False

    def get_redirect_url(self, *args, **kwargs):
        pin = get_object_or_404(Pin, pk=kwargs["pin_id"])
        return reverse("pin_by_slug", kwargs={"pin_slug": pin.slug})


class LegacyHomeRedirectView(RedirectView):
    pattern_name = "home"
    permanent = False


class DebugGetView(View):
    """Базовый класс View — демо GET-параметров."""

    def get(self, request):
        return JsonResponse({"get": dict(request.GET)})


class FeedbackPageView(HinterestMixin, FormView):
    """FormView — форма без модели."""

    form_class = FeedbackForm
    template_name = "pins/feedback.html"
    success_url = reverse_lazy("feedback")
    page_title = "Обратная связь"
    page_subtitle = "Class-Based View: FormView"

    def form_valid(self, form):
        messages.success(
            self.request,
            f"Спасибо, {form.cleaned_data['name']}! Сообщение прошло проверку валидаторов.",
        )
        return super().form_valid(form)


class PinCreateView(HinterestMixin, CreateView):
    """CreateView — добавление пина."""

    model = Pin
    form_class = PinCreateForm
    template_name = "pins/upload.html"
    page_title = "Добавить пин"
    page_subtitle = "Class-Based View: CreateView"

    def form_valid(self, form):
        self.object = form.save(
            author=self.request.user if self.request.user.is_authenticated else None,
            author_name=_author_name(self.request),
        )
        if self.request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse(
                {
                    "ok": True,
                    "pin_id": self.object.pk,
                    "likes": self.object.likes,
                    "redirect": self.object.get_absolute_url(),
                }
            )
        messages.success(self.request, f"Пин «{self.object.title}» добавлен.")
        return redirect(self.object.get_absolute_url())

    def form_invalid(self, form):
        if self.request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"ok": False, "error": form.errors.as_text()}, status=400)
        return super().form_invalid(form)

    def get(self, request, *args, **kwargs):
        ensure_boards()
        return super().get(request, *args, **kwargs)


class PinUpdateView(HinterestMixin, UpdateView):
    """UpdateView — редактирование пина."""

    model = Pin
    form_class = PinCreateForm
    template_name = "pins/pin_edit.html"
    slug_field = "slug"
    slug_url_kwarg = "pin_slug"
    page_title = "Редактировать пин"
    page_subtitle = "Class-Based View: UpdateView"

    def get_success_url(self):
        return self.object.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, board_selected=self.object.board.slug)


class PinDeleteView(HinterestMixin, DeleteView):
    """DeleteView — удаление пина."""

    model = Pin
    template_name = "pins/pin_confirm_delete.html"
    slug_field = "slug"
    slug_url_kwarg = "pin_slug"
    success_url = reverse_lazy("home")
    page_title = "Удаление пина"
    page_subtitle = "Class-Based View: DeleteView"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, board_selected=self.object.board.slug)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Пин удалён.")
        return super().delete(request, *args, **kwargs)


class RegisterFormView(HinterestMixin, FormView):
    """FormView — регистрация пользователя."""

    form_class = UserCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("home")
    page_title = "Регистрация"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        UserProfile.objects.get_or_create(user=user)
        login(self.request, user)
        return super().form_valid(form)


class PinLikeView(View):
    """View — POST-лайк (по id или slug)."""

    def post(self, request, pin_id=None, pin_slug=None):
        if pin_slug:
            pin = get_object_or_404(Pin.published, slug=pin_slug)
        else:
            pin = get_object_or_404(Pin.published, pk=pin_id)
        likes = increment_likes(pin.pk)
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"ok": True, "likes": likes})
        return redirect("pin_by_slug", pin_slug=pin.slug)


class AboutTemplateView(HinterestMixin, TemplateView):
    """TemplateView — статическая страница."""

    template_name = "pins/about.html"
    page_title = "О проекте"
    page_subtitle = "Class-Based View: TemplateView"

    def get_context_data(self, **kwargs):
        return self.get_mixin_context({})


def page_not_found(request, exception):
    ctx = HinterestMixin().get_mixin_context(
        {"page_title": "Страница не найдена"},
        board_selected="",
    )
    from django.shortcuts import render

    return render(request, "errors/404.html", ctx, status=404)


def page_error(request):
    ctx = HinterestMixin().get_mixin_context(
        {"page_title": "Ошибка сервера"},
        board_selected="",
    )
    from django.shortcuts import render

    return render(request, "errors/500.html", ctx, status=500)
