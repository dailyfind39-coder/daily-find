from django.urls import reverse

from .models import SiteBranding


def admin_link(request):
    return {
        "admin_home_url": reverse("admin:index"),
        "is_site_editor": request.user.is_authenticated and request.user.is_staff,
        "site_branding": SiteBranding.objects.filter(pk=1).first(),
    }
