from django.utils import timezone
from rest_framework import serializers

from plans.services import PlanService
from subscriptions.models import Subscription
from users_app.services import UserService


class SubscriptionSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    plan_name = serializers.CharField(source='plan.name', read_only=True)

    class Meta:
        model = Subscription
        fields = (
            'id',
            'user_id',
            'user_email',
            'plan_id',
            'plan_name',
            'status',
            'start_date',
            'end_date',
        )
        read_only_fields = ('id', 'status')


class SubscriptionCreateSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(min_value=1)
    plan_id = serializers.IntegerField(min_value=1)
    start_date = serializers.DateField()
    end_date = serializers.DateField()

    def validate_user_id(self, value):
        company_id = self.context.get('company_id')
        if company_id and not UserService.get_user(company_id, value):
            raise serializers.ValidationError('User not found in this company.')
        return value

    def validate_plan_id(self, value):
        if not PlanService.get_plan(value):
            raise serializers.ValidationError('Plan not found.')
        return value

    def validate(self, attrs):
        errors = {}

        if attrs['end_date'] <= attrs['start_date']:
            errors['end_date'] = 'End date must be after start date.'

        today = timezone.now().date()
        if attrs['end_date'] < today:
            errors['end_date'] = 'End date cannot be in the past.'

        if Subscription.objects.filter(
            user_id=attrs['user_id'],
            status=Subscription.Status.ACTIVE,
        ).exists():
            errors['user_id'] = 'User already has an active subscription.'

        if errors:
            raise serializers.ValidationError(errors)

        return attrs
