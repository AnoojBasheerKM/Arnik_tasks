from rest_framework import generics, status
from rest_framework.response import Response

from core.permissions import IsCompanyOwner
from users_app.serializers import CompanyUserCreateSerializer, CompanyUserSerializer
from users_app.services import UserService


class UserListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCompanyOwner]
    serializer_class = CompanyUserSerializer

    def get_queryset(self):
        return UserService.list_users(self.request.company_id)

    def create(self, request, *args, **kwargs):
        serializer = CompanyUserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = UserService.create_user(
                company_id=request.company_id,
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password'],
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            CompanyUserSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )
