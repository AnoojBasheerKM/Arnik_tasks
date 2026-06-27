from django.urls import path

from plans.views import PlanDestroyView, PlanListCreateView

urlpatterns = [
    path('', PlanListCreateView.as_view(), name='plan-list-create'),
    path('<int:id>/', PlanDestroyView.as_view(), name='plan-destroy'),
]
