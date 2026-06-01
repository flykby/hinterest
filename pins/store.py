"""
Хранилище пинов в памяти + файлы картинок в media/pins/.
Без ORM — только для первой лабораторной.
"""
import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

from django.conf import settings

DATA_FILE = Path(settings.BASE_DIR) / "pins_data.json"
_next_id = 1
_pins: dict[int, dict] = {}
_boards: dict[str, list[int]] = {
    "ideas": [],
    "food": [],
    "travel": [],
}


@dataclass
class PinRecord:
    id: int
    title: str
    description: str
    image: str
    board_slug: str
    author: str
    likes: int = 0
    created_year: int = field(default_factory=lambda: datetime.now().year)


def _ensure_demo():
    global _next_id
    if _pins:
        return
    demo = [
        PinRecord(1, "Уютная гостиная", "Светлые тона и много растений", "", "ideas", "demo", 3, 2024),
        PinRecord(2, "Завтрак", "Блины с ягодами", "", "food", "demo", 7, 2024),
        PinRecord(3, "Горы", "Поход на выходные", "", "travel", "demo", 12, 2025),
    ]
    for p in demo:
        _pins[p.id] = asdict(p)
        _boards.setdefault(p.board_slug, []).append(p.id)
    _next_id = max(_pins) + 1


def load():
    global _next_id, _pins, _boards
    _ensure_demo()
    if not DATA_FILE.exists():
        return
    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return
    _pins = {int(k): v for k, v in raw.get("pins", {}).items()}
    _boards = raw.get("boards", _boards)
    if _pins:
        _next_id = max(_pins) + 1


def save():
    payload = {"pins": {str(k): v for k, v in _pins.items()}, "boards": _boards}
    DATA_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def all_pins():
    load()
    return sorted(_pins.values(), key=lambda p: p["id"], reverse=True)


def pin_by_id(pin_id: int):
    load()
    return _pins.get(pin_id)


def pins_for_board(slug: str):
    load()
    ids = _boards.get(slug, [])
    return [_pins[i] for i in ids if i in _pins]


def pins_for_year(year: int):
    load()
    return [p for p in _pins.values() if p.get("created_year") == year]


def search_pins(query: str):
    load()
    q = query.lower().strip()
    if not q:
        return all_pins()
    return [
        p
        for p in _pins.values()
        if q in p["title"].lower() or q in p["description"].lower()
    ]


def add_pin(title, description, image_name, board_slug, author, created_year=None):
    global _next_id
    load()
    year = created_year or datetime.now().year
    rec = {
        "id": _next_id,
        "title": title,
        "description": description,
        "image": image_name,
        "board_slug": board_slug,
        "author": author,
        "likes": 0,
        "created_year": year,
    }
    _pins[_next_id] = rec
    _boards.setdefault(board_slug, []).append(_next_id)
    _next_id += 1
    save()
    return rec


def like_pin(pin_id: int):
    load()
    p = _pins.get(pin_id)
    if not p:
        return None
    p["likes"] = int(p.get("likes", 0)) + 1
    save()
    return p


def save_uploaded_file(uploaded_file) -> str:
    ext = Path(uploaded_file.name).suffix.lower() or ".jpg"
    if ext not in {".jpg", ".jpeg", ".png", ".gif", ".webp"}:
        ext = ".jpg"
    name = f"{uuid.uuid4().hex}{ext}"
    dest_dir = Path(settings.MEDIA_ROOT) / "pins"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / name
    with dest.open("wb") as out:
        for chunk in uploaded_file.chunks():
            out.write(chunk)
    return name
