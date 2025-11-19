from django import forms
from django.contrib.auth.models import User, Group
from .models import OTM, TareaOTM, MaterialOTM, ComentarioOTM

class OTMForm(forms.ModelForm):
    class Meta:
        model = OTM
        fields = [
            'nombre_trabajo',
            'fecha_ingreso',
            'fecha_termino',
            'estado',
            'cliente',
            'diagnostico_inicial',
        ]
        labels = {
            'diagnostico_inicial': 'Detalle Adicional',
        }
        widgets = {
            'fecha_ingreso': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'fecha_termino': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'diagnostico_inicial': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user and not user.groups.filter(name='Administrativo').exists():
            estado_field = self.fields['estado']
            estado_field.choices = [c for c in estado_field.choices if c[0] != 'CERRADO']

        if user and user.groups.filter(name='Cliente').exists():
            self.fields.pop('cliente', None)
        else:
            try:
                clientes_group = Group.objects.get(name='Cliente')
                self.fields['cliente'].queryset = User.objects.filter(groups=clientes_group)
            except Group.DoesNotExist:
                self.fields['cliente'].queryset = User.objects.none()


class ComentarioOTMForm(forms.ModelForm):
    class Meta:
        model = ComentarioOTM
        fields = ['texto']
        widgets = {'texto': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Escribe una actualización…'})}
        labels = {'texto': ''}


class TareaOTMForm(forms.ModelForm):
    class Meta:
        model = TareaOTM
        fields = ['descripcion', 'horas', 'valor_hora', 'situacion']
        widgets = {
            'descripcion': forms.TextInput(attrs={'class': 'form-control'}),
            'horas': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}),
            'valor_hora': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '1'}),
            'situacion': forms.Select(attrs={'class': 'form-select'}),
        }


class MaterialOTMForm(forms.ModelForm):
    class Meta:
        model = MaterialOTM
        fields = ['id', 'nombre', 'cantidad', 'valor_unitario', 'factor', 'entregado']
        widgets = { 
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'valor_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'factor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'entregado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }