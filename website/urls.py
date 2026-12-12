from django.urls import path, re_path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("video/", views.latest_video, name="latest-video"),
    re_path(r"^[vV][iI][dD][eE][oO]/?$", views.latest_video),
    path(
        "latest-video/",
        RedirectView.as_view(pattern_name="latest-video", permanent=True),
        name="legacy-latest-video",
    ),
    path("logo-studio/", views.logo_studio, name="logo-studio"),
    re_path(r"^[lL][oO][gG][oO]/?$", views.logo_studio),
    path("healthz/", views.health_check, name="health-check"),
]
