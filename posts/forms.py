from datetime import timezone as dt_timezone

from django import forms
from django.utils import timezone

from .models import PostStatusChoices, ScheduledPost


class ScheduledPostForm(forms.ModelForm):
    scheduled_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        help_text="Time is stored in UTC.",
    )

    class Meta:
        model = ScheduledPost
        fields = ["platform", "content", "image", "scheduled_time"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 5, "maxlength": 280, "id": "id_content"}),
        }

    def clean_scheduled_time(self):
        scheduled_time = self.cleaned_data["scheduled_time"]
        if timezone.is_naive(scheduled_time):
            scheduled_time = timezone.make_aware(scheduled_time, timezone.get_current_timezone())
        scheduled_time = scheduled_time.astimezone(dt_timezone.utc)
        if scheduled_time <= timezone.now():
            raise forms.ValidationError("Scheduled time must be in the future.")
        return scheduled_time

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.status = PostStatusChoices.QUEUED
        if commit:
            instance.save()
        return instance
