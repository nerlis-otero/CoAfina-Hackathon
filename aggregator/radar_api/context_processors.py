from django.conf import settings


def partner_links(request):
    """URL pública de la red de sitios socios para los enlaces de navegación."""
    return {'partners_public_url': settings.PARTNERS_PUBLIC_URL}
