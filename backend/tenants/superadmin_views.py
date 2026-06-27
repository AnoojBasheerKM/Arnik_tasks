from django.contrib.auth import authenticate
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from core.superadmin_auth import IsPlatformAdmin, SuperAdminJWTAuthentication
from tenants.serializers import AdminCompanyCreateSerializer, CompanySerializer
from tenants.services import CompanyService
from tenants.superadmin_serializers import SuperAdminLoginSerializer

superadmin_auth = [SuperAdminJWTAuthentication]
superadmin_perms = [IsPlatformAdmin]


class SuperAdminLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SuperAdminLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password'],
        )
        if not user or not user.is_superuser:
            return Response({'detail': 'Invalid admin credentials.'}, status=status.HTTP_401_UNAUTHORIZED)

        refresh = RefreshToken()
        refresh['is_superadmin'] = True
        refresh['username'] = user.username

        return Response({
            'username': user.username,
            'tokens': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            },
        })


class SuperAdminDashboardView(APIView):
    authentication_classes = superadmin_auth
    permission_classes = superadmin_perms

    def get(self, request):
        companies = CompanyService.list_companies()
        return Response({
            'total_companies': companies.count(),
            'companies': CompanySerializer(companies, many=True).data,
        })


class CompanyListCreateView(generics.ListCreateAPIView):
    authentication_classes = superadmin_auth
    permission_classes = superadmin_perms
    serializer_class = CompanySerializer

    def get_queryset(self):
        return CompanyService.list_companies()

    def create(self, request, *args, **kwargs):
        serializer = AdminCompanyCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            company, owner = CompanyService.create_company(
                name=data['name'],
                owner_email=data.get('owner_email'),
                owner_password=data.get('owner_password'),
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        response = CompanySerializer(company).data
        if owner:
            response['owner_email'] = owner.email
        return Response(response, status=status.HTTP_201_CREATED)


class CompanyDestroyView(generics.DestroyAPIView):
    authentication_classes = superadmin_auth
    permission_classes = superadmin_perms
    serializer_class = CompanySerializer
    lookup_url_kwarg = 'id'

    def get_queryset(self):
        return CompanyService.list_companies()

    def destroy(self, request, *args, **kwargs):
        try:
            CompanyService.delete_company(kwargs['id'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)
