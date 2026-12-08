"""URLs web do app clinica."""
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("consultas/", views.ConsultaListView.as_view(), name="consulta_list"),
    path("consultas/nova/", views.ConsultaCreateView.as_view(), name="consulta_create"),
    path("consultas/<int:pk>/cancelar/", views.consulta_cancelar, name="consulta_cancelar"),
    path("pacientes/", views.PacienteListView.as_view(), name="paciente_list"),
    path("pacientes/novo/", views.PacienteCreateView.as_view(), name="paciente_create"),
    path("medicos/", views.MedicoListView.as_view(), name="medico_list"),
    path("medicos/novo/", views.MedicoCreateView.as_view(), name="medico_create"),
]
