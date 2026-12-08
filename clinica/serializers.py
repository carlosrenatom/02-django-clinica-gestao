"""Serializers da API REST da clínica."""
from rest_framework import serializers

from .models import Consulta, Medico, Paciente


class PacienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Paciente
        fields = ["id", "nome", "cpf", "telefone", "data_nascimento"]


class MedicoSerializer(serializers.ModelSerializer):
    especialidade = serializers.StringRelatedField()

    class Meta:
        model = Medico
        fields = ["id", "nome", "crm", "especialidade", "telefone"]


class ConsultaSerializer(serializers.ModelSerializer):
    paciente_nome = serializers.CharField(source="paciente.nome", read_only=True)
    medico_nome = serializers.CharField(source="medico.nome", read_only=True)

    class Meta:
        model = Consulta
        fields = [
            "id", "paciente", "paciente_nome", "medico", "medico_nome",
            "inicio", "fim", "status", "observacoes",
        ]
        read_only_fields = ["status"]
