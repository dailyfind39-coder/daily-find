import json
from io import BytesIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.test import TestCase
from django.urls import reverse

from .models import ChannelStats, FeaturedVideo, SiteBranding, VideoCard, extract_youtube_video_id
from .storage import VercelBlobStorage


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


class VercelBlobStorageTests(TestCase):
    @patch.dict(
        "os.environ",
        {
            "BLOB_READ_WRITE_TOKEN": "test-token",
            "BLOB_STORE_ID": "store_test-store",
        },
    )
    @patch("website.storage.urlopen")
    def test_saves_public_blob_and_returns_unique_path(self, mocked_urlopen):
        mocked_urlopen.return_value = BytesIO(
            json.dumps({"pathname": "branding/logo-random.png"}).encode("utf-8")
        )
        storage = VercelBlobStorage()

        saved_name = storage._save("branding/logo.png", ContentFile(b"image-data"))

        self.assertEqual(saved_name, "branding/logo-random.png")
        request = mocked_urlopen.call_args.args[0]
        self.assertEqual(request.method, "PUT")
        self.assertEqual(request.get_header("X-vercel-blob-access"), "public")
        self.assertEqual(request.get_header("X-add-random-suffix"), "1")
        self.assertEqual(request.data, b"image-data")

    @patch.dict(
        "os.environ",
        {
            "BLOB_READ_WRITE_TOKEN": "test-token",
            "BLOB_STORE_ID": "store_test-store",
        },
    )
    def test_builds_public_url_from_store_and_blob_path(self):
        storage = VercelBlobStorage()

        self.assertEqual(
            storage.url("branding/site logo.png"),
            "https://test-store.public.blob.vercel-storage.com/branding/site%20logo.png",
        )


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
        self.assertNotContains(response, ">Admin</a>")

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

    def test_video_management_route_accepts_mixed_case_and_optional_slash(self):
        for path in ("/video/", "/VIDEO/", "/Video/", "/vIdEo"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Keep the channel")

    def test_logo_route_accepts_mixed_case_and_optional_slash(self):
        for path in ("/logo/", "/LOGO/", "/Logo/", "/lOgO"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Logo Studio")

    def test_legacy_latest_video_route_redirects_to_video(self):
        response = self.client.get("/latest-video/")
        self.assertRedirects(
            response,
            reverse("latest-video"),
            status_code=301,
            fetch_redirect_response=False,
        )

    def test_latest_video_is_not_in_site_navigation(self):
        response = self.client.get(reverse("home"))
        self.assertNotContains(response, "Latest video</a>")

    def test_logo_studio_is_not_linked_from_footer(self):
        response = self.client.get(reverse("home"))
        self.assertNotContains(response, "Logo studio</a>")

    def test_content_management_requires_admin_login(self):
        response = self.client.get(reverse("admin:website_videocard_changelist"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)

    def test_daily_admin_alias_redirects_to_django_admin(self):
        for path in ("/daily-admin/", "/DAILY-ADMIN/", "/Daily-Admin"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertRedirects(
                    response,
                    reverse("admin:index"),
                    status_code=302,
                    fetch_redirect_response=False,
                )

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
