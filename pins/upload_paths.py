"""Случайные имена файлов при загрузке (лаб. 10, п. 3)."""
import uuid
from pathlib import Path


def unique_pin_upload(instance, filename):
    ext = Path(filename).suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".gif", ".webp"}:
        ext = ".jpg"
    return f"pins/{uuid.uuid4().hex}{ext}"
