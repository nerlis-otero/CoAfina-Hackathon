"""
Receptor de Envíos Directos desde Widgets Embebidos.
Método 3 de evaluación del Reto.
"""

import logging
from .mapper import upsert_event_from_schema

logger = logging.getLogger(__name__)


def process_widget_submission(payload):
    """
    Procesa un paquete de evento enviado en tiempo real por el Widget JS de Radar.
    Retorna un diccionario de resultado con el ID y estado.
    """
    if not isinstance(payload, dict):
        raise ValueError("El payload debe ser un objeto JSON")

    partner = payload.get('partner', 'Socio con Widget')
    source_url = payload.get('source_url', 'http://partner.local/widget')
    event_data = payload.get('event')

    if not event_data or not isinstance(event_data, dict):
        raise ValueError("El objeto 'event' es obligatorio en el payload")

    if not event_data.get('organizer'):
        event_data['organizer'] = {'@type': 'Organization', 'name': partner}

    event_obj, created = upsert_event_from_schema(
        event_data,
        source_url=source_url,
        method_name='widget_push'
    )

    return {
        'status': 'success',
        'event_id': str(event_obj.id),
        'title': event_obj.title,
        'action': 'created' if created else 'updated',
        'partner': partner,
        'schema_url': f"/api/v1/events/{event_obj.slug}/schema/",
    }
