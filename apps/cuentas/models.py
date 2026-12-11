"""Modelos del módulo Cuentas: un solo usuario para todo el sistema (tabla compartida con Reservas)."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Rol(models.TextChoices):
    ADMINISTRADOR = 'ADMINISTRADOR', 'Administrador de BioTour'
    EMPRENDEDOR = 'EMPRENDEDOR', 'Emprendedor'
    VIAJERO = 'VIAJERO', 'Viajero'


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _crear(self, email, nombre, password, **extra):
        if not email:
            raise ValueError('El correo es obligatorio')
        usuario = self.model(email=self.normalize_email(email).lower(), nombre=nombre, **extra)
        if password:
            usuario.set_password(password)      # se guarda cifrada con Argon2
        else:
            usuario.set_unusable_password()     # por ejemplo, cuentas creadas con Google
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email, nombre, password=None, **extra):
        extra.setdefault('rol', Rol.VIAJERO)
        return self._crear(email, nombre, password, **extra)

    def create_superuser(self, email, nombre, password=None, **extra):
        extra.update(rol=Rol.ADMINISTRADOR, correo_verificado=True, acepta_terminos=True)
        return self._crear(email, nombre, password, **extra)


class Usuario(AbstractBaseUser):
    id_usuario = models.AutoField(primary_key=True)
    password = models.CharField('contraseña cifrada', max_length=255, db_column='password_hash')
    nombre = models.CharField(max_length=100)
    email = models.EmailField('correo', max_length=150, unique=True)
    google_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    rol = models.CharField(max_length=15, choices=Rol.choices, default=Rol.VIAJERO, db_index=True)
    correo_verificado = models.BooleanField(default=False)
    idioma_preferido = models.CharField(max_length=2, default='es')
    acepta_terminos = models.BooleanField(default=False)
    fecha_aceptacion_terminos = models.DateTimeField(null=True, blank=True)
    bloqueado = models.BooleanField(default=False)
    motivo_bloqueo = models.CharField(max_length=200, null=True, blank=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(default=timezone.now)

    objects = UsuarioManager()

    USERNAME_FIELD = 'email'
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = ['nombre']

    class Meta:
        db_table = 'usuario'
        verbose_name = 'usuario'
        verbose_name_plural = 'usuarios'
        constraints = [
            models.CheckConstraint(check=Q(rol__in=Rol.values), name='chk_usuario_rol'),
            models.CheckConstraint(check=Q(idioma_preferido__in=['es', 'en', 'pt']), name='chk_usuario_idioma'),
        ]

    def __str__(self):
        return f'{self.nombre} <{self.email}>'

    # Un usuario bloqueado o desactivado no puede iniciar sesión.
    @property
    def is_active(self):
        return self.activo and not self.bloqueado

    @property
    def es_administrador(self):
        return self.rol == Rol.ADMINISTRADOR

    @property
    def es_emprendedor(self):
        return self.rol == Rol.EMPRENDEDOR

    @property
    def es_viajero(self):
        return self.rol == Rol.VIAJERO

    # Permisos mínimos que pide el sitio de administración de Django.
    @property
    def is_staff(self):
        return self.es_administrador

    def has_perm(self, perm, obj=None):
        return self.is_active and self.es_administrador

    def has_module_perms(self, app_label):
        return self.is_active and self.es_administrador
