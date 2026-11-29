"""
Mapper semántico: transforma objetos Schema.org JSON-LD en modelos de Radar Cultural.
Soporta:
- schema:Event, TheaterEvent, MusicEvent, DanceEvent, ExhibitionEvent, Festival
- Vinculación semántica con Wikidata (QIDs) en Place y Organizer
- Precios y ofertas (schema:Offer)
- Identidad e idempotencia para evitar eventos duplicados
"""

import re
from datetime import datetime
from decimal import Decimal
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.accounts.models import User
from apps.catalog.models import Category, Place
from apps.events.models import Event, EventScheduleItem


def get_or_create_harvester_user():
    user, _ = User.objects.get_or_create(
        username='harvester_bot',
        defaults={
            'email': 'harvester@radarcultural.mx',
            'public_name': 'Recolector Automático de Datos Abiertos',
            'bio': 'Bot de ingesta y federación de eventos culturales para Radar Cultural.',
            'is_organizer': True,
        }
    )
    return user


def extract_wikidata_id(url_or_qid):
    if not url_or_qid:
        return ''
    match = re.search(r'(Q\d+)', str(url_or_qid))
    return match.group(1) if match else ''


def get_or_create_place_from_schema(location_data):
    if not location_data:
        return None
    if isinstance(location_data, str):
        name = location_data
        same_as = ''
        address = ''
        lat, lon = None, None
    elif isinstance(location_data, dict):
        name = location_data.get('name', 'Recinto Cultural')
        same_as = location_data.get('sameAs', '')
        addr = location_data.get('address')
        if isinstance(addr, dict):
            address = addr.get('streetAddress', '') or addr.get('addressLocality', '')
        else:
            address = str(addr or '')
        geo = location_data.get('geo', {})
        lat = geo.get('latitude') if isinstance(geo, dict) else None
        lon = geo.get('longitude') if isinstance(geo, dict) else None
    else:
        return None

    wikidata_id = extract_wikidata_id(same_as)
    
    # Buscar por wikidata_id o por nombre en Puebla
    place = None
    if wikidata_id:
        place = Place.objects.filter(wikidata_id=wikidata_id).first()
    if not place:
        place = Place.objects.filter(name__iexact=name).first()

    if not place:
        place = Place(
            name=name,
            address=address[:500] if address else 'Centro Histórico',
            locality='Puebla',
            region='Puebla',
            country_code='MX',
            wikidata_id=wikidata_id,
            same_as=same_as,
        )
        if lat and lon:
            try:
                place.latitude = Decimal(str(lat))
                place.longitude = Decimal(str(lon))
            except Exception:
                pass
        place.save()
    else:
        # Actualizar datos de autoridad si no estaban
        dirty = False
        if wikidata_id and not place.wikidata_id:
            place.wikidata_id = wikidata_id
            dirty = True
        if same_as and not place.same_as:
            place.same_as = same_as
            dirty = True
        if dirty:
            place.save()

    return place


def get_or_create_category_from_schema_type(schema_type):
    mapping = {
        'TheaterEvent': ('Teatro', 'Artes escénicas y obras dramáticas'),
        'MusicEvent': ('Música', 'Conciertos, recitales y música en vivo'),
        'DanceEvent': ('Danza', 'Danza clásica, folklórica y contemporánea'),
        'ExhibitionEvent': ('Exposiciones', 'Artes visuales, museos y patrimonio'),
        'Festival': ('Festivales', 'Festivales multidisciplinarios y complejos'),
        'EducationEvent': ('Talleres y Cursos', 'Formación artística y académica'),
        'Event': ('Cultura General', 'Eventos culturales y artísticos'),
    }
    st = schema_type.replace('schema:', '').strip()
    name, desc = mapping.get(st, ('Cultura General', 'Eventos culturales'))
    
    cat, _ = Category.objects.get_or_create(
        name=name,
        defaults={'description': desc, 'schema_type': f'https://schema.org/{st}'}
    )
    return cat


