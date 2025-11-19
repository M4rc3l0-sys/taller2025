from django.contrib import admin

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Equipo, OT, ManoDeObra, Tercero, Tarea, PlantillaOT, PlantillaTarea


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ('patente', 'marca', 'modelo', 'cliente')
    search_fields = ('patente', 'marca', 'modelo')
    list_filter = ('marca', 'cliente')


class ManoDeObraInline(admin.TabularInline):
    model = ManoDeObra
    extra = 1




@admin.register(OT)
class OTAdmin(admin.ModelAdmin):
    list_display = ('id', 'equipo', 'cliente', 'fecha_ingreso', 'estado', 'fecha_entrega')
    list_filter = ('estado', 'fecha_ingreso', 'fecha_entrega')
    search_fields = ('equipo__patente', 'cliente__nombre')
    inlines = [ManoDeObraInline]


@admin.register(ManoDeObra)
class ManoDeObraAdmin(admin.ModelAdmin):
    list_display = ('ot', 'usuario', 'horas_trabajadas')
    list_filter = ('usuario',)
    search_fields = ('usuario__username', 'ot__id')


@admin.register(Tercero)
class TerceroAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'servicio', 'pago')
    search_fields = ('nombre', 'servicio')
    list_filter = ('nombre',)


def mostrar_grupos(obj):
    return ", ".join([group.name for group in obj.groups.all()])
mostrar_grupos.short_description = 'Rol'

# Creamos una clase personalizada del UserAdmin
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'first_name', 'email', mostrar_grupos, 'is_staff')

# Desregistramos el User original
admin.site.unregister(User)
# Registramos el personalizado
admin.site.register(User, CustomUserAdmin)


class TareaAdmin(admin.ModelAdmin):
    list_display = ('id', 'descripcion', 'situacion', 'horas_estimadas', 'ot', 'responsable_realizada')
    list_filter = ('situacion', 'ot')
    search_fields = ('descripcion',)

admin.site.register(Tarea, TareaAdmin)

# Inline para mostrar las tareas dentro de la plantilla
class PlantillaTareaInline(admin.TabularInline):
    model = PlantillaTarea
    extra = 1  # cuántas filas vacías aparecerán al crear una plantilla
    fields = ('descripcion', 'horas_estimadas')
    # Puedes agregar más campos si tu modelo los tiene

# Registro de la plantilla con las tareas inline
@admin.register(PlantillaOT)
class PlantillaOTAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    inlines = [PlantillaTareaInline]