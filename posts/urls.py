from django.urls import path

from .views import (
    QueueDashboardView,
    ScheduledPostCreateView,
    ScheduledPostDeleteView,
    home_redirect,
)

app_name = "posts"

urlpatterns = [
    path("", home_redirect, name="home"),
    path("dashboard/", QueueDashboardView.as_view(), name="dashboard"),
    path("posts/new/", ScheduledPostCreateView.as_view(), name="create"),
    path("posts/<int:pk>/delete/", ScheduledPostDeleteView.as_view(), name="delete"),
]
