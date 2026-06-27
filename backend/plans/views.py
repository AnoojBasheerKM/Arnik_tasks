from rest_framework import generics, status
from rest_framework.response import Response

from core.permissions import IsCompanyOwner
from plans.serializers import PlanSerializer
from plans.services import PlanService


class PlanListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCompanyOwner]
    serializer_class = PlanSerializer

    def get_queryset(self):
        return PlanService.list_plans()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = PlanService.create_plan(**serializer.validated_data)
        return Response(PlanSerializer(plan).data, status=status.HTTP_201_CREATED)


class PlanDestroyView(generics.RetrieveDestroyAPIView):
    permission_classes = [IsCompanyOwner]
    serializer_class = PlanSerializer
    lookup_url_kwarg = 'id'

    def get_queryset(self):
        return PlanService.list_plans()

    def destroy(self, request, *args, **kwargs):
        plan_id = kwargs.get('id')
        try:
            PlanService.delete_plan(plan_id)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)
