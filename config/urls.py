"""URL configuration for Hinterest project."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("users.urls")),
    path("", include("pins.urls")),
]

handler403 = "pins.views.page_forbidden"
handler404 = "pins.views.page_not_found"
handler500 = "pins.views.page_error"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
