# Hinterest

Учебный аналог Pinterest на Django + React (лаб. 13).

## Запуск Django (лаб. 5–12)

```bash
./run.sh
python manage.py createsuperuser
```

## Запуск React (лаб. 13)

Требуется Node.js 18+.

```bash
./run_frontend.sh
```

Откройте http://127.0.0.1:5173/ — отдельная SPA без бэкенда.

Сборка production:

```bash
cd frontend && npm install && npm run build
```

## Лабораторная 13 (React)

### Задание PDF

1. Установить инструменты React (Node.js, npm, Vite).
2. Страница на компонентах, аналогичная Hinterest, **без** Django/БД/авторизации.
3. **Сортировка** записей; **key** у элементов списка; `React.memo` на карточке.
4. **Форма добавления** пина с валидацией и визуальной подсветкой полей (красная/зелёная граница).

### Структура `frontend/`

| Файл | Назначение |
|------|------------|
| `src/App.jsx` | состояние, фильтр по доске, сортировка |
| `src/components/PinGrid.jsx` | список с `key={pin.id}` |
| `src/components/PinCard.jsx` | карточка, обёрнута в `memo()` |
| `src/components/SortBar.jsx` | выбор сортировки |
| `src/components/AddPinForm.jsx` | форма + классы `form-field--error` / `--ok` |
| `src/utils/validatePinForm.js` | правила валидации |

### Что показать в отчёте

- Скрин ленты с сортировкой (лайки, заголовок, год).
- Скрин формы с ошибкой (короткий заголовок, неверный URL).
- Скрин успешного добавления пина в ленту.
- Листинг `PinGrid` (keys) и `AddPinForm` (валидация).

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

### Почта (сброс пароля)

По умолчанию письма в консоль сервера. Для SMTP — переменные `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (см. `config/settings.py`).

## Лабораторная 11 (CBV и пагинация)

| CBV | Маршрут | Назначение |
|-----|---------|------------|
| `ListView` | `/` | лента с пагинацией |
| `DetailView` | `/p/<slug>/` | страница пина |
| `FormView` | `/feedback/` | обратная связь |
| `CreateView` | `/upload/` | новый пин |
| `UpdateView` | `/p/<slug>/edit/` | редактирование |
| `DeleteView` | `/p/<slug>/delete/` | удаление |

Пагинация: 6 пинов на страницу, шаблон `pins/_pagination.html`.
