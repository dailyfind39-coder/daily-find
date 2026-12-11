from django.http import HttpResponse
from django.shortcuts import render

from .models import ChannelStats, FeaturedVideo, VideoCard


def home(request):
    context = {
        "page_name": "home",
        "featured_video": FeaturedVideo.objects.filter(pk=1, is_published=True).first(),
        "video_cards": VideoCard.objects.all(),
        "channel_stats": ChannelStats.objects.filter(pk=1).first(),
    }
    return render(request, "website/home.html", context)


def about(request):
    return render(request, "website/about.html", {"page_name": "about"})


def contact(request):
    return render(request, "website/contact.html", {"page_name": "contact"})


def latest_video(request):
    return render(
        request,
        "website/latest_video.html",
        {
            "page_name": "latest-video",
            "featured_video": FeaturedVideo.objects.filter(pk=1, is_published=True).first(),
        },
    )


def logo_studio(request):
    return render(request, "website/logo_studio.html", {"page_name": "logo-studio"})


def health_check(request):
    return HttpResponse("ok", content_type="text/plain")
