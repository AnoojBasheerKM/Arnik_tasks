from django.utils import timezone

from billing.models import BillingLog
from subscriptions.models import Subscription
from subscriptions.services import SubscriptionService


class BillingService:
    @staticmethod
    def list_logs():
        return (
            BillingLog.objects.filter(status=BillingLog.Status.SUCCESS)
            .select_related('subscription', 'plan')
            .order_by('-timestamp')
        )

    @staticmethod
    def run_billing_cycle():
        today = timezone.now().date()
        billed = 0
        already_collected = 0
        expired = 0

        subscriptions = SubscriptionService.get_active_subscriptions()

        for subscription in subscriptions:
            if subscription.end_date < today:
                subscription.status = Subscription.Status.EXPIRED
                subscription.save(update_fields=['status'])
                expired += 1
                continue

            collected_today = BillingLog.objects.filter(
                subscription_id=subscription.id,
                status=BillingLog.Status.SUCCESS,
                timestamp__date=today,
            ).exists()

            if collected_today:
                already_collected += 1
                continue

            BillingLog.objects.create(
                subscription=subscription,
                plan=subscription.plan,
                amount=subscription.plan.price,
                status=BillingLog.Status.SUCCESS,
            )
            billed += 1

        return {
            'billed': billed,
            'already_collected': already_collected,
            'expired': expired,
        }
