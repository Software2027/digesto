from django.conf.urls.static import static
from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from apps.ordenanzas import views as ordenanzas_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('usuarios/', include('apps.usuarios.urls')),
    path('', include('apps.ordenanzas.urls'))
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

"""
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
"""
