from django.db import models
from django.contrib.auth.models import User

ESTADOS_OTM = [
    ('RECIBIDO', 'Recibido'),
    ('STANDBY', 'Standby'),
    ('EN PROCESO', 'En Proceso'),
    ('TERMINADO', 'Terminado'),
    ('ENTREGADO', 'Entregado'),
    ('CERRADO', 'CERRADO'),
]

class OTM(models.Model):
    nombre_trabajo = models.CharField(max_length=200)
    cliente = models.ForeignKey(User, on_delete=models.PROTECT, related_name='otm_cliente')
    fecha_ingreso = models.DateField()
    fecha_termino = models.DateField(blank=True, null=True)
    estado = models.CharField(max_length=20, choices=ESTADOS_OTM, default='RECIBIDO')
    diagnostico_inicial = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-id']


    def __str__(self):
        return f"OTM #{self.id} - {self.nombre_trabajo}"


class ComentarioOTM(models.Model):
    otm = models.ForeignKey(OTM, related_name='comentarios', on_delete=models.CASCADE)
    texto = models.TextField()
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado_en']

    def __str__(self):
        return f"Comentario #{self.id} OTM {self.otm_id}"


class TareaOTM(models.Model):
    SITUACIONES = [
        ('Pendiente', 'Pendiente'),
        ('Realizada', 'Realizada'),
    ]

    otm = models.ForeignKey(OTM, related_name='tareas', on_delete=models.CASCADE)
    numero_tarea = models.PositiveIntegerField(default=1)
    descripcion = models.CharField(max_length=255)
    horas = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    valor_hora = models.IntegerField (default=0)
    valor_total = models.DecimalField(max_digits=14, decimal_places=0, blank=True, null=True)
    situacion = models.CharField(max_length=20, choices=SITUACIONES, default='Pendiente')
    responsable_realizada = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='tareas_otm_realizadas')
    fecha_realizada = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['numero_tarea', 'id']

    def save(self, *args, **kwargs):
        self.valor_total = (self.horas or 0) * (self.valor_hora or 0)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Tarea #{self.numero_tarea} OTM {self.otm_id}"


class MaterialOTM(models.Model):
    otm = models.ForeignKey(OTM, related_name='materiales', on_delete=models.CASCADE)
    nombre = models.CharField(max_length=200)
    cantidad = models.PositiveIntegerField(default=1)
    valor_unitario = models.IntegerField(default=0)
    factor = models.DecimalField(max_digits=8, decimal_places=2, default=1)
    valor_total = models.DecimalField(max_digits=14, decimal_places=0, blank=True, null=True)

    entregado = models.BooleanField(default=False)
    fecha_entrega = models.DateTimeField(blank=True, null=True)
    responsable_entrega = models.ForeignKey(
        User, on_delete=models.SET_NULL, blank=True, null=True, related_name='materiales_otm_entregados'
    )

    class Meta:
        ordering = ['id']

    def save(self, *args, **kwargs):
        self.valor_total = (self.cantidad or 0) * (self.valor_unitario or 0) * (self.factor or 1)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Material #{self.id} - {self.nombre}"