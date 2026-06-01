"""Заполнение БД демо-данными: python manage.py seed_demo"""
import json
from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone

from pins.boards import ensure_boards
from pins.models import Board, Pin, Tag


class Command(BaseCommand):
    help = "Создать доски, теги и демо-пины в БД"

    TAGS = [
        ("interior", "Интерьер"),
        ("cozy", "Уют"),
        ("breakfast", "Завтрак"),
        ("food", "Еда"),
        ("nature", "Природа"),
        ("hike", "Поход"),
    ]

    PIN_TAGS = {
        "uyutnaya-gostinaya": ["interior", "cozy"],
        "zavtrak": ["breakfast", "food"],
        "gory": ["nature", "hike", "travel"],
    }

    def handle(self, *args, **options):
        ensure_boards()
        boards = {b.slug: b for b in Board.objects.all()}
        tags = self._ensure_tags()

        demo = [
            ("uyutnaya-gostinaya", "Уютная гостиная", "Светлые тона и много растений", "ideas", "demo", 3, 2024),
            ("zavtrak", "Завтрак", "Блины с ягодами", "food", "demo", 7, 2024),
            ("gory", "Горы", "Поход на выходные", "travel", "demo", 12, 2025),
        ]
        for slug, title, desc, board_slug, author, likes, year in demo:
            board = boards.get(board_slug)
            if not board:
                continue
            pin, created = Pin.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "description": desc,
                    "board": board,
                    "author_name": author,
                    "likes": likes,
                    "status": Pin.Status.PUBLISHED,
                },
            )
            if created:
                self._set_year(pin, year)
                self.stdout.write(f"  + пин «{title}»")
            else:
                self.stdout.write(f"  = пин «{title}» уже есть")
            self._assign_tags(pin, tags)

        self._import_json(boards, tags)
        self._bulk_pins(boards, tags)
        self.stdout.write(self.style.SUCCESS(f"Готово. Пинов: {Pin.objects.count()}, тегов: {Tag.objects.count()}"))

    def _bulk_pins(self, boards, tags):
        """Доп. пины для демонстрации пагинации (лаб. 11)."""
        if Pin.objects.count() >= 20:
            return
        board_list = list(boards.values())
        tag_list = list(tags.values())
        for i in range(1, 22):
            slug = f"demo-pin-{i}"
            if Pin.objects.filter(slug=slug).exists():
                continue
            board = board_list[i % len(board_list)]
            pin = Pin.objects.create(
                title=f"Демо-пин #{i}",
                slug=slug,
                description=f"Автоматически создан для пагинации ({i})",
                board=board,
                author_name="seed",
                likes=i % 15,
                status=Pin.Status.PUBLISHED,
            )
            if tag_list:
                pin.tags.set(tag_list[: (i % 3) + 1])
        self.stdout.write("  + пакет демо-пинов для пагинации")

    def _ensure_tags(self):
        tags = {}
        for slug, name in self.TAGS:
            tag, _ = Tag.objects.get_or_create(slug=slug, defaults={"name": name})
            tags[slug] = tag
        Tag.objects.get_or_create(slug="travel", defaults={"name": "Путешествия"})
        tags["travel"] = Tag.objects.get(slug="travel")
        return tags

    def _assign_tags(self, pin, tags):
        slugs = self.PIN_TAGS.get(pin.slug, [])
        if slugs:
            pin.tags.set([tags[s] for s in slugs if s in tags])

    def _set_year(self, pin, year):
        dt = timezone.make_aware(datetime(int(year), 6, 1, 12, 0, 0))
        Pin.objects.filter(pk=pin.pk).update(created_at=dt)

    def _import_json(self, boards, tags):
        data_file = Path(__file__).resolve().parents[3] / "pins_data.json"
        if not data_file.exists():
            return
        try:
            raw = json.loads(data_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return
        for _pid, rec in raw.get("pins", {}).items():
            board = boards.get(rec.get("board_slug"))
            if not board:
                continue
            title = rec.get("title") or "Без названия"
            if Pin.objects.filter(title=title, board=board).exists():
                continue
            pin = Pin(
                title=title,
                slug=Pin.make_unique_slug(title),
                description=rec.get("description", ""),
                board=board,
                author_name=rec.get("author", "гость"),
                likes=int(rec.get("likes", 0)),
                status=Pin.Status.PUBLISHED,
            )
            image_name = rec.get("image")
            if image_name:
                pin.image = f"pins/{image_name}"
            pin.save()
            year = rec.get("created_year")
            if year:
                self._set_year(pin, year)
            self.stdout.write(f"  + из JSON: «{title}»")
