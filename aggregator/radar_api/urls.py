from django.contrib import admin
from django.contrib.sitemaps.views import index as sitemap_index
from django.contrib.sitemaps.views import sitemap
from django.http import HttpResponse
from django.urls import include, path
from django.views.generic import RedirectView

from apps.events.views import agenda_view, public_event_page
from apps.events.views_sparql import SparqlEndpointView
from apps.harvester.views import HarvesterDashboardView
from radar_api.sitemaps import sitemaps

FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
    '<rect width="32" height="32" rx="8" fill="#07090f"/>'
    '<g fill="none" stroke="#5fe0c8" stroke-width="1.6">'
    '<circle cx="16" cy="16" r="11" opacity=".4"/>'
    '<circle cx="16" cy="16" r="6.5" opacity=".7"/>'
    '<path d="M16 16V5"/><path d="M16 16l7.8 5" opacity=".6"/>'
    '</g>'
    '<circle cx="16" cy="16" r="2.4" fill="#5fe0c8"/>'
    '</svg>'
)


def favicon(request):
    return HttpResponse(FAVICON_SVG, content_type='image/svg+xml')


urlpatterns = [
    path('', RedirectView.as_view(url='/agenda/', permanent=False), name='home-redirect'),
    path('favicon.svg', favicon, name='favicon'),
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
