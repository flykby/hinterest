from django.urls import path

from . import views

app_name = "users"

urlpatterns = [
    path("login/", views.LoginUser.as_view(), name="login"),
    path("logout/", views.UserLogoutView.as_view(), name="logout"),
    path("register/", views.RegisterUserView.as_view(), name="register"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("password/change/", views.UserPasswordChangeView.as_view(), name="password_change"),
    path("password/reset/", views.UserPasswordResetView.as_view(), name="password_reset"),
    path("password/reset/done/", views.UserPasswordResetDoneView.as_view(), name="password_reset_done"),
    path(
        "password/reset/<uidb64>/<token>/",
        views.UserPasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path("password/reset/complete/", views.UserPasswordResetCompleteView.as_view(), name="password_reset_complete"),
]
