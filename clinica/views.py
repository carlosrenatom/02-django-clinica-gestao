"""Views web do sistema de clínica (templates + login obrigatório)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, ListView

from .forms import ConsultaForm, MedicoForm, PacienteForm
from .models import Consulta, Medico, Paciente


def home(request):
    """Página inicial: painel com contagens e próximas consultas."""
    context = {
        "total_pacientes": Paciente.objects.count(),
        "total_medicos": Medico.objects.count(),
        "total_consultas": Consulta.objects.count(),
        "proximas": Consulta.objects.filter(
            status=Consulta.Status.AGENDADA, inicio__gte=timezone.now()
        ).order_by("inicio")[:5],
    }
    return render(request, "clinica/home.html", context)


class ConsultaListView(LoginRequiredMixin, ListView):
    model = Consulta
    template_name = "clinica/consulta_list.html"
    context_object_name = "consultas"
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset().select_related("paciente", "medico")
        status = self.request.GET.get("status")
        if status:
            qs = qs.filter(status=status)
        return qs


class ConsultaCreateView(LoginRequiredMixin, CreateView):
    model = Consulta
    form_class = ConsultaForm
    template_name = "clinica/consulta_form.html"
    success_url = reverse_lazy("consulta_list")

    def form_valid(self, form):
        messages.success(self.request, "Consulta agendada com sucesso.")
        return super().form_valid(form)


@login_required
def consulta_cancelar(request, pk):
    consulta = get_object_or_404(Consulta, pk=pk)
    if request.method == "POST":
        consulta.cancelar()
        messages.success(request, "Consulta cancelada. O registro foi mantido.")
    return redirect("consulta_list")


class PacienteListView(LoginRequiredMixin, ListView):
    model = Paciente
    template_name = "clinica/paciente_list.html"
    context_object_name = "pacientes"
    paginate_by = 20


class PacienteCreateView(LoginRequiredMixin, CreateView):
    model = Paciente
    form_class = PacienteForm
    template_name = "clinica/paciente_form.html"
    success_url = reverse_lazy("paciente_list")


class MedicoListView(LoginRequiredMixin, ListView):
    model = Medico
    template_name = "clinica/medico_list.html"
    context_object_name = "medicos"
    paginate_by = 20


class MedicoCreateView(LoginRequiredMixin, CreateView):
    model = Medico
    form_class = MedicoForm
    template_name = "clinica/medico_form.html"
    success_url = reverse_lazy("medico_list")
