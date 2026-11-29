import sys

from django.core.management.base import BaseCommand
from apps.harvester.services.engine import run_full_harvest


class Command(BaseCommand):
    help = 'Ejecuta la recolección e intercambio de eventos de los 3 sitios socios simulados (3 métodos).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--partner-url',
            default='http://127.0.0.1:5000',
            help='URL base donde se ejecutan los sitios socios (por defecto http://127.0.0.1:5000)'
        )
        parser.add_argument(
            '--format',
            choices=['json', 'csv'],
            default='json',
            help='Formato del feed descargable del festival a probar (json o csv)'
        )

    def handle(self, *args, **options):
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        partner_url = options['partner_url']
        feed_format = options['format']
        self.stdout.write(self.style.NOTICE(f'Iniciando recolección HTTP desde {partner_url} (feed: {feed_format})...'))
        
        results = run_full_harvest(partner_base_url=partner_url, feed_format=feed_format)

        self.stdout.write(self.style.SUCCESS('==========================================================='))
        self.stdout.write(self.style.SUCCESS('🎉 RECOLECCIÓN (HARVESTING) COMPLETADA:'))
        self.stdout.write(f"   • Total encontrados: {results['total_found']}")
        self.stdout.write(f"   • Nuevos creados:   {results['total_created']}")
        self.stdout.write(f"   • Actualizados:     {results['total_updated']}")
        self.stdout.write(self.style.SUCCESS('==========================================================='))
        
        for method_name, stats in results['methods'].items():
            self.stdout.write(f"[{method_name}] -> Encontrados: {stats.get('found',0)}, Creados: {stats.get('created',0)}, Actualizados: {stats.get('updated',0)}")
            if stats.get('errors'):
                for err in stats['errors']:
                    self.stdout.write(self.style.ERROR(f"   ⚠️ Error: {err}"))
        
        self.stdout.write(self.style.SUCCESS('Todos los eventos han sido normalizados con Schema.org y enlazados a Wikidata.'))
