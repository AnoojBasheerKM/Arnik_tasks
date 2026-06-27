from django.db import models

from plans.models import Plan
from subscriptions.models import Subscription


class BillingLog(models.Model):
    class Status(models.TextChoices):
        SUCCESS = 'success', 'Success'
        SKIPPED = 'skipped', 'Skipped'

    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.CASCADE,
        related_name='billing_logs',
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='billing_logs')
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'billing_logs'
        ordering = ['-timestamp']

    def __str__(self):
        return f'BillingLog {self.id} - {self.status}'
