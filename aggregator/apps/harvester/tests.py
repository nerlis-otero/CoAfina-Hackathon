from unittest import mock

from django.test import TestCase, override_settings

from .services.engine import DEFAULT_PARTNER_URL

EMPTY_RESULT = {'methods': {}, 'errors': []}


class HarvesterRunPartnerUrlTests(TestCase):
    @override_settings(DEBUG=False, SECURE_SSL_REDIRECT=False)
    def test_production_ignores_partner_url_parameter(self):
        with mock.patch('apps.harvester.views.run_full_harvest', return_value=EMPTY_RESULT) as run:
            response = self.client.post('/api/v1/harvester/run/?partner_url=http://169.254.169.254/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(run.call_args.kwargs['partner_base_url'], DEFAULT_PARTNER_URL)

    @override_settings(DEBUG=True)
    def test_development_accepts_partner_url_parameter(self):
        with mock.patch('apps.harvester.views.run_full_harvest', return_value=EMPTY_RESULT) as run:
            self.client.post('/api/v1/harvester/run/?partner_url=http://publishers:5000')
        self.assertEqual(run.call_args.kwargs['partner_base_url'], 'http://publishers:5000')
