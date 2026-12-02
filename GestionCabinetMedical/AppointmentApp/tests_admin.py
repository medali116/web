from io import StringIO

from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient

from .models import Appointment


class AdminBackOfficeTests(TestCase):
    """Partie III : Dashboard Admin (données de peupler_cabinet)."""

    @classmethod
    def setUpTestData(cls):
        call_command('peupler_cabinet', stdout=StringIO())
        cls.admin = get_user_model().objects.create_superuser('admin', 'admin@test.tn', 'x')
        cls.secretaire = get_user_model().objects.get(username='secretaire1')

    def setUp(self):
        self.client.force_login(self.admin)

    def url(self, model, view='changelist', *args):
        return reverse(f'admin:{model._meta.app_label}_{model._meta.model_name}_{view}',
                       args=args)

    # --- données de démonstration ------------------------------------------

    def test_seed_counts(self):
        self.assertEqual(Doctor.objects.count(), 5)
        self.assertEqual(Patient.objects.count(), 5)
        self.assertEqual(Appointment.objects.count(), 10)
        call_command('peupler_cabinet', stdout=StringIO())
        self.assertEqual(Appointment.objects.count(), 10)  # pas de doublons

    # --- pages du dashboard -------------------------------------------------

    def test_all_pages_load(self):
        from AccountApp.models import Specialty
        for model in (Specialty, Doctor, Patient, Appointment, get_user_model()):
            self.assertEqual(self.client.get(self.url(model)).status_code, 200, model)
            self.assertEqual(self.client.get(self.url(model, 'add')).status_code, 200, model)

    def test_appointment_label_readable(self):
        rdv = Appointment.objects.first()
        self.assertTrue(str(rdv).startswith('RDV '))
        self.assertNotIn('object', str(rdv))

    def test_patient_change_page_shows_appointments_inline(self):
        patient = Patient.objects.get(national_id='01234567')
        response = self.client.get(self.url(Patient, 'change', patient.pk))
        self.assertContains(response, 'Douleurs thoraciques')
        # identifiant métier en lecture seule après création
        self.assertNotContains(response, 'name="national_id"')

    def test_doctor_license_number_readonly_on_change(self):
        doctor = Doctor.objects.first()
        response = self.client.get(self.url(Doctor, 'change', doctor.pk))
        self.assertNotContains(response, 'name="license_number"')
        response = self.client.get(self.url(Doctor, 'add'))
        self.assertContains(response, 'name="license_number"')

    def test_search_by_patient_cin(self):
        response = self.client.get(self.url(Appointment), {'q': '01234567'})
        self.assertEqual(response.context['cl'].result_count, 2)

    def test_date_range_filter(self):
        today = timezone.localdate()
        cl = self.client.get(self.url(Appointment), {'periode': 'today'}).context['cl']
        self.assertEqual(cl.result_count, 3)
        self.assertTrue(all(timezone.localtime(a.appointment_date).date() == today
                            for a in cl.queryset))
        cl = self.client.get(self.url(Appointment), {'periode': 'upcoming'}).context['cl']
        self.assertTrue(all(a.appointment_date >= timezone.now() for a in cl.queryset))

    def test_add_appointment_in_past_rejected_by_admin_form(self):
        response = self.client.post(self.url(Appointment, 'add'), {
            'doctor': Doctor.objects.first().pk, 'patient': Patient.objects.first().pk,
            'appointment_date_0': '01/01/2020', 'appointment_date_1': '10:00',
            'duration_minutes': 30, 'status': 'PENDING', 'reason': 'Test',
        })
        self.assertEqual(response.status_code, 200)  # formulaire réaffiché avec l'erreur
        self.assertEqual(Appointment.objects.count(), 10)

    def test_bulk_actions(self):
        ids = list(Appointment.objects.values_list('pk', flat=True)[:4])
        self.client.post(self.url(Appointment), {
            'action': 'confirmer_rendez_vous', ACTION_CHECKBOX_NAME: ids})
        self.assertEqual(Appointment.objects.filter(pk__in=ids, status='CONFIRMED').count(), 4)
        self.client.post(self.url(Appointment), {
            'action': 'annuler_rendez_vous', ACTION_CHECKBOX_NAME: ids})
        self.assertEqual(Appointment.objects.filter(pk__in=ids, status='CANCELLED').count(), 4)

    # --- groupe « Secrétaires » ---------------------------------------------

    def test_secretaire_permissions(self):
        self.client.force_login(self.secretaire)
        rdv = Appointment.objects.first()
        doctor = Doctor.objects.first()
        self.assertEqual(self.client.get(self.url(Appointment)).status_code, 200)
        self.assertEqual(self.client.get(self.url(Appointment, 'add')).status_code, 200)
        self.assertEqual(self.client.get(self.url(Appointment, 'change', rdv.pk)).status_code, 200)
        self.assertEqual(self.client.get(self.url(Appointment, 'delete', rdv.pk)).status_code, 403)
        self.assertEqual(self.client.get(self.url(Doctor, 'change', doctor.pk)).status_code, 200)
        self.assertEqual(self.client.get(self.url(Doctor, 'add')).status_code, 403)
        self.assertEqual(self.client.get(self.url(get_user_model())).status_code, 403)
