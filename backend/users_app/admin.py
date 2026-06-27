from django.contrib import admin

from users_app.models import CompanyUser


@admin.register(CompanyUser)
class CompanyUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'role', 'company_id')
