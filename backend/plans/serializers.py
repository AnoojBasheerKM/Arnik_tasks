from decimal import Decimal

from rest_framework import serializers

from plans.models import Plan


class PlanSerializer(serializers.ModelSerializer):
    name = serializers.CharField(max_length=255, trim_whitespace=True)
    price = serializers.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        model = Plan
        fields = ('id', 'name', 'price', 'billing_interval', 'created_at')
        read_only_fields = ('id', 'created_at')

    def validate_name(self, value):
        if not value:
            raise serializers.ValidationError('Plan name is required.')
        return value

    def validate_price(self, value):
        if value <= Decimal('0'):
            raise serializers.ValidationError('Price must be greater than zero.')
        return value
