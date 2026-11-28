"""
Lector de Archivos Estructurados Descargables (JSON-LD y CSV).
Método 2 de evaluación del Reto.
"""

import csv
import io
import json
import logging
import urllib.request

from .mapper import upsert_event_from_schema

logger = logging.getLogger(__name__)


def read_feed_events(url_or_path, content_text=None, format_type='json'):
    """
    Descarga o procesa un archivo estructurado (JSON-LD o CSV).
    Soporta eventos simples y eventos complejos (Festivales con sub-eventos).
    """
    stats = {'source': url_or_path, 'method': f'feed_{format_type}', 'found': 0, 'created': 0, 'updated': 0, 'errors': []}

    if not content_text:
        try:
            req = urllib.request.Request(url_or_path, headers={'User-Agent': 'RadarCultural-Harvester/1.0'})
            with urllib.request.urlopen(req, timeout=10) as response:
                content_text = response.read().decode('utf-8')
        except Exception as e:
            stats['errors'].append(f"Error al descargar feed {url_or_path}: {e}")
            return stats

    if format_type == 'csv' or url_or_path.endswith('.csv'):
        # Parsear CSV estructurado
        reader = csv.DictReader(io.StringIO(content_text))
        for row in reader:
            stats['found'] += 1
            schema_ev = {
                '@type': row.get('type', 'Event'),
                '@id': row.get('id'),
                'name': row.get('title'),
                'description': row.get('description', ''),
                'superEvent': row.get('super_event') or None,
                'startDate': row.get('starts_at'),
                'endDate': row.get('ends_at'),
                'location': {
                    '@type': 'Place',
                    'name': row.get('venue_name', 'Recinto Cultural'),
                    'sameAs': f"https://www.wikidata.org/wiki/{row.get('wikidata_place')}" if row.get('wikidata_place') else ''
                },
                'offers': {
                    '@type': 'Offer',
                    'price': row.get('price_mxn', '0'),
                    'priceCurrency': 'MXN'
                },
                'organizer': {
                    '@type': 'Organization',
                    'name': row.get('organizer', 'Organizador Oficial')
                }
            }
            try:
                _, created = upsert_event_from_schema(schema_ev, source_url=url_or_path, method_name='feed_csv')
                if created:
                    stats['created'] += 1
                else:
                    stats['updated'] += 1
            except Exception as e:
                stats['errors'].append(f"Error guardando fila CSV {row.get('title')}: {e}")

    else:
        # Parsear JSON / JSON-LD
        try:
            data = json.loads(content_text)
        except Exception as e:
            stats['errors'].append(f"Error decodificando JSON: {e}")
            return stats

        events = []
        if isinstance(data, dict):
            if '@graph' in data:
                events = data['@graph']
            elif 'events' in data:
                events = data['events']
            else:
                events = [data]
        elif isinstance(data, list):
            events = data

        for ev in events:
            stats['found'] += 1
            try:
                _, created = upsert_event_from_schema(ev, source_url=url_or_path, method_name='feed_json')
                if created:
                    stats['created'] += 1
                else:
                    stats['updated'] += 1
            except Exception as e:
                stats['errors'].append(f"Error guardando evento {ev.get('name')}: {e}")

    return stats
