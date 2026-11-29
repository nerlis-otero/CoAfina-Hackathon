from django.contrib import admin
from django.contrib.sitemaps.views import index as sitemap_index
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from django.views.generic import RedirectView
from apps.events.views import agenda_view, public_event_page
from apps.events.views_sparql import SparqlEndpointView
from apps.harvester.views import HarvesterDashboardView
from radar_api.sitemaps import sitemaps

urlpatterns = [
    path('', RedirectView.as_view(url='/agenda/', permanent=False), name='home-redirect'),
    path('agenda/', agenda_view, name='agenda'),
    path('sparql/', SparqlEndpointView.as_view(), name='sparql-endpoint'),
    path('admin/', admin.site.urls),
    path('api/v1/', include('apps.api.urls')),
    path('api/v1/harvester/', include('apps.harvester.urls')),
    path('harvester/', HarvesterDashboardView.as_view(), name='harvester-ui-dashboard'),
    path('eventos/<slug:slug>/', public_event_page, name='public-event-page'),
    path('sitemap.xml', sitemap_index, {'sitemaps': sitemaps}, name='sitemap-index'),
    path(
        'sitemap-<section>.xml',
        sitemap,
        {'sitemaps': sitemaps},
        name='django.contrib.sitemaps.views.sitemap',
    ),
]
