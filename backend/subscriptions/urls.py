from django.urls import path

from subscriptions.views import SubscriptionListCreateView

urlpatterns = [
    path('', SubscriptionListCreateView.as_view(), name='subscription-list-create'),
]
