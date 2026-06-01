"""Формы приложения users."""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm

from pins.models import Board, UserProfile

User = get_user_model()


class EmailAuthenticationForm(AuthenticationForm):
    """Вход по e-mail и паролю."""

    username = forms.EmailField(
        label="E-mail",
        widget=forms.EmailInput(attrs={"autofocus": True, "placeholder": "you@example.com"}),
    )


class RegisterUserForm(UserCreationForm):
    email = forms.EmailField(label="E-mail", required=True)
    first_name = forms.CharField(label="Имя", required=False, max_length=150)
    last_name = forms.CharField(label="Фамилия", required=False, max_length=150)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Пользователь с таким e-mail уже зарегистрирован.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data.get("first_name", "")
        user.last_name = self.cleaned_data.get("last_name", "")
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(label="Имя", required=False, max_length=150)
    last_name = forms.CharField(label="Фамилия", required=False, max_length=150)
    email = forms.EmailField(label="E-mail")
    bio = forms.CharField(label="О себе", required=False, widget=forms.Textarea(attrs={"rows": 3}))
    favorite_board = forms.ModelChoiceField(
        label="Любимая доска",
        queryset=Board.objects.all(),
        required=False,
        empty_label="— не выбрана —",
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        profile = kwargs.pop("profile", None)
        super().__init__(*args, **kwargs)
        if profile:
            self.fields["bio"].initial = profile.bio
            self.fields["favorite_board"].initial = profile.favorite_board_id

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        qs = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Этот e-mail уже используется.")
        return email

    def save_profile(self, profile: UserProfile):
        profile.bio = self.cleaned_data.get("bio", "")
        profile.favorite_board = self.cleaned_data.get("favorite_board")
        profile.save()


class HinterestPasswordChangeForm(PasswordChangeForm):
    pass
