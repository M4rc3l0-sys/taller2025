from django.db import models
from django.contrib.auth.models import User
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal


# Equipo
class Equipo(models.Model):
    nombre = models.CharField(max_length=50, null=True, blank=True)
    patente = models.CharField(max_length=10, unique=True)
    cliente = models.ForeignKey(User, on_delete=models.CASCADE)
    marca = models.CharField(max_length=50)
    modelo = models.CharField(max_length=50)
    def __str__(self):
        return f"{self.nombre} | {self.patente}"


# Terceros
class Tercero(models.Model):
    rut = models.CharField(max_length=12)
    nombre = models.CharField(max_length=100)
    servicio = models.CharField(max_length=200)
    pago = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.nombre} ({self.servicio})"



def user_str(self):
    return f"{self.username} - {self.first_name}"

User.add_to_class("__str__", user_str)

# Orden de Trabajo (OT)
class OT(models.Model):
    ESTADOS_OT = [
        ('RECEPCION', 'Recepción'),
        ('EVALUACION', 'Evaluación'),
        ('REPARACION', 'Reparación'),
        ('STANDBY', 'StandBy'),
        ('TERMINADO', 'Terminado'),
        ('ENTREGADO', 'Entregado'),
        ('CERRADO', 'Cerrado'),
    ]
    equipo = models.ForeignKey(Equipo, on_delete=models.CASCADE)
    horometro = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    cliente = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ordenes_trabajo')
    fecha_ingreso = models.DateField()
    estado = models.CharField(max_length=20, choices=ESTADOS_OT, default='RECEPCION')
    fecha_entrega = models.DateField(null=True, blank=True)
    diagnostico_inicial = models.TextField()
    terceros = models.ManyToManyField(Tercero, blank=True)  # aquí seleccionas los terceros asignados

    def __str__(self):
        return f"{self.id}"


# Mano de Obra (relación muchos-a-uno con OT)
class ManoDeObra(models.Model):
    ot = models.ForeignKey(OT, on_delete=models.CASCADE, related_name='manos_de_obra')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    horas_trabajadas = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.usuario.username} - {self.horas_trabajadas} hrs (OT #{self.ot.id})"







class ComentarioOT(models.Model):
    ot = models.ForeignKey(OT, on_delete=models.CASCADE, related_name='comentarios')
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    texto = models.TextField()
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comentario de {self.usuario} en OT {self.ot.id} - {self.creado_en.strftime('%Y-%m-%d %H:%M')}"
    

class Tarea(models.Model):
    ESTADOS = [
        ('Pendiente', 'Pendiente'),
        ('Realizada', 'Realizada'),
        ('Realizada por Tercero', 'Realizada por Tercero'),
    ]

    ot = models.ForeignKey(OT, on_delete=models.CASCADE, related_name='tareas')
    categoria = models.ForeignKey(
        'CategoriaTarea',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tareas'
    )
    descripcion = models.CharField(max_length=255)
    situacion = models.CharField(max_length=50, choices=ESTADOS, default='Pendiente')
    horas_estimadas = models.FloatField(validators=[MinValueValidator(0.01)])
    
    # 💰 nuevos campos
    valor_hora = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    valor_total = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    responsable_realizada = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='tareas_realizadas'
    )
    fecha_realizada = models.DateTimeField(null=True, blank=True)
    tercero_realizador = models.ForeignKey(Tercero, on_delete=models.SET_NULL, null=True, blank=True)

    numero_tarea = models.PositiveIntegerField(editable=False, null=True, blank=True)

    def save(self, *args, **kwargs):
        # numeración incremental dentro de la OT
        if self.numero_tarea is None:
            ultimo = Tarea.objects.filter(ot=self.ot).aggregate(models.Max('numero_tarea'))['numero_tarea__max']
            self.numero_tarea = 1 if ultimo is None else ultimo + 1

        # 💡 Convertimos horas_estimadas a Decimal antes de multiplicar
        if self.valor_hora and self.horas_estimadas:
            try:
                horas = Decimal(str(self.horas_estimadas))
                self.valor_total = self.valor_hora * horas
            except Exception:
                self.valor_total = None

        super().save(*args, **kwargs)

    def __str__(self):
        categoria = f" [{self.categoria.nombre}]" if self.categoria else ""
        return f"Tarea {self.numero_tarea}{categoria} - {self.descripcion}"


    


class PlantillaOT(models.Model):
    nombre = models.CharField(max_length=100, unique=True)  # ej: "Camion Tolva"

    def __str__(self):
        return self.nombre

class PlantillaTarea(models.Model):
    plantilla = models.ForeignKey(
    PlantillaOT, 
    on_delete=models.CASCADE, 
    related_name="tareas",
    null=True,   # permite valores vacíos para las filas antiguas
    blank=True)
    descripcion = models.CharField(max_length=255, blank=True)
    horas_estimadas = models.FloatField(validators=[MinValueValidator(0.01)], null=True, blank=True)

    def __str__(self):
        return f"{self.plantilla.nombre} - {self.descripcion or 'Sin descripción'}"


class CategoriaTarea(models.Model):
    ot = models.ForeignKey('OT', on_delete=models.CASCADE, related_name='categorias', null=True, blank=True)  # 👈 agrega esto
    nombre = models.CharField(max_length=100)

    class Meta:
        unique_together = ('ot', 'nombre')
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} (OT {self.ot.id if self.ot else 'Sin OT'})"


class Repuesto(models.Model):
    ot = models.ForeignKey('OT', on_delete=models.CASCADE, related_name='repuestos')
    nombre = models.CharField(max_length=100)
    cantidad = models.PositiveIntegerField(default=1)
    valor_compra = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    factor = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    valor_venta = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    valor_total = models.DecimalField(max_digits=14, decimal_places=2, blank=True, null=True)
    proveedor = models.CharField(max_length=100, blank=True, null=True)

    # Estado
    entregado = models.BooleanField(default=False)
    responsable_entrega = models.ForeignKey(
        User, on_delete=models.SET_NULL, blank=True, null=True, related_name='repuestos_entregados'
    )
    fecha_entrega = models.DateTimeField(blank=True, null=True)

    # 👇 Nuevo campo
    numero_repuesto = models.PositiveIntegerField(editable=False, null=True, blank=True)

    class Meta:
        ordering = ['id']

    def save(self, *args, **kwargs):
        # Asignar número interno dentro de la OT
        if self.numero_repuesto is None:
            ultimo = Repuesto.objects.filter(ot=self.ot).aggregate(models.Max('numero_repuesto'))['numero_repuesto__max']
            self.numero_repuesto = 1 if ultimo is None else ultimo + 1

        # Calcular el valor de venta
        if self.valor_compra and self.factor:
            try:
                self.valor_venta = self.valor_compra / self.factor
            except ZeroDivisionError:
                self.valor_venta = self.valor_compra

        # Calcular el total
        if self.valor_venta and self.cantidad:
            self.valor_total = self.valor_venta * self.cantidad

        super().save(*args, **kwargs)

    def marcar_entregado(self, usuario):
        """Marca el repuesto como entregado por el usuario actual"""
        self.entregado = True
        self.responsable_entrega = usuario
        self.fecha_entrega = timezone.now()
        self.save()

    def __str__(self):
        return f"Repuesto {self.numero_repuesto} - {self.nombre} (OT #{self.ot.id})"
