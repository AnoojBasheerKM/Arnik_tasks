from rest_framework import generics, status
from rest_framework.response import Response

from core.permissions import IsCompanyOwner
from subscriptions.serializers import SubscriptionCreateSerializer, SubscriptionSerializer
from subscriptions.services import SubscriptionService


class SubscriptionListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCompanyOwner]
    serializer_class = SubscriptionSerializer

    def get_queryset(self):
        return SubscriptionService.list_subscriptions()

    def create(self, request, *args, **kwargs):
        serializer = SubscriptionCreateSerializer(
            data=request.data,
            context={'company_id': request.company_id},
        )
        serializer.is_valid(raise_exception=True)
        subscription = SubscriptionService.assign_plan(
            company_id=request.company_id,
            **serializer.validated_data,
        )
        return Response(
            SubscriptionSerializer(subscription).data,
            status=status.HTTP_201_CREATED,
        )
