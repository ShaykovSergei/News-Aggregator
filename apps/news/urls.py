from django.urls import path
from django.contrib.auth import views as auth_views

from apps.news import views

urlpatterns = [
    path("", views.home, name="home"),
    path("telegram/", views.telegram_settings, name="telegram_settings"),
    path("telegram/generate-code", views.telegram_generate_code, name="telegram_generate_code"),
    path("telegram/unlink", views.telegram_unlink, name="telegram_unlink"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("preferences", views.preferences, name="preferences"),
    path("refresh", views.refresh, name="refresh"),
    path("api/news", views.api_news, name="api_news"),
    path("favorites/toggle", views.toggle_favorite, name="toggle_favorite"),
]
