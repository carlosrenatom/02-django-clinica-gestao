"""API REST da clínica (DRF): listar/criar consultas, só para usuário logado."""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Consulta, Medico, Paciente
from .serializers import ConsultaSerializer, MedicoSerializer, PacienteSerializer


class ConsultaViewSet(viewsets.ModelViewSet):
    queryset = Consulta.objects.select_related("paciente", "medico").all()
    serializer_class = ConsultaSerializer
    permission_classes = [IsAuthenticated]


class PacienteViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Paciente.objects.all()
    serializer_class = PacienteSerializer
    permission_classes = [IsAuthenticated]


class MedicoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Medico.objects.select_related("especialidade").all()
    serializer_class = MedicoSerializer
    permission_classes = [IsAuthenticated]
