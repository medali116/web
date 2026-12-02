from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        CONFIRMED = 'CONFIRMED', 'Confirmé'
        CANCELLED = 'CANCELLED', 'Annulé'

    appointment_date = models.DateTimeField('Date du rendez-vous')
    reason = models.TextField('Motif')
    prescription = models.FileField(
        'Ordonnance',
        upload_to='prescriptions/',
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
    )
    status = models.CharField(
        'Statut',
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    duration_minutes = models.PositiveIntegerField('Durée (minutes)', default=30)
    created_at = models.DateTimeField('Créé le', auto_now_add=True)
    updated_at = models.DateTimeField('Modifié le', auto_now=True)

    # Deux relations one-to-many indépendantes
    doctor = models.ForeignKey(
        'AccountApp.Doctor',
        verbose_name='Médecin',
        on_delete=models.CASCADE,
        related_name='appointments',
    )
    patient = models.ForeignKey(
        'AccountApp.Patient',
        verbose_name='Patient',
        on_delete=models.CASCADE,
        related_name='appointments',
    )

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        ordering = ['appointment_date']
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date',
            ),
        ]

    def clean(self):
        super().clean()
        if self.appointment_date is None:
            return
        # La règle s'applique à la création ou si la date a été modifiée :
        # un rendez-vous passé reste modifiable (ex. ajout de l'ordonnance).
        date_changed = True
        if self.pk:
            old_date = (
                Appointment.objects.filter(pk=self.pk)
                .values_list('appointment_date', flat=True)
                .first()
            )
            date_changed = old_date != self.appointment_date
        if date_changed and self.appointment_date <= timezone.now():
            raise ValidationError({
                'appointment_date': "La date du rendez-vous doit être postérieure "
                                    "à la date et l'heure actuelles.",
            })

    def __str__(self):
        # Libellé lisible (au lieu de « Appointment object (1) »),
        # date affichée dans le fuseau local (TIME_ZONE)
        date = timezone.localtime(self.appointment_date)
        return f"RDV {self.patient} avec {self.doctor} le {date:%d/%m/%Y %H:%M}"
