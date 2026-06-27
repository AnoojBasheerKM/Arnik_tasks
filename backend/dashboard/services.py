from datetime import timedelta

from django.db.models import Count, Sum
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone

from billing.models import BillingLog
from subscriptions.models import Subscription
from users_app.models import CompanyUser


class DashboardService:
    @staticmethod
    def get_summary(company_id):
        total_users = CompanyUser.objects.filter(company_id=company_id).count()
        active_subscriptions = Subscription.objects.filter(
            status=Subscription.Status.ACTIVE,
        ).count()
        expired_subscriptions = Subscription.objects.filter(
            status=Subscription.Status.EXPIRED,
        ).count()
        revenue = BillingLog.objects.filter(
            status=BillingLog.Status.SUCCESS,
        ).aggregate(total=Sum('amount'))['total'] or 0

        plan_distribution = (
            Subscription.objects.filter(status=Subscription.Status.ACTIVE)
            .values('plan__name')
            .annotate(count=Count('id'))
            .order_by('-count')
        )

        subscription_status = (
            Subscription.objects.values('status')
            .annotate(count=Count('id'))
            .order_by('status')
        )

        six_months_ago = timezone.now() - timedelta(days=180)
        revenue_trend = (
            BillingLog.objects.filter(
                status=BillingLog.Status.SUCCESS,
                timestamp__gte=six_months_ago,
            )
            .annotate(month=TruncMonth('timestamp'))
            .values('month')
            .annotate(revenue=Sum('amount'))
            .order_by('month')
        )

        seven_days_ago = timezone.now() - timedelta(days=7)
        billing_activity = (
            BillingLog.objects.filter(timestamp__gte=seven_days_ago)
            .annotate(day=TruncDate('timestamp'))
            .values('day', 'status')
            .annotate(count=Count('id'))
            .order_by('day')
        )

        activity_by_day = {}
        for row in billing_activity:
            day_key = row['day'].isoformat()
            if day_key not in activity_by_day:
                activity_by_day[day_key] = {'date': day_key, 'success': 0, 'skipped': 0}
            if row['status'] == BillingLog.Status.SUCCESS:
                activity_by_day[day_key]['success'] = row['count']
            else:
                activity_by_day[day_key]['skipped'] = row['count']

        return {
            'total_users': total_users,
            'active_subscriptions': active_subscriptions,
            'expired_subscriptions': expired_subscriptions,
            'total_revenue': str(revenue),
            'plan_distribution': [
                {'plan_name': item['plan__name'], 'count': item['count']}
                for item in plan_distribution
            ],
            'subscription_status': [
                {'status': item['status'], 'count': item['count']}
                for item in subscription_status
            ],
            'revenue_trend': [
                {
                    'month': item['month'].strftime('%b %Y'),
                    'revenue': float(item['revenue']),
                }
                for item in revenue_trend
            ],
            'billing_activity': list(activity_by_day.values()),
        }
  
    @staticmethod
    def get_subscription_expiring_soon(company_id):
        today = timezone.now().date()
        return Subscription.objects.filter(
            user__company_id=company_id,
            start_date__lte=today,
            end_date__gte=today,
            end_date__lte=today + timedelta(days=7),
            status=Subscription.Status.ACTIVE,
        ).select_related('user', 'plan').order_by('end_date')