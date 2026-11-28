"""
Motor orquestador del Harvester: ejecuta la recolección integral de los 3 métodos
en los socios culturales federados.
"""

import json
from pathlib import Path
from django.conf import settings

from .html_crawler import crawl_html_events
from .feed_reader import read_feed_events
from .widget_receiver import process_widget_submission

# Ruta raíz del monorepo
BASE_DIR = Path(settings.BASE_DIR).parent


def run_full_harvest(partner_base_url="http://127.0.0.1:5000"):
    """
    Ejecuta la cosecha completa de eventos a través de las 3 vías:
    1. Vía Microdatos HTML (Teatro)
    2. Vía Archivo descargable JSON-LD / CSV (Festival)
    3. Vía Widget (Museo)
    """
    results = {
        'total_found': 0,
        'total_created': 0,
        'total_updated': 0,
        'methods': {},
        'errors': []
    }

    # 1. Cosecha Método 1: Microdatos en HTML (Teatro Principal)
    teatro_url = f"{partner_base_url}/teatro/"
    teatro_file = BASE_DIR / 'publishers' / 'teatro_puebla' / 'index.html'
    try:
        if teatro_file.exists():
            with open(teatro_file, 'r', encoding='utf-8') as f:
                res_teatro = crawl_html_events(teatro_url, html_content=f.read())
        else:
            res_teatro = crawl_html_events(teatro_url)
    except Exception as e:
        res_teatro = {'method': 'html_microdata', 'errors': [str(e)], 'found': 0, 'created': 0, 'updated': 0}
    
    results['methods']['1_html_microdata'] = res_teatro

    # 2. Cosecha Método 2: Feed descargable JSON-LD (Festival de Jazz)
    festival_url = f"{partner_base_url}/festival/events.json"
    festival_file = BASE_DIR / 'publishers' / 'festival_puebla' / 'events.json'
    try:
        if festival_file.exists():
            with open(festival_file, 'r', encoding='utf-8') as f:
                res_festival = read_feed_events(festival_url, content_text=f.read(), format_type='json')
        else:
            res_festival = read_feed_events(festival_url, format_type='json')
    except Exception as e:
        res_festival = {'method': 'feed_json', 'errors': [str(e)], 'found': 0, 'created': 0, 'updated': 0}

    results['methods']['2_downloadable_feed'] = res_festival

    # 3. Cosecha Método 3: Widget Push (Museo Universitario)
    widget_payload = {
        'partner': 'Museo Universitario Casa de los Muñecos (BUAP)',
        'source_url': f"{partner_base_url}/museo/",
        'event': {
            "@context": "https://schema.org",
            "@type": "ExhibitionEvent",
            "@id": "urn:museobuap:exposicion:arte-virreinal",
            "name": "El Arte Virreinal y Novohispano en Puebla",
            "description": "Muestra curatorial con más de 80 piezas pictóricas y escultóricas de los siglos XVII y XVIII del acervo universitario.",
            "startDate": "2026-12-01T10:00:00-06:00",
            "endDate": "2027-02-28T18:00:00-06:00",
            "location": {
                "@type": "Place",
                "name": "Museo Universitario Casa de los Muñecos BUAP",
                "sameAs": "https://www.wikidata.org/wiki/Q18635037",
                "address": "2 Norte 2, Centro Histórico de Puebla"
            },
            "offers": {
                "@type": "Offer",
                "name": "Entrada General",
                "price": "40.00",
                "priceCurrency": "MXN"
            }
        }
    }
    try:
        res_widget = process_widget_submission(widget_payload)
        res_widget_stat = {
            'method': 'widget_push',
            'found': 1,
            'created': 1 if res_widget.get('action') == 'created' else 0,
            'updated': 1 if res_widget.get('action') == 'updated' else 0,
            'event_id': res_widget.get('event_id'),
            'errors': []
        }
    except Exception as e:
        res_widget_stat = {'method': 'widget_push', 'errors': [str(e)], 'found': 0, 'created': 0, 'updated': 0}

    results['methods']['3_widget_push'] = res_widget_stat

    # Consolidar totales
    for k, v in results['methods'].items():
        results['total_found'] += v.get('found', 0)
        results['total_created'] += v.get('created', 0)
        results['total_updated'] += v.get('updated', 0)
        if v.get('errors'):
            results['errors'].extend(v['errors'])

    return results
