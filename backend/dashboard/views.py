from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsCompanyOwner
from dashboard.services import DashboardService
from subscriptions.serializers import SubscriptionSerializer


class DashboardView(APIView):
    permission_classes = [IsCompanyOwner]

    def get(self, request):
        summary = DashboardService.get_summary(request.company_id)
        return Response(summary)

class SubscriptionExpiringView(APIView):

    permission_classes  = [IsCompanyOwner]

    def get(self, request):
        queryset = DashboardService.get_subscription_expiring_soon(request.company_id)
        serializer = SubscriptionSerializer(queryset, many=True)
        return Response(serializer.data)