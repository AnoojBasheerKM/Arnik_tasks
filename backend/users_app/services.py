from users_app.models import CompanyUser


class UserService:
    @staticmethod
    def list_users(company_id):
        return CompanyUser.objects.filter(company_id=company_id).order_by('id')

    @staticmethod
    def create_user(company_id, email, password, role=CompanyUser.Role.USER):
        if CompanyUser.objects.filter(email=email, company_id=company_id).exists():
            raise ValueError('A user with this email already exists in this company.')
        return CompanyUser.objects.create_user(
            email=email,
            password=password,
            role=role,
            company_id=company_id,
        )

    @staticmethod
    def get_user(company_id, user_id):
        return CompanyUser.objects.filter(id=user_id, company_id=company_id).first()
