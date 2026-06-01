# Hinterest

Учебный аналог Pinterest на Django (курс WEB-программирование).

## Запуск

```bash
./run.sh
```

Скрипт создаёт `.venv`, ставит зависимости, применяет миграции (SQLite) и поднимает сервер на http://127.0.0.1:8000/

## Лабораторная 5 (первая)

- Проект `config`, приложение `pins`
- Динамические URL, конвертер `year4`, GET/POST, redirect, обработка ошибок
- Пины без ORM: JSON + файлы в `media/pins/`

## Лабораторная 6 (шаблоны)

- `templates/base.html` — базовый шаблон с блоками `title`, `extra_css`, `body_class`, `content`, `scripts`
- Шаблоны приложения в `pins/templates/pins/`
- `{% static 'css/hinterest.css' %}`, доп. CSS на странице пина
- Пользовательские теги в `pins/templatetags/pin_tags.py`:
  - фильтр `likes_display`
  - `{% site_name %}` (simple_tag)
  - `{% board_nav %}` и `{% pin_meta %}` (inclusion_tag)
- Контекст из views: `page_title`, `board_selected`, `pins_count`
- Стандартные теги: `{% url %}`, `{% if %}`, `{% for %}`, `{% csrf_token %}`
- Стандартные фильтры: `truncatechars`, `default`, `linebreaksbr`, `striptags`

Следующие лабы: БД (ORM), админка — пока не реализованы.
