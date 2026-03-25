from django.contrib import admin

from .models import PostLog, ScheduledPost, SocialAccount


@admin.register(SocialAccount)
class SocialAccountAdmin(admin.ModelAdmin):
    list_display = ("user", "platform", "updated_at")
    list_filter = ("platform",)
    search_fields = ("user__username",)


@admin.register(ScheduledPost)
class ScheduledPostAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "platform", "status", "scheduled_time", "published_at")
    list_filter = ("platform", "status")
    search_fields = ("user__username", "content")


@admin.register(PostLog)
class PostLogAdmin(admin.ModelAdmin):
    list_display = ("id", "post", "attempt_count", "created_at")
    search_fields = ("post__content", "error_message")
