from django.db import models
from django.conf import settings


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre
    
    class Meta:
        db_table = 'categoria'

class Ordenanza(models.Model):
    numero = models.CharField(max_length=20) #, unique=True
    titulo = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True)
    fecha_publicacion = models.DateField()
    fecha_modificacion = models.DateField(null=True, blank=True)
    fecha_vencimiento = models.DateField(blank=True, null=True)

    pdf = models.CharField(max_length=255, blank=True, null=True)
    digitalizacion = models.CharField(max_length=255, blank=True, null=True)
    vigente = models.BooleanField(default=True)

    reemplaza_a = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.numero} - {self.titulo}"
    
    class Meta: 
        db_table = 'ordenanza'





 