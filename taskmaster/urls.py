from django.urls import include, path
from . import views
from .api_views import LoginAPIView, LogoutAPIView, RegisterAPIView, TaskViewSet
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("tasks", TaskViewSet, basename="api-task")

urlpatterns = [
    path("", views.task_list, name="task_list"),
    path("edit/<int:pk>/", views.task_edit, name="task_edit"),
    path("delete/<int:pk>/", views.task_delete, name="task_delete"),
    path("toggle/<int:pk>/", views.task_toggle, name="task_toggle"),
    path("api/auth/register/", RegisterAPIView.as_view(), name="api-register"),
    path("api/auth/login/", LoginAPIView.as_view(), name="api-login"),
    path("api/auth/logout/", LogoutAPIView.as_view(), name="api-logout"),
    path("api/", include(router.urls)),
]
