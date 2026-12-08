"""Formulários do sistema de clínica."""
from django import forms

from .models import Consulta, Medico, Paciente


class _BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class PacienteForm(_BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Paciente
        fields = ["nome", "cpf", "telefone", "data_nascimento"]
        widgets = {"data_nascimento": forms.DateInput(attrs={"type": "date"})}


class MedicoForm(_BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Medico
        fields = ["nome", "crm", "especialidade", "telefone"]


class ConsultaForm(_BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Consulta
        fields = ["paciente", "medico", "inicio", "fim", "observacoes"]
        widgets = {
            "inicio": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "fim": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
