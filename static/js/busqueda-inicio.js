document.addEventListener("DOMContentLoaded", function () {
    const inputBusqueda = document.getElementById("busqueda");
    const btnBuscar = document.getElementById("btnBuscar");

    if (inputBusqueda.value.trim().length > 0) {
        btnBuscar.disabled = false;
    }

    inputBusqueda.addEventListener("input", function () {
        if (this.value.trim().length > 0) {
            btnBuscar.disabled = false;
        } else {
            btnBuscar.disabled = true;
        }
    });
});

