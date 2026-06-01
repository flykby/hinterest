# Hinterest

Учебный аналог Pinterest на Django.

## Запуск

```bash
./run.sh
python manage.py createsuperuser   # один раз
```

## Лабораторная 10 (формы и загрузка файлов)

### 1. Form (не ModelForm) — `/feedback/`

`pins/forms.py` → `FeedbackForm`: `EmailValidator`, `MinLengthValidator`, свой `validate_no_forbidden_words`.

### 2. ModelForm — `/upload/`

`PinCreateForm`: поля модели `Pin`, свои `clean_title`, `clean_image`, `validate_pin_title`.

### 3. Случайные имена файлов

`pins/upload_paths.py` → `unique_pin_upload()` (UUID), подключено в `Pin.image.upload_to`.

### 4. Изображения

- На сайте: карточки и `/p/<slug>/`
- В админке: колонка `pin_photo`, превью в форме (`readonly_fields`)

### Проверка валидаторов

| Страница | Некорректный ввод |
|----------|-------------------|
| `/feedback/` | имя `1`, email `bad`, текст `spam test` |
| `/upload/` | заголовок `123`, описание с `casino`, файл > 5 МБ |

Файлы: `pins/forms.py`, `pins/validators.py`, `pins/upload_paths.py`.
