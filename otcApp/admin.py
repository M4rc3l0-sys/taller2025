from django.contrib import admin
from .models import OTC, TareaOTC, MaterialOTC, ComentarioOTC


@admin.register(OTC)
class OTCAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'cliente', 'marca', 'modelo', 'horometro', 'estado', 'fecha_ingreso', 'fecha_termino')
    list_filter = ('estado', 'fecha_ingreso', 'fecha_termino', 'marca', 'modelo')
    search_fields = ('nombre', 'cliente__username', 'marca', 'modelo')


@admin.register(TareaOTC)
class TareaOTCAdmin(admin.ModelAdmin):
    list_display = ('id', 'otc', 'descripcion', 'situacion', 'valor_total')
    list_filter = ('situacion',)
    search_fields = ('descripcion',)


@admin.register(MaterialOTC)
class MaterialOTCAdmin(admin.ModelAdmin):
    list_display = ('id', 'otc', 'nombre', 'cantidad', 'valor_unitario', 'factor', 'valor_total', 'entregado')
    list_filter = ('entregado',)
    search_fields = ('nombre',)


@admin.register(ComentarioOTC)
class ComentarioOTCAdmin(admin.ModelAdmin):
    list_display = ('id', 'otc', 'usuario', 'creado_en')
    search_fields = ('texto', 'usuario__username')
