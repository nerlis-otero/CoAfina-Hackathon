"""Servicio SPARQL 1.1 sobre el grafo RDF de eventos públicos de Radar Cultural."""

import json

from rdflib import BNode, Graph, Namespace, URIRef

from apps.events.models import Event
from apps.events.services.rdf import render_event_rdf
from apps.events.services.semantic import build_event_schema

SCHEMA = Namespace('https://schema.org/')
WIKIDATA = Namespace('https://www.wikidata.org/wiki/')

DEFAULT_SPARQL_QUERY = """PREFIX schema: <https://schema.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?evento ?tipo ?inicio ?lugar ?wikidata
WHERE {
  ?uri a ?tipo ;
       schema:name ?evento ;
       schema:startDate ?inicio .
  OPTIONAL {
    ?uri schema:location ?loc .
    ?loc schema:name ?lugar .
    OPTIONAL { ?loc schema:sameAs ?wikidata . }
  }
}
ORDER BY ?inicio
LIMIT 50"""


def build_public_rdf_graph(request):
    """Construye un grafo rdflib con todos los eventos públicos publicados."""
    graph = Graph()
    graph.bind('schema', SCHEMA)
    graph.bind('wd', WIKIDATA)

    events = (
        Event.objects.filter(
            publication_status=Event.PUBLICATION_PUBLISHED,
            visibility_status=Event.VISIBILITY_PUBLIC,
        )
        .select_related('place', 'place__parent', 'organizer', 'super_event')
        .prefetch_related('categories', 'audiences', 'schedule_items', 'sub_events')
        .order_by('starts_at')
    )
    for event in events:
        schema_data = build_event_schema(event, request)
        rdf_bytes = render_event_rdf(schema_data)
        graph.parse(data=rdf_bytes, format='xml')

    return graph


def _term_to_sparql_json(term):
    if isinstance(term, URIRef):
        return {'type': 'uri', 'value': str(term)}
    if isinstance(term, BNode):
        return {'type': 'bnode', 'value': str(term)}
    return {'type': 'literal', 'value': str(term)}


import re as _re

# Palabras clave bloqueadas: abren conexiones externas o sustituyen el grafo
# SERVICE → SSRF; FROM / FROM NAMED → reemplazo de grafo remoto
_PATRON_BLOQUEADO = _re.compile(
    r'(?<![A-Z0-9_])(SERVICE|FROM(?:\s+NAMED)?)(?![A-Z0-9_])',
    _re.IGNORECASE,
)


def _validar_consulta(query_text):
    """Bloquea palabras clave que abren conexiones externas o sustituyen el grafo.

    Usa una expresión regular con word-boundary adaptada a SPARQL para detectar
    SERVICE y FROM/FROM NAMED aunque estén pegados a llaves ({SERVICE) o URIs
    (SERVICE<http://...>), sin importar mayúsculas/minúsculas.
    """
    if '\\u' in query_text.lower():
        raise ValueError(
            'No se permiten secuencias de escape Unicode (\\uXXXX) en las consultas. '
            'Escribe los términos directamente en UTF-8.'
        )

    match = _PATRON_BLOQUEADO.search(query_text)
    if match:
        palabra = match.group(0).upper()
        raise ValueError(
            f'La palabra clave «{palabra}» no está permitida en esta demo '
            f'porque abre conexiones hacia servidores externos. '
            f'Usa solo SELECT, ASK, CONSTRUCT y DESCRIBE sobre el grafo local.'
        )


def execute_sparql_query(graph, query_text):
    """Ejecuta una consulta SPARQL de solo lectura (SELECT, ASK, CONSTRUCT, DESCRIBE)."""
    cleaned = (query_text or '').strip()
    if not cleaned:
        raise ValueError('La consulta SPARQL no puede estar vacía.')

    _validar_consulta(cleaned)

    result = graph.query(cleaned)
    query_type = result.type

    if query_type == 'SELECT':
        vars_list = [str(v) for v in result.vars]
        bindings = []
        for row in result:
            binding = {}
            for idx, var_name in enumerate(vars_list):
                val = row[idx]
                if val is not None:
                    binding[var_name] = _term_to_sparql_json(val)
            bindings.append(binding)
        return {
            'type': 'SELECT',
            'sparql_results': {
                'head': {'vars': vars_list},
                'results': {'bindings': bindings},
            },
        }

    if query_type == 'ASK':
        return {
            'type': 'ASK',
            'sparql_results': {'head': {}, 'boolean': bool(result.askAnswer)},
        }

    # CONSTRUCT / DESCRIBE
    turtle_data = result.graph.serialize(format='turtle')
    return {
        'type': query_type,
        'turtle': turtle_data,
        'triples_count': len(result.graph),
    }


def serialize_sparql_response(payload):
    """Serializa el resultado de SELECT/ASK como application/sparql-results+json."""
    return json.dumps(payload['sparql_results'], ensure_ascii=False, indent=2)
