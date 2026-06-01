"""
Представления Hinterest — лабораторная работа №5 (знакомство с Django).
Без ORM для пинов: данные в store.py + файлы в media/pins/.
"""
import logging
from datetime import datetime

from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from . import store

logger = logging.getLogger(__name__)

BOARD_LABELS = {
    "ideas": "Идеи для дома",
    "food": "Еда",
    "travel": "Путешествия",
}


def _author_name(request):
    if request.user.is_authenticated:
        return request.user.username
    return "гость"


@require_http_methods(["GET"])
def home(request):
    pins = store.all_pins()
    return render(
        request,
        "pins/home.html",
        {
            "pins": pins,
            "boards": BOARD_LABELS,
        },
    )


@require_http_methods(["GET"])
def search(request):
    """Демонстрация GET-параметров (request.GET)."""
    q = request.GET.get("q", "")
    logger.info("GET /search/ params=%s", dict(request.GET))
    pins = store.search_pins(q)
    return render(
        request,
        "pins/search.html",
        {"pins": pins, "query": q, "boards": BOARD_LABELS},
    )


@require_http_methods(["GET"])
def debug_get(request):
    """Учебный маршрут: все GET-параметры в ответе JSON."""
    return JsonResponse({"get": dict(request.GET)})


@require_http_methods(["GET"])
def pin_detail(request, pin_id):
    pin = store.pin_by_id(pin_id)
    if not pin:
        raise Http404("Пин не найден")
    return render(request, "pins/detail.html", {"pin": pin, "boards": BOARD_LABELS})


@require_http_methods(["GET"])
def board(request, board_slug):
    if board_slug not in BOARD_LABELS:
        raise Http404("Доска не найдена")
    pins = store.pins_for_board(board_slug)
    return render(
        request,
        "pins/board.html",
        {
            "pins": pins,
            "board_slug": board_slug,
            "board_title": BOARD_LABELS[board_slug],
            "boards": BOARD_LABELS,
        },
    )


@require_http_methods(["GET"])
def archive(request, year):
    """Динамический URL + пользовательский конвертер year4."""
    current = datetime.now().year
    if year > current:
        return redirect("home")
    pins = store.pins_for_year(year)
    return render(
        request,
        "pins/archive.html",
        {"pins": pins, "year": year, "boards": BOARD_LABELS},
    )


@require_http_methods(["GET"])
def legacy_home_redirect(request):
    """Перенаправление со старого URL на главную (redirect по имени маршрута)."""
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
    return render(request, "registration/register.html", {"form": form})


@require_http_methods(["GET", "POST"])
def upload_pin(request):
    if request.method == "GET":
        return render(
            request,
            "pins/upload.html",
            {"boards": BOARD_LABELS},
        )

    title = (request.POST.get("title") or "").strip()
    description = (request.POST.get("description") or "").strip()
    board_slug = (request.POST.get("board") or "ideas").strip()
    image = request.FILES.get("image")

    ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    def _bad(msg, status=400):
        if ajax:
            return JsonResponse({"ok": False, "error": msg}, status=status)
        return render(
            request,
            "pins/upload.html",
            {"boards": BOARD_LABELS, "error": msg},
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
    return render(request, "errors/404.html", status=404)


def page_error(request):
    return render(request, "errors/500.html", status=500)
