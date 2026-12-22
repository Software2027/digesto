setTimeout(function() {
    const mensajes = document.querySelectorAll('.mensajes .mensaje');
    mensajes.forEach(function(mensaje) {
        mensaje.style.transition = 'opacity 0.5s ease';
        mensaje.style.opacity = '0';
        setTimeout(() => mensaje.remove(), 500);
    });
}, 4000);
