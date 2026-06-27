from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.conf import settings

from core.database import create_postgres_database


class Command(BaseCommand):
    help = 'Create the main PostgreSQL database (if missing) and run migrations.'

    def handle(self, *args, **options):
        db_name = settings.DATABASES['default']['NAME']
        self.stdout.write(f'Ensuring main database "{db_name}" exists...')
        create_postgres_database(db_name)

        self.stdout.write('Running migrations on default database...')
        call_command('migrate', database='default', verbosity=1)

        self.stdout.write(self.style.SUCCESS(
            f'Main database "{db_name}" is ready. '
            'Tenant databases are created automatically when you register a company.'
        ))
