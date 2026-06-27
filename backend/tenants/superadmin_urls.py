from django.urls import path

from tenants.superadmin_views import (
    CompanyDestroyView,
    CompanyListCreateView,
    SuperAdminDashboardView,
    SuperAdminLoginView,
)

urlpatterns = [
    path('login/', SuperAdminLoginView.as_view(), name='superadmin-login'),
    path('dashboard/', SuperAdminDashboardView.as_view(), name='superadmin-dashboard'),
    path('companies/', CompanyListCreateView.as_view(), name='superadmin-companies'),
    path('companies/<int:id>/', CompanyDestroyView.as_view(), name='superadmin-company-delete'),
]
