import hashlib
from django.conf import settings
from django.utils import timezone

from apps.ordenanzas.models import VisitaSitio
from apps.ordenanzas.utils import actualizar_ordenanzas_vencidas


class VencimientoOrdenanzasMiddleware:
    """Middleware que marca como no vigentes las ordenanzas cuya fecha de vencimiento ya pasó."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        actualizar_ordenanzas_vencidas()
        return self.get_response(request)


class RegistroVisitasMiddleware:
    """Registra visitas exitosas solo en las vistas públicas de la app ordenanzas."""

    RUTAS_PUBLICAS = {'inicio', 'busqueda_avanzada', 'resultados', 'ordenanza'}

    def __init__(self, get_response):
        self.get_response = get_response

    def _obtener_ip_cliente(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '0.0.0.0')

    def _generar_hash_ip(self, ip):
        contenido = f"{settings.SECRET_KEY}:{ip}".encode('utf-8')
        return hashlib.sha256(contenido).hexdigest()

    def __call__(self, request):
        response = self.get_response(request)

        if request.method != 'GET' or response.status_code != 200:
            return response

        resolver_match = getattr(request, 'resolver_match', None)
        if not resolver_match or resolver_match.url_name not in self.RUTAS_PUBLICAS:
            return response

        ordenanza_id = None
        if resolver_match.url_name == 'ordenanza':
            ordenanza_id = resolver_match.kwargs.get('ordenanza_id')

        ip = self._obtener_ip_cliente(request)
        VisitaSitio.objects.create(
            fecha=timezone.localdate(),
            ip_hash=self._generar_hash_ip(ip),
            ruta=(request.path or '/')[:255],
            ordenanza_id=ordenanza_id,
        )
        return response
