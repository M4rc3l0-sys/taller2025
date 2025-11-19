from django.urls import path
from . import views

urlpatterns = [
    path('otc/dashboard/', views.dashboard_otc, name='dashboard_otc'),
    path('otc/<int:otc_id>/', views.otc_detalle, name='otc_detalle'),
    path('otc/<int:otc_id>/editar/', views.editar_otc, name='editar_otc'),
    path('otc/<int:otc_id>/eliminar/', views.eliminar_otc, name='eliminar_otc'),

    path('otc/<int:otc_id>/tareas/', views.tareas_otc, name='tareas_otc'),
    path('otc/tarea/<int:tarea_id>/editar/', views.editar_tarea_otc, name='editar_tarea_otc'),
    path('otc/tarea/<int:tarea_id>/eliminar/', views.eliminar_tarea_otc, name='eliminar_tarea_otc'),
    path('otc/tarea/<int:tarea_id>/realizada/', views.marcar_tarea_realizada_otc, name='marcar_tarea_realizada_otc'),

    path('otc/<int:otc_id>/materiales/', views.materiales_otc, name='materiales_otc'),
    path('otc/material/<int:material_id>/editar/', views.editar_material_otc, name='editar_material_otc'),
    path('otc/material/<int:material_id>/eliminar/', views.eliminar_material_otc, name='eliminar_material_otc'),
    path('otc/material/<int:material_id>/entregar/', views.entregar_material_otc, name='entregar_material_otc'),

    path('otc/<int:otc_id>/resumen/', views.resumen_otc, name='resumen_otc'),
    path('otc/cerradas/', views.otc_cerradas, name='otc_cerradas'),
]