# Hinterest

Учебный аналог Pinterest на Django.

## Запуск

```bash
./run.sh
python manage.py createsuperuser
python manage.py seed_demo   # демо-пины для ленты
```

Ветка **`rgz`** — итоговое Django-приложение для расчётно-графического задания (лабы 5–12 + доп. возможности).

## РГЗ (расчётно-графическое задание)

| Требование | Реализация |
|------------|------------|
| Создание контента пользователем | `/upload/` — `PinCreateView`, `author=request.user` |
| Комментарии | модель `Comment`, форма на `/p/<slug>/` |
| Действия в одно нажатие | лайк и дизлайк — POST + AJAX (`?ajax=1`) |
| Права автора | `PinAuthorRequiredMixin` — edit/delete только автору (или staff) |

### Проверка сценариев

1. Зарегистрировать двух пользователей (A и B).
2. A создаёт пин на `/upload/`.
3. B открывает `/p/<slug>/edit/` чужого пина → **403**.
4. На странице пина — лайк, дизлайк, комментарий (после входа).

### Файлы РГЗ

- `pins/models.py` — `Comment`, поле `Pin.dislikes`
- `pins/mixins.py` — `PinAuthorRequiredMixin`
- `pins/forms.py` — `CommentForm`
- `pins/views.py` — комментарии в `PinDetailView`, `PinDislikeView`
- `pins/templates/pins/_comments.html`, `detail.html`
- `templates/errors/403.html`

## Лабораторная 12 (авторизация и users)

### Приложение `users`

| Компонент | Назначение |
|-----------|------------|
| `EmailBackend` | вход по e-mail + пароль |
| `RegisterUserForm` | регистрация, проверка уникальности e-mail |
| `LoginUser` | вход, redirect на `?next=` |
| `ProfileView` | профиль + редактирование `UserProfile` |
| `UserPasswordChangeView` | смена пароля в профиле |
| Password reset | `/password/reset/` — письмо со ссылкой |

### Защита страниц

`LoginRequiredMixin` на `/upload/`, `/p/<slug>/edit/`, `/p/<slug>/delete/` — гость перенаправляется на `/login/?next=...`.

### Группы и права

```bash
python manage.py setup_permissions
```

Создаёт группы «Редакторы» и «Модераторы», permission `moderate_pins`, учебное `social_auth`. Назначения видны в `/admin/auth/user/`.

### Почта (сброс пароля)

По умолчанию письма выводятся в **консоль** сервера (`runserver`).

Для реального SMTP:

```bash
export DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
export EMAIL_HOST=smtp.gmail.com
export EMAIL_PORT=587
export EMAIL_HOST_USER=you@gmail.com
export EMAIL_HOST_PASSWORD=app-password
export DEFAULT_FROM_EMAIL=you@gmail.com
./run.sh
```

### Маршруты users

- `/login/`, `/logout/`, `/register/`
- `/profile/`, `/password/change/`
- `/password/reset/` … confirm … complete

### Файлы

- `users/backends.py`, `users/forms.py`, `users/views.py`, `users/urls.py`
- `users/management/commands/setup_permissions.py`
- `users/templates/users/` — шаблоны auth

## Лабораторная 11 (CBV и пагинация)

### Классы представлений

| CBV | Маршрут | Назначение |
|-----|---------|------------|
| `ListView` | `/` | лента с пагинацией |
| `DetailView` | `/p/<slug>/` | страница пина |
| `FormView` | `/feedback/` | форма обратной связи |
| `CreateView` | `/upload/` | новый пин (только авторизованные) |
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
