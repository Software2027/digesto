from datetime import datetime, date
import os
import re
from django.contrib import messages
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect, render
from apps.ordenanzas.models import Categoria, Ordenanza
from apps.ordenanzas.forms import *
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from apps.ordenanzas.utils import *
from django.core.paginator import Paginator



def inicio(request):
    return render(request, 'ordenanzas/public/inicio.html')


def busqueda_avanzada(request):
    categorias = Categoria.objects.all()
    return render(request, 'ordenanzas/public/busqueda_avanzada.html', {
        'categorias': categorias
    })


def resultados(request):
    query = request.GET.get('q', '').strip()
    numero = request.GET.get('numero', '').strip()
    descripcion = request.GET.get('descripcion', '').strip()
    categoria_id = request.GET.get('categoria', '').strip()
    anio = request.GET.get('anio', '').strip()
    estado = request.GET.get('estado', '').strip()

    ordenanzas = Ordenanza.objects.all()

    if query:
        ordenanzas = ordenanzas.filter(
            Q(titulo__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(numero__icontains=query) |
            Q(categoria__nombre__icontains=query)
        )

    if numero:
        ordenanzas = ordenanzas.filter(numero__icontains=numero) 

    if descripcion:
        ordenanzas = ordenanzas.filter(descripcion__icontains=descripcion)

    if categoria_id:
        ordenanzas = ordenanzas.filter(categoria_id=categoria_id)

    if anio:
        ordenanzas = ordenanzas.filter(
            Q(fecha_publicacion__year=anio) |
            Q(fecha_modificacion__year=anio)
        )

    if estado == 'vigente':
        ordenanzas = ordenanzas.filter(vigente=True)
    elif estado == 'no_vigente':
        ordenanzas = ordenanzas.filter(vigente=False)

    ordenanzas = ordenanzas.order_by('-fecha_publicacion', '-numero')

    paginator = Paginator(ordenanzas, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'estado': estado,
        'numero': numero,
        'descripcion': descripcion,
        'categoria_id': categoria_id,
        'anio': anio,
    }

    return render(request, 'ordenanzas/public/resultados.html', context)


def ordenanza(request, ordenanza_id):
    ordenanza = get_object_or_404(Ordenanza, id=ordenanza_id)

    if ordenanza.fecha_modificacion:
        año = ordenanza.fecha_modificacion.year
    else:
        año = ordenanza.fecha_publicacion.year

    numero_completo = f"{ordenanza.numero} / {año} - {ordenanza.categoria.nombre}"

    return render(request, 'ordenanzas/public/ordenanza.html', {
        'ordenanza': ordenanza,
        'numero_completo': numero_completo
    })


@login_required(login_url='login')
def crear_ordenanza(request):
    categorias = Categoria.objects.all()
    
    if request.method == 'POST':
        form = OrdenanzaForm(request.POST, request.FILES, request=request)
        
        if form.is_valid():
            # Guardar archivos
            pdf_file = form.cleaned_data['pdf']
            digital_file = form.cleaned_data.get('digitalizacion')
            
            pdf_nombre = normalizar_nombre_archivo(pdf_file.name)
            ruta_pdf = os.path.join(settings.MEDIA_ROOT, 'pdfs', pdf_nombre)
            with open(ruta_pdf, 'wb+') as destino:
                for chunk in pdf_file.chunks():
                    destino.write(chunk)
            
            digital_nombre = ''
            if digital_file:
                digital_nombre = normalizar_nombre_archivo(digital_file.name)
                ruta_digital = os.path.join(settings.MEDIA_ROOT, 'digitalizacion', digital_nombre)
                with open(ruta_digital, 'wb+') as destino:
                    for chunk in digital_file.chunks():
                        destino.write(chunk)
            
            # Crear la ordenanza
            Ordenanza.objects.create(
                numero=form.cleaned_data['numero'],
                titulo=form.cleaned_data['titulo'],
                descripcion=form.cleaned_data['descripcion'],
                categoria=form.cleaned_data['categoria'],
                fecha_publicacion=form.cleaned_data['fecha_sancion'],
                fecha_vencimiento=form.cleaned_data.get('fecha_vencimiento'),
                pdf=pdf_nombre,
                digitalizacion=digital_nombre,
                vigente=True,
                usuario=request.user
            )
            messages.success(request, 'Ordenanza creada exitosamente.')
            return redirect('listado_ordenanzas_admin')
        else:
            # Mostrar errores del formulario
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{form.fields[field].label}: {error}")
    
    else:
        form = OrdenanzaForm(request=request)
    
    return render(request, 'ordenanzas/admin/crear_ordenanza.html', {
        'form': form,
        'categorias': categorias
    })

 
@login_required(login_url='login')
def listado_ordenanzas_admin(request):
    query = request.GET.get('q', '').strip()
    estado = request.GET.get('estado', '').strip()

    # Siempre inicializar ordenanzas
    ordenanzas = Ordenanza.objects.all()

    # Aplicar filtros de búsqueda
    if query:
        ordenanzas = ordenanzas.filter(
            Q(titulo__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(numero__icontains=query) |
            Q(categoria__nombre__icontains=query)
        )

    # Aplicar filtro de estado
    if estado == 'vigente':
        ordenanzas_filtradas = ordenanzas.filter(vigente=True)
    elif estado == 'no_vigente':
        ordenanzas_filtradas = ordenanzas.filter(vigente=False)
    else:
        ordenanzas_filtradas = ordenanzas

    # Ordenar resultados
    ordenanzas_filtradas = ordenanzas_filtradas.order_by('-fecha_publicacion', '-numero')

    # Calcular estadísticas para mostrar en el template
    vigentes_count = ordenanzas_filtradas.filter(vigente=True).count()
    no_vigentes_count = ordenanzas_filtradas.filter(vigente=False).count()
    total_count = ordenanzas_filtradas.count()

    # Paginación
    paginator = Paginator(ordenanzas_filtradas, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'estado': estado,
        'vigentes_count': vigentes_count,
        'no_vigentes_count': no_vigentes_count,
        'total_count': total_count,
    }

    return render(request, 'ordenanzas/admin/listado_de_ordenanza.html', context)


@login_required(login_url='login')
def seleccionar_ordenanza(request):
    ordenanzas = Ordenanza.objects.filter(vigente=True)

    if request.GET.get('ordenanza_id') and request.GET.get('accion'):
        ordenanza_id = request.GET['ordenanza_id']
        accion = request.GET['accion']

        if accion == 'crear_modificacion':
            return redirect('crear_modificacion_ordenanza', ordenanza_id=ordenanza_id)
        elif accion == 'modificar_actual':
            return redirect('modificar_ordenanza_actual', ordenanza_id=ordenanza_id)

    return render(request, 'ordenanzas/admin/seleccionar_ordenanza.html', {'ordenanzas': ordenanzas})


@login_required(login_url='login')
def crear_modificacion_ordenanza(request, ordenanza_id):
    ordenanza = get_object_or_404(Ordenanza, id=ordenanza_id)
    categorias = Categoria.objects.all()
    
    if request.method == 'POST':
        form = OrdenanzaModificacionForm(
            request.POST, 
            request.FILES, 
            request=request,
            ordenanza_original=ordenanza
        )
        
        if form.is_valid():
            # Guardar archivos
            pdf_file = form.cleaned_data.get('pdf')
            digital_file = form.cleaned_data.get('digitalizacion')
            
            pdf_nombre = None
            if pdf_file:
                pdf_nombre = normalizar_nombre_archivo(pdf_file.name)
                ruta_pdf = os.path.join(settings.MEDIA_ROOT, 'pdfs', pdf_nombre)
                with open(ruta_pdf, 'wb+') as destino:
                    for chunk in pdf_file.chunks():
                        destino.write(chunk)
            
            digital_nombre = None
            if digital_file:
                digital_nombre = normalizar_nombre_archivo(digital_file.name)
                ruta_digital = os.path.join(settings.MEDIA_ROOT, 'digitalizacion', digital_nombre)
                with open(ruta_digital, 'wb+') as destino:
                    for chunk in digital_file.chunks():
                        destino.write(chunk)
            
            # Crear nueva ordenanza modificada
            nueva_ordenanza = Ordenanza.objects.create(
                numero=form.cleaned_data['numero'] or ordenanza.numero,
                titulo=form.cleaned_data['titulo'] or ordenanza.titulo,
                descripcion=form.cleaned_data['descripcion'] or ordenanza.descripcion,
                categoria=form.cleaned_data['categoria'] or ordenanza.categoria,
                fecha_publicacion=ordenanza.fecha_publicacion,
                fecha_modificacion=form.cleaned_data['fecha_modificacion'],
                fecha_vencimiento=form.cleaned_data.get('fecha_vencimiento'),
                pdf=pdf_nombre or ordenanza.pdf,
                digitalizacion=digital_nombre or ordenanza.digitalizacion,
                vigente=True,
                reemplaza_a=ordenanza,
                usuario=request.user
            )
            
            # Inactivar ordenanza original si corresponde
            if not form.cleaned_data.get('mantener_vigente_anterior'):
                ordenanza.vigente = False
                ordenanza.save()
            
            messages.success(request, "Ordenanza modificada exitosamente.")
            return redirect('listado_ordenanzas_admin')
        else:
            # Mostrar errores del formulario
            for field, errors in form.errors.items():
                for error in errors:
                    if field in form.fields:
                        messages.error(request, f"{form.fields[field].label}: {error}")
                    else:
                        messages.error(request, error)
    
    else:
        # Pre-cargar datos de la ordenanza original
        initial_data = {
            'numero': ordenanza.numero,
            'titulo': ordenanza.titulo,
            'descripcion': ordenanza.descripcion,
            'categoria': ordenanza.categoria,
            'fecha_sancion': ordenanza.fecha_publicacion,
            'fecha_vencimiento': ordenanza.fecha_vencimiento,
            'fecha_modificacion': date.today(),
        }
        form = OrdenanzaModificacionForm(
            initial=initial_data,
            request=request,
            ordenanza_original=ordenanza
        )
    
    return render(request, 'ordenanzas/admin/crear_modificacion_ordenanza.html', {
        'form': form,
        'ordenanza': ordenanza,
        'categorias': categorias
    })


@login_required(login_url='login')
def modificar_ordenanza_actual(request, ordenanza_id):
    ordenanza = get_object_or_404(Ordenanza, id=ordenanza_id)
    
    if request.method == 'POST':
        # Crear un formulario de modificación (similar al de creación pero sin validaciones estrictas)
        form = OrdenanzaForm(
            request.POST, 
            request.FILES, 
            request=request,
            ordenanza_original=ordenanza
        )
        
        if form.is_valid():
            # Actualizar campos de la ordenanza
            if form.cleaned_data.get('numero'):
                ordenanza.numero = form.cleaned_data['numero']
            if form.cleaned_data.get('titulo'):
                ordenanza.titulo = form.cleaned_data['titulo']
            if form.cleaned_data.get('descripcion'):
                ordenanza.descripcion = form.cleaned_data['descripcion']
            if form.cleaned_data.get('categoria'):
                ordenanza.categoria = form.cleaned_data['categoria']
            if form.cleaned_data.get('fecha_vencimiento'):
                ordenanza.fecha_vencimiento = form.cleaned_data['fecha_vencimiento']
            
            # Fecha de modificación
            ordenanza.fecha_modificacion = date.today()
            
            # Estado vigente
            ordenanza.vigente = request.POST.get('vigente') == 'on'
            
            # PDF
            pdf_file = form.cleaned_data.get('pdf')
            if pdf_file:
                nuevo_pdf = guardar_archivo_con_reemplazo(
                    archivo_subido=pdf_file,
                    nombre_anterior=ordenanza.pdf,
                    carpeta_destino='pdfs',
                    normalizador=normalizar_nombre_archivo
                )
                ordenanza.pdf = nuevo_pdf
            
            # Digitalización
            digital_file = form.cleaned_data.get('digitalizacion')
            if digital_file:
                nuevo_digital = guardar_archivo_con_reemplazo(
                    archivo_subido=digital_file,
                    nombre_anterior=ordenanza.digitalizacion,
                    carpeta_destino='digitalizacion',
                    normalizador=normalizar_nombre_archivo
                )
                ordenanza.digitalizacion = nuevo_digital
            
            ordenanza.save()
            messages.success(request, "La ordenanza fue modificada correctamente.")
            return redirect('panel_admin')
        else:
            # Mostrar errores del formulario
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{form.fields[field].label}: {error}")
    
    else:
        form = OrdenanzaForm(
            initial={
                'numero': ordenanza.numero,
                'titulo': ordenanza.titulo,
                'descripcion': ordenanza.descripcion,
                'categoria': ordenanza.categoria,
                'fecha_sancion': ordenanza.fecha_publicacion,
                'fecha_vencimiento': ordenanza.fecha_vencimiento,
            },
            request=request,
            ordenanza_original=ordenanza
        )
    
    return render(request, 'ordenanzas/admin/modificar_ordenanza_actual.html', {
        'form': form,
        'ordenanza': ordenanza
    })





