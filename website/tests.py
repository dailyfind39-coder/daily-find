from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import ChannelStats, FeaturedVideo, SiteBranding, VideoCard, extract_youtube_video_id


class YouTubeVideoValidationTests(TestCase):
    def test_extracts_supported_youtube_video_urls(self):
        examples = (
            ("https://www.youtube.com/watch?v=abcdefghijk", "abcdefghijk"),
            ("https://youtu.be/abcdefghijk", "abcdefghijk"),
            ("https://www.youtube.com/shorts/abcdefghijk", "abcdefghijk"),
            ("https://www.youtube.com/embed/abcdefghijk", "abcdefghijk"),
        )
        for url, expected in examples:
            with self.subTest(url=url):
                self.assertEqual(extract_youtube_video_id(url), expected)

    def test_rejects_non_youtube_and_non_https_urls(self):
        self.assertIsNone(extract_youtube_video_id("https://example.com/watch?v=abcdefghijk"))
        self.assertIsNone(extract_youtube_video_id("http://www.youtube.com/watch?v=abcdefghijk"))
        self.assertIsNone(extract_youtube_video_id("https://www.youtube.com/watch?v=short"))


class PublicSiteTests(TestCase):
    def test_homepage_renders_database_backed_content(self):
        self.assertEqual(FeaturedVideo.objects.count(), 1)
        self.assertEqual(VideoCard.objects.count(), 3)
        self.assertEqual(SiteBranding.objects.count(), 1)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Why do traffic jams happen?")
        self.assertContains(response, "https://img.youtube.com/vi/rttZroYtIMs/hqdefault.jpg")

    def test_staff_homepage_links_to_shared_admin_management(self):
        user = get_user_model().objects.create_superuser(
            username="site-editor",
            email="site-editor@example.com",
            password="test-password-for-django",
        )
        self.client.force_login(user)
        response = self.client.get(reverse("home"))
        self.assertContains(response, reverse("admin:website_channelstats_changelist"))
        self.assertContains(response, "Manage site")

    def test_channel_stats_are_rendered_from_database(self):
        stats = ChannelStats.objects.get(pk=1)
        stats.views = 123456
        stats.subscribers = 789
        stats.likes = 2468
        stats.comments = 135
        stats.save()

        response = self.client.get(reverse("home"))
        self.assertContains(response, "123,456")
        self.assertContains(response, "2,468")
        self.assertContains(response, "135")

    def test_all_public_pages_render(self):
        for route in ("home", "about", "contact", "latest-video", "logo-studio"):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "/static/website/styles.css")

    def test_content_management_requires_admin_login(self):
        response = self.client.get(reverse("admin:website_videocard_changelist"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)

    def test_staff_user_can_open_content_admin(self):
        user = get_user_model().objects.create_superuser(
            username="editor",
            email="editor@example.com",
            password="test-password-for-django",
        )
        self.client.force_login(user)
        response = self.client.get(reverse("admin:website_videocard_changelist"))
        self.assertEqual(response.status_code, 200)

    def test_health_check_is_plain_text(self):
        response = self.client.get(reverse("health-check"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"ok")
