import json
from datetime import timedelta

from django.test import TestCase, override_settings
from django.utils import timezone

from apps.accounts.models import User
from apps.catalog.models import Place
from apps.events.models import Event


@override_settings(
    ALLOWED_HOSTS=['testserver', 'localhost', '127.0.0.1'],
    STORAGES={
        'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
        'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
    },
)
class SparqlEndpointTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            username='sparql-editor',
            email='sparql@example.test',
            password='not-a-production-password',
        )
        place = Place.objects.create(
            name='Teatro Principal de Puebla',
            locality='Puebla',
            country_code='MX',
            wikidata_id='Q18286474',
        )
        self.event = Event.objects.create(
            title='Hamlet SPARQL Test',
            summary='Resumen de prueba',
            description='Descripción de prueba',
            starts_at=timezone.now() + timedelta(days=3),
            time_zone='America/Mexico_City',
            place=place,
            schema_type='TheaterEvent',
            external_organizer_name='BUAP',
            source_url='http://127.0.0.1:5000/teatro/',
            created_by=user,
            publication_status=Event.PUBLICATION_PUBLISHED,
            visibility_status=Event.VISIBILITY_PUBLIC,
        )

    def test_sparql_html_console_renders(self):
        response = self.client.get('/sparql/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/html', response['Content-Type'])
        self.assertContains(response, 'Endpoint SPARQL de Radar Cultural')

    def test_sparql_select_returns_event_and_wikidata(self):
        query = """
        PREFIX schema: <https://schema.org/>
        SELECT ?nombre ?wikidata WHERE {
          ?e schema:name ?nombre ;
             schema:location ?loc .
          ?loc schema:sameAs ?wikidata .
        }
        """
        response = self.client.post(
            '/sparql/',
            data=query,
            content_type='application/sparql-query',
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('application/sparql-results+json', response['Content-Type'])
        data = json.loads(response.content.decode('utf-8'))
        bindings = data['results']['bindings']
        self.assertEqual(len(bindings), 1)
        self.assertEqual(bindings[0]['nombre']['value'], 'Hamlet SPARQL Test')
        self.assertEqual(
            bindings[0]['wikidata']['value'],
            'https://www.wikidata.org/wiki/Q18286474',
        )

    def test_sparql_ask_and_construct_and_error(self):
        ask_res = self.client.get(
            '/sparql/',
            {'query': 'PREFIX schema: <https://schema.org/> ASK { ?e schema:name "Hamlet SPARQL Test" . }'},
        )
        self.assertEqual(ask_res.status_code, 200)
        self.assertTrue(json.loads(ask_res.content.decode('utf-8'))['boolean'])

        construct_res = self.client.post(
            '/sparql/',
            data='PREFIX schema: <https://schema.org/> CONSTRUCT { ?e schema:name ?n } WHERE { ?e schema:name ?n }',
            content_type='application/sparql-query',
        )
        self.assertEqual(construct_res.status_code, 200)
        self.assertIn('text/turtle', construct_res['Content-Type'])
        self.assertIn('Hamlet SPARQL Test', construct_res.content.decode('utf-8'))

        bad_res = self.client.post(
            '/sparql/',
            data='NOT VALID SPARQL',
            content_type='application/sparql-query',
        )
        self.assertEqual(bad_res.status_code, 400)

    def test_sparql_bloquea_service_y_from(self):
        """SERVICE y FROM deben rechazarse aunque estén pegados a llaves o URIs."""
        casos_bloqueados = [
            # SERVICE con espacio
            'SELECT * WHERE { SERVICE <http://evil.example/> { ?s ?p ?o } }',
            # SERVICE pegado a llave (sin espacio antes)
            'SELECT * WHERE {SERVICE <http://evil.example/> { ?s ?p ?o } }',
            # SERVICE pegado a URI (sin espacio después)
            'SELECT * WHERE { SERVICE<http://evil.example/> { ?s ?p ?o } }',
            # FROM clásico
            'SELECT * FROM <http://evil.example/graph> WHERE { ?s ?p ?o }',
            # FROM NAMED
            'SELECT * FROM NAMED <http://evil.example/graph> WHERE { ?s ?p ?o }',
            # Mayúsculas mezcladas
            'SELECT * WHERE { sErViCe <http://evil.example/> { ?s ?p ?o } }',
            # Escape Unicode para evadir el filtro de texto
            'SELECT * WHERE { \\u0053ERVICE <http://evil.example/> { ?s ?p ?o } }',
        ]
        for consulta in casos_bloqueados:
            with self.subTest(consulta=consulta[:60]):
                res = self.client.post(
                    '/sparql/',
                    data=consulta,
                    content_type='application/sparql-query',
                )
                self.assertEqual(
                    res.status_code, 400,
                    msg=f'Debería haber bloqueado: {consulta[:60]}',
                )
