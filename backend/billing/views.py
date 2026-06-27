from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.serializers import BillingLogSerializer
from billing.services import BillingService
from core.permissions import IsCompanyOwner


class BillingRunCycleView(APIView):
    permission_classes = [IsCompanyOwner]

    def post(self, request):
        summary = BillingService.run_billing_cycle()
        return Response(summary)


class BillingLogListView(generics.ListAPIView):
    permission_classes = [IsCompanyOwner]
    serializer_class = BillingLogSerializer

    def get_queryset(self):
        return BillingService.list_logs()
