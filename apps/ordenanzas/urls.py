from django.urls import path
from . import views

urlpatterns = [
    # Publicas
    path('', views.inicio, name='inicio'),
    path('busqueda_avanzada/', views.busqueda_avanzada, name='busqueda_avanzada'),
    path('resultados/', views.resultados, name='resultados'),
    path('ordenanza/<int:ordenanza_id>/', views.ordenanza, name='ordenanza'),
    # Administrativas 
    path('crear_ordenanza/', views.crear_ordenanza, name='crear_ordenanza'),
    path('listado_de_ordenanza/', views.listado_ordenanzas_admin, name='listado_ordenanzas_admin'),
    path('ordenanza/<int:ordenanza_id>/crear-modificacion/', views.crear_modificacion_ordenanza, name='crear_modificacion_ordenanza'),
    path('ordenanza/<int:ordenanza_id>/modificar-actual/', views.modificar_ordenanza_actual, name='modificar_ordenanza_actual'),
    path('seleccionar-ordenanza/', views.seleccionar_ordenanza, name='seleccionar_ordenanza'),
]


