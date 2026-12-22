document.addEventListener('DOMContentLoaded', function () {
    const toggle = document.getElementById('menu-toggle');
    const logoutLink = document.getElementById('logout-link');

    // Verificar que los elementos existan
    if (!toggle || !logoutLink) return;

    // Función para cerrar el menú
    function closeMenu() {
        logoutLink.classList.remove('active');
        toggle.style.display = 'inline-flex';
        // Restaurar ícono
        const icon = toggle.querySelector('i');
        if (icon) {
            icon.className = 'fas fa-bars';
        }
    }

    // Función para abrir el menú
    function openMenu() {
        logoutLink.classList.add('active');
        toggle.style.display = 'none';
        // Cambiar ícono (opcional, aunque el botón se oculta)
    }

    // Evento click en el botón toggle
    toggle.addEventListener('click', function (e) {
        e.stopPropagation(); // Evita que el clic se propague y cierre el menú inmediatamente
        
        if (logoutLink.classList.contains('active')) {
            closeMenu();
        } else {
            openMenu();
        }
    });

    // Clic en cualquier parte fuera del menú lo cierra
    document.addEventListener('click', function (e) {
        // Si el menú está visible y el clic NO es sobre el botón toggle ni sobre el logoutLink
        if (logoutLink.classList.contains('active') && 
            !logoutLink.contains(e.target) && 
            !toggle.contains(e.target)) {
            closeMenu();
        }
    });

    // Evitar que clics dentro del logoutLink cierren el menú
    logoutLink.addEventListener('click', function (e) {
        e.stopPropagation();
    });

    // Cerrar menú al redimensionar la ventana si está en modo escritorio
    window.addEventListener('resize', function() {
        if (window.innerWidth > 768 && logoutLink.classList.contains('active')) {
            closeMenu();
        }
    });
});