"""Admin do sistema de clínica."""
from django.contrib import admin

from .models import Consulta, Especialidade, Medico, Paciente


@admin.register(Especialidade)
class EspecialidadeAdmin(admin.ModelAdmin):
    list_display = ("nome",)
    search_fields = ("nome",)


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ("nome", "cpf", "telefone", "data_nascimento", "criado_em")
    search_fields = ("nome", "cpf")
    list_filter = ("data_nascimento",)


@admin.register(Medico)
class MedicoAdmin(admin.ModelAdmin):
    list_display = ("nome", "crm", "especialidade", "telefone")
    search_fields = ("nome", "crm")
    list_filter = ("especialidade",)


@admin.register(Consulta)
class ConsultaAdmin(admin.ModelAdmin):
    list_display = ("paciente", "medico", "inicio", "fim", "status")
    search_fields = ("paciente__nome", "medico__nome")
    list_filter = ("status", "medico__especialidade", "inicio")
    date_hierarchy = "inicio"
