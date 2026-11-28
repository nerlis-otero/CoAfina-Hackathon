"""
Extractor de Microdatos / JSON-LD Schema.org desde páginas HTML.
Método 1 de evaluación del Reto.
"""

import json
import logging
import urllib.request
from bs4 import BeautifulSoup

from .mapper import upsert_event_from_schema

logger = logging.getLogger(__name__)


def crawl_html_events(url_or_path, html_content=None):
    """
    Descarga una página web (o usa contenido HTML provisto),
    extrae todos los bloques <script type="application/ld+json">
    y los inserta en Radar Cultural.
    """
    stats = {'source': url_or_path, 'method': 'html_microdata', 'found': 0, 'created': 0, 'updated': 0, 'errors': []}

    if not html_content:
        try:
            req = urllib.request.Request(url_or_path, headers={'User-Agent': 'RadarCultural-Harvester/1.0'})
            with urllib.request.urlopen(req, timeout=10) as response:
                html_content = response.read().decode('utf-8')
        except Exception as e:
            stats['errors'].append(f"Error al descargar {url_or_path}: {e}")
            return stats

    soup = BeautifulSoup(html_content, 'html.parser')
    scripts = soup.find_all('script', type='application/ld+json')

    for script in scripts:
        raw_text = script.string
        if not raw_text:
            continue
        try:
            data = json.loads(raw_text.strip())
        except Exception as e:
            stats['errors'].append(f"Error parseando JSON-LD: {e}")
            continue

        items = data if isinstance(data, list) else [data]
        for item in items:
            # Si contiene un @graph
            if '@graph' in item:
                events = item['@graph']
            else:
                events = [item]

            for ev in events:
                schema_type = ev.get('@type', '')
                if 'Event' in schema_type or schema_type in ('Festival', 'Exhibition'):
                    stats['found'] += 1
                    try:
                        _, created = upsert_event_from_schema(ev, source_url=url_or_path, method_name='html_microdata')
                        if created:
                            stats['created'] += 1
                        else:
                            stats['updated'] += 1
                    except Exception as e:
                        stats['errors'].append(f"Error guardando evento {ev.get('name')}: {e}")

    return stats
