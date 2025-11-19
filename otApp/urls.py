from django.urls import path
from . import views

urlpatterns = [
    path('dashboard', views.dashboard, name='dashboard'),
    path('ot/<int:ot_id>/', views.ot_detalle, name='ot_detalle'),
    path('ot/<int:ot_id>/editar/', views.editar_ot, name='editar_ot'),
    path('ot/<int:ot_id>/eliminar/', views.eliminar_ot, name='eliminar_ot'),
    path('ot/<int:ot_id>/tareas/', views.tareas_ot, name='tareas_ot'),
    path('tarea/<int:tarea_id>/realizada/', views.marcar_tarea_realizada, name='marcar_tarea_realizada'),
    path('tareas/<int:tarea_id>/editar/', views.editar_tarea, name='editar_tarea'),
    path('tareas/<int:tarea_id>/eliminar/', views.eliminar_tarea, name='eliminar_tarea'),
    path('ot/<int:ot_id>/terceros/', views.terceros_ot, name='terceros_ot'),
    path('terceros/', views.listado_terceros, name='listado_terceros'),
    path('ot/<int:ot_id>/asignar-terceros/', views.asignar_terceros_ot, name='asignar_terceros_ot'),
    path('ot/<int:ot_id>/plantilla/', views.aplicar_plantilla_ot, name='aplicar_plantilla_ot'),
    path('categorias/<int:categoria_id>/editar/', views.editar_categoria, name='editar_categoria'),
    path('categorias/<int:categoria_id>/eliminar/', views.eliminar_categoria, name='eliminar_categoria'),
    path('ot/<int:ot_id>/repuestos/', views.repuestos_ot, name='repuestos_ot'),
    path('repuesto/<int:repuesto_id>/entregar/', views.entregar_repuesto, name='entregar_repuesto'),
    path('repuestos/<int:repuesto_id>/editar/', views.editar_repuesto, name='editar_repuesto'),
    path('repuestos/<int:repuesto_id>/eliminar/', views.eliminar_repuesto, name='eliminar_repuesto'),
    path('ot/<int:ot_id>/resumen/', views.resumen_ot, name='resumen_ot'),
    path('ot/cerradas/', views.ot_cerradas, name='ots_cerradas'),
    
]
