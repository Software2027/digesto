import unicodedata
import re
import os
from django.conf import settings

def normalizar_nombre_archivo(nombre_original):
    nombre, extension = os.path.splitext(nombre_original)
    nombre = nombre.lower()
    nombre = re.sub(r'[\s\-]+', '_', nombre)
    nombre = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode('utf-8')
    nombre = re.sub(r'[^a-z0-9_]', '', nombre)

    return f"{nombre}{extension}"

#------------------------------------------------------------------------

def clean_filename(nombre):
    nombre = re.sub(r'[^\w\s-]', '', nombre)
    nombre = re.sub(r'\s+', '_', nombre)
    return nombre.lower()

def clean_filename_pdf(nombre):
    nombre_base, extension = os.path.splitext(nombre)
    if not extension.startswith('.'):
        extension = '.' + extension
    return f"{nombre_base}{extension}"

#------------------------------------------------------------------------

def guardar_archivo_con_reemplazo(archivo_subido, nombre_anterior, carpeta_destino, normalizador):
    # Normalizar nombre nuevo
    nuevo_nombre = normalizador(archivo_subido.name)

    # Ruta destino donde se guarda el nuevo archivo
    carpeta_absoluta = os.path.join(settings.MEDIA_ROOT, carpeta_destino)
    ruta_nueva = os.path.join(carpeta_absoluta, nuevo_nombre)

    # Asegurar que la carpeta exista
    os.makedirs(carpeta_absoluta, exist_ok=True)

    # Eliminar el archivo anterior (de la misma carpeta)
    if nombre_anterior:
        ruta_anterior = os.path.join(carpeta_absoluta, nombre_anterior)
        if os.path.exists(ruta_anterior):
            os.remove(ruta_anterior)

    # Guardar nuevo archivo (aunque tenga el mismo nombre)
    with open(ruta_nueva, 'wb+') as destino:
        for chunk in archivo_subido.chunks():
            destino.write(chunk)

    return nuevo_nombre

