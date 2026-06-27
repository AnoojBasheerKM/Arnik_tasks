from django.urls import path

from dashboard.views import DashboardView, SubscriptionExpiringView

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('expiring-soon/', SubscriptionExpiringView.as_view(), name='subscription-expiring-soon'),
]
