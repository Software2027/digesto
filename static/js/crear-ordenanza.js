document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('crearOrdenanzaForm');
    const btnReset = document.getElementById('btnReset');
    
    // Función para actualizar la previsualización de archivos
    function updateFilePreview(input, wrapperId) {
        const wrapper = document.getElementById(wrapperId);
        const previewContent = wrapper.querySelector('.file-preview-content');
        const file = input.files[0];
        
        if (file) {
            const fileName = file.name;
            const fileSize = (file.size / 1024 / 1024).toFixed(2);
            
            previewContent.innerHTML = `
                <i class="fas fa-file-pdf" style="color: #338c33;"></i>
                <div class="file-info">
                    <strong>${fileName.length > 40 ? fileName.substring(0, 40) + '...' : fileName}</strong>
                    <small>${fileSize} MB</small>
                </div>
                <i class="fas fa-check-circle" style="color: #338c33;"></i>
            `;
            previewContent.style.background = '#e8f5e9';
        } else {
            previewContent.innerHTML = `
                <i class="fas fa-cloud-upload-alt"></i>
                <span class="file-preview-text">Seleccionar archivo PDF</span>
            `;
            previewContent.style.background = '';
        }
    }
    
    // Evento para el campo PDF
    const pdfInput = document.getElementById('id_pdf');
    if (pdfInput) {
        pdfInput.addEventListener('change', function() {
            updateFilePreview(this, 'pdf-wrapper');
        });
    }
    
    // Evento para el campo Digitalización
    const digitalizacionInput = document.getElementById('id_digitalizacion');
    if (digitalizacionInput) {
        digitalizacionInput.addEventListener('change', function() {
            updateFilePreview(this, 'digitalizacion-wrapper');
        });
    }
    
    // Botón reset
    btnReset.addEventListener('click', function(e) {
        e.preventDefault();
        if (confirm('¿Estás seguro de que deseas limpiar todos los campos?')) {
            form.reset();
            // Resetear previsualización de archivos
            if (pdfInput) updateFilePreview(pdfInput, 'pdf-wrapper');
            if (digitalizacionInput) updateFilePreview(digitalizacionInput, 'digitalizacion-wrapper');
        }
    });
    
    // Animación de entrada
    const formCard = document.querySelector('.form-card');
    if (formCard) {
        formCard.style.animation = 'fadeInUp 0.6s ease-out';
    }
});
