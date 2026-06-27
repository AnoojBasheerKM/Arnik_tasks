from django.urls import path

from billing.views import BillingLogListView, BillingRunCycleView

urlpatterns = [
    path('run-cycle/', BillingRunCycleView.as_view(), name='billing-run-cycle'),
    path('logs/', BillingLogListView.as_view(), name='billing-logs'),
]
