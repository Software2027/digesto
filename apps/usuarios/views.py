from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, login
from django.contrib import messages  
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from apps.ordenanzas.models import *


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
    # Obtener estadísticas de las ordenanzas
    total_ordenanzas = Ordenanza.objects.count()
    vigentes_ordenanzas = Ordenanza.objects.filter(vigente=True).count()
    no_vigentes_ordenanzas = Ordenanza.objects.filter(vigente=False).count()
    total_categorias = Categoria.objects.count()
    
    # Obtener el nombre de usuario para el mensaje de bienvenida
    nombre_usuario = request.user.nombre if request.user.nombre else request.user.email
    
    # Mensaje de bienvenida
    if not request.session.get('mensaje_bienvenida_mostrado', False):
        messages.success(request, f'Bienvenido {nombre_usuario}')
        request.session['mensaje_bienvenida_mostrado'] = True
    
    context = {
        'total_ordenanzas': total_ordenanzas,
        'vigentes_ordenanzas': vigentes_ordenanzas,
        'no_vigentes_ordenanzas': no_vigentes_ordenanzas,
        'total_categorias': total_categorias,
    }
    
    return render(request, 'usuarios/panel_admin.html', context)