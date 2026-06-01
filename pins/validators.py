"""Пользовательские валидаторы (лабораторная работа №10)."""
import re

from django.core.exceptions import ValidationError

FORBIDDEN_WORDS = ("spam", "casino", "xxx", "казино")


def validate_no_forbidden_words(value):
    """Запрет «мусорных» слов в тексте."""
    text = (value or "").lower()
    for word in FORBIDDEN_WORDS:
        if word in text:
            raise ValidationError(f'Текст содержит запрещённое слово «{word}».')


def validate_pin_title(value):
    """Заголовок пина: не только цифры, минимум 3 символа."""
    title = (value or "").strip()
    if len(title) < 3:
        raise ValidationError("Заголовок должен содержать не менее 3 символов.")
    if re.fullmatch(r"\d+", title):
        raise ValidationError("Заголовок не может состоять только из цифр.")


def validate_image_size(file_obj):
    """Размер изображения — не более 5 МБ."""
    if file_obj and file_obj.size > 5 * 1024 * 1024:
        raise ValidationError("Размер файла не должен превышать 5 МБ.")
