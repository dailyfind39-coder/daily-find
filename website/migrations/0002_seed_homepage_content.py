from django.db import migrations


def create_homepage_content(apps, schema_editor):
    FeaturedVideo = apps.get_model("website", "FeaturedVideo")
    VideoCard = apps.get_model("website", "VideoCard")
    ChannelStats = apps.get_model("website", "ChannelStats")

    FeaturedVideo.objects.get_or_create(
        pk=1,
        defaults={
            "title": "The latest from Daily Find",
            "youtube_url": "https://www.youtube.com/watch?v=yvf_1MTeH5U",
            "is_published": True,
        },
    )
    initial_cards = (
        (
            1,
            "EVERYDAY MYSTERIES",
            "Why do traffic jams happen?",
            "https://www.youtube.com/shorts/rttZroYtIMs",
            "A video about why traffic jams happen",
        ),
        (
            2,
            "PLANET EARTH",
            "The volcano that cooled Earth.",
            "https://www.youtube.com/shorts/Nb13l6vM5Oc",
            "A video about the volcano that cooled the planet",
        ),
        (
            3,
            "HOW THINGS WORK",
            "How does a quartz clock work?",
            "https://www.youtube.com/shorts/yQtG1W-6t1k",
            "A video explaining how quartz clocks work",
        ),
    )
    for position, category, title, youtube_url, alt_text in initial_cards:
        VideoCard.objects.get_or_create(
            position=position,
            defaults={
                "category_label": category,
                "title": title,
                "youtube_url": youtube_url,
                "image_alt_text": alt_text,
            },
        )
    ChannelStats.objects.get_or_create(pk=1)


def remove_seeded_content(apps, schema_editor):
    apps.get_model("website", "FeaturedVideo").objects.filter(pk=1).delete()
    apps.get_model("website", "VideoCard").objects.filter(position__in=(1, 2, 3)).delete()
    apps.get_model("website", "ChannelStats").objects.filter(pk=1).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0001_initial")]

    operations = [migrations.RunPython(create_homepage_content, remove_seeded_content)]
