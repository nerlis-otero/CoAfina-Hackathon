import json

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from apps.events.services.sparql import (
    DEFAULT_SPARQL_QUERY,
    build_public_rdf_graph,
    execute_sparql_query,
)


def _with_cors(response):
    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response['Access-Control-Allow-Headers'] = 'Content-Type, Accept'
    response['Cache-Control'] = 'no-store'
    return response


@method_decorator(csrf_exempt, name='dispatch')
class SparqlEndpointView(View):
    """Endpoint SPARQL 1.1 (/sparql/) con consola interactiva HTML y salida W3C JSON/Turtle."""

    def options(self, request, *args, **kwargs):
        return _with_cors(HttpResponse(status=204))

    def _extract_query(self, request):
        if request.method == 'GET':
            return request.GET.get('query', '').strip()
        content_type = (request.content_type or '').lower()
        if 'application/sparql-query' in content_type:
            return request.body.decode('utf-8').strip()
        if 'application/json' in content_type:
            try:
                body = json.loads(request.body.decode('utf-8') or '{}')
                return str(body.get('query', '')).strip()
            except json.JSONDecodeError:
                return ''
        return (request.POST.get('query') or request.GET.get('query') or '').strip()

    def get(self, request, *args, **kwargs):
        query = self._extract_query(request)
        if not query:
            graph = build_public_rdf_graph(request)
            return render(
                request,
                'events/sparql.html',
                {
                    'default_query': DEFAULT_SPARQL_QUERY,
                    'triples_count': len(graph),
                },
            )
        return self._run_query(request, query)

    def post(self, request, *args, **kwargs):
        query = self._extract_query(request)
        return self._run_query(request, query)

    def _run_query(self, request, query):
        try:
            graph = build_public_rdf_graph(request)
            result = execute_sparql_query(graph, query)
        except Exception as exc:
            return _with_cors(
                JsonResponse({'error': f'Error en consulta SPARQL: {exc}'}, status=400)
            )

        if result['type'] in ('SELECT', 'ASK'):
            return _with_cors(
                HttpResponse(
                    json.dumps(result['sparql_results'], ensure_ascii=False, indent=2),
                    content_type='application/sparql-results+json; charset=utf-8',
                )
            )
        return _with_cors(
            HttpResponse(
                result['turtle'],
                content_type='text/turtle; charset=utf-8',
            )
        )
