from datetime import timedelta
import json
from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, login
from django.contrib import messages  
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.db.models import Count
from django.utils import timezone
from apps.ordenanzas.models import Categoria, Ordenanza, VisitaSitio


def login_view(request):

    if request.user.is_authenticated:
        return redirect('panel_admin')

    # Detecta redirección desde login_required (por sesión expirada)
    next_url = request.GET.get('next')
    if next_url:
        messages.warning(request, "Tu sesión ha expirado. Por favor, iniciá sesión nuevamente.")

    context = {}

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        context['email'] = email
        
        if not email or not password:
            messages.error(request, "Por favor, complete todos los campos.")
            return render(request, 'usuarios/login.html')

        usuario = authenticate(request, email=email, password=password)

        if usuario is not None:
            if usuario.is_active:
                login(request, usuario)
                request.session['mostrar_mensaje_bienvenida'] = True
                return redirect('panel_admin')  
            else:
                messages.error(request, 'Tu cuenta está desactivada.')
        else:
            messages.error(request, 'Credenciales inválidas. Intente nuevamente.')

    return render(request, 'usuarios/login.html')


def cerrar_sesion(request):
    logout(request)
    request.session.pop('mostrar_mensaje_bienvenida', None)
    messages.info(request, "Sesión cerrada correctamente.")
    return redirect('login')


@login_required(login_url='login')
def panel_admin(request):
    hoy = timezone.localdate()

    # Estadísticas de ordenanzas
    total_ordenanzas = Ordenanza.objects.count()
    vigentes_ordenanzas = Ordenanza.objects.filter(vigente=True).count()
    no_vigentes_ordenanzas = Ordenanza.objects.filter(vigente=False).count()
    total_categorias = Categoria.objects.count()

    # Estadísticas globales de tráfico y usuarios reales por IP
    total_vistas = VisitaSitio.objects.count()
    vistas_hoy = VisitaSitio.objects.filter(fecha=hoy).count()
    usuarios_unicos_total = VisitaSitio.objects.values('ip_hash').distinct().count()
    usuarios_unicos_hoy = VisitaSitio.objects.filter(fecha=hoy).values('ip_hash').distinct().count()

    # Serie de los últimos 7 días para el gráfico Evolución de Tráfico
    inicio_semana = hoy - timedelta(days=6)
    resumen_diario = {
        item['fecha']: item
        for item in VisitaSitio.objects.filter(fecha__gte=inicio_semana, fecha__lte=hoy)
        .values('fecha')
        .annotate(vistas=Count('id'), usuarios=Count('ip_hash', distinct=True))
    }

    fechas_labels = []
    vistas_7_dias = []
    usuarios_7_dias = []
    for offset in range(7):
        dia = inicio_semana + timedelta(days=offset)
        datos_dia = resumen_diario.get(dia, {})
        fechas_labels.append(dia.strftime('%d/%m'))
        vistas_7_dias.append(datos_dia.get('vistas', 0))
        usuarios_7_dias.append(datos_dia.get('usuarios', 0))

    # Top 10 ordenanzas más vistas
    top_10_qs = list(
        VisitaSitio.objects.filter(ordenanza__isnull=False)
        .values('ordenanza_id', 'ordenanza__numero', 'ordenanza__titulo')
        .annotate(total=Count('id'))
        .order_by('-total')[:10]
    )
    ordenanza_mas_vista = top_10_qs[0] if top_10_qs else None

    # Obtener el nombre de usuario para el mensaje de bienvenida
    nombre_usuario = request.user.nombre if request.user.nombre else request.user.email

    if not request.session.get('mensaje_bienvenida_mostrado', False):
        messages.success(request, f'Bienvenido {nombre_usuario}')
        request.session['mensaje_bienvenida_mostrado'] = True

    context = {
        'hoy': hoy,
        'total_ordenanzas': total_ordenanzas,
        'vigentes_ordenanzas': vigentes_ordenanzas,
        'no_vigentes_ordenanzas': no_vigentes_ordenanzas,
        'total_categorias': total_categorias,
        'total_vistas': total_vistas,
        'vistas_hoy': vistas_hoy,
        'usuarios_unicos_total': usuarios_unicos_total,
        'usuarios_unicos_hoy': usuarios_unicos_hoy,
        'ordenanza_mas_vista': ordenanza_mas_vista,
        'top_10_ordenanzas': top_10_qs,
        'trafico_json': json.dumps({
            'labels': fechas_labels,
            'vistas': vistas_7_dias,
            'usuarios': usuarios_7_dias,
        }),
        'top_10_json': json.dumps({
            'labels': [f"Ord. {item['ordenanza__numero']}" for item in top_10_qs],
            'titulos': [item['ordenanza__titulo'] for item in top_10_qs],
            'valores': [item['total'] for item in top_10_qs],
        }),
    }

    return render(request, 'usuarios/panel_admin.html', context)