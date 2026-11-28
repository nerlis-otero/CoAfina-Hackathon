from django.apps import AppConfig


class HarvesterConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.harvester'
    verbose_name = 'Recolector e Ingesta de Eventos (Harvester)'
