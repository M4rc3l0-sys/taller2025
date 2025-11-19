from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.urls import reverse
from .forms import OTForm, EquipoForm, ManoDeObraForm, TerceroForm, ComentarioOTForm, TareaForm, AsignarTerceroForm, CategoriaTareaForm, RepuestoForm
from .models import OT, Tarea, Tercero, PlantillaOT, CategoriaTarea, Repuesto
from django.http import HttpResponseForbidden
from django.utils import timezone
from datetime import date
from django.core.paginator import Paginator


@login_required
def home(request):
    return render(request, 'index.html')


@login_required
def dashboard(request):
    sort = request.GET.get('sort', 'id')
    direction = request.GET.get('direction', 'asc')

    valid_fields = ['id', 'fecha_ingreso', 'fecha_entrega', 'estado', 'cliente__username', 'equipo__nombre']
    if sort not in valid_fields:
        sort = 'id'

    # Prefijo de orden
    order_by = F(sort).asc(nulls_last=True) if direction == 'asc' else F(sort).desc(nulls_last=True)

    # 🔹 Base queryset: excluir OTs cerradas
    ots = OT.objects.exclude(estado='CERRADO').order_by(order_by)

    success_message = None
    form_submitted = None
    tiene_rol = request.user.groups.exists()

    # Roles
    es_cliente = request.user.groups.filter(name='Cliente').exists()
    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    es_ayudante = request.user.groups.filter(name='Ayudante').exists()

    # 🔹 Filtros por rol
    if es_cliente:
        ots = ots.filter(cliente=request.user)
        tiene_rol = True
    elif es_admin or es_mecanico or es_ayudante:
        tiene_rol = True
    else:
        ots = OT.objects.none()
        tiene_rol = False

    # Paginación
    paginator = Paginator(ots, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Calcular días restantes
    for ot in page_obj:
        ot.dias_restantes = (ot.fecha_entrega - date.today()).days if ot.fecha_entrega else None

    # Formularios
    equipo_form = EquipoForm()
    ot_form = OTForm()
    mano_obra_form = ManoDeObraForm()
    tercero_form = TerceroForm()

    if request.method == 'POST':
        if 'submit_equipo' in request.POST:
            equipo_form = EquipoForm(request.POST)
            form_submitted = 'equipo'
            if equipo_form.is_valid():
                equipo_form.save()
                success_message = 'Equipo agregado exitosamente.'
                equipo_form = EquipoForm()
                last_page = paginator.num_pages
                return redirect(f'{reverse("dashboard")}?page={last_page}')

        elif 'submit_ot' in request.POST:
            ot_form = OTForm(request.POST)
            form_submitted = 'ot'
            if ot_form.is_valid():
                ot = ot_form.save(commit=False)
                ot.cliente = ot.equipo.cliente
                ot.save()
                success_message = 'OT agregada exitosamente.'
                ot_form = OTForm()
                last_page = paginator.num_pages
                return redirect(f'{reverse("dashboard")}?page={last_page}')

        elif 'submit_mano_obra' in request.POST:
            mano_obra_form = ManoDeObraForm(request.POST)
            form_submitted = 'mano_obra'
            if mano_obra_form.is_valid():
                mano_obra_form.save()
                success_message = 'Mano de obra agregada exitosamente.'
                mano_obra_form = ManoDeObraForm()
                last_page = paginator.num_pages
                return redirect(f'{reverse("dashboard")}?page={last_page}')

        elif 'submit_tercero' in request.POST:
            tercero_form = TerceroForm(request.POST)
            form_submitted = 'tercero'
            if tercero_form.is_valid():
                tercero_form.save()
                success_message = 'Tercero agregado exitosamente.'
                tercero_form = TerceroForm()
                last_page = paginator.num_pages
                return redirect(f'{reverse("dashboard")}?page={last_page}')

    context = {
        'page_obj': page_obj,
        'equipo_form': equipo_form,
        'ot_form': ot_form,
        'mano_obra_form': mano_obra_form,
        'tercero_form': tercero_form,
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

    return render(request, 'ot/dashboard.html', context)


@login_required
def ot_detalle(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)

    # Manejo seguro si no hay fecha_entrega
    dias_restantes = (ot.fecha_entrega - date.today()).days if ot.fecha_entrega else None

    comentarios = ot.comentarios.all().order_by('-creado_en')

    es_admin = request.user.groups.filter(name='Administrativo').exists()
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_editar = es_mecanico or es_admin

    # Formulario de comentarios (actualizaciones)
    if request.method == 'POST':
        form = ComentarioOTForm(request.POST)
        if form.is_valid():
            comentario = form.save(commit=False)
            comentario.ot = ot
            comentario.usuario = request.user
            comentario.save()
            return redirect('ot_detalle', ot_id=ot.id)
    else:
        form = ComentarioOTForm()

    # ✅ Formulario para EDITAR OT dentro del popup
    form_editar_ot = OTForm(instance=ot, user=request.user)

    # ✅ Listado COMPLETO de terceros para el popup "Listado de Terceros"
    lista_terceros = Tercero.objects.all().order_by('nombre')

    return render(request, 'ot/ot_detalle.html', {
        'ot': ot,
        'comentarios': comentarios,
        'form': form,                  # Comentarios
        'dias_restantes': dias_restantes,
        'es_admin': es_admin,
        'puede_editar': puede_editar,
        'form_editar_ot': form_editar_ot,      # 👈 para el popup Editar OT
        'lista_terceros': lista_terceros,      # 👈 para el popup Listado de Terceros
    })


@login_required
def editar_ot(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)

    if request.method == 'POST':
        form = OTForm(request.POST, instance=ot, user=request.user)  # <- Aquí pasamos la instancia
        if form.is_valid():
            form.save()
            return redirect('ot_detalle', ot_id=ot.id)
    else:
        form = OTForm(instance=ot, user=request.user)  # <- Inicializamos con los datos existentes

    return render(request, 'ot/editar_ot.html', {
        'form': form,
        'ot': ot,
    })


@login_required
def eliminar_ot(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)
    if request.method == 'POST':
        ot.delete()
        messages.success(request, 'OT eliminada exitosamente.')
        return redirect('dashboard')
    return render(request, 'ot/eliminar_ot.html', {'ot': ot})


@login_required
def tareas_ot(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)

    # tareas de esta OT, ordenadas por categoría y número de tarea
    tareas = ot.tareas.select_related('categoria').order_by('categoria__nombre', 'numero_tarea')

    # categorías SOLO de esta OT
    categorias = CategoriaTarea.objects.filter(ot=ot).order_by('nombre')

    # tareas sin categoría (para el bloque "Sin categoría")
    tareas_sin_categoria = ot.tareas.filter(categoria__isnull=True).order_by('numero_tarea')

    # permisos
    es_admin = (
        request.user.is_staff
        or request.user.is_superuser
        or request.user.groups.filter(name='Administrativo').exists()
    )
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_marcar = es_mecanico or es_admin

    # progreso
    total = tareas.count()
    realizadas = tareas.filter(
        Q(situacion='Realizada') | Q(situacion='Realizada por Tercero')
    ).count()
    porcentaje = int((realizadas / total) * 100) if total > 0 else 0

    # ========= FORMULARIOS =========

    # 1) formulario de tarea
    form = TareaForm(request.POST or None, ocultar_situacion=True, ot=ot)
    # ⚠️ por si tu TareaForm NO recibe `ot=...`, igual filtramos acá:
    if 'categoria' in form.fields:
        form.fields['categoria'].queryset = CategoriaTarea.objects.filter(ot=ot).order_by('nombre')

    # 2) formulario de categoría
    cat_form = CategoriaTareaForm(request.POST or None)

    # ========= POST =========
    if request.method == 'POST':
        # agregar tarea
        if 'agregar_tarea' in request.POST and form.is_valid():
            tarea = form.save(commit=False)
            tarea.ot = ot
            tarea.save()
            return redirect('tareas_ot', ot_id=ot.id)

        # agregar categoría
        elif 'agregar_categoria' in request.POST and cat_form.is_valid():
            nueva_categoria = cat_form.save(commit=False)
            nueva_categoria.ot = ot  # 👈 se amarra a ESTA OT
            nueva_categoria.save()
            return redirect('tareas_ot', ot_id=ot.id)

    # ========= CONTEXTO =========
    context = {
        'ot': ot,
        'tareas': tareas,
        'categorias': categorias,
        'tareas_sin_categoria': tareas_sin_categoria,
        'form': form,
        'cat_form': cat_form,
        'es_admin': es_admin,
        'es_mecanico': es_mecanico,
        'puede_marcar': puede_marcar,
        'porcentaje': porcentaje,
    }
    return render(request, 'ot/tareas_ot.html', context)


@login_required
def marcar_tarea_realizada(request, tarea_id):
    tarea = get_object_or_404(Tarea, id=tarea_id)
    tarea.situacion = 'Realizada'
    tarea.responsable_realizada = request.user
    tarea.fecha_realizada = timezone.now()
    tarea.save()
    return redirect('tareas_ot', ot_id=tarea.ot.id)


@login_required
def editar_tarea(request, tarea_id):
    tarea = get_object_or_404(Tarea, id=tarea_id)
    ot = tarea.ot  # OT a la que pertenece la tarea

    if request.method == 'POST':
        form = TareaForm(request.POST, instance=tarea, ot=ot)
        # 🔹 Filtrar categorías solo de la OT actual
        if 'categoria' in form.fields:
            form.fields['categoria'].queryset = CategoriaTarea.objects.filter(ot=ot).order_by('nombre')

        if form.is_valid():
            form.save()
            return redirect('tareas_ot', ot_id=ot.id)
    else:
        form = TareaForm(instance=tarea, ot=ot)
        # 🔹 Filtrar categorías solo de la OT actual (también en modo GET)
        if 'categoria' in form.fields:
            form.fields['categoria'].queryset = CategoriaTarea.objects.filter(ot=ot).order_by('nombre')

    return render(request, 'ot/editar_tarea.html', {
        'form': form,
        'tarea': tarea,
    })


@login_required
def eliminar_tarea(request, tarea_id):
    tarea = get_object_or_404(Tarea, id=tarea_id)
    tarea.delete()
    return redirect('tareas_ot', ot_id=tarea.ot.id)


@login_required
def terceros_ot(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)
    context = {
        'ot': ot,
        'terceros': ot.terceros.all()  # terceros asignados a la OT
    }
    return render(request, 'ot/terceros_ot.html', context)


@login_required
def listado_terceros(request):
    terceros = Tercero.objects.all()
    context = {'terceros': terceros}
    return render(request, 'ot/listado_terceros.html', context)


@login_required
def asignar_terceros_ot(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)

    if request.method == "POST":
        form = AsignarTerceroForm(request.POST, instance=ot)
        if form.is_valid():
            form.save()  # Asigna los terceros seleccionados a la OT
            return redirect('terceros_ot', ot_id=ot.id)
    else:
        form = AsignarTerceroForm(instance=ot)

    return render(request, 'ot/asignar_terceros.html', {'form': form, 'ot': ot})


@login_required
def aplicar_plantilla_ot(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)
    plantillas = PlantillaOT.objects.all()

    if request.method == "POST":
        plantilla_id = request.POST.get("plantilla_id")
        plantilla = get_object_or_404(PlantillaOT, id=plantilla_id)

        tareas_incluidas = request.POST.getlist("tareas")  # lista de IDs de tareas seleccionadas

        for tarea_id in tareas_incluidas:
            tarea_plantilla = plantilla.tareas.get(id=tarea_id)
            Tarea.objects.create(
                ot=ot,
                descripcion=tarea_plantilla.descripcion,
                horas_estimadas=tarea_plantilla.horas_estimadas or 0,
                situacion='Pendiente'
            )

        messages.success(request, f"Se agregaron las tareas seleccionadas de la plantilla '{plantilla.nombre}' a la OT.")
        return redirect('ot_detalle', ot_id=ot.id)

    return render(request, "ot/seleccionar_plantilla.html", {
        "ot": ot,
        "plantillas": plantillas
    })


@login_required
def editar_categoria(request, categoria_id):
    categoria = get_object_or_404(CategoriaTarea, id=categoria_id)
    ot = categoria.ot

    if request.method == 'POST':
        form = CategoriaTareaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            return redirect('tareas_ot', ot_id=ot.id)
    else:
        form = CategoriaTareaForm(instance=categoria)

    return render(request, 'ot/editar_categoria.html', {
        'form': form,
        'categoria': categoria,
    })


@login_required
def eliminar_categoria(request, categoria_id):
    categoria = get_object_or_404(CategoriaTarea, id=categoria_id)
    ot_id = categoria.ot.id
    categoria.delete()
    return redirect('tareas_ot', ot_id=ot_id)


@login_required
def repuestos_ot(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)
    repuestos = ot.repuestos.all().order_by('id')

    es_admin = (
        request.user.is_staff
        or request.user.is_superuser
        or request.user.groups.filter(name='Administrativo').exists()
    )
    es_mecanico = request.user.groups.filter(name='Mecánico').exists()
    puede_entregar = es_admin or es_mecanico

    form = RepuestoForm(request.POST or None)

    if request.method == 'POST':
        if 'agregar_repuesto' in request.POST and form.is_valid():
            repuesto = form.save(commit=False)
            repuesto.ot = ot
            repuesto.save()
            return redirect('repuestos_ot', ot_id=ot.id)

    # Calcular total general
    total_general = sum(r.valor_total or 0 for r in repuestos)

    context = {
        'ot': ot,
        'repuestos': repuestos,
        'form': form,
        'es_admin': es_admin,
        'puede_entregar': puede_entregar,
        'total_general': total_general,
    }
    return render(request, 'ot/repuestos_ot.html', context)


@login_required
def entregar_repuesto(request, repuesto_id):
    repuesto = get_object_or_404(Repuesto, id=repuesto_id)
    repuesto.entregado = True
    repuesto.responsable_entrega = request.user
    repuesto.fecha_entrega = timezone.now()
    repuesto.save()
    return redirect('repuestos_ot', ot_id=repuesto.ot.id)


@login_required
def editar_repuesto(request, repuesto_id):
    repuesto = get_object_or_404(Repuesto, id=repuesto_id)
    ot = repuesto.ot  # OT a la que pertenece el repuesto

    if request.method == 'POST':
        form = RepuestoForm(request.POST, instance=repuesto)
        if form.is_valid():
            form.save()
            return redirect('repuestos_ot', ot_id=ot.id)
    else:
        form = RepuestoForm(instance=repuesto)

    return render(request, 'ot/editar_repuesto.html', {
        'form': form,
        'repuesto': repuesto,
    })


@login_required
def eliminar_repuesto(request, repuesto_id):
    repuesto = get_object_or_404(Repuesto, id=repuesto_id)
    ot_id = repuesto.ot.id
    repuesto.delete()
    return redirect('repuestos_ot', ot_id=ot_id)


def formatear_rut(rut_str):
    rut = str(rut_str).replace('.', '').replace('-', '')
    if len(rut) < 2:
        return rut
    cuerpo = rut[:-1]
    dv = rut[-1]
    cuerpo_formateado = f"{int(cuerpo):,}".replace(",", ".")
    return f"{cuerpo_formateado}-{dv}"


@login_required
def resumen_ot(request, ot_id):
    ot = get_object_or_404(OT, id=ot_id)
    
    # Datos relacionados
    equipo = ot.equipo
    cliente = ot.cliente
    rut_formateado = formatear_rut(cliente.username)

    tareas = ot.tareas.all().order_by('categoria__nombre', 'id')

    repuestos = ot.repuestos.all().order_by('numero_repuesto')

    # Totales de repuestos
    total_repuestos = sum(r.valor_total or 0 for r in repuestos)
    total_tareas = sum(t.valor_total or 0 for t in tareas)
    total_ot = total_tareas + total_repuestos

    context = {
        'ot': ot,
        'equipo': equipo,
        'cliente': cliente,
        'rut_formateado': rut_formateado,
        'tareas': tareas,
        'repuestos': repuestos,
        'total_tareas': total_tareas,
        'total_repuestos': total_repuestos,
        'total_ot': total_ot,
    }
    return render(request, 'ot/resumen_ot.html', context)


@login_required
def ot_cerradas(request):
    sort = request.GET.get('sort', 'id')
    direction = request.GET.get('direction', 'asc')

    # Campos válidos para ordenar
    valid_fields = ['id', 'fecha_ingreso', 'fecha_entrega', 'estado', 'cliente__username', 'equipo__nombre']
    if sort not in valid_fields:
        sort = 'id'

    order_by = F(sort).asc(nulls_last=True) if direction == 'asc' else F(sort).desc(nulls_last=True)

    # 🔒 Verificar que el usuario sea del grupo Administrativo
    es_admin = request.user.groups.filter(name='Administrativo').exists()
    if not es_admin:
        return HttpResponseForbidden("Solo los usuarios administrativos pueden ver las OTs cerradas.")

    # 🔹 Filtrar solo OTs cerradas
    ots = OT.objects.filter(estado='CERRADO').order_by(order_by)

    # Paginación
    paginator = Paginator(ots, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'sort': sort,
        'direction': direction,
    }

    return render(request, 'ot/ots_cerradas.html', context)
