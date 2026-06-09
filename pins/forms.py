"""Формы Django (лабораторная работа №10)."""
from django import forms
from django.core.validators import EmailValidator, MinLengthValidator, MaxLengthValidator

from .models import Comment, Pin
from .validators import validate_image_size, validate_no_forbidden_words, validate_pin_title


class FeedbackForm(forms.Form):
    """Форма, не связанная с моделью — обратная связь."""

    name = forms.CharField(
        label="Имя",
        max_length=80,
        validators=[MinLengthValidator(2, message="Имя слишком короткое.")],
    )
    email = forms.EmailField(
        label="E-mail",
        validators=[EmailValidator(message="Некорректный адрес e-mail.")],
    )
    message = forms.CharField(
        label="Сообщение",
        widget=forms.Textarea(attrs={"rows": 5}),
        validators=[
            MinLengthValidator(10, message="Сообщение должно быть не короче 10 символов."),
            MaxLengthValidator(1000),
            validate_no_forbidden_words,
        ],
    )

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if name.isdigit():
            raise forms.ValidationError("Имя не может состоять только из цифр.")
        return name


class PinCreateForm(forms.ModelForm):
    """ModelForm — добавление пина с изображением."""

    class Meta:
        model = Pin
        fields = ("title", "description", "board", "image", "tags")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "tags": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["title"].validators.append(validate_pin_title)
        self.fields["description"].validators.append(validate_no_forbidden_words)
        self.fields["image"].validators.append(validate_image_size)
        if self.instance and self.instance.pk:
            self.fields["image"].required = False
        else:
            self.fields["image"].required = True

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        validate_pin_title(title)
        return title

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image:
            validate_image_size(image)
            allowed = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
            ext = image.name.rsplit(".", 1)[-1].lower() if "." in image.name else ""
            if ext and f".{ext}" not in allowed:
                raise forms.ValidationError("Допустимы только JPG, PNG, GIF, WEBP.")
        return image

    def save(self, commit=True, *, author=None, author_name="гость"):
        pin = super().save(commit=False)
        pin.slug = Pin.make_unique_slug(pin.title)
        pin.author = author
        pin.author_name = author_name
        pin.status = Pin.Status.PUBLISHED
        if commit:
            pin.save()
            self.save_m2m()
        return pin


class CommentForm(forms.ModelForm):
    """Комментарий к пину (РГЗ)."""

    class Meta:
        model = Comment
        fields = ("text",)
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3, "placeholder": "Ваш комментарий…"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["text"].validators.append(
            MinLengthValidator(2, message="Комментарий слишком короткий.")
        )
        self.fields["text"].validators.append(MaxLengthValidator(500))
