from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

from core.database import ensure_tenant_database
from core.tenant_user import TenantUser
from core.thread_local import set_current_db_alias


class TenantJWTAuthentication(JWTAuthentication):
    """Authenticate JWT and attach tenant context to the request."""

    def authenticate(self, request):
        header = self.get_header(request)
        if header is None:
            return None

        raw_token = self.get_raw_token(header)
        if raw_token is None:
            return None

        validated_token = self.get_validated_token(raw_token)
        user = self.get_user(validated_token)

        company_id = validated_token.get('company_id')
        if company_id:
            db_alias = ensure_tenant_database(company_id)
            request.company_id = company_id
            request.db_alias = db_alias
            set_current_db_alias(db_alias)

        return user, validated_token

    def get_user(self, validated_token):
        user_id = validated_token.get('user_id')
        email = validated_token.get('email')
        role = validated_token.get('role')
        company_id = validated_token.get('company_id')

        if not all([user_id, email, role, company_id]):
            raise InvalidToken('Token missing required claims.')

        return TenantUser(
            user_id=user_id,
            email=email,
            role=role,
            company_id=company_id,
        )
