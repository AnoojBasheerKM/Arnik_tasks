from django.contrib import admin, messages

from tenants.models import Company
from tenants.services import CompanyService


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'db_name', 'created_at')
    search_fields = ('name', 'db_name')
    readonly_fields = ('db_name', 'created_at')

    def save_model(self, request, obj, form, change):
        if change:
            super().save_model(request, obj, form, change)
            return
        try:
            company, _ = CompanyService.create_company(name=obj.name)
            obj.pk = company.pk
            obj.db_name = company.db_name
            obj.created_at = company.created_at
            messages.success(request, f'Tenant DB created: {company.db_name}')
        except ValueError as exc:
            messages.error(request, str(exc))

    def delete_model(self, request, obj):
        CompanyService.delete_company(obj.id)
        messages.success(request, f'Deleted {obj.name} and its database')

    def delete_queryset(self, request, queryset):
        for company in queryset:
            CompanyService.delete_company(company.id)
