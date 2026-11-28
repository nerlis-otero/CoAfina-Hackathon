from django.urls import path
from .views import WidgetSubmitView, HarvesterRunView, HarvesterDashboardView

urlpatterns = [
    path('widget-submit/', WidgetSubmitView.as_view(), name='harvester-widget-submit'),
    path('run/', HarvesterRunView.as_view(), name='harvester-run'),
    path('dashboard/', HarvesterDashboardView.as_view(), name='harvester-dashboard'),
]
