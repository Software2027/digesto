from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import date
import re
from .models import Ordenanza, Categoria


class OrdenanzaForm(forms.ModelForm):
    """Formulario completo para crear/modificar ordenanzas"""
    
    fecha_sancion = forms.DateField(
        label="Fecha de Sanción",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
        required=True
    )
    
    fecha_vencimiento = forms.DateField( 
        label="Fecha de Vencimiento",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
        required=False
    )
    
    pdf = forms.FileField(
        label="Documento PDF",
        widget=forms.FileInput(attrs={'class': 'file-input', 'accept': '.pdf'}),
        required=True
    )
    
    digitalizacion = forms.FileField(
        label="Digitalización",
        widget=forms.FileInput(attrs={'class': 'file-input', 'accept': '.pdf'}),
        required=False
    )
    
    class Meta:
        model = Ordenanza
        fields = ['numero', 'titulo', 'descripcion', 'categoria', 
                  'fecha_sancion', 'fecha_vencimiento', 'pdf', 'digitalizacion']
        widgets = {
            'numero': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ej: 1234'
            }),
            'titulo': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ej: Ordenanza Fiscal Impositiva 2024'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 5,
                'placeholder': 'Describa el contenido y alcance de la ordenanza...'
            }),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        self.ordenanza_original = kwargs.pop('ordenanza_original', None)
        super().__init__(*args, **kwargs)
        
        # Configurar opciones de categoría
        self.fields['categoria'].queryset = Categoria.objects.all()
        self.fields['categoria'].empty_label = "Seleccione una categoría"
        
        # Si es modificación, algunos campos no son obligatorios
        if self.ordenanza_original:
            self.fields['pdf'].required = False
            self.fields['numero'].required = False
            self.fields['titulo'].required = False
            self.fields['descripcion'].required = False
            self.fields['categoria'].required = False
            self.fields['fecha_sancion'].required = False
    
    def clean_numero(self):
        """Validar número de ordenanza"""
        numero = self.cleaned_data.get('numero')
        if numero:
            numero_str = str(numero)
            if not re.fullmatch(r'\d+', numero_str):
                raise ValidationError("El número de ordenanza solo puede contener números.")
            
            # Verificar si ya existe (excepto en modificación)
            if not self.ordenanza_original:
                if Ordenanza.objects.filter(numero=numero_str).exists():
                    raise ValidationError("Ya existe una ordenanza con ese número.")
        return numero
    
    def clean_titulo(self):
        """Validar título"""
        titulo = self.cleaned_data.get('titulo')
        if not self.ordenanza_original and not titulo:
            raise ValidationError("El título es obligatorio.")
        return titulo
    
    def clean_descripcion(self):
        """Validar descripción"""
        descripcion = self.cleaned_data.get('descripcion')
        if not self.ordenanza_original and not descripcion:
            raise ValidationError("La descripción es obligatoria.")
        return descripcion
    
    def clean_categoria(self):
        """Validar categoría"""
        categoria = self.cleaned_data.get('categoria')
        if not self.ordenanza_original and not categoria:
            raise ValidationError("Debe seleccionar una categoría.")
        return categoria
    
    def clean_fecha_sancion(self):
        """Validar fecha de sanción"""
        fecha_sancion = self.cleaned_data.get('fecha_sancion')
        
        if not self.ordenanza_original:
            if not fecha_sancion:
                raise ValidationError("La fecha de sanción es obligatoria.")
            
            if fecha_sancion:
                hoy = date.today()
                if fecha_sancion > hoy:
                    raise ValidationError("La fecha de sanción no puede ser posterior a hoy.")
        
        return fecha_sancion
    
    def clean_fecha_vencimiento(self):
        """Validar fecha de vencimiento"""
        fecha_vencimiento = self.cleaned_data.get('fecha_vencimiento')
        fecha_sancion = self.cleaned_data.get('fecha_sancion')
        
        if fecha_vencimiento and fecha_sancion:
            if fecha_vencimiento < fecha_sancion:
                raise ValidationError("La fecha de vencimiento no puede ser anterior a la fecha de sanción.")
        
        return fecha_vencimiento
    
    def clean_pdf(self):
        """Validar archivo PDF"""
        pdf = self.cleaned_data.get('pdf')
        
        # En creación, el PDF es obligatorio
        if not self.ordenanza_original and not pdf:
            raise ValidationError("Debe subir un archivo PDF.")
        
        if pdf:
            # Validar extensión
            if not pdf.name.lower().endswith('.pdf'):
                raise ValidationError("El archivo debe ser un PDF.")
            
            # Validar tamaño (10MB)
            if pdf.size > 10 * 1024 * 1024:
                raise ValidationError("El archivo no puede superar los 10MB.")
        
        return pdf
    
    def clean_digitalizacion(self):
        """Validar archivo de digitalización"""
        digitalizacion = self.cleaned_data.get('digitalizacion')
        
        if digitalizacion:
            # Validar extensión
            if not digitalizacion.name.lower().endswith('.pdf'):
                raise ValidationError("El archivo de digitalización debe ser un PDF.")
            
            # Validar tamaño (10MB)
            if digitalizacion.size > 10 * 1024 * 1024:
                raise ValidationError("El archivo de digitalización no puede superar los 10MB.")
        
        return digitalizacion
    
    def clean(self):
        """Validaciones cruzadas"""
        cleaned_data = super().clean()
        
        # Si hay errores, no continuar
        if self.errors:
            return cleaned_data
        
        return cleaned_data


