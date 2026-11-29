import json

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from apps.catalog.models import Place
from apps.events.models import Event

from .services.engine import DEFAULT_PARTNER_URL, run_full_harvest
from .services.widget_receiver import process_widget_submission


def _cors_response(response):
    """Habilita CORS para que el Widget en el puerto 5000 pueda enviar al agregador en el 8000."""
    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response['Access-Control-Allow-Headers'] = 'Content-Type'
    return response


def _partner_url(request):
    """URL de los sitios socios a cosechar.

    Solo en desarrollo se acepta ?partner_url=. En producción el endpoint es
    público y ese parámetro permitiría que el servidor hiciera peticiones a
    cualquier dirección (SSRF), así que se usa únicamente la URL configurada.
    """
    if settings.DEBUG:
        return request.GET.get('partner_url') or DEFAULT_PARTNER_URL
    return DEFAULT_PARTNER_URL


# NOTA DE SEGURIDAD: WidgetSubmitView y HarvesterRunView están abiertos sin autenticación
# únicamente para la demostración local de la hackatón. En producción requieren API Key / OAuth2.
@method_decorator(csrf_exempt, name='dispatch')
class WidgetSubmitView(View):
    def options(self, request, *args, **kwargs):
        return _cors_response(HttpResponse(status=204))

    def post(self, request, *args, **kwargs):
        try:
            payload = json.loads(request.body.decode('utf-8'))
            result = process_widget_submission(payload)
            return _cors_response(JsonResponse(result, status=200))
        except Exception as e:
            return _cors_response(JsonResponse({'status': 'error', 'message': str(e)}, status=400))


@method_decorator(csrf_exempt, name='dispatch')
class HarvesterRunView(View):
    def options(self, request, *args, **kwargs):
        return _cors_response(HttpResponse(status=204))

    def post(self, request, *args, **kwargs):
        partner_url = _partner_url(request)
        feed_format = request.GET.get('feed_format', 'json')
        results = run_full_harvest(partner_base_url=partner_url, feed_format=feed_format)
        return _cors_response(JsonResponse(results, status=200))

    def get(self, request, *args, **kwargs):
        partner_url = _partner_url(request)
        feed_format = request.GET.get('feed_format', 'json')
        results = run_full_harvest(partner_base_url=partner_url, feed_format=feed_format)
        return _cors_response(JsonResponse(results, status=200))


class HarvesterDashboardView(View):
    method_map = {
        'html_microdata': ('m-html', 'JSON-LD / Microdatos HTML'),
        'feed_json': ('m-feed', 'Feed JSON-LD'),
        'feed_csv': ('m-feed', 'Feed CSV'),
        'widget_push': ('m-widget', 'Widget Push'),
    }

    def get(self, request, *args, **kwargs):
        events = (
            Event.objects.all()
            .select_related('place', 'super_event')
            .prefetch_related('sub_events')
            .order_by('-created_at')[:20]
        )
        rows = [self._row(event) for event in events]
        return render(
            request,
            'harvester/dashboard.html',
            {
                'events': rows,
                'event_count': Event.objects.count(),
                'place_count': Place.objects.count(),
            },
        )

    def _row(self, event):
        method_class, method_label = self.method_map.get(
            event.ingestion_method,
            ('m-type', event.ingestion_method or 'Manual'),
        )
        return {
            'slug': event.slug,
            'title': event.title,
            'schema_type': event.schema_type,
            'method_class': method_class,
            'method_label': method_label,
            'place_name': event.place.name if event.place_id else 'No asignado',
            'place_qid': event.place.wikidata_id if event.place_id else '',
            'starts_at': event.starts_at,
            'source_url': event.source_url or '',
            'source_is_http': (event.source_url or '').startswith(('http://', 'https://')),
            'work_performed_name': event.work_performed_name,
            'work_performed_wikidata_id': event.work_performed_wikidata_id,
            'performer_name': event.performer_name,
            'performer_wikidata_id': event.performer_wikidata_id,
            'parent_org_name': event.parent_org_name,
            'parent_org_wikidata_id': event.parent_org_wikidata_id,
            'super_event_title': event.super_event.title[:28] if event.super_event_id else '',
            'sub_events_count': event.sub_events.count(),
        }
