from django.urls import path

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    RegisterView,
    TaskListCreateView,
    TaskDetailView,
    TaskToggleCompleteView,
    AdminUserListView,
)

urlpatterns = [

    path("auth/register/",RegisterView.as_view(), name="register"),
    path("auth/login/",TokenObtainPairView.as_view(),name="login"),
    path("auth/refresh/",TokenRefreshView.as_view(),name="refresh"),
    path("tasks/",TaskListCreateView.as_view(),name="task-list"),# http://127.0.0.1:8000/api/tasks/
    path("tasks/<int:pk>/",TaskDetailView.as_view(),name="task-detail"),
    path("tasks/<int:pk>/complete/",TaskToggleCompleteView.as_view(),name="task-complete"),
    path("admin/users/",AdminUserListView.as_view(),name="admin-users"),

]