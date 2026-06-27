from rest_framework_simplejwt.tokens import AccessToken

from core.database import ensure_tenant_database
from core.thread_local import clear_current_db_alias, set_current_db_alias


class TenantMiddleware:
    """Attach company_id and db_alias to every authenticated request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.company_id = None
        request.db_alias = 'default'

        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ', 1)[1]
            try:
                validated = AccessToken(token)
                company_id = validated.get('company_id')
                if company_id:
                    request.company_id = company_id
                    request.db_alias = ensure_tenant_database(company_id)
                    set_current_db_alias(request.db_alias)
            except Exception:
                pass

        try:
            response = self.get_response(request)
        finally:
            clear_current_db_alias()

        return response
