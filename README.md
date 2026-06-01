# Hinterest

Учебный аналог Pinterest на Django (курс WEB-программирование).

## Запуск

```bash
./run.sh
```

## Лабораторная 8 (связи и сложные запросы)

### Связи в моделях

| Тип | Пример |
|-----|--------|
| **ForeignKey** | `Pin.board` → `Board` |
| **OneToOne** | `UserProfile.user` → `User` |
| **ManyToMany** | `Pin.tags` ↔ `Tag` |

### На сайте

- Облако тегов в сайдбаре (только теги с пинами, `annotate(Count)`)
- Страница `/tag/<slug>/`
- Теги на карточках и в деталях пина
- Лайк через `F('likes') + 1` (`pins/queries.py`)
- На главной — `aggregate(Sum, Avg, Count)`

### Shell для отчёта

```bash
python manage.py shell
```

```python
from pins.models import Board, Pin, Tag, UserProfile
from pins import queries

# FK + select_related
list(queries.published_pins_qs().values("title", "board__title")[:5])

# M2M
t = Tag.objects.first()
Pin.published.filter(tags=t).count()

# O2O
from django.contrib.auth import get_user_model
User = get_user_model()
User.objects.select_related("profile").first()

# Q, F, aggregate, group by
list(queries.popular_pins())
queries.increment_likes(Pin.objects.first().pk)
queries.pin_stats()
list(queries.board_stats())
list(queries.pins_with_line_annotation())
list(queries.pins_outcome_annotation())
list(queries.boards_with_popular_pin().values("slug", "title"))
list(queries.boards_with_recent_pins())
```

Следующая лаба: админ-панель.
