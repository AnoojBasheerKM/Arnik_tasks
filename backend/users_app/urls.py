from django.urls import path

from users_app.views import UserListCreateView

urlpatterns = [
    path('', UserListCreateView.as_view(), name='user-list-create'),
]
