document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("formBusquedaAvanzada"); // ID del formulario
    const btnBuscar = document.getElementById("btnBuscar");

    const campos = form.querySelectorAll("input, select, textarea");

    function verificarCampos() {
        let hayDatos = false;

        campos.forEach(campo => {
            if (campo.value && campo.value.trim().length > 0) {
                hayDatos = true;
            }
        });

        btnBuscar.disabled = !hayDatos;
    }

    // Verificamos al cargar la página (por si hay campos con valores)
    verificarCampos();

    // Escuchamos cambios en todos los campos
    campos.forEach(campo => {
        campo.addEventListener("input", verificarCampos);
        campo.addEventListener("change", verificarCampos); // para selects
    });
});
