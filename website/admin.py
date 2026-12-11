from django.contrib import admin
from django.core.exceptions import ValidationError

from .models import ChannelStats, FeaturedVideo, SiteBranding, VideoCard

admin.site.site_header = "Daily Find administration"
admin.site.site_title = "Daily Find admin"
admin.site.index_title = "Manage the Daily Find website"


@admin.register(FeaturedVideo)
class FeaturedVideoAdmin(admin.ModelAdmin):
    fields = ("title", "youtube_url", "is_published", "updated_at")
    readonly_fields = ("updated_at",)
    list_display = ("title", "youtube_url", "is_published", "updated_at")

    def has_add_permission(self, request):
        return not FeaturedVideo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        obj.full_clean()
        super().save_model(request, obj, form, change)


@admin.register(VideoCard)
class VideoCardAdmin(admin.ModelAdmin):
    fields = ("position", "category_label", "title", "youtube_url", "image_alt_text")
    list_display = ("position", "title", "category_label", "youtube_url")
    ordering = ("position",)

    def save_model(self, request, obj, form, change):
        obj.full_clean()
        super().save_model(request, obj, form, change)


@admin.register(ChannelStats)
class ChannelStatsAdmin(admin.ModelAdmin):
    fields = ("views", "subscribers", "likes", "comments", "updated_at")
    readonly_fields = ("updated_at",)
    list_display = ("views", "subscribers", "likes", "comments", "updated_at")

    def has_add_permission(self, request):
        return not ChannelStats.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        obj.full_clean()
        super().save_model(request, obj, form, change)


@admin.register(SiteBranding)
class SiteBrandingAdmin(admin.ModelAdmin):
    fields = ("festival", "custom_image", "updated_at")
    readonly_fields = ("updated_at",)
    list_display = ("festival", "custom_image", "updated_at")

    def has_add_permission(self, request):
        return not SiteBranding.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        obj.full_clean()
        super().save_model(request, obj, form, change)
