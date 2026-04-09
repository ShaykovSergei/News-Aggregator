from django.urls import path
from apps.api.views import health_api

urlpatterns = [path("health/", health_api, name="api_health")]
