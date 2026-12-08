"""Testes do sistema de clínica: regras de agendamento, cancelamento e listagem."""
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Consulta, Especialidade, Medico, Paciente


def _base():
    esp = Especialidade.objects.create(nome="Clínica Geral")
    esp2 = Especialidade.objects.create(nome="Pediatria")
    med1 = Medico.objects.create(nome="Ana Souza", crm="CRM/SP 111111", especialidade=esp)
    med2 = Medico.objects.create(nome="Bruno Lima", crm="CRM/SP 222222", especialidade=esp2)
    pac1 = Paciente.objects.create(
        nome="Carlos Silva", cpf="111.111.111-11", telefone="(11) 99999-1111",
        data_nascimento="1990-05-10",
    )
    pac2 = Paciente.objects.create(
        nome="Maria Santos", cpf="222.222.222-22", telefone="(11) 99999-2222",
        data_nascimento="1985-03-20",
    )
    return esp, esp2, med1, med2, pac1, pac2


class ConsultaRegrasTest(TestCase):
    def setUp(self):
        _, _, self.med1, self.med2, self.pac1, self.pac2 = _base()
        self.inicio = timezone.now() + timedelta(days=1, hours=2)
        self.fim = self.inicio + timedelta(minutes=30)
        self.consulta = Consulta.objects.create(
            paciente=self.pac1, medico=self.med1, inicio=self.inicio, fim=self.fim
        )

    def test_agendamento_valido(self):
        self.assertEqual(Consulta.objects.count(), 1)
        self.assertEqual(self.consulta.status, Consulta.Status.AGENDADA)

    def test_conflito_de_horario_do_medico(self):
        with self.assertRaises(ValidationError):
            Consulta.objects.create(
                paciente=self.pac2, medico=self.med1,
                inicio=self.inicio + timedelta(minutes=10),
                fim=self.fim + timedelta(minutes=10),
            )

    def test_conflito_de_horario_do_paciente(self):
        with self.assertRaises(ValidationError):
            Consulta.objects.create(
                paciente=self.pac1, medico=self.med2,
                inicio=self.inicio + timedelta(minutes=10),
                fim=self.fim + timedelta(minutes=10),
            )

    def test_agendamento_no_passado(self):
        passado = timezone.now() - timedelta(days=1)
        with self.assertRaises(ValidationError):
            Consulta.objects.create(
                paciente=self.pac2, medico=self.med2,
                inicio=passado, fim=passado + timedelta(minutes=30),
            )

    def test_fim_antes_do_inicio(self):
        with self.assertRaises(ValidationError):
            Consulta.objects.create(
                paciente=self.pac2, medico=self.med2,
                inicio=self.inicio + timedelta(days=2),
                fim=self.inicio + timedelta(days=2) - timedelta(minutes=10),
            )

    def test_cancelamento_mantem_registro(self):
        self.consulta.cancelar()
        self.assertEqual(Consulta.objects.count(), 1)
        self.consulta.refresh_from_db()
        self.assertEqual(self.consulta.status, Consulta.Status.CANCELADA)

    def test_horario_liberado_apos_cancelamento(self):
        self.consulta.cancelar()
        nova = Consulta.objects.create(
            paciente=self.pac2, medico=self.med1, inicio=self.inicio, fim=self.fim
        )
        self.assertEqual(nova.status, Consulta.Status.AGENDADA)


class ViewsETest(TestCase):
    def setUp(self):
        _, _, self.med1, self.med2, self.pac1, self.pac2 = _base()
        self.user = User.objects.create_user(username="admin", password="senha123")
        self.client = Client()

    def test_home_publica(self):
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)

    def test_consultas_exigem_login(self):
        resp = self.client.get(reverse("consulta_list"))
        self.assertEqual(resp.status_code, 302)  # redireciona para /login/

    def test_listagem_de_consultas_logado(self):
        inicio = timezone.now() + timedelta(days=1)
        Consulta.objects.create(
            paciente=self.pac1, medico=self.med1, inicio=inicio, fim=inicio + timedelta(minutes=30)
        )
        self.client.login(username="admin", password="senha123")
        resp = self.client.get(reverse("consulta_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Carlos Silva")

    def test_api_consultas_exige_login(self):
        resp = self.client.get("/api/consultas/")
        self.assertIn(resp.status_code, (401, 403))

    def test_api_consultas_logado(self):
        inicio = timezone.now() + timedelta(days=1)
        Consulta.objects.create(
            paciente=self.pac1, medico=self.med1, inicio=inicio, fim=inicio + timedelta(minutes=30)
        )
        self.client.login(username="admin", password="senha123")
        resp = self.client.get("/api/consultas/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()), 1)
