from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import F
from django.core.paginator import Paginator
from django.utils import timezone
from django.http import HttpResponseForbidden
from datetime import date

from .models import OTC, TareaOTC, MaterialOTC, ComentarioOTC
from .forms import OTCForm, TareaOTCForm, MaterialOTCForm, ComentarioOTCForm


@login_required
def dashboard_otc(request): 
    sort = request.GET.get('sort', 'id')
    direction = request.GET.get('direction', 'asc')
 
    valid_fields = ['id', 'nombre', 'fecha_ingreso', 'fecha_termino', 'estado', 'cliente__username']
    if sort not in valid_fields:
        sort = 'id'

    order_by = F(sort).asc(nulls_last=True) if direction == 'asc' else F(sort).desc(nulls_last=True)
    otcs = OTC.objects.exclude(estado='CERRADO').order_by(order_by)

    success_message = None
    form_submitted = None
    tiene_rol = request.user.groups.exists()

    es_cliente = request.user.groups.filter(name='Cliente').exists()
    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    es_ayudante = request.user.groups.filter(name='Ayudante').exists()

    if es_cliente:
        otcs = otcs.filter(cliente=request.user)
        tiene_rol = True
    elif es_admin or es_mecanico or es_ayudante:
        tiene_rol = True
    else:
        otcs = OTC.objects.none()
        tiene_rol = False

    if request.method == 'POST' and 'submit_otc' in request.POST:
        otc_form = OTCForm(request.POST, user=request.user)
        form_submitted = 'otc'
        if otc_form.is_valid():
            otc = otc_form.save(commit=False)
            if es_cliente:
                otc.cliente = request.user
            else:
                otc.cliente = otc_form.cleaned_data.get('cliente')
            otc.save()
            messages.success(request, f'OTC #{otc.id} creada correctamente.')
            return redirect('dashboard_otc')
    else:
        otc_form = OTCForm(user=request.user)

    paginator = Paginator(otcs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    for otc in page_obj:
        otc.dias_restantes = (otc.fecha_termino - date.today()).days if otc.fecha_termino else None

    context = {
        'page_obj': page_obj,
        'otc_form': otc_form,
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
    return render(request, 'otc/dashboard_otc.html', context)

@login_required
def otc_detalle(request, otc_id):
    otc = get_object_or_404(OTC, id=otc_id)
    comentarios = otc.comentarios.all().order_by('-creado_en')

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_editar = es_mecanico or es_admin

    # Form normal de comentario
    comentario_form = ComentarioOTCForm()

    # -------------------------
    # POST: Guardar comentario normal
    # -------------------------
    if request.method == 'POST' and 'guardar_comentario' in request.POST:
        comentario_form = ComentarioOTCForm(request.POST)
        if comentario_form.is_valid():
            c = comentario_form.save(commit=False)
            c.otc = otc
            c.usuario = request.user
            c.save()
            return redirect('otc_detalle', otc_id=otc.id)

    # -------------------------
    # POST: Editar OTC desde popup
    # -------------------------
    if request.method == 'POST' and 'editar_otc_popup' in request.POST:
        form_editar = OTCForm(request.POST, instance=otc, user=request.user)
        if form_editar.is_valid():
            obj = form_editar.save(commit=False)

            # Mantener lógica original
            if request.user.groups.filter(name='Cliente').exists():
                obj.cliente = otc.cliente
            else:
                obj.cliente = form_editar.cleaned_data.get('cliente') or otc.cliente

            obj.save()
            return redirect('otc_detalle', otc_id=otc.id)
    else:
        form_editar = OTCForm(instance=otc, user=request.user)

    # -------------------------
    # POST: Eliminar OTC desde popup
    # -------------------------
    if request.method == 'POST' and 'eliminar_otc_popup' in request.POST:
        otc.delete()
        messages.success(request, 'OTC eliminada exitosamente.')
        return redirect('dashboard_otc')

    # -------------------------
    # Render final
    # -------------------------
    return render(request, 'otc/otc_detalle.html', {
        'otc': otc,
        'comentarios': comentarios,
        'form': comentario_form,
        'form_editar': form_editar,
        'es_admin': es_admin,
        'puede_editar': puede_editar,
    })

@login_required
def editar_otc(request, otc_id):
    otc = get_object_or_404(OTC, id=otc_id)
    if request.method == 'POST':
        form = OTCForm(request.POST, instance=otc, user=request.user)
        if form.is_valid():
            obj = form.save(commit=False)
            if request.user.groups.filter(name='Cliente').exists():
                obj.cliente = otc.cliente
            else:
                obj.cliente = form.cleaned_data.get('cliente') or otc.cliente
            obj.save()
            return redirect('otc_detalle', otc_id=otc.id)
    else:
        form = OTCForm(instance=otc, user=request.user)
    return render(request, 'otc/editar_otc.html', {'form': form, 'otc': otc})


@login_required
def eliminar_otc(request, otc_id):
    otc = get_object_or_404(OTC, id=otc_id)
    if request.method == 'POST':
        otc.delete()
        messages.success(request, 'OTC eliminada exitosamente.')
        return redirect('dashboard_otc')
    return render(request, 'otc/eliminar_otc.html', {'otc': otc})


@login_required
def tareas_otc(request, otc_id):
    otc = get_object_or_404(OTC, id=otc_id)
    tareas = otc.tareas.order_by('id')

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_marcar = es_mecanico or es_admin

    form = TareaOTCForm(request.POST or None)

    if request.method == 'POST':
        if 'agregar_tarea' in request.POST and form.is_valid():
            t = form.save(commit=False)
            t.otc = otc
            t.save()
            return redirect('tareas_otc', otc_id=otc.id)

    total = tareas.count()
    realizadas = tareas.filter(situacion='Realizada').count()
    porcentaje = int((realizadas / total) * 100) if total else 0

    return render(request, 'otc/tareas_otc.html', {
        'otc': otc,
        'tareas': tareas,
        'form': form,
        'puede_marcar': puede_marcar,
        'porcentaje': porcentaje,
    })


@login_required
def marcar_tarea_realizada_otc(request, tarea_id):
    tarea = get_object_or_404(TareaOTC, id=tarea_id)
    tarea.situacion = 'Realizada'
    tarea.fecha_realizada = timezone.now()
    tarea.responsable_realizada = request.user
    tarea.save()
    return redirect('tareas_otc', otc_id=tarea.otc.id)


@login_required
def editar_tarea_otc(request, tarea_id):
    tarea = get_object_or_404(TareaOTC, id=tarea_id)
    if request.method == 'POST':
        form = TareaOTCForm(request.POST, instance=tarea)
        if form.is_valid():
            form.save()
            return redirect('tareas_otc', otc_id=tarea.otc.id)
    else:
        form = TareaOTCForm(instance=tarea)
    return render(request, 'otc/editar_tarea_otc.html', {'form': form, 'tarea': tarea})


@login_required
def eliminar_tarea_otc(request, tarea_id):
    tarea = get_object_or_404(TareaOTC, id=tarea_id)
    otc_id = tarea.otc.id
    tarea.delete()
    return redirect('tareas_otc', otc_id=otc_id)


@login_required
def materiales_otc(request, otc_id):
    otc = get_object_or_404(OTC, id=otc_id)
    materiales = otc.materiales.all().order_by('id')

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_entregar = es_admin or es_mecanico

    form = MaterialOTCForm(request.POST or None)

    if request.method == 'POST':
        if 'agregar_material' in request.POST and form.is_valid():
            m = form.save(commit=False)
            m.otc = otc
            m.save()
            return redirect('materiales_otc', otc_id=otc.id)

    total_general = sum(m.valor_total or 0 for m in materiales)

    return render(request, 'otc/materiales_otc.html', {
        'otc': otc,
        'materiales': materiales,
        'form': form,
        'total_general': total_general,
        'puede_entregar': puede_entregar,
    })


@login_required
def entregar_material_otc(request, material_id):
    material = get_object_or_404(MaterialOTC, id=material_id)
    material.entregado = True
    material.fecha_entrega = timezone.now()
    material.responsable_entrega = request.user
    material.save()
    return redirect('materiales_otc', otc_id=material.otc.id)


@login_required
def editar_material_otc(request, material_id):
    material = get_object_or_404(MaterialOTC, id=material_id)
    if request.method == 'POST':
        form = MaterialOTCForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            return redirect('materiales_otc', otc_id=material.otc.id)
    else:
        form = MaterialOTCForm(instance=material)
    return render(request, 'otc/editar_material_otc.html', {'form': form, 'material': material})


@login_required
def eliminar_material_otc(request, material_id):
    material = get_object_or_404(MaterialOTC, id=material_id)
    otc_id = material.otc.id
    material.delete()
    return redirect('materiales_otc', otc_id=otc_id)


@login_required
def resumen_otc(request, otc_id):
    otc = get_object_or_404(OTC, id=otc_id)
    tareas = otc.tareas.all().order_by('id')
    materiales = otc.materiales.all().order_by('id')

    total_tareas = sum(t.valor_total or 0 for t in tareas)
    total_materiales = sum(m.valor_total or 0 for m in materiales)
    total_general = (total_tareas or 0) + (total_materiales or 0)

    return render(request, 'otc/resumen_otc.html', {
        'otc': otc,
        'tareas': tareas,
        'materiales': materiales,
        'total_tareas': total_tareas,
        'total_materiales': total_materiales,
        'total_general': total_general,
    })


@login_required
def otc_cerradas(request):
    sort = request.GET.get('sort', 'id')
    direction = request.GET.get('direction', 'asc')

    valid_fields = ['id', 'nombre', 'fecha_ingreso', 'fecha_termino', 'estado', 'cliente__username']
    if sort not in valid_fields:
        sort = 'id'

    order_by = F(sort).asc(nulls_last=True) if direction == 'asc' else F(sort).desc(nulls_last=True)

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    if not es_admin:
        return HttpResponseForbidden("Solo los usuarios administrativos pueden ver las OTC cerradas.")

    otcs = OTC.objects.filter(estado='CERRADO').order_by(order_by)

    paginator = Paginator(otcs, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'otc/otc_cerradas.html', {
        'page_obj': page_obj,
        'sort': sort,
        'direction': direction,
    })