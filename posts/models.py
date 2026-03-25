from django.conf import settings
from django.db import models


class PlatformChoices(models.TextChoices):
    X = "x", "X (Twitter)"
    LINKEDIN = "linkedin", "LinkedIn"


class PostStatusChoices(models.TextChoices):
    DRAFT = "draft", "Draft"
    QUEUED = "queued", "Queued"
    SENT = "sent", "Sent"
    FAILED = "failed", "Failed"


class SocialAccount(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="social_accounts")
    platform = models.CharField(max_length=20, choices=PlatformChoices.choices)
    access_token = models.TextField()
    refresh_token = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "platform")

    def __str__(self) -> str:
        return f"{self.user.username} - {self.get_platform_display()}"


class ScheduledPost(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="scheduled_posts")
    platform = models.CharField(max_length=20, choices=PlatformChoices.choices, default=PlatformChoices.X)
    content = models.TextField(max_length=280)
    image = models.ImageField(upload_to="scheduled_posts/", blank=True, null=True)
    scheduled_time = models.DateTimeField()
    status = models.CharField(max_length=10, choices=PostStatusChoices.choices, default=PostStatusChoices.DRAFT)
    celery_task_id = models.CharField(max_length=100, blank=True, default="")
    published_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("scheduled_time",)

    def __str__(self) -> str:
        return f"{self.get_platform_display()} @ {self.scheduled_time.isoformat()}"


class PostLog(models.Model):
    post = models.ForeignKey(ScheduledPost, on_delete=models.CASCADE, related_name="logs")
    error_message = models.TextField(blank=True, default="")
    attempt_count = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"Log for Post #{self.post_id} attempt {self.attempt_count}"
