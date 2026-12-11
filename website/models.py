import re
from urllib.parse import parse_qs, urlsplit

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}


def extract_youtube_video_id(value):
    try:
        parsed = urlsplit(value)
    except (TypeError, ValueError):
        return None

    try:
        port = parsed.port
    except ValueError:
        return None

    host = (parsed.hostname or "").lower()
    if (
        parsed.scheme != "https"
        or host not in YOUTUBE_HOSTS
        or parsed.username
        or parsed.password
        or port not in (None, 443)
    ):
        return None

    video_id = ""
    if host == "youtu.be":
        video_id = parsed.path.strip("/").split("/")[0]
    elif parsed.path == "/watch":
        video_id = parse_qs(parsed.query).get("v", [""])[0]
    else:
        match = re.match(r"^/(?:shorts|embed|live)/([^/]+)", parsed.path)
        if match:
            video_id = match.group(1)

    return video_id if VIDEO_ID_PATTERN.fullmatch(video_id) else None


def validate_youtube_video_url(value):
    if not extract_youtube_video_id(value):
        raise ValidationError("Enter a valid HTTPS link to a YouTube video.")


def validate_logo_file_size(uploaded_file):
    if uploaded_file.size > 5 * 1024 * 1024:
        raise ValidationError("Choose a logo image no larger than 5 MB.")


class YouTubeVideoModel(models.Model):
    youtube_url = models.URLField(
        max_length=500,
        validators=[validate_youtube_video_url],
        verbose_name="YouTube video link",
    )

    class Meta:
        abstract = True

    @property
    def video_id(self):
        return extract_youtube_video_id(self.youtube_url)

    @property
    def thumbnail_url(self):
        video_id = self.video_id
        if not video_id:
            return ""
        return f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"


class FeaturedVideo(YouTubeVideoModel):
    title = models.CharField(max_length=160, default="The latest from Daily Find")
    is_published = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Featured video"
        verbose_name_plural = "Featured video"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class SiteBranding(models.Model):
    FESTIVALS = (
        ("none", "No festival decoration"),
        ("christmas", "Christmas"),
        ("onam", "Onam"),
        ("easter", "Easter"),
    )

    festival = models.CharField(max_length=16, choices=FESTIVALS, default="none")
    custom_image = models.ImageField(
        upload_to="branding/",
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["apng", "gif", "jpg", "jpeg", "png", "webp"]),
            validate_logo_file_size,
        ],
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site branding"
        verbose_name_plural = "Site branding"

    def __str__(self):
        return "Daily Find site branding"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class VideoCard(YouTubeVideoModel):
    POSITIONS = ((1, "Video 1"), (2, "Video 2"), (3, "Video 3"))

    position = models.PositiveSmallIntegerField(unique=True, choices=POSITIONS)
    category_label = models.CharField(max_length=80)
    title = models.CharField(max_length=160)
    image_alt_text = models.CharField(max_length=180)

    class Meta:
        ordering = ("position",)
        verbose_name = "Homepage video card"
        verbose_name_plural = "Homepage video cards"

    def __str__(self):
        return f"Video {self.position}: {self.title}"


class ChannelStats(models.Model):
    views = models.PositiveBigIntegerField(null=True, blank=True)
    subscribers = models.PositiveBigIntegerField(null=True, blank=True)
    likes = models.PositiveBigIntegerField(null=True, blank=True)
    comments = models.PositiveBigIntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Channel statistics"
        verbose_name_plural = "Channel statistics"

    def __str__(self):
        return "Daily Find channel statistics"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
