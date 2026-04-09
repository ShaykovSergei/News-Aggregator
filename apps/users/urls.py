from django.urls import path
from apps.users.views import health_users

urlpatterns = [path("health/", health_users, name="users_health")]
