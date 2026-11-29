"""
Motor orquestador del Harvester: ejecuta la recolección real vía HTTP
sobre los sitios socios culturales federados.
"""

import os

from apps.events.models import Event
from .html_crawler import crawl_html_events
from .feed_reader import read_feed_events

# En Docker el nombre de red es "publishers"; en local sigue siendo 127.0.0.1:5000.
DEFAULT_PARTNER_URL = os.environ.get("PARTNER_BASE_URL", "http://127.0.0.1:5000")


def run_full_harvest(partner_base_url=DEFAULT_PARTNER_URL, feed_format="json"):
    """
    Ejecuta la cosecha real por HTTP de las fuentes PULL:
    1. Vía Microdatos HTML (http://.../teatro/)
    2. Vía Archivo descargable JSON-LD o CSV (http://.../festival/events.json o .csv)
    Y reporta los eventos recibidos por PUSH vía Widget (http://.../museo/).
    """
    results = {
        'total_found': 0,
        'total_created': 0,
        'total_updated': 0,
        'methods': {},
        'errors': []
    }

    # 1. Cosecha Método 1: Microdatos en HTML vía HTTP real (Teatro Principal)
    teatro_url = f"{partner_base_url.rstrip('/')}/teatro/"
    res_teatro = crawl_html_events(teatro_url)
    results['methods']['1_html_microdata'] = res_teatro

    # 2. Cosecha Método 2: Feed descargable vía HTTP real (JSON-LD o CSV)
    if feed_format == 'csv':
        festival_url = f"{partner_base_url.rstrip('/')}/festival/events.csv"
        res_festival = read_feed_events(festival_url, format_type='csv')
    else:
        festival_url = f"{partner_base_url.rstrip('/')}/festival/events.json"
        res_festival = read_feed_events(festival_url, format_type='json')
    results['methods']['2_downloadable_feed'] = res_festival

    # 3. Método 3: Widget Push (los eventos llegan en tiempo real desde /museo/)
    widget_count = Event.objects.filter(ingestion_method='widget_push').count()
    results['methods']['3_widget_push'] = {
        'method': 'widget_push',
        'mode': 'PUSH (Webhook en tiempo real)',
        'received_in_db': widget_count,
        'found': 0,
        'created': 0,
        'updated': 0,
        'errors': [] if widget_count > 0 else [
            f"Aún no se han recibido eventos vía Widget. Abre {partner_base_url}/museo/ y pulsa 'Publicar / Enviar a Radar Cultural'."
        ]
    }

    # Consolidar totales de cosecha PULL
    for key in ('1_html_microdata', '2_downloadable_feed'):
        v = results['methods'][key]
        results['total_found'] += v.get('found', 0)
        results['total_created'] += v.get('created', 0)
        results['total_updated'] += v.get('updated', 0)
        if v.get('errors'):
            results['errors'].extend(v['errors'])

    return results
