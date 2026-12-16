from rest_framework.permissions import BasePermission

from .models import User


class BaseRolePermission(BasePermission):
    required_role = None
    role_levels = {
        User.Role.READER: 1,
        User.Role.EDITOR: 2,
        User.Role.ADMIN: 3,
    }

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False

        required_level = self.role_levels[self.required_role]
        return self.role_levels.get(user.role, 0) >= required_level


class IsReader(BaseRolePermission):
    required_role = User.Role.READER


class IsEditor(BaseRolePermission):
    required_role = User.Role.EDITOR


class IsAdmin(BaseRolePermission):
    required_role = User.Role.ADMIN
