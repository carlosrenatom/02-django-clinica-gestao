"""URLs da API REST do app clinica."""
from rest_framework.routers import DefaultRouter

from .api_views import ConsultaViewSet, MedicoViewSet, PacienteViewSet

router = DefaultRouter()
router.register("consultas", ConsultaViewSet, basename="api-consulta")
router.register("pacientes", PacienteViewSet, basename="api-paciente")
router.register("medicos", MedicoViewSet, basename="api-medico")

urlpatterns = router.urls
