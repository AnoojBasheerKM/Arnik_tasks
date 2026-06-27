from django.db import models


class Plan(models.Model):
    class BillingInterval(models.TextChoices):
        MONTHLY = 'monthly', 'Monthly'

    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_interval = models.CharField(
        max_length=20,
        choices=BillingInterval.choices,
        default=BillingInterval.MONTHLY,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'plans'

    def __str__(self):
        return self.name
