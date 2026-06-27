from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from billing.models import BillingLog
from billing.services import BillingService
from core.database import register_tenant_database, tenant_db_alias
from core.thread_local import set_current_db_alias
from plans.models import Plan
from plans.services import PlanService
from subscriptions.models import Subscription
from subscriptions.services import SubscriptionService
from tenants.models import Company
from tenants.services import CompanyService
from users_app.models import CompanyUser
from users_app.services import UserService


MOCK_COMPANY = 'Acme Corp'
MOCK_OWNER_EMAIL = 'owner@acme.com'
MOCK_OWNER_PASSWORD = 'password123'


class Command(BaseCommand):
    help = 'Seed the database with a demo company, plans, users, and subscriptions.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Re-seed even if Acme Corp already has data.',
        )

    def handle(self, *args, **options):
        company = Company.objects.filter(name=MOCK_COMPANY).first()

        if company and not options['force']:
            db_alias = register_tenant_database(company.id, company.db_name)
            set_current_db_alias(db_alias)
            if Plan.objects.exists():
                self.stdout.write(self.style.WARNING(
                    f'"{MOCK_COMPANY}" already has data. '
                    'Use --force to re-seed (adds more records).'
                ))
                self._print_credentials(company)
                return

        if not company:
            self.stdout.write(f'Creating company "{MOCK_COMPANY}" and provisioning tenant DB...')
            company, owner = CompanyService.register_company(
                name=MOCK_COMPANY,
                owner_email=MOCK_OWNER_EMAIL,
                owner_password=MOCK_OWNER_PASSWORD,
            )
            self.stdout.write(self.style.SUCCESS(f'Owner created: {owner.email}'))
        else:
            db_alias = register_tenant_database(company.id, company.db_name)
            set_current_db_alias(db_alias)
            self.stdout.write(f'Using existing company "{MOCK_COMPANY}"...')

        db_alias = tenant_db_alias(company.id)
        set_current_db_alias(db_alias)

        self.stdout.write('Creating plans...')
        basic = PlanService.create_plan(name='Basic', price='9.99', billing_interval='monthly')
        pro = PlanService.create_plan(name='Pro', price='29.99', billing_interval='monthly')
        enterprise = PlanService.create_plan(name='Enterprise', price='99.99', billing_interval='monthly')

        self.stdout.write('Creating users...')
        alice = UserService.create_user(company.id, 'alice@acme.com', 'password123')
        bob = UserService.create_user(company.id, 'bob@acme.com', 'password123')
        carol = UserService.create_user(company.id, 'carol@acme.com', 'password123')

        today = date.today()

        self.stdout.write('Creating subscriptions...')
        SubscriptionService.assign_plan(
            company.id, alice.id, pro.id,
            start_date=today - timedelta(days=15),
            end_date=today + timedelta(days=15),
        )
        SubscriptionService.assign_plan(
            company.id, bob.id, basic.id,
            start_date=today - timedelta(days=30),
            end_date=today + timedelta(days=30),
        )
        SubscriptionService.assign_plan(
            company.id, carol.id, enterprise.id,
            start_date=today - timedelta(days=60),
            end_date=today - timedelta(days=1),
        )

        expired_sub = Subscription.objects.filter(user=carol).first()
        if expired_sub:
            expired_sub.status = Subscription.Status.EXPIRED
            expired_sub.save(update_fields=['status'])

        self.stdout.write('Creating sample billing logs...')
        active_subs = Subscription.objects.filter(status=Subscription.Status.ACTIVE)
        for sub in active_subs:
            BillingLog.objects.create(
                subscription=sub,
                plan=sub.plan,
                amount=sub.plan.price,
                status=BillingLog.Status.SUCCESS,
                timestamp=timezone.now() - timedelta(days=5),
            )

        self.stdout.write('Running billing cycle for today...')
        summary = BillingService.run_billing_cycle()
        self.stdout.write(f'Billing result: {summary}')

        self.stdout.write(self.style.SUCCESS('Mock data seeded successfully.'))
        self._print_credentials(company)

    def _print_credentials(self, company):
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('--- Login credentials ---'))
        self.stdout.write(f'  Company : {company.name}')
        self.stdout.write(f'  Email   : {MOCK_OWNER_EMAIL}')
        self.stdout.write(f'  Password: {MOCK_OWNER_PASSWORD}')
        self.stdout.write('')
        self.stdout.write('Other users: alice@acme.com, bob@acme.com, carol@acme.com (password123)')
