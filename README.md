# Hinterest

Учебный аналог Pinterest на Django (курс WEB-программирование).

## Запуск

```bash
./run.sh
```

Сайт: http://127.0.0.1:8000/  
Админка: http://127.0.0.1:8000/admin/

### Суперпользователь (один раз)

```bash
cd hinterest
source .venv/bin/activate
python manage.py createsuperuser
```

## Лабораторная 9 (админ-панель)

- Русская локаль: `LANGUAGE_CODE = "ru-ru"` в `config/settings.py`
- Заголовки: `config/urls.py` (`site_header`, `site_title`, `index_title`)
- Модели в `pins/admin.py`: **Board**, **Tag**, **Pin**, **UserProfile**
- **Пины:** `list_display`, `list_editable` (лайки, статус), `list_filter`, поиск
- **Пользовательские колонки:** `short_description`, `is_popular`, `has_image`, `preview_image`
- **Действия:** «Опубликовать», «В черновики», «Обнулить лайки» + `message_user`
- **Свой фильтр:** `PinLikesFilter` (диапазоны лайков)
- **Формы:** `fieldsets`, `readonly_fields`, `raw_id_fields`, `filter_horizontal`
- **Оформление:** `templates/admin/base_site.html`, `static/admin/css/admin.css`

### Скрины для отчёта

1. Вход в `/admin/`
2. Список пинов с колонками и фильтрами слева
3. Выполнение action и зелёное сообщение сверху
4. Форма редактирования пина с fieldsets и превью
5. Кастомные цвета шапки админки

Предыдущие лабы: маршруты, шаблоны, БД, связи/Q/F — см. историю коммитов и `pins/queries.py`.
