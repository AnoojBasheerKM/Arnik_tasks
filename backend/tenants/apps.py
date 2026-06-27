from django.apps import AppConfig


class TenantsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tenants'

    def ready(self):
        import sys

        if len(sys.argv) > 1 and sys.argv[1] in {
            'migrate', 'makemigrations', 'createsuperuser', 'setup_db',
            'seed_mock_data', 'check', 'shell', 'test',
        }:
            return

        from core.database import load_tenant_databases
        load_tenant_databases()
