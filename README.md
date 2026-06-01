# Hinterest

Учебный аналог Pinterest на Django (курс WEB-программирование).

## Запуск

```bash
./run.sh
```

Скрипт создаёт `.venv`, ставит зависимости, `migrate`, `seed_demo` и поднимает сервер на http://127.0.0.1:8000/

## Лабораторная 7 (БД)

- Модели **`Board`**, **`Pin`** в `pins/models.py`
- Связь **ForeignKey**: пин → доска
- **Slug** у пина, страница `/p/<slug>/`
- **Перечисление** `Pin.Status` (черновик / опубликован)
- **Менеджер** `Pin.published` — только опубликованные
- Демо-данные: `python manage.py seed_demo`
- БД: SQLite (`db.sqlite3`), смотреть в SQLiteStudio

### Shell (CRUD для отчёта)

```bash
python manage.py shell
```

```python
from pins.models import Board, Pin

Pin.objects.count()
Pin.published.count()
Pin.objects.filter(board__slug="food").order_by("-likes")
p = Pin.objects.first()
p.likes = 10
p.save()
Pin.objects.filter(status=Pin.Status.DRAFT)
```

Следующие лабы: сложные запросы (Q/F), админка — по мере прохождения.
