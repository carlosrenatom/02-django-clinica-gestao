"""Modelos do sistema de gestão de clínica.

Regras de negócio (validadas em Consulta.clean):
- não agendar consulta no passado;
- não agendar consulta com médico em horário conflitante;
- não agendar duas consultas do mesmo paciente no mesmo horário;
- cancelamento muda o status, sem apagar o registro.
"""
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Especialidade(models.Model):
    nome = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Especialidades"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Paciente(models.Model):
    nome = models.CharField(max_length=150)
    cpf = models.CharField(max_length=14, unique=True, help_text="Formato: 000.000.000-00")
    telefone = models.CharField(max_length=20, blank=True)
    data_nascimento = models.DateField()
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.cpf})"


class Medico(models.Model):
    nome = models.CharField(max_length=150)
    crm = models.CharField(max_length=20, unique=True, help_text="Ex.: CRM/SP 123456")
    especialidade = models.ForeignKey(
        Especialidade, on_delete=models.PROTECT, related_name="medicos"
    )
    telefone = models.CharField(max_length=20, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Médicos"
        ordering = ["nome"]

    def __str__(self):
        return f"Dr(a). {self.nome} — {self.especialidade}"


class Consulta(models.Model):
    class Status(models.TextChoices):
        AGENDADA = "agendada", "Agendada"
        REALIZADA = "realizada", "Realizada"
        CANCELADA = "cancelada", "Cancelada"

    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="consultas")
    medico = models.ForeignKey(Medico, on_delete=models.CASCADE, related_name="consultas")
    inicio = models.DateTimeField(verbose_name="Início")
    fim = models.DateTimeField(verbose_name="Fim")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AGENDADA)
    observacoes = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["inicio"]

    def __str__(self):
        return f"{self.paciente.nome} com {self.medico.nome} em {self.inicio:%d/%m/%Y %H:%M}"

    def clean(self):
        super().clean()
        if self.fim <= self.inicio:
            raise ValidationError({"fim": "O fim deve ser depois do início."})
        # Consultas canceladas não bloqueiam a agenda.
        if self.status == self.Status.CANCELADA:
            return
        if self.inicio < timezone.now():
            raise ValidationError({"inicio": "Não é possível agendar consulta no passado."})
        conflitos_medico = (
            Consulta.objects.filter(medico=self.medico, status=self.Status.AGENDADA)
            .exclude(pk=self.pk)
            .filter(inicio__lt=self.fim, fim__gt=self.inicio)
        )
        if conflitos_medico.exists():
            raise ValidationError("O médico já tem uma consulta nesse horário.")
        conflitos_paciente = (
            Consulta.objects.filter(paciente=self.paciente, status=self.Status.AGENDADA)
            .exclude(pk=self.pk)
            .filter(inicio__lt=self.fim, fim__gt=self.inicio)
        )
        if conflitos_paciente.exists():
            raise ValidationError("O paciente já tem uma consulta nesse horário.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def cancelar(self):
        """Cancela a consulta sem apagar o registro."""
        self.status = self.Status.CANCELADA
        self.save()
