from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Q

from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Task
from .serializers import (
    RegisterSerializer,
    TaskSerializer,
    UserSerializer
)

from .permissions import (
    IsOwnerOrAdmin,
    IsAdminRole
)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class TaskListCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        # Base queryset (role-based access)
        if self.request.user.groups.filter(name="Admin").exists():
            queryset = Task.objects.all()
        else:
            queryset = Task.objects.filter(owner=self.request.user)

        # ----------------------------
        # STATUS FILTER
        # ----------------------------
        status_param = self.request.query_params.get("status")
        if status_param is not None:
            queryset = queryset.filter(
                status=status_param.lower() == "true"
            )

        # ----------------------------
        # PRIORITY FILTER
        # ----------------------------
        priority = self.request.query_params.get("priority")
        if priority:
            queryset = queryset.filter(priority=priority)

        # ----------------------------
        # OWNER FILTER (Admin only)
        # ----------------------------
        owner_param = self.request.query_params.get("owner")
        if owner_param and self.request.user.groups.filter(name="Admin").exists():
            queryset = queryset.filter(owner__username=owner_param)

        # ----------------------------
        # SEARCH (title + description)
        # ----------------------------
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search)
            )

        # ----------------------------
        # ORDERING
        # ----------------------------
        ordering = self.request.query_params.get("ordering")
        allowed_ordering = [
            "created_at",
            "-created_at",
            "due_date",
            "-due_date"
        ]

        if ordering in allowed_ordering:
            queryset = queryset.order_by(ordering)

        return queryset

    def perform_create(self, serializer):
        # Admin can assign task to another user by sending owner_id
        # Regular user always gets task assigned to themselves
        owner_id = self.request.data.get("owner_id")

        if (
            owner_id
            and self.request.user.groups.filter(name="Admin").exists()
        ):
            try:
                owner = User.objects.get(id=owner_id)
                serializer.save(owner=owner)
                return
            except User.DoesNotExist:
                pass

        serializer.save(owner=self.request.user)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):

        if self.request.user.groups.filter(name="Admin").exists():
            return Task.objects.all()

        return Task.objects.filter(owner=self.request.user)


class TaskToggleCompleteView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):

        try:
            task = Task.objects.get(pk=pk)
        except Task.DoesNotExist:
            return Response(
                {"error": "Task not found"},
                status=404
            )

        # Permission check
        if (
            task.owner != request.user
            and not request.user.groups.filter(name="Admin").exists()
        ):
            return Response(
                {"error": "Permission denied"},
                status=403
            )

        # Toggle status
        task.status = not task.status

        if task.status:
            task.completed_at = timezone.now()
        else:
            task.completed_at = None

        task.save()

        return Response(TaskSerializer(task).data)


class AdminUserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]