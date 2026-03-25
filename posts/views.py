from celery import current_app
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView

from .forms import ScheduledPostForm
from .models import PostStatusChoices, ScheduledPost
from .tasks import send_social_post


class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("login")


class ScheduledPostCreateView(LoginRequiredMixin, CreateView):
    model = ScheduledPost
    form_class = ScheduledPostForm
    template_name = "posts/post_form.html"

    def get_success_url(self) -> str:
        return reverse("posts:dashboard")

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)

        # Use UTC eta so Celery and Django stay aligned.
        async_result = send_social_post.apply_async(args=[self.object.id], eta=self.object.scheduled_time)
        self.object.celery_task_id = async_result.id
        self.object.save(update_fields=["celery_task_id", "updated_at"])
        return response


class QueueDashboardView(LoginRequiredMixin, ListView):
    model = ScheduledPost
    template_name = "posts/post_list.html"
    context_object_name = "all_posts"

    def get_queryset(self):
        return ScheduledPost.objects.filter(user=self.request.user).order_by("scheduled_time")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        posts = context["all_posts"]
        context["pending_posts"] = posts.filter(Q(status=PostStatusChoices.DRAFT) | Q(status=PostStatusChoices.QUEUED))
        context["published_posts"] = posts.filter(status=PostStatusChoices.SENT)
        context["failed_posts"] = posts.filter(status=PostStatusChoices.FAILED)
        context["now_utc"] = timezone.now()
        return context


class ScheduledPostDeleteView(LoginRequiredMixin, DeleteView):
    model = ScheduledPost
    template_name = "posts/post_confirm_delete.html"
    success_url = reverse_lazy("posts:dashboard")

    def get_queryset(self):
        return ScheduledPost.objects.filter(user=self.request.user)

    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        self.object = self.get_object()
        if self.object.celery_task_id and self.object.status == PostStatusChoices.QUEUED:
            current_app.control.revoke(self.object.celery_task_id)
        return super().post(request, *args, **kwargs)


def home_redirect(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("posts:dashboard")
    return redirect("login")
