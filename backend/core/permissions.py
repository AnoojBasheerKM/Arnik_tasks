from rest_framework.permissions import BasePermission


class IsCompanyOwner(BasePermission):
    message = 'Only company owners can perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and getattr(request.user, 'role', None) == 'owner'
        )


class IsCompanyUser(BasePermission):
    message = 'You must belong to a company to perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and getattr(request.user, 'company_id', None) is not None
        )
