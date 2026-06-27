import re

from django.db import transaction

from core.database import (
    create_postgres_database,
    migrate_tenant_database,
    register_tenant_database,
    tenant_db_alias,
)
from core.thread_local import set_current_db_alias
from tenants.models import Company
from users_app.models import CompanyUser


class CompanyService:
    @staticmethod
    def _sanitize_db_name(name):
        slug = re.sub(r'[^a-z0-9]', '_', name.lower())
        slug = re.sub(r'_+', '_', slug).strip('_')
        return f'tenant_{slug}'[:63]

    @staticmethod
    def register_company(name, owner_email, owner_password):
        db_name = CompanyService._sanitize_db_name(name)
        if Company.objects.filter(name=name).exists():
            raise ValueError('A company with this name already exists.')

        with transaction.atomic(using='default'):
            company = Company.objects.create(name=name, db_name=db_name)

        create_postgres_database(db_name)
        db_alias = register_tenant_database(company.id, db_name)
        migrate_tenant_database(db_alias)

        set_current_db_alias(db_alias)
        owner = CompanyUser.objects.create_user(
            email=owner_email,
            password=owner_password,
            role=CompanyUser.Role.OWNER,
            company_id=company.id,
        )

        return company, owner

    @staticmethod
    def get_by_name(name):
        return Company.objects.filter(name__iexact=name.strip()).first()

    @staticmethod
    def get_by_id(company_id):
        return Company.objects.filter(id=company_id).first()

    @staticmethod
    def list_companies():
        return Company.objects.using('default').order_by('-created_at')

    @staticmethod
    def create_company(name, owner_email=None, owner_password=None):
        db_name = CompanyService._sanitize_db_name(name)
        if Company.objects.filter(name__iexact=name.strip()).exists():
            raise ValueError('Company already exists.')

        with transaction.atomic(using='default'):
            company = Company.objects.create(name=name.strip(), db_name=db_name)

        create_postgres_database(db_name)
        db_alias = register_tenant_database(company.id, db_name)
        migrate_tenant_database(db_alias)

        owner = None
        if owner_email and owner_password:
            set_current_db_alias(db_alias)
            owner = CompanyUser.objects.create_user(
                email=owner_email,
                password=owner_password,
                role=CompanyUser.Role.OWNER,
                company_id=company.id,
            )

        return company, owner

    @staticmethod
    def delete_company(company_id):
        from core.database import drop_postgres_database, unregister_tenant_database

        company = Company.objects.using('default').filter(id=company_id).first()
        if not company:
            raise ValueError('Company not found.')

        db_name = company.db_name
        unregister_tenant_database(company.id)
        company.delete(using='default')
        drop_postgres_database(db_name)
        return company
