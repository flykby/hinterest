# Hinterest

Учебный аналог Pinterest на Django.

## Запуск

```bash
./run.sh
python manage.py createsuperuser
```

## Лабораторная 11 (CBV и пагинация)

### Классы представлений

| CBV | Маршрут | Назначение |
|-----|---------|------------|
| `ListView` | `/` | лента с пагинацией |
| `DetailView` | `/p/<slug>/` | страница пина |
| `FormView` | `/feedback/`, `/register/` | формы |
| `CreateView` | `/upload/` | новый пин |
| `UpdateView` | `/p/<slug>/edit/` | редактирование |
| `DeleteView` | `/p/<slug>/delete/` | удаление |
| `TemplateView` | `/about/` | статическая страница |
| `RedirectView` | `/legacy-home/`, `/pin/<id>/` | редиректы |
| `View` | `/debug/get/`, лайк POST | произвольная логика |

### Миксин

`pins/mixins.py` → `HinterestMixin`: заголовки, доски, `page_range` для пагинации.

### Пагинация

- 6 пинов на страницу (`paginate_by`)
- Шаблон `pins/_pagination.html`: номера, текущая без ссылки, `<` `>`, скрыта если 1 страница
- `seed_demo` создаёт 20+ пинов при необходимости

### Файлы

- `pins/views.py` — все CBV
- `pins/mixins.py`
- `pins/templates/pins/_pagination.html`
