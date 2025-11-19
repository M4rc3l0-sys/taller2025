import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

def validar_rut(rut):
    rut = rut.replace('.', '').replace('-', '').upper()
    if not re.match(r'^\d{7,8}[0-9K]$', rut):
        return False

    cuerpo = rut[:-1]
    dv = rut[-1]

    multiplo = 2
    suma = 0
    for digit in reversed(cuerpo):
        suma += int(digit) * multiplo
        multiplo = multiplo + 1 if multiplo < 7 else 2

    dv_esperado = 11 - (suma % 11)
    if dv_esperado == 11:
        dv_calculado = '0'
    elif dv_esperado == 10:
        dv_calculado = 'K'
    else:
        dv_calculado = str(dv_esperado)

    return dv == dv_calculado

class RegistroForm(UserCreationForm):
    rut = forms.CharField(label="RUT", max_length=12, help_text="Ej: 12345678-9 o 12.345.678-9")
    first_name = forms.CharField(label="Nombre", max_length=30)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('rut', 'first_name', 'email', 'password1', 'password2')

    def clean_rut(self):
        rut = self.cleaned_data['rut']
        rut_limpio = rut.replace('.', '').replace('-', '').upper()

        if not validar_rut(rut):
            raise forms.ValidationError("RUT inválido")

        if User.objects.filter(username=rut_limpio).exists():
            raise forms.ValidationError("Este RUT ya está registrado")

        return rut_limpio

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['rut'].replace('.', '').replace('-', '').upper()
        user.first_name = self.cleaned_data['first_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
