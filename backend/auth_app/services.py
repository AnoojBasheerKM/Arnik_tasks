from django.contrib.auth.hashers import check_password
from rest_framework_simplejwt.tokens import RefreshToken

from core.database import ensure_tenant_database
from core.thread_local import set_current_db_alias
from tenants.services import CompanyService
from users_app.models import CompanyUser


class AuthService:
    @staticmethod
    def _build_tokens(user, company_id):
        refresh = RefreshToken()
        refresh['user_id'] = user.id
        refresh['email'] = user.email
        refresh['role'] = user.role
        refresh['company_id'] = company_id
        return {
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }

    @staticmethod
    def register(company_name, email, password):
        company, owner = CompanyService.register_company(
            name=company_name,
            owner_email=email,
            owner_password=password,
        )
        tokens = AuthService._build_tokens(owner, company.id)
        return {
            'company_id': company.id,
            'company_name': company.name,
            'user_id': owner.id,
            'email': owner.email,
            'role': owner.role,
            'tokens': tokens,
        }

    @staticmethod
    def login(company_name, email, password):
        company = CompanyService.get_by_name(company_name)
        if not company:
            raise ValueError('Company not found.')

        db_alias = ensure_tenant_database(company.id)
        set_current_db_alias(db_alias)

        try:
            user = CompanyUser.objects.get(email=email, company_id=company.id)
        except CompanyUser.DoesNotExist:
            raise ValueError('Invalid credentials.')

        if not check_password(password, user.password):
            raise ValueError('Invalid credentials.')

        tokens = AuthService._build_tokens(user, company.id)
        return {
            'company_id': company.id,
            'company_name': company.name,
            'user_id': user.id,
            'email': user.email,
            'role': user.role,
            'tokens': tokens,
        }
