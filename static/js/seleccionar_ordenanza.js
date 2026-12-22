$(document).ready(function () {
    // Inicializar Select2
    $('#select-ordenanza').select2({
        placeholder: "Buscar ordenanza por número, título o categoría...",
        allowClear: true,
        width: '100%',
        language: {
            noResults: function() {
                return "No se encontraron ordenanzas";
            },
            searching: function() {
                return "Buscando...";
            }
        },
        templateResult: formatOption,
        templateSelection: formatSelection
    });
    
    // Función para formatear las opciones en el dropdown
    function formatOption(option) {
        if (!option.id) {
            return option.text;
        }
        
        var $option = $(
            '<div class="select2-option">' +
                '<div class="select2-option-number">' + option.text.split(' - ')[0] + '</div>' +
                '<div class="select2-option-title">' + (option.text.split(' - ')[1] || '') + '</div>' +
            '</div>'
        );
        return $option;
    }
    
    // Función para formatear la selección
    function formatSelection(option) {
        if (!option.id) {
            return option.text;
        }
        
        // Mostrar solo el número y categoría en la selección
        var text = option.text;
        var parts = text.split(' : ');
        return parts[0];
    }
    
    // Agregar estilos personalizados para Select2
    var style = document.createElement('style');
    style.textContent = `
        .select2-container--default .select2-selection--single {
            height: 45px;
            border: 2px solid var(--border-color, #e0e0e0);
            border-radius: 8px;
            padding: 5px 12px;
            font-size: 0.95rem;
            font-family: 'Ubuntu', sans-serif;
            transition: all 0.3s ease;
        }
        
        .select2-container--default .select2-selection--single:hover {
            border-color: var(--primary-color, #338c33);
        }
        
        .select2-container--default.select2-container--open .select2-selection--single {
            border-color: var(--primary-color, #338c33);
            box-shadow: 0 0 0 3px rgba(51, 140, 51, 0.1);
        }
        
        .select2-container--default .select2-selection--single .select2-selection__rendered {
            line-height: 32px;
            color: var(--text-dark, #333);
            font-weight: 500;
        }
        
        .select2-container--default .select2-selection--single .select2-selection__arrow {
            height: 43px;
        }
        
        .select2-dropdown {
            border: 2px solid var(--primary-color, #338c33);
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        
        .select2-search__field {
            border: 1px solid var(--border-color, #e0e0e0) !important;
            border-radius: 6px !important;
            padding: 8px !important;
            font-family: 'Ubuntu', sans-serif !important;
        }
        
        .select2-search__field:focus {
            border-color: var(--primary-color, #338c33) !important;
            box-shadow: 0 0 0 2px rgba(51, 140, 51, 0.1) !important;
        }
        
        .select2-results__option {
            padding: 10px 12px !important;
            font-family: 'Ubuntu', sans-serif;
        }
        
        .select2-results__option--highlighted {
            background-color: var(--primary-light, rgba(51, 140, 51, 0.1)) !important;
            color: var(--primary-color, #338c33) !important;
        }
        
        .select2-results__option--selected {
            background-color: var(--primary-color, #338c33) !important;
            color: white !important;
        }
        
        .select2-option {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }
        
        .select2-option-number {
            font-weight: 600;
            color: var(--primary-color, #338c33);
            font-size: 0.85rem;
        }
        
        .select2-option-title {
            font-size: 0.75rem;
            color: var(--text-gray, #666);
        }
        
        .select2-container--default .select2-results__option--selected .select2-option-number,
        .select2-container--default .select2-results__option--selected .select2-option-title {
            color: white;
        }
        
        .select2-container--default .select2-results__option--highlighted .select2-option-number,
        .select2-container--default .select2-results__option--highlighted .select2-option-title {
            color: var(--primary-color, #338c33);
        }
        
        .select2-container--default .select2-results__option--selected.select2-results__option--highlighted .select2-option-number,
        .select2-container--default .select2-results__option--selected.select2-results__option--highlighted .select2-option-title {
            color: white;
        }
    `;
    document.head.appendChild(style);
});