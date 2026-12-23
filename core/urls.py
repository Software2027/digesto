from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from core import views as core_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('usuarios/', include('apps.usuarios.urls')),
    path('', include('apps.ordenanzas.urls')),
    # Servir archivos media incluso cuando DEBUG = False
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]

# Rutas de previsualización de páginas de error solo en modo desarrollo
if settings.DEBUG:
    urlpatterns += [
        path('error-preview/400/', core_views.error_400, name='preview_400'),
        path('error-preview/403/', core_views.error_403, name='preview_403'),
        path('error-preview/404/', core_views.error_404, name='preview_404'),
        path('error-preview/500/', core_views.error_500, name='preview_500'),
    ]

# Manejadores globales de errores HTTP (activos cuando DEBUG = False)
handler400 = 'core.views.error_400'
handler403 = 'core.views.error_403'
handler404 = 'core.views.error_404'
handler500 = 'core.views.error_500'
