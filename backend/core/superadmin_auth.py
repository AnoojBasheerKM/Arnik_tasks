from rest_framework.permissions import BasePermission
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

from core.superadmin_user import SuperAdminUser


class SuperAdminJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        if not validated_token.get('is_superadmin'):
            raise InvalidToken('Not a platform admin token.')
        username = validated_token.get('username')
        if not username:
            raise InvalidToken('Token missing username.')
        return SuperAdminUser(username)


class IsPlatformAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return user and user.is_authenticated and getattr(user, 'is_superuser', False)