def upsert_event_from_schema(event_data, source_url, method_name='desconocido', parent_event=None):
    """
    Inserta o actualiza un evento Schema.org en la base de datos de Radar Cultural.
    Retorna (event_obj, created_boolean).
    """
    user = get_or_create_harvester_user()
    
    title = event_data.get('name') or event_data.get('title')
    if not title:
        raise ValueError("El evento carece de título/name")

    description = event_data.get('description', '')
    summary = description[:490] if description else title[:490]
    
    starts_at_str = event_data.get('startDate') or event_data.get('starts_at')
    starts_at = parse_datetime(starts_at_str) if starts_at_str else None
    if not starts_at:
        starts_at = timezone.now() + timezone.timedelta(days=7)

    ends_at_str = event_data.get('endDate') or event_data.get('ends_at')
    ends_at = parse_datetime(ends_at_str) if ends_at_str else None

    # Recinto / Lugar
    place = get_or_create_place_from_schema(event_data.get('location'))

    # Oferta / Admisión
    offers = event_data.get('offers', {})
    admission_type = Event.ADMISSION_FREE
    admission_options = []
    
    if isinstance(offers, dict) and offers:
        price = str(offers.get('price', '0'))
        if price and price != '0' and price != '0.00':
            admission_type = Event.ADMISSION_PAID
            admission_options = [{
                'name': offers.get('name', 'Entrada general'),
                'price': price,
                'price_currency': offers.get('priceCurrency', 'MXN')
            }]
    elif isinstance(offers, list) and offers:
        admission_type = Event.ADMISSION_PAID
        admission_options = [{
            'name': o.get('name', 'Boleto'),
            'price': str(o.get('price', '0')),
            'price_currency': o.get('priceCurrency', 'MXN')
        } for o in offers]

    # Organizador externo (hereda el del super_event si el subevento no declara uno propio)
    organizer_data = event_data.get('organizer', {})
    if isinstance(organizer_data, dict) and organizer_data.get('name'):
        organizer_name = organizer_data['name']
    elif isinstance(organizer_data, str) and organizer_data.strip():
        organizer_name = organizer_data.strip()
    elif parent_event and parent_event.external_organizer_name:
        organizer_name = parent_event.external_organizer_name
    else:
        organizer_name = 'Organizador Cultural'

    # Imagen
    image_url = event_data.get('image', '')
    if isinstance(image_url, list) and image_url:
        image_url = image_url[0]

    # Tipo ontológico Schema.org y enlaces Wikidata (Artista y Obra)
    schema_type = str(event_data.get('@type', 'Event')).replace('schema:', '').strip()

    performer_data = event_data.get('performer', {})
    if isinstance(performer_data, list) and performer_data:
        performer_data = performer_data[0]
    performer_name = performer_data.get('name', '') if isinstance(performer_data, dict) else str(performer_data or '')
    performer_wikidata = extract_wikidata_id(performer_data.get('sameAs', '')) if isinstance(performer_data, dict) else ''

    # Organización matriz (ej. BUAP Q495032 en performer.parentOrganization o en organizer.sameAs)
    parent_org_name = ''
    parent_org_wikidata = ''
    if isinstance(performer_data, dict) and isinstance(performer_data.get('parentOrganization'), dict):
        po = performer_data['parentOrganization']
        parent_org_name = po.get('name', '')
        parent_org_wikidata = extract_wikidata_id(po.get('sameAs', ''))
    elif isinstance(organizer_data, dict) and organizer_data.get('sameAs'):
        parent_org_name = organizer_data.get('name', '')
        parent_org_wikidata = extract_wikidata_id(organizer_data.get('sameAs', ''))

    work_data = event_data.get('workPerformed', {})
    if isinstance(work_data, list) and work_data:
        work_data = work_data[0]
    work_name = work_data.get('name', '') if isinstance(work_data, dict) else str(work_data or '')
    work_wikidata = extract_wikidata_id(work_data.get('sameAs', '')) if isinstance(work_data, dict) else ''

    # Resolver superEvent si viene como ID string (ej. desde CSV)
    if not parent_event and isinstance(event_data.get('superEvent'), str) and event_data.get('superEvent'):
        parent_event = Event.objects.filter(external_id=event_data['superEvent']).first()

    # Identificador único de origen para idempotencia
    origin_id = event_data.get('@id') or event_data.get('id') or f"{source_url}#{title}"
    clean_source_url = source_url if str(source_url).startswith('http') else f"http://127.0.0.1:5000/"

    # Buscar si ya existe por external_id, antiguo source_url o por título y lugar
    event = Event.objects.filter(external_id=origin_id).first()
    if not event:
        event = Event.objects.filter(source_url=origin_id).first()
    if not event:
        event = Event.objects.filter(title=title, place=place, starts_at=starts_at).first()

    created = False
    if not event:
        created = True
        event = Event(
            title=title,
            summary=summary,
            description=description,
            time_zone='America/Mexico_City',
            starts_at=starts_at,
            ends_at=ends_at,
            place=place,
            online_url=event_data.get('online_url', ''),
            source_url=clean_source_url,
            external_id=origin_id,
            ingestion_method=method_name,
            external_organizer_name=organizer_name,
            admission_type=admission_type,
            admission_options=admission_options,
            image_url=image_url if isinstance(image_url, str) else '',
            image_license=Event.IMAGE_CC0,
            description_license=Event.DESCRIPTION_CC0,
            publication_status=Event.PUBLICATION_PUBLISHED,
            visibility_status=Event.VISIBILITY_PUBLIC,
            created_by=user,
            published_by=user,
            published_at=timezone.now(),
            super_event=parent_event,
            schema_type=schema_type,
            performer_name=performer_name,
            performer_wikidata_id=performer_wikidata,
            parent_org_name=parent_org_name,
            parent_org_wikidata_id=parent_org_wikidata,
            work_performed_name=work_name,
            work_performed_wikidata_id=work_wikidata,
        )
        event.save()
    else:
        # Actualización idempotente (nunca sobrescribir campos ricos con vacíos si vienen de CSV)
        event.title = title
        if description:
            event.description = description
            event.summary = summary
        elif not event.description:
            event.summary = summary
        event.starts_at = starts_at
        if ends_at:
            event.ends_at = ends_at
        if place:
            event.place = place
        event.source_url = clean_source_url
        event.external_id = origin_id
        event.ingestion_method = method_name
        if organizer_name:
            event.external_organizer_name = organizer_name
        event.admission_type = admission_type
        event.admission_options = admission_options
        event.schema_type = schema_type
        if parent_event:
            event.super_event = parent_event
        if performer_name:
            event.performer_name = performer_name
        if performer_wikidata:
            event.performer_wikidata_id = performer_wikidata
        if parent_org_name:
            event.parent_org_name = parent_org_name
        if parent_org_wikidata:
            event.parent_org_wikidata_id = parent_org_wikidata
        if work_name:
            event.work_performed_name = work_name
        if work_wikidata:
            event.work_performed_wikidata_id = work_wikidata
        if image_url and isinstance(image_url, str):
            event.image_url = image_url
        event.save()

    # Asignar categoría según el @type de schema.org
    cat = get_or_create_category_from_schema_type(schema_type)
    event.categories.add(cat)

    # Manejar sub-eventos si es un evento complejo (ej. Festival)
    sub_events = event_data.get('subEvent') or event_data.get('subEvents') or []
    if isinstance(sub_events, list):
        for idx, sub in enumerate(sub_events):
            sub_title = sub.get('name') or sub.get('title')
            sub_start = parse_datetime(sub.get('startDate', '')) or starts_at
            sub_end = parse_datetime(sub.get('endDate', '')) or ends_at
            
            # Registrar como sub-item de horario en el evento principal
            EventScheduleItem.objects.update_or_create(
                event=event,
                title=sub_title,
                defaults={
                    'starts_at': sub_start,
                    'ends_at': sub_end,
                    'position': idx + 1,
                }
            )
            # Y también recursivamente como evento independiente enlazado
            upsert_event_from_schema(
                sub,
                source_url=clean_source_url,
                method_name=method_name,
                parent_event=event
            )

    return event, created