class OrdenanzaModificacionForm(OrdenanzaForm):
    """Formulario específico para modificar ordenanzas existentes"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # En modificación, estos campos no son obligatorios
        self.fields['numero'].required = False
        self.fields['titulo'].required = False
        self.fields['descripcion'].required = False
        self.fields['categoria'].required = False
        self.fields['fecha_sancion'].required = False
        self.fields['pdf'].required = False
        
        # Agregar campo para fecha de modificación
        self.fields['fecha_modificacion'] = forms.DateField(
            label="Fecha de Modificación",
            widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            required=True
        )
        
        self.fields['mantener_vigente_anterior'] = forms.BooleanField(
            label="Mantener vigente la ordenanza anterior",
            required=False,
            widget=forms.CheckboxInput(attrs={'class': 'form-checkbox'})
        )
        
        # Agregar hint para el campo número
        if self.ordenanza_original:
            self.fields['numero'].help_text = f"El número debe ser mayor al original ({self.ordenanza_original.numero})"
            self.fields['numero'].widget.attrs.update({
                'placeholder': f'Debe ser mayor a {self.ordenanza_original.numero}'
            })
    
    def clean_fecha_modificacion(self):
        """Validar fecha de modificación"""
        fecha_modificacion = self.cleaned_data.get('fecha_modificacion')
        fecha_sancion = self.cleaned_data.get('fecha_sancion') or self.ordenanza_original.fecha_publicacion
        
        if not fecha_modificacion:
            raise ValidationError("La fecha de modificación es obligatoria.")
        
        hoy = date.today()
        if fecha_modificacion > hoy:
            raise ValidationError("La fecha de modificación no puede ser futura.")
        
        if fecha_sancion and fecha_modificacion < fecha_sancion:
            raise ValidationError("La fecha de modificación debe ser igual o posterior a la fecha de sanción.")
        
        return fecha_modificacion
    
    def clean_numero(self):
        """Validar número en modificación - Debe ser mayor que el original y no existir otra ordenanza con ese número"""
        numero = self.cleaned_data.get('numero')
        
        if numero:
            # Convertir a entero para comparación
            try:
                numero_int = int(numero)
                numero_original_int = int(self.ordenanza_original.numero)
                
                # Validar que sea mayor al original
                if numero_int <= numero_original_int:
                    raise ValidationError(
                        f"El número de ordenanza debe ser mayor que el original ({self.ordenanza_original.numero}). "
                        f"El número {numero} no es válido."
                    )
                
            except (ValueError, TypeError):
                raise ValidationError("El número de ordenanza debe ser un valor numérico válido.")
            
            # Validar formato
            numero_str = str(numero)
            if not re.fullmatch(r'\d+', numero_str):
                raise ValidationError("El número de ordenanza solo puede contener números.")
            
            # Verificar si ya existe otra ordenanza con ese número (excepto la original)
            if Ordenanza.objects.filter(numero=numero_str).exclude(id=self.ordenanza_original.id).exists():
                raise ValidationError(f"Ya existe una ordenanza con el número {numero}.")
        
        return numero
    
    def clean(self):
        """Validaciones cruzadas adicionales para modificación"""
        cleaned_data = super().clean()
        
        # Si hay errores, no continuar
        if self.errors:
            return cleaned_data
        
        return cleaned_data