"""
Представления Hinterest.
Лаб. 5–6: маршруты, шаблоны.
Лаб. 7: данные из БД (ORM), слаги, менеджер published, перечисление Status.
"""
import logging
from datetime import datetime

from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from . import store
from .boards import board_labels, ensure_boards
from .models import Board, Pin

logger = logging.getLogger(__name__)


def _page(request, template, *, page_title="", page_subtitle="", board_selected="", status=200, **extra):
    context = {
        "page_title": page_title,
        "page_subtitle": page_subtitle,
        "board_selected": board_selected,
        "boards": board_labels(),
    }
    context.update(extra)
    return render(request, template, context, status=status)


def _author_name(request):
    if request.user.is_authenticated:
        return request.user.username
    return "гость"


def _published_pins():
    ensure_boards()
    return Pin.published.select_related("board")


@require_http_methods(["GET"])
def home(request):
    pins = list(_published_pins())
    return _page(
        request,
        "pins/home.html",
        page_title="Лента пинов",
        page_subtitle="Главная — только опубликованные пины (менеджер published)",
        board_selected="",
        pins=pins,
        pins_count=len(pins),
    )


@require_http_methods(["GET"])
def search(request):
    q = request.GET.get("q", "").strip()
    logger.info("GET /search/ params=%s", dict(request.GET))
    qs = _published_pins()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
    pins = list(qs)
    return _page(
        request,
        "pins/search.html",
        page_title="Поиск",
        board_selected="",
        pins=pins,
        query=q,
    )


@require_http_methods(["GET"])
def debug_get(request):
    return JsonResponse({"get": dict(request.GET)})


@require_http_methods(["GET"])
def pin_detail(request, pin_id):
    """Старый URL по id — перенаправление на страницу по слагу."""
    pin = get_object_or_404(Pin, pk=pin_id)
    return redirect("pin_by_slug", pin_slug=pin.slug, permanent=False)


@require_http_methods(["GET"])
def pin_by_slug(request, pin_slug):
    pin = get_object_or_404(Pin.published.select_related("board"), slug=pin_slug)
    return _page(
        request,
        "pins/detail.html",
        page_title=pin.title,
        board_selected=pin.board.slug,
        pin=pin,
    )


@require_http_methods(["GET"])
def board(request, board_slug):
    board_obj = Board.objects.filter(slug=board_slug).first()
    if not board_obj:
        raise Http404("Доска не найдена")
    pins = list(_published_pins().filter(board=board_obj))
    return _page(
        request,
        "pins/board.html",
        page_title=f"Доска: {board_obj.title}",
        board_selected=board_slug,
        pins=pins,
        board_slug=board_slug,
        board_title=board_obj.title,
    )


@require_http_methods(["GET"])
def archive(request, year):
    current = datetime.now().year
    if year > current:
        return redirect("home")
    pins = list(_published_pins().filter(created_at__year=year))
    return _page(
        request,
        "pins/archive.html",
        page_title=f"Архив за {year} год",
        board_selected="",
        pins=pins,
        year=year,
    )


@require_http_methods(["GET"])
def legacy_home_redirect(request):
    return redirect("home", permanent=False)


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()
    return _page(
        request,
        "registration/register.html",
        page_title="Регистрация",
        board_selected="",
        form=form,
    )


@require_http_methods(["GET", "POST"])
def upload_pin(request):
    ensure_boards()
    boards = board_labels()
    if request.method == "GET":
        return _page(
            request,
            "pins/upload.html",
            page_title="Добавить пин",
            board_selected="",
        )

    title = (request.POST.get("title") or "").strip()
    description = (request.POST.get("description") or "").strip()
    board_slug = (request.POST.get("board") or "ideas").strip()
    image = request.FILES.get("image")
    ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    def _bad(msg, status=400):
        if ajax:
            return JsonResponse({"ok": False, "error": msg}, status=status)
        return _page(
            request,
            "pins/upload.html",
            page_title="Добавить пин",
            board_selected="",
            error=msg,
            status=status,
        )

    if not title:
        return _bad("Укажите заголовок")
    board_obj = Board.objects.filter(slug=board_slug).first()
    if not board_obj:
        return _bad("Неизвестная доска")
    if not image:
        return _bad("Выберите изображение")
    if image.size > 5 * 1024 * 1024:
        return _bad("Файл больше 5 МБ")

    try:
        rel_path = store.save_uploaded_file(image)
        pin = Pin.objects.create(
            title=title,
            slug=Pin.make_unique_slug(title),
            description=description,
            board=board_obj,
            author_name=_author_name(request),
            status=Pin.Status.PUBLISHED,
        )
        pin.image = rel_path
        pin.save(update_fields=["image"])
    except OSError:
        return _bad("Не удалось сохранить файл")

    if ajax:
        return JsonResponse(
            {
                "ok": True,
                "pin_id": pin.pk,
                "likes": pin.likes,
                "redirect": pin.get_absolute_url(),
            }
        )
    return redirect("pin_by_slug", pin_slug=pin.slug)


def _like_response(request, pin):
    pin.likes += 1
    pin.save(update_fields=["likes"])
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "likes": pin.likes})
    return redirect("pin_by_slug", pin_slug=pin.slug)


@require_http_methods(["POST"])
def pin_like(request, pin_id):
    pin = get_object_or_404(Pin.published, pk=pin_id)
    return _like_response(request, pin)


@require_http_methods(["POST"])
def pin_like_slug(request, pin_slug):
    pin = get_object_or_404(Pin.published, slug=pin_slug)
    return _like_response(request, pin)


def page_not_found(request, exception):
    return _page(
        request,
        "errors/404.html",
        page_title="Страница не найдена",
        board_selected="",
        status=404,
    )


def page_error(request):
    return _page(
        request,
        "errors/500.html",
        page_title="Ошибка сервера",
        board_selected="",
        status=500,
    )
