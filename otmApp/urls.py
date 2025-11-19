from django.urls import path
from . import views

urlpatterns = [
    path('otm/dashboard/', views.dashboard_otm, name='dashboard_otm'),
    path('otm/<int:otm_id>/', views.otm_detalle, name='otm_detalle'),
    path('otm/<int:otm_id>/editar/', views.editar_otm, name='editar_otm'),
    path('otm/<int:otm_id>/eliminar/', views.eliminar_otm, name='eliminar_otm'),

    path('otm/<int:otm_id>/tareas/', views.tareas_otm, name='tareas_otm'),
    path('otm/tarea/<int:tarea_id>/editar/', views.editar_tarea_otm, name='editar_tarea_otm'),
    path('otm/tarea/<int:tarea_id>/eliminar/', views.eliminar_tarea_otm, name='eliminar_tarea_otm'),
    path('otm/tarea/<int:tarea_id>/realizada/', views.marcar_tarea_realizada_otm, name='marcar_tarea_realizada_otm'),

    path('otm/<int:otm_id>/materiales/', views.materiales_otm, name='materiales_otm'),
    path('otm/material/<int:material_id>/editar/', views.editar_material_otm, name='editar_material_otm'),
    path('otm/material/<int:material_id>/eliminar/', views.eliminar_material_otm, name='eliminar_material_otm'),
    path('otm/material/<int:material_id>/entregar/', views.entregar_material_otm, name='entregar_material_otm'),

    path('otm/<int:otm_id>/resumen/', views.resumen_otm, name='resumen_otm'),
    path('otm/cerradas/', views.otm_cerradas, name='otm_cerradas'),
]