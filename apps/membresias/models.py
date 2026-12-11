"""
Modelos del módulo Membresías: lo que el emprendedor le paga a BioTour.
No se guarda ningún pago de reservas (viajero → emprendedor): eso es del módulo de Reservas.
"""
from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class EstadoSuscripcion(models.TextChoices):
    EN_PRUEBA = 'EN_PRUEBA', 'En prueba gratis'
    ACTIVA = 'ACTIVA', 'Activa'
    VENCIDA = 'VENCIDA', 'Vencida (pago pendiente)'
    OCULTA = 'OCULTA', 'Oculta por BioTour'
    CANCELADA = 'CANCELADA', 'Cancelada'


class Suscripcion(models.Model):
    id_suscripcion = models.AutoField(primary_key=True)
    emprendimiento = models.OneToOneField('emprendimientos.Emprendimiento', on_delete=models.PROTECT,
                                          db_column='id_emprendimiento', related_name='suscripcion')
    plan = models.ForeignKey('afiliacion.Plan', on_delete=models.PROTECT, db_column='id_plan')
    precio_acordado = models.PositiveIntegerField(null=True, blank=True, help_text='Para el plan a convenir')
    estado = models.CharField(max_length=12, choices=EstadoSuscripcion.choices, default=EstadoSuscripcion.EN_PRUEBA)
    fecha_inicio_prueba = models.DateField(default=timezone.localdate)
    fecha_fin_prueba = models.DateField()
    fecha_activacion = models.DateField(null=True, blank=True)
    proximo_vencimiento = models.DateField(null=True, blank=True)
    id_suscripcion_pasarela = models.CharField(max_length=60, null=True, blank=True)
    fecha_baja = models.DateField(null=True, blank=True)
    motivo_baja = models.CharField(max_length=60, null=True, blank=True)
    admin_baja = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                   db_column='id_admin_baja', related_name='+')

    class Meta:
        db_table = 'suscripcion'
        verbose_name = 'suscripción'
        verbose_name_plural = 'suscripciones'
        indexes = [models.Index(fields=['estado', 'proximo_vencimiento'], name='idx_suscripcion_estado_venc')]
        constraints = [
            models.CheckConstraint(check=Q(estado__in=EstadoSuscripcion.values), name='chk_suscripcion_estado'),
            models.CheckConstraint(check=Q(fecha_fin_prueba__gte=F('fecha_inicio_prueba')),
                                   name='chk_suscripcion_prueba'),
        ]

    def __str__(self):
        return f'{self.emprendimiento} · {self.plan} · {self.get_estado_display()}'

    @property
    def monto_mensual(self):
        return self.precio_acordado if self.precio_acordado else self.plan.precio_mensual


class TipoPago(models.TextChoices):
    NUEVA = 'NUEVA', 'Nueva membresía'
    RENOVACION = 'RENOVACION', 'Renovación'
    CAMBIO_PLAN = 'CAMBIO_PLAN', 'Cambio de plan'


class EstadoPago(models.TextChoices):
    APROBADO = 'APROBADO', 'Aprobado'
    RECHAZADO = 'RECHAZADO', 'Rechazado'
    PENDIENTE = 'PENDIENTE', 'Pendiente'


class PagoMembresia(models.Model):
    id_pago = models.AutoField(primary_key=True)
    suscripcion = models.ForeignKey(Suscripcion, on_delete=models.PROTECT, db_column='id_suscripcion',
                                    related_name='pagos')
    plan = models.ForeignKey('afiliacion.Plan', on_delete=models.PROTECT, db_column='id_plan')
    tipo = models.CharField(max_length=15, choices=TipoPago.choices)
    periodo = models.DateField(help_text='Primer día del mes que se paga')
    monto = models.PositiveIntegerField()
    pasarela = models.CharField(max_length=20, default='MERCADO_PAGO')
    id_transaccion_pasarela = models.CharField(max_length=60, unique=True, null=True, blank=True)
    estado = models.CharField(max_length=10, choices=EstadoPago.choices, default=EstadoPago.PENDIENTE)
    fecha_pago = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'pago_membresia'
        ordering = ['-fecha_pago']
        verbose_name = 'pago de membresía'
        verbose_name_plural = 'pagos de membresía'
        indexes = [models.Index(fields=['estado', 'periodo'], name='idx_pago_estado_periodo')]
        constraints = [
            models.CheckConstraint(check=Q(tipo__in=TipoPago.values), name='chk_pago_tipo'),
            models.CheckConstraint(check=Q(estado__in=EstadoPago.values), name='chk_pago_estado'),
            models.CheckConstraint(check=Q(monto__gt=0), name='chk_pago_monto'),
        ]
