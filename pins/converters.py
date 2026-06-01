"""Пользовательские конвертеры URL (лаб. 5, п. 4)."""


class Year4Converter:
    """Год из ровно четырёх цифр, как в методичке Django."""

    regex = r"[0-9]{4}"

    def to_python(self, value):
        return int(value)

    def to_url(self, value):
        return f"{int(value):04d}"
