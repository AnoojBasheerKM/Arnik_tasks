from subscriptions.models import Subscription
from users_app.services import UserService


class SubscriptionService:
    @staticmethod
    def list_subscriptions():
        return Subscription.objects.select_related('user', 'plan').order_by('-id')

    @staticmethod
    def assign_plan(company_id, user_id, plan_id, start_date, end_date):
        user = UserService.get_user(company_id, user_id)
        if not user:
            raise ValueError('User not found in this company.')

        from plans.services import PlanService

        plan = PlanService.get_plan(plan_id)
        if not plan:
            raise ValueError('Plan not found.')

        return Subscription.objects.create(
            user=user,
            plan=plan,
            start_date=start_date,
            end_date=end_date,
            status=Subscription.Status.ACTIVE,
        )

    @staticmethod
    def get_active_subscriptions():
        return Subscription.objects.filter(
            status=Subscription.Status.ACTIVE,
        ).select_related('plan')
