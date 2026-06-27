from plans.models import Plan
from subscriptions.models import Subscription


class PlanService:
    @staticmethod
    def list_plans():
        return Plan.objects.all().order_by('-created_at')

    @staticmethod
    def create_plan(name, price, billing_interval):
        return Plan.objects.create(
            name=name,
            price=price,
            billing_interval=billing_interval,
        )

    @staticmethod
    def get_plan(plan_id):
        return Plan.objects.filter(id=plan_id).first()

    @staticmethod
    def delete_plan(plan_id):
        plan = PlanService.get_plan(plan_id)
        if not plan:
            raise ValueError('Plan not found.')
        if Subscription.objects.filter(
            plan_id=plan_id,
            status=Subscription.Status.ACTIVE,
        ).exists():
            raise ValueError('Cannot delete a plan with active subscriptions.')
        plan.delete()
        return plan
