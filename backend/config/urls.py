from django.conf import settings
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('superadmin/', include('tenants.superadmin_urls')),
    path('auth/', include('auth_app.urls')),
    path('plans/', include('plans.urls')),
    path('users/', include('users_app.urls')),
    path('subscriptions/', include('subscriptions.urls')),
    path('billing/', include('billing.urls')),
    path('dashboard/', include('dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()
