"""Seed de demonstração: 2 especialidades, 2 médicos, 3 pacientes e 1 consulta."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from clinica.models import Consulta, Especialidade, Medico, Paciente


class Command(BaseCommand):
    help = "Cria dados de exemplo para demonstração rápida."

    def handle(self, *args, **options):
        clinica_geral, _ = Especialidade.objects.get_or_create(nome="Clínica Geral")
        pediatria, _ = Especialidade.objects.get_or_create(nome="Pediatria")
        ana, _ = Medico.objects.get_or_create(
            crm="CRM/SP 111111",
            defaults={"nome": "Ana Souza", "especialidade": clinica_geral, "telefone": "(11) 98888-1111"},
        )
        bruno, _ = Medico.objects.get_or_create(
            crm="CRM/SP 222222",
            defaults={"nome": "Bruno Lima", "especialidade": pediatria, "telefone": "(11) 98888-2222"},
        )
        carlos, _ = Paciente.objects.get_or_create(
            cpf="111.111.111-11",
            defaults={"nome": "Carlos Silva", "telefone": "(11) 99999-1111", "data_nascimento": "1990-05-10"},
        )
        maria, _ = Paciente.objects.get_or_create(
            cpf="222.222.222-22",
            defaults={"nome": "Maria Santos", "telefone": "(11) 99999-2222", "data_nascimento": "1985-03-20"},
        )
        joao, _ = Paciente.objects.get_or_create(
            cpf="333.333.333-33",
            defaults={"nome": "João Pereira", "telefone": "(11) 99999-3333", "data_nascimento": "2000-01-15"},
        )
        inicio = timezone.now() + timedelta(days=1, hours=2)
        consulta, criada = Consulta.objects.get_or_create(
            paciente=carlos, medico=ana, inicio=inicio,
            defaults={"fim": inicio + timedelta(minutes=30), "observacoes": "Consulta de rotina."},
        )
        self.stdout.write(self.style.SUCCESS(
            "Seed pronto: 2 especialidades, 2 médicos, 3 pacientes"
            + (" e 1 consulta de exemplo." if criada else " (consulta já existia).")
        ))
