from django.contrib import admin
from .models import OTM, TareaOTM, MaterialOTM, ComentarioOTM

@admin.register(OTM)
class OTMAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre_trabajo', 'cliente', 'estado', 'fecha_ingreso', 'fecha_termino')
    list_filter = ('estado', 'fecha_ingreso', 'fecha_termino')
    search_fields = ('nombre_trabajo', 'cliente__username')

@admin.register(TareaOTM)
class TareaOTMAdmin(admin.ModelAdmin):
    list_display = ('id', 'otm', 'descripcion', 'situacion', 'valor_total')
    list_filter = ('situacion',)
    search_fields = ('descripcion',)

@admin.register(MaterialOTM)
class MaterialOTMAdmin(admin.ModelAdmin):
    list_display = ('id', 'otm', 'nombre', 'cantidad', 'valor_unitario', 'factor', 'valor_total', 'entregado')
    list_filter = ('entregado',)
    search_fields = ('nombre',)

@admin.register(ComentarioOTM)
class ComentarioOTMAdmin(admin.ModelAdmin):
    list_display = ('id', 'otm', 'usuario', 'creado_en')
    search_fields = ('texto', 'usuario__username')