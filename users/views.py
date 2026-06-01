from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from pins.mixins import HinterestMixin
from pins.models import Pin, UserProfile

from .forms import EmailAuthenticationForm, HinterestPasswordChangeForm, ProfileForm, RegisterUserForm


class LoginUser(HinterestMixin, LoginView):
    """Вход по e-mail; после авторизации — redirect на ?next=."""

    template_name = "users/login.html"
    authentication_form = EmailAuthenticationForm
    redirect_authenticated_user = True
    page_title = "Вход"
    page_subtitle = "Авторизация по e-mail и паролю"

    def get_success_url(self):
        return self.get_redirect_url() or reverse_lazy("home")


class RegisterUserView(HinterestMixin, FormView):
    template_name = "users/register.html"
    form_class = RegisterUserForm
    success_url = reverse_lazy("home")
    page_title = "Регистрация"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return self.redirect_authenticated()
        return super().dispatch(request, *args, **kwargs)

    def redirect_authenticated(self):
        return redirect("home")

    def form_valid(self, form):
        user = form.save()
        UserProfile.objects.get_or_create(user=user)
        login(self.request, user)
        return super().form_valid(form)


class ProfileView(LoginRequiredMixin, HinterestMixin, TemplateView):
    template_name = "users/profile.html"
    page_title = "Профиль"
    login_url = reverse_lazy("users:login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        context["profile"] = profile
        context["pin_count"] = Pin.objects.filter(author=self.request.user).count()
        context["profile_form"] = ProfileForm(instance=self.request.user, profile=profile)
        return context

    def post(self, request, *args, **kwargs):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        form = ProfileForm(request.POST, instance=request.user, profile=profile)
        if form.is_valid():
            form.save()
            form.save_profile(profile)
            messages.success(request, "Профиль обновлён.")
            return redirect("users:profile")
        context = self.get_context_data(**kwargs)
        context["profile_form"] = form
        return self.render_to_response(context)


class UserPasswordChangeView(LoginRequiredMixin, HinterestMixin, SuccessMessageMixin, PasswordChangeView):
    template_name = "users/password_change.html"
    form_class = HinterestPasswordChangeForm
    success_url = reverse_lazy("users:profile")
    success_message = "Пароль успешно изменён."
    page_title = "Смена пароля"
    login_url = reverse_lazy("users:login")


class UserPasswordResetView(PasswordResetView):
    template_name = "users/password_reset_form.html"
    email_template_name = "users/password_reset_email.html"
    subject_template_name = "users/password_reset_subject.txt"
    success_url = reverse_lazy("users:password_reset_done")


class UserPasswordResetDoneView(PasswordResetDoneView):
    template_name = "users/password_reset_done.html"


class UserPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "users/password_reset_confirm.html"
    success_url = reverse_lazy("users:password_reset_complete")


class UserPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "users/password_reset_complete.html"


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("home")
