from django.contrib import admin

from billing.models import BillingLog


@admin.register(BillingLog)
class BillingLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'subscription', 'plan', 'amount', 'status', 'timestamp')
