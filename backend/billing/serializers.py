from rest_framework import serializers

from billing.models import BillingLog


class BillingLogSerializer(serializers.ModelSerializer):
    subscription_id = serializers.IntegerField(source='subscription.id', read_only=True)
    plan_name = serializers.CharField(source='plan.name', read_only=True)

    class Meta:
        model = BillingLog
        fields = (
            'id',
            'subscription_id',
            'plan_id',
            'plan_name',
            'amount',
            'status',
            'timestamp',
        )
