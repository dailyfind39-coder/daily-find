from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path, re_path
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "daily-admin/",
        RedirectView.as_view(pattern_name="admin:index", permanent=False),
        name="daily-admin",
    ),
    re_path(
        r"^[dD][aA][iI][lL][yY]-[aA][dD][mM][iI][nN]/?$",
        RedirectView.as_view(pattern_name="admin:index", permanent=False),
    ),
    path("", include("website.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
