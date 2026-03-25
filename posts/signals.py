from celery import current_app
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from .models import PostStatusChoices, ScheduledPost


@receiver(pre_delete, sender=ScheduledPost)
def revoke_scheduled_task(sender, instance: ScheduledPost, **kwargs):  # noqa: ANN001
    if instance.celery_task_id and instance.status == PostStatusChoices.QUEUED:
        current_app.control.revoke(instance.celery_task_id)
