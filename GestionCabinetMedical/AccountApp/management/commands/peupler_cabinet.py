"""Données de démonstration pour le Dashboard Admin (partie III de l'étude de cas).

    python manage.py peupler_cabinet

Crée 5 spécialités, 5 médecins, 5 patients, 10 rendez-vous (passés, du jour et à
venir), le groupe « Secrétaires » et le compte staff « secretaire1 ».
Relancer la commande ne crée pas de doublons.
"""
from datetime import date, datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment

SPECIALITES = ['Cardiologie', 'Dermatologie', 'Pédiatrie', 'Neurologie', 'Ophtalmologie']

MEDECINS = [
    # username, prénom, nom, license_number, phone, spécialités
    ('dr.bensalah', 'Ali', 'Ben Salah', 'CA1001', '22334455', ['Cardiologie']),
    ('dr.trabelsi', 'Amira', 'Trabelsi', 'DE2002', '23445566', ['Dermatologie']),
    ('dr.gharbi', 'Karim', 'Gharbi', 'PE3003', '24556677', ['Pédiatrie']),
    ('dr.mansour', 'Leila', 'Mansour', 'NE4004', '25667788', ['Neurologie', 'Cardiologie']),
    ('dr.jaziri', 'Youssef', 'Jaziri', 'OP5005', '26778899', ['Ophtalmologie']),
]

PATIENTS = [
    # username, prénom, nom, CIN, phone, date de naissance
    ('sami.ayari', 'Sami', 'Ayari', '01234567', '50111222', date(1990, 4, 12)),
    ('ines.hammami', 'Inès', 'Hammami', '02345678', '50222333', date(1985, 9, 30)),
    ('omar.zouari', 'Omar', 'Zouari', '03456789', '50333444', date(2015, 1, 5)),
    ('mariem.chaabane', 'Mariem', 'Chaabane', '04567890', '50444555', date(1978, 11, 21)),
    ('hedi.karoui', 'Hédi', 'Karoui', '05678901', '50555666', date(2001, 6, 17)),
]

# (jours par rapport à aujourd'hui, heure, index médecin, index patient, motif, statut)
RENDEZ_VOUS = [
    (-7, 9, 0, 0, "Douleurs thoraciques", Appointment.Status.CONFIRMED),
    (-1, 10, 1, 1, "Eczéma", Appointment.Status.CANCELLED),
    (0, 9, 2, 2, "Vaccination", Appointment.Status.CONFIRMED),
    (0, 11, 0, 3, "Contrôle tension artérielle", Appointment.Status.CONFIRMED),
    (0, 15, 3, 4, "Migraines fréquentes", Appointment.Status.PENDING),
    (1, 9, 4, 0, "Baisse de la vue", Appointment.Status.PENDING),
    (2, 14, 1, 3, "Grain de beauté à examiner", Appointment.Status.PENDING),
    (3, 10, 2, 2, "Fièvre persistante", Appointment.Status.PENDING),
    (5, 16, 3, 1, "Suivi neurologique", Appointment.Status.CONFIRMED),
    (10, 8, 0, 4, "Électrocardiogramme", Appointment.Status.PENDING),
]

PERMISSIONS_SECRETAIRES = [
    ('AppointmentApp', 'view_appointment'),
    ('AppointmentApp', 'add_appointment'),
    ('AppointmentApp', 'change_appointment'),
    ('AccountApp', 'view_doctor'),
    ('AccountApp', 'view_patient'),
    ('AccountApp', 'view_specialty'),
]


class Command(BaseCommand):
    help = "Remplit la base avec des données de démonstration pour le Dashboard Admin."

    def add_arguments(self, parser):
        parser.add_argument(
            '--password-secretaire', default='Secretaire2026!',
            help="Mot de passe du compte secretaire1 (défaut : Secretaire2026!).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        specialites = {
            nom: Specialty.objects.get_or_create(name=nom)[0] for nom in SPECIALITES
        }

        medecins = []
        for username, prenom, nom, licence, phone, specs in MEDECINS:
            medecin, cree = Doctor.objects.get_or_create(
                license_number=licence,
                defaults=dict(username=username, first_name=prenom, last_name=nom,
                              email=f'{username}@cabinet.tn', phone=phone),
            )
            if cree:
                medecin.set_unusable_password()
                medecin.save()
            medecin.specialties.set([specialites[s] for s in specs])
            medecins.append(medecin)

        patients = []
        for username, prenom, nom, cin, phone, naissance in PATIENTS:
            patient, cree = Patient.objects.get_or_create(
                national_id=cin,
                defaults=dict(username=username, first_name=prenom, last_name=nom,
                              email=f'{username}@mail.tn', phone=phone,
                              birth_date=naissance),
            )
            if cree:
                patient.set_unusable_password()
                patient.save()
            patients.append(patient)

        nb_rdv = 0
        if not Appointment.objects.exists():
            aujourd_hui = timezone.localdate()
            for jours, heure, i_med, i_pat, motif, statut in RENDEZ_VOUS:
                quand = timezone.make_aware(
                    datetime.combine(aujourd_hui + timedelta(days=jours), time(heure))
                )
                Appointment.objects.create(
                    doctor=medecins[i_med], patient=patients[i_pat],
                    appointment_date=quand, reason=motif, status=statut,
                )
                nb_rdv += 1

        groupe, _ = Group.objects.get_or_create(name='Secrétaires')
        groupe.permissions.set([
            Permission.objects.get(content_type__app_label=app, codename=code)
            for app, code in PERMISSIONS_SECRETAIRES
        ])

        User = get_user_model()
        secretaire, cree = User.objects.get_or_create(
            username='secretaire1',
            defaults=dict(first_name='Salma', last_name='Secrétaire',
                          email='secretaire1@cabinet.tn', is_staff=True,
                          is_superuser=False),
        )
        if cree:
            secretaire.set_password(options['password_secretaire'])
            secretaire.save()
        secretaire.groups.add(groupe)

        self.stdout.write(self.style.SUCCESS(
            f"{Specialty.objects.count()} spécialités, {Doctor.objects.count()} médecins, "
            f"{Patient.objects.count()} patients, {Appointment.objects.count()} rendez-vous "
            f"({nb_rdv} créés). Groupe « Secrétaires » et compte secretaire1 prêts."
        ))
