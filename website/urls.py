from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("latest-video/", views.latest_video, name="latest-video"),
    path("logo-studio/", views.logo_studio, name="logo-studio"),
    path("healthz/", views.health_check, name="health-check"),
]
