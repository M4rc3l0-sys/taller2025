from django import forms
from django.contrib.auth.models import User, Group
from .models import OT, Equipo, ManoDeObra, Tercero, ComentarioOT, Tarea, CategoriaTarea, Repuesto


class OTForm(forms.ModelForm):

    class Meta:
        model = OT
        fields = ['equipo','horometro', 'fecha_ingreso','estado', 'fecha_entrega', 'diagnostico_inicial']
        widgets = {
            'fecha_ingreso': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),
            'fecha_entrega': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),
        }
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # 🔒 Filtra el estado si el usuario no es administrativo
        if user and not user.groups.filter(name='Administrativo').exists():
            estado_field = self.fields['estado']
            estado_field.choices = [choice for choice in estado_field.choices if choice[0] != 'CERRADO']


class EquipoForm(forms.ModelForm):
    class Meta:
        model = Equipo
        fields = '__all__'
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtramos solo los usuarios que están en el grupo 'Cliente'
        clientes_group = Group.objects.get(name='Cliente')
        self.fields['cliente'].queryset = User.objects.filter(groups=clientes_group)
    def clean_patente(self):
        patente = self.cleaned_data.get('patente')
        if Equipo.objects.filter(patente__iexact=patente).exists():
            raise forms.ValidationError("La patente ya está registrada.")
        return patente    

class ManoDeObraForm(forms.ModelForm):
    class Meta:
        model = ManoDeObra
        fields = '__all__'
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ejemplo: Filtrar usuarios que NO están en el grupo 'Cliente'
        clientes_group = Group.objects.get(name='Cliente')
        self.fields['usuario'].queryset = User.objects.exclude(groups=clientes_group)
    

class TerceroForm(forms.ModelForm):
    class Meta:
        model = Tercero
        fields = '__all__'


class ComentarioOTForm(forms.ModelForm):
    class Meta:
        model = ComentarioOT
        fields = ['texto']
        widgets = {
            'texto': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Escribe un comentario...'}),
        }
        labels = {
            'texto': '',
        }


class TareaForm(forms.ModelForm):
    tercero_realizador = forms.ModelChoiceField(
        queryset=Tercero.objects.none(),
        required=False,
        label="Seleccionar tercero que realizó la tarea"
    )

    class Meta:
        model = Tarea
        fields = ['categoria','descripcion', 'horas_estimadas', 'situacion', 'tercero_realizador', 'fecha_realizada','valor_hora','valor_total']
        widgets = {
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control'}),
            'situacion': forms.Select(attrs={'class': 'form-select'}),
            'horas_estimadas': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'valor_hora': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
                'placeholder': 'Ej: 25000'
            }),
            'valor_total': forms.NumberInput(attrs={
                'class': 'form-control',
                'readonly': True,  # 👈 no editable
                'style': 'background-color: #f8f9fa;'  # 👈 se ve más claro
            }),
            'fecha_realizada': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'}
            ),
        }

    def __init__(self, *args, **kwargs):
        # Recibimos parámetros extra
        ocultar_situacion = kwargs.pop('ocultar_situacion', False)
        ot = kwargs.pop('ot', None)  # recibimos la OT desde la view
        super().__init__(*args, **kwargs)

        # Ocultar el campo 'situacion' si es necesario
        if ocultar_situacion and 'situacion' in self.fields:
            self.fields.pop('situacion')

        # Filtrar el queryset de terceros según la OT
        if ot:
            self.fields['tercero_realizador'].queryset = ot.terceros.all()

        # Ocultar campo tercero si la tarea no es "Realizada por Tercero"
        situacion_actual = None
        if self.instance and self.instance.pk:  # estamos editando
            situacion_actual = self.instance.situacion
        elif 'situacion' in self.initial:  # inicializamos con datos del POST
            situacion_actual = self.initial.get('situacion')

        if situacion_actual != 'Realizada por Tercero':
            self.fields['tercero_realizador'].widget = forms.HiddenInput()

class AsignarTerceroForm(forms.ModelForm):
    terceros = forms.ModelMultipleChoiceField(
        queryset=Tercero.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        label="Selecciona los terceros a asignar"
    )

    class Meta:
        model = OT
        fields = ['terceros']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['terceros'].required = False


class CategoriaTareaForm(forms.ModelForm):
    class Meta:
        model = CategoriaTarea
        fields = ['nombre']
        labels = {'nombre': 'Nombre de la categoría'}
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Motor, Electricidad, Estructura...'})
        }


class RepuestoForm(forms.ModelForm):
    class Meta:
        model = Repuesto
        fields = ['nombre', 'cantidad', 'valor_compra', 'factor', 'entregado','proveedor']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'valor_compra': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'factor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'entregado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'proveedor': forms.TextInput(attrs={'class': 'form-control'}),
        }