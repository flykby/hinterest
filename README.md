# Hinterest

Учебный аналог Pinterest на Django (курс WEB-программирование).

## Запуск

```bash
./run.sh
```

Скрипт создаёт `.venv`, ставит зависимости, применяет миграции (SQLite) и поднимает сервер на http://127.0.0.1:8000/

## Лабораторная 5 (первая по счёту курса)

- Проект `config`, приложение `pins`
- Динамические URL: `/pin/<id>/`, `/board/<slug>/`, `/archive/<year4>/`
- Собственный конвертер `year4` в `pins/converters.py`
- GET (`/search/?q=...`) и POST (`/upload/`, `/pin/<id>/like/`)
- `redirect` после регистрации и с `/legacy-home/`
- Обработка ошибок: `JsonResponse` 400, `Http404`, `handler404` / `handler500`
- Пины без ORM: JSON + файлы в `media/pins/`

Следующие лабы: шаблоны, БД, админка — пока не реализованы.
