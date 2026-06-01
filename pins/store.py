"""Вспомогательные функции работы с файлами (загрузка изображений)."""
import uuid
from pathlib import Path

from django.conf import settings


def save_uploaded_file(uploaded_file) -> str:
  """Сохранить файл в media/pins/ и вернуть относительный путь для ImageField."""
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
  return f"pins/{name}"
