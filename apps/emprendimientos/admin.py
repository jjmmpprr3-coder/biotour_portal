from django.contrib import admin

from .models import (DocumentoFormalizacion, Emprendimiento, EmprendimientoFormal, EmprendimientoInformal,
                     MediaEmprendimiento)


class FormalInline(admin.StackedInline):
    model = EmprendimientoFormal
    extra = 0
    fk_name = 'emprendimiento'


class InformalInline(admin.StackedInline):
    model = EmprendimientoInformal
    extra = 0


class MediaInline(admin.TabularInline):
    model = MediaEmprendimiento
    extra = 0


class DocumentoInline(admin.TabularInline):
    model = DocumentoFormalizacion
    extra = 0


@admin.register(Emprendimiento)
class EmprendimientoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'tipo_formalizacion', 'comuna', 'categoria', 'estado', 'calificacion_promedio')
    list_filter = ('tipo_formalizacion', 'estado', 'comuna', 'categoria', 'destacado')
    search_fields = ('nombre',)
    inlines = [FormalInline, InformalInline, MediaInline, DocumentoInline]
