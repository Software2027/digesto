from datetime import timedelta
import json
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, override_settings
from django.utils import timezone

from apps.ordenanzas.middleware import VencimientoOrdenanzasMiddleware
from apps.ordenanzas.models import Categoria, Ordenanza, VisitaSitio
from apps.ordenanzas.utils import actualizar_ordenanzas_vencidas
from core import views as core_views


class VencimientoOrdenanzasTests(TestCase):
    """Pruebas para el vencimiento automático de ordenanzas."""

    def setUp(self):
        cache.clear()
        self.hoy = timezone.localdate()

    def tearDown(self):
        cache.clear()

    def _crear_ordenanza(self, numero, fecha_vencimiento, vigente=True):
        """Crea una ordenanza de prueba con los campos mínimos requeridos."""
        return Ordenanza.objects.create(
            numero=numero,
            titulo=f"Ordenanza {numero}",
            fecha_publicacion=self.hoy - timedelta(days=30),
            fecha_vencimiento=fecha_vencimiento,
            vigente=vigente,
        )

    def test_pasa_a_no_vigente_si_fecha_vencimiento_ya_paso(self):
        vencida = self._crear_ordenanza("001/2026", self.hoy - timedelta(days=1))
        vence_hoy = self._crear_ordenanza("002/2026", self.hoy)
        futura = self._crear_ordenanza("003/2026", self.hoy + timedelta(days=5))
        sin_vencimiento = self._crear_ordenanza("004/2026", None)

        actualizadas = actualizar_ordenanzas_vencidas()

        vencida.refresh_from_db()
        vence_hoy.refresh_from_db()
        futura.refresh_from_db()
        sin_vencimiento.refresh_from_db()

        self.assertEqual(actualizadas, 1)
        self.assertFalse(vencida.vigente)
        self.assertTrue(vence_hoy.vigente)
        self.assertTrue(futura.vigente)
        self.assertTrue(sin_vencimiento.vigente)

    def test_cache_diaria_evita_ejecucion_repetida_en_el_mismo_dia(self):
        self._crear_ordenanza("005/2026", self.hoy - timedelta(days=2))
        primera_ejecucion = actualizar_ordenanzas_vencidas()
        self.assertEqual(primera_ejecucion, 1)

        # Una nueva ordenanza vencida no se procesa hasta que expire la caché del día
        otra_vencida = self._crear_ordenanza("006/2026", self.hoy - timedelta(days=1))
        segunda_ejecucion = actualizar_ordenanzas_vencidas()
        otra_vencida.refresh_from_db()

        self.assertEqual(segunda_ejecucion, 0)
        self.assertTrue(otra_vencida.vigente)

    def test_middleware_actualiza_ordenanzas_al_recibir_peticion(self):
        vencida = self._crear_ordenanza("007/2026", self.hoy - timedelta(days=3))
        factory = RequestFactory()
        request = factory.get("/")
        middleware = VencimientoOrdenanzasMiddleware(lambda req: HttpResponse("ok"))

        response = middleware(request)
        vencida.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertFalse(vencida.vigente)


class PaginasErrorTests(TestCase):
    """Pruebas para las páginas personalizadas de error HTTP."""

    def setUp(self):
        self.factory = RequestFactory()

    def test_handlers_devuelven_estado_y_template_correspondiente(self):
        casos = [
            (core_views.error_400, 400, 'errors/400.html', '400'),
            (core_views.error_403, 403, 'errors/403.html', '403'),
            (core_views.error_404, 404, 'errors/404.html', '404'),
            (core_views.error_500, 500, 'errors/500.html', '500'),
        ]
        for vista, codigo, template, texto_esperado in casos:
            request = self.factory.get('/')
            with self.assertTemplateUsed(template):
                response = vista(request)
            self.assertEqual(response.status_code, codigo)
            self.assertContains(response, texto_esperado, status_code=codigo)

    @override_settings(DEBUG=False, ALLOWED_HOSTS=['*'])
    def test_ruta_inexistente_usa_template_404_en_produccion(self):
        response = self.client.get('/ruta-que-no-existe-12345/')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, 'errors/404.html')


class EstadisticasPanelAdminTests(TestCase):
    """Pruebas para el registro de visitas y el dashboard de panel_admin."""

    def setUp(self):
        cache.clear()
        self.hoy = timezone.localdate()
        self.categoria = Categoria.objects.create(nombre="General", descripcion="General")
        self.usuario = get_user_model().objects.create_user(
            email="admin@malagueno.gob.ar",
            nombre="Octavio",
            password="Password123!",
            rol="admin",
        )
        self.ordenanza = Ordenanza.objects.create(
            numero="100/2026",
            titulo="Ordenanza de Prueba",
            fecha_publicacion=self.hoy,
            vigente=True,
            categoria=self.categoria,
            usuario=self.usuario,
        )

    def tearDown(self):
        cache.clear()

    def test_middleware_registra_visitas_publicas_y_excluye_admin_usuarios(self):
        self.client.get('/', REMOTE_ADDR='190.10.10.1')
        self.client.get(f'/ordenanza/{self.ordenanza.id}/', REMOTE_ADDR='190.10.10.1')
        self.client.get(f'/ordenanza/{self.ordenanza.id}/', REMOTE_ADDR='190.10.10.2')
        self.client.get('/usuarios/login/', REMOTE_ADDR='190.10.10.1')

        # Las rutas administrativas dentro de ordenanzas tampoco deben contarse
        self.client.force_login(self.usuario)
        self.client.get('/listado_de_ordenanza/', REMOTE_ADDR='190.10.10.1')
        self.client.get('/crear_ordenanza/', REMOTE_ADDR='190.10.10.1')

        self.assertEqual(VisitaSitio.objects.count(), 3)
        self.assertEqual(VisitaSitio.objects.filter(ordenanza=self.ordenanza).count(), 2)
        self.assertEqual(VisitaSitio.objects.values('ip_hash').distinct().count(), 2)

    def test_panel_admin_muestra_metricas_y_top_10(self):
        self.client.get(f'/ordenanza/{self.ordenanza.id}/', REMOTE_ADDR='181.1.1.1')
        self.client.force_login(self.usuario)

        response = self.client.get('/usuarios/panel_admin/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/panel_admin.html')
        self.assertEqual(response.context['total_vistas'], 1)
        self.assertEqual(response.context['usuarios_unicos_total'], 1)

        trafico = json.loads(response.context['trafico_json'])
        self.assertEqual(len(trafico['labels']), 7)
        self.assertEqual(trafico['vistas'][-1], 1)

        top_10 = json.loads(response.context['top_10_json'])
        self.assertEqual(top_10['labels'], ['Ord. 100/2026'])
        self.assertEqual(top_10['valores'], [1])

    def test_login_renderiza_template_nuevo(self):
        response = self.client.get('/usuarios/login/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/login.html')
        self.assertContains(response, 'Ingresar a la plataforma')
