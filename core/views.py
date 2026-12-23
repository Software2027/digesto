from django.shortcuts import render


def error_400(request, exception=None):
    """Renderiza la página personalizada para errores 400 (Solicitud incorrecta)."""
    return render(request, 'errors/400.html', status=400)


def error_403(request, exception=None):
    """Renderiza la página personalizada para errores 403 (Acceso denegado)."""
    return render(request, 'errors/403.html', status=403)


def error_404(request, exception=None):
    """Renderiza la página personalizada para errores 404 (Página no encontrada)."""
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    """Renderiza la página personalizada para errores 500 (Error interno)."""
    return render(request, 'errors/500.html', status=500)
