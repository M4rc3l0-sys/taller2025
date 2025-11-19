from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import F
from django.core.paginator import Paginator
from django.utils import timezone
from django.http import HttpResponseForbidden
from datetime import date

from .models import OTM, TareaOTM, MaterialOTM, ComentarioOTM
from .forms import OTMForm, TareaOTMForm, MaterialOTMForm, ComentarioOTMForm


@login_required
def dashboard_otm(request):
    sort = request.GET.get('sort', 'id')
    direction = request.GET.get('direction', 'asc')

    valid_fields = ['id', 'nombre_trabajo', 'fecha_ingreso', 'fecha_termino', 'estado', 'cliente__username']
    if sort not in valid_fields:
        sort = 'id'

    order_by = F(sort).asc(nulls_last=True) if direction == 'asc' else F(sort).desc(nulls_last=True)
    otms = OTM.objects.exclude(estado='CERRADO').order_by(order_by)

    success_message = None
    form_submitted = None
    tiene_rol = request.user.groups.exists()

    es_cliente = request.user.groups.filter(name='Cliente').exists()
    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    es_ayudante = request.user.groups.filter(name='Ayudante').exists()

    if es_cliente:
        otms = otms.filter(cliente=request.user)
        tiene_rol = True
    elif es_admin or es_mecanico or es_ayudante:
        tiene_rol = True
    else:
        otms = OTM.objects.none()
        tiene_rol = False

    if request.method == 'POST' and 'submit_otm' in request.POST:
        otm_form = OTMForm(request.POST, user=request.user)
        form_submitted = 'otm'
        if otm_form.is_valid():
            otm = otm_form.save(commit=False)
            if es_cliente:
                otm.cliente = request.user
            else:
                otm.cliente = otm_form.cleaned_data.get('cliente')
            otm.save()
            messages.success(request, f'OTM #{otm.id} creada correctamente.')
            return redirect('dashboard_otm')
    else:
        otm_form = OTMForm(user=request.user)

    paginator = Paginator(otms, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    for otm in page_obj:
        otm.dias_restantes = (otm.fecha_termino - date.today()).days if otm.fecha_termino else None

    context = {
        'page_obj': page_obj,
        'otm_form': otm_form,
        'success_message': success_message,
        'form_submitted': form_submitted,
        'tiene_rol': tiene_rol,
        'es_cliente': es_cliente,
        'es_admin': es_admin,
        'es_mecanico': es_mecanico,
        'es_ayudante': es_ayudante,
        'sort': sort,
        'direction': direction,
    }
    return render(request, 'otm/dashboard_otm.html', context)

@login_required
def otm_detalle(request, otm_id):
    otm = get_object_or_404(OTM, id=otm_id)
    comentarios = otm.comentarios.all().order_by('-creado_en')

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_editar = es_mecanico or es_admin

    # Form de comentario (funciona normal, NO popup)
    comentario_form = ComentarioOTMForm()

    # -------------------------
    # POST: guardar comentario normal
    # -------------------------
    if request.method == 'POST' and 'guardar_comentario' in request.POST:
        comentario_form = ComentarioOTMForm(request.POST)
        if comentario_form.is_valid():
            c = comentario_form.save(commit=False)
            c.otm = otm
            c.usuario = request.user
            c.save()
            return redirect('otm_detalle', otm_id=otm.id)

    # -------------------------
    # POST: editar OTM desde popup
    # -------------------------
    if request.method == 'POST' and 'editar_otm_popup' in request.POST:
        form_editar = OTMForm(request.POST, instance=otm, user=request.user)
        if form_editar.is_valid():
            obj = form_editar.save(commit=False)

            # Mantener lógica original
            if request.user.groups.filter(name='Cliente').exists():
                obj.cliente = otm.cliente
            else:
                obj.cliente = form_editar.cleaned_data.get('cliente') or otm.cliente

            obj.save()
            return redirect('otm_detalle', otm_id=otm.id)

    else:
        form_editar = OTMForm(instance=otm, user=request.user)

    # -------------------------
    # POST: eliminar OTM desde popup
    # -------------------------
    if request.method == 'POST' and 'eliminar_otm_popup' in request.POST:
        otm.delete()
        messages.success(request, 'OTM eliminada exitosamente.')
        return redirect('dashboard_otm')

    # -------------------------
    # Render normal
    # -------------------------
    return render(request, 'otm/otm_detalle.html', {
        'otm': otm,
        'comentarios': comentarios,
        'form': comentario_form,
        'form_editar': form_editar,
        'es_admin': es_admin,
        'puede_editar': puede_editar,
    })


@login_required
def editar_otm(request, otm_id):
    otm = get_object_or_404(OTM, id=otm_id)
    if request.method == 'POST':
        form = OTMForm(request.POST, instance=otm, user=request.user)
        if form.is_valid():
            obj = form.save(commit=False)
            if request.user.groups.filter(name='Cliente').exists():
                obj.cliente = otm.cliente
            else:
                obj.cliente = form.cleaned_data.get('cliente') or otm.cliente
            obj.save()
            return redirect('otm_detalle', otm_id=otm.id)
    else:
        form = OTMForm(instance=otm, user=request.user)
    return render(request, 'otm/editar_otm.html', {'form': form, 'otm': otm})


@login_required
def eliminar_otm(request, otm_id):
    otm = get_object_or_404(OTM, id=otm_id)
    if request.method == 'POST':
        otm.delete()
        messages.success(request, 'OTM eliminada exitosamente.')
        return redirect('dashboard_otm')
    return render(request, 'otm/eliminar_otm.html', {'otm': otm})


@login_required
def tareas_otm(request, otm_id):
    otm = get_object_or_404(OTM, id=otm_id)
    tareas = otm.tareas.order_by('id')

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_marcar = es_mecanico or es_admin

    form = TareaOTMForm(request.POST or None)

    if request.method == 'POST':
        if 'agregar_tarea' in request.POST and form.is_valid():
            t = form.save(commit=False)
            t.otm = otm
            t.save()
            return redirect('tareas_otm', otm_id=otm.id)

    total = tareas.count()
    realizadas = tareas.filter(situacion='Realizada').count()
    porcentaje = int((realizadas / total) * 100) if total else 0

    return render(request, 'otm/tareas_otm.html', {
        'otm': otm,
        'tareas': tareas,
        'form': form,
        'puede_marcar': puede_marcar,
        'porcentaje': porcentaje,
    })


@login_required
def marcar_tarea_realizada_otm(request, tarea_id):
    tarea = get_object_or_404(TareaOTM, id=tarea_id)
    tarea.situacion = 'Realizada'
    tarea.fecha_realizada = timezone.now()
    tarea.responsable_realizada = request.user
    tarea.save()
    return redirect('tareas_otm', otm_id=tarea.otm.id)


@login_required
def editar_tarea_otm(request, tarea_id):
    tarea = get_object_or_404(TareaOTM, id=tarea_id)
    if request.method == 'POST':
        form = TareaOTMForm(request.POST, instance=tarea)
        if form.is_valid():
            form.save()
            return redirect('tareas_otm', otm_id=tarea.otm.id)
    else:
        form = TareaOTMForm(instance=tarea)
    return render(request, 'otm/editar_tarea_otm.html', {'form': form, 'tarea': tarea})


@login_required
def eliminar_tarea_otm(request, tarea_id):
    tarea = get_object_or_404(TareaOTM, id=tarea_id)
    otm_id = tarea.otm.id
    tarea.delete()
    return redirect('tareas_otm', otm_id=otm_id)


@login_required
def materiales_otm(request, otm_id):
    otm = get_object_or_404(OTM, id=otm_id)
    materiales = otm.materiales.all().order_by('id')

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_entregar = es_admin or es_mecanico

    form = MaterialOTMForm(request.POST or None)

    if request.method == 'POST':
        if 'agregar_material' in request.POST and form.is_valid():
            m = form.save(commit=False)
            m.otm = otm
            m.save()
            return redirect('materiales_otm', otm_id=otm.id)

    total_general = sum(m.valor_total or 0 for m in materiales)

    return render(request, 'otm/materiales_otm.html', {
        'otm': otm,
        'materiales': materiales,
        'form': form,
        'total_general': total_general,
        'puede_entregar': puede_entregar,
    })


@login_required
def entregar_material_otm(request, material_id):
    material = get_object_or_404(MaterialOTM, id=material_id)
    material.entregado = True
    material.fecha_entrega = timezone.now()
    material.responsable_entrega = request.user
    material.save()
    return redirect('materiales_otm', otm_id=material.otm.id)


@login_required
def editar_material_otm(request, material_id):
    material = get_object_or_404(MaterialOTM, id=material_id)
    if request.method == 'POST':
        form = MaterialOTMForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            return redirect('materiales_otm', otm_id=material.otm.id)
    else:
        form = MaterialOTMForm(instance=material)
    return render(request, 'otm/editar_material_otm.html', {'form': form, 'material': material})


@login_required
def eliminar_material_otm(request, material_id):
    material = get_object_or_404(MaterialOTM, id=material_id)
    otm_id = material.otm.id
    material.delete()
    return redirect('materiales_otm', otm_id=otm_id)


@login_required
def resumen_otm(request, otm_id):
    otm = get_object_or_404(OTM, id=otm_id)
    tareas = otm.tareas.all().order_by('id')
    materiales = otm.materiales.all().order_by('id')

    total_tareas = sum(t.valor_total or 0 for t in tareas)
    total_materiales = sum(m.valor_total or 0 for m in materiales)
    total_general = (total_tareas or 0) + (total_materiales or 0)  

    return render(request, 'otm/resumen_otm.html', {
        'otm': otm,
        'tareas': tareas,
        'materiales': materiales,
        'total_tareas': total_tareas,
        'total_materiales': total_materiales,
        'total_general': total_general,
    })


@login_required
def otm_cerradas(request):
    sort = request.GET.get('sort', 'id')
    direction = request.GET.get('direction', 'asc')

    valid_fields = ['id', 'nombre_trabajo', 'fecha_ingreso', 'fecha_termino', 'estado', 'cliente__username']
    if sort not in valid_fields:
        sort = 'id'

    order_by = F(sort).asc(nulls_last=True) if direction == 'asc' else F(sort).desc(nulls_last=True)

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    if not es_admin:
        return HttpResponseForbidden("Solo los usuarios administrativos pueden ver las OTM cerradas.")

    otms = OTM.objects.filter(estado='CERRADO').order_by(order_by)

    paginator = Paginator(otms, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'otm/otm_cerradas.html', {
        'page_obj': page_obj,
        'sort': sort,
        'direction': direction,
    })