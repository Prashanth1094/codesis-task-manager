from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.groups.filter(name="Admin").exists()
        )


class IsOwnerOrAdmin(BasePermission):

    def has_object_permission(self, request, view, obj):

        if request.user.groups.filter(name="Admin").exists():
            return True

        return obj.owner == request.user