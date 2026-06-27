import logging

from django.conf import settings

logger = logging.getLogger(__name__)


def tenant_db_alias(company_id):
    return f'tenant_{company_id}'


def build_tenant_db_config(db_name):
    base = settings.DATABASES['default'].copy()
    base['NAME'] = db_name
    return base


def register_tenant_database(company_id, db_name):
    from django.db import connections

    alias = tenant_db_alias(company_id)
    config = build_tenant_db_config(db_name)
    settings.DATABASES[alias] = config
    connections.databases[alias] = config
    return alias


def ensure_tenant_database(company_id):
    """Register tenant DB connection if not already loaded (e.g. after server restart)."""
    from django.db import connections

    alias = tenant_db_alias(company_id)
    if alias in connections.databases:
        return alias

    from tenants.models import Company

    company = Company.objects.using('default').get(id=company_id)
    return register_tenant_database(company.id, company.db_name)


def load_tenant_databases():
    """Populate settings.DATABASES from all registered companies at startup."""
    try:
        from django.db import connections
        from tenants.models import Company

        if 'default' not in connections.databases:
            return

        for company in Company.objects.using('default').all():
            register_tenant_database(company.id, company.db_name)
    except Exception as exc:
        logger.debug('Skipping tenant DB load: %s', exc)


def create_postgres_database(db_name):
    import psycopg2
    from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

    default = settings.DATABASES['default']
    conn = psycopg2.connect(
        dbname='postgres',
        user=default['USER'],
        password=default['PASSWORD'],
        host=default['HOST'],
        port=default['PORT'],
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    try:
        with conn.cursor() as cursor:
            cursor.execute('SELECT 1 FROM pg_database WHERE datname = %s', (db_name,))
            if cursor.fetchone() is None:
                cursor.execute(f'CREATE DATABASE "{db_name}"')
    finally:
        conn.close()


def migrate_tenant_database(db_alias):
    from django.core.management import call_command

    call_command('migrate', database=db_alias, run_syncdb=True, verbosity=0)


def unregister_tenant_database(company_id):
    from django.db import connections

    alias = tenant_db_alias(company_id)
    if alias in connections:
        connections[alias].close()
    settings.DATABASES.pop(alias, None)
    connections.databases.pop(alias, None)


def drop_postgres_database(db_name):
    import psycopg2
    from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

    default = settings.DATABASES['default']
    conn = psycopg2.connect(
        dbname='postgres',
        user=default['USER'],
        password=default['PASSWORD'],
        host=default['HOST'],
        port=default['PORT'],
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                'SELECT pg_terminate_backend(pid) FROM pg_stat_activity '
                'WHERE datname = %s AND pid <> pg_backend_pid()',
                (db_name,),
            )
            cursor.execute(f'DROP DATABASE IF EXISTS "{db_name}"')
    finally:
        conn.close()
