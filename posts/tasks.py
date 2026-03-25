from celery import shared_task
from django.conf import settings
from django.db import transaction
from django.utils import timezone
import tweepy

from .models import PostLog, PostStatusChoices, ScheduledPost


def _record_failure(post: ScheduledPost, error_message: str) -> None:
    with transaction.atomic():
        attempts = post.logs.count() + 1
        PostLog.objects.create(post=post, error_message=error_message, attempt_count=attempts)
        post.status = PostStatusChoices.FAILED
        post.save(update_fields=["status", "updated_at"])


def _send_to_x(post: ScheduledPost) -> None:
    if not all(
        [
            settings.X_API_KEY,
            settings.X_API_SECRET,
            settings.X_ACCESS_TOKEN,
            settings.X_ACCESS_TOKEN_SECRET,
        ]
    ):
        raise RuntimeError("Missing X API credentials in environment variables.")

    client = tweepy.Client(
        consumer_key=settings.X_API_KEY,
        consumer_secret=settings.X_API_SECRET,
        access_token=settings.X_ACCESS_TOKEN,
        access_token_secret=settings.X_ACCESS_TOKEN_SECRET,
    )
    client.create_tweet(text=post.content)


@shared_task(bind=True, autoretry_for=(), retry_backoff=False)
def send_social_post(self, post_id: int) -> None:
    try:
        post = ScheduledPost.objects.select_related("user").get(id=post_id)
    except ScheduledPost.DoesNotExist:
        return

    if post.status not in {PostStatusChoices.QUEUED, PostStatusChoices.DRAFT}:
        return

    print(f"Posting to {post.get_platform_display()}...")  # noqa: T201

    try:
        if post.platform == "x":
            _send_to_x(post)
        elif post.platform == "linkedin":
            raise NotImplementedError("LinkedIn publishing will be added in a follow-up step.")
        else:
            raise ValueError(f"Unsupported platform: {post.platform}")

        post.status = PostStatusChoices.SENT
        post.published_at = timezone.now()
        post.save(update_fields=["status", "published_at", "updated_at"])
    except Exception as exc:  # noqa: BLE001
        _record_failure(post, str(exc))
