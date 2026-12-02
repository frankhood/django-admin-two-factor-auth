from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("two_factor/", include(("admin_two_factor.urls", "admin_two_factor"), namespace="two_factor")),
]
