"""
Представления Hinterest.
Лаб. 5: маршруты, GET/POST, redirect.
Лаб. 6: контекст для шаблонов (page_title, board_selected).
"""
import logging
from datetime import datetime

from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from . import store
from .boards import BOARD_LABELS

logger = logging.getLogger(__name__)


def _page(request, template, *, page_title="", page_subtitle="", board_selected="", status=200, **extra):
    """Общий контекст для шаблонов с наследованием base.html."""
    context = {
        "page_title": page_title,
        "page_subtitle": page_subtitle,
        "board_selected": board_selected,
        "boards": BOARD_LABELS,
    }
    context.update(extra)
    return render(request, template, context, status=status)


def _author_name(request):
    if request.user.is_authenticated:
        return request.user.username
    return "гость"


@require_http_methods(["GET"])
def home(request):
    pins = store.all_pins()
    return _page(
        request,
        "pins/home.html",
        page_title="Лента пинов",
        page_subtitle="Главная страница Hinterest",
        board_selected="",
        pins=pins,
        pins_count=len(pins),
    )


@require_http_methods(["GET"])
def search(request):
    q = request.GET.get("q", "")
    logger.info("GET /search/ params=%s", dict(request.GET))
    pins = store.search_pins(q)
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
    pin = store.pin_by_id(pin_id)
    if not pin:
        raise Http404("Пин не найден")
    return _page(
        request,
        "pins/detail.html",
        page_title=pin["title"],
        board_selected=pin.get("board_slug", ""),
        pin=pin,
    )


@require_http_methods(["GET"])
def board(request, board_slug):
    if board_slug not in BOARD_LABELS:
        raise Http404("Доска не найдена")
    pins = store.pins_for_board(board_slug)
    return _page(
        request,
        "pins/board.html",
        page_title=f"Доска: {BOARD_LABELS[board_slug]}",
        board_selected=board_slug,
        pins=pins,
        board_slug=board_slug,
        board_title=BOARD_LABELS[board_slug],
    )


@require_http_methods(["GET"])
def archive(request, year):
    current = datetime.now().year
    if year > current:
        return redirect("home")
    pins = store.pins_for_year(year)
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
    if board_slug not in BOARD_LABELS:
        return _bad("Неизвестная доска")
    if not image:
        return _bad("Выберите изображение")
    if image.size > 5 * 1024 * 1024:
        return _bad("Файл больше 5 МБ")

    try:
        image_name = store.save_uploaded_file(image)
        pin = store.add_pin(
            title=title,
            description=description,
            image_name=image_name,
            board_slug=board_slug,
            author=_author_name(request),
        )
    except OSError:
        return _bad("Не удалось сохранить файл")

    if ajax:
        return JsonResponse(
            {
                "ok": True,
                "pin_id": pin["id"],
                "likes": pin["likes"],
                "redirect": f"/pin/{pin['id']}/",
            }
        )
    return redirect("pin_detail", pin_id=pin["id"])


@require_http_methods(["POST"])
def pin_like(request, pin_id):
    pin = store.like_pin(pin_id)
    if not pin:
        return JsonResponse({"ok": False, "error": "Пин не найден"}, status=404)
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "likes": pin["likes"]})
    return redirect("pin_detail", pin_id=pin_id)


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
