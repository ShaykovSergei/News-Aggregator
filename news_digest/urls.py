from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.news.urls")),
    path("users/", include("apps.users.urls")),
    path("api/", include("apps.api.urls")),
]
