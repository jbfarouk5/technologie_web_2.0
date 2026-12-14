from datetime import datetime, timedelta, timezone as datetime_timezone
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient

from .models import Appointment


class AppointmentAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser('admin')
        doctor = Doctor.objects.create(username='doctor', license_number='123456', phone='12345678')
        patient = Patient.objects.create(
            username='patient', national_id='87654321', phone='12345678', birth_date='1990-05-10',
        )
        cls.now = datetime(2026, 12, 10, 8, tzinfo=datetime_timezone.utc)
        cls.past = Appointment.objects.create(
            doctor=doctor, patient=patient, reason='Past', appointment_date=cls.now - timedelta(days=1),
        )
        cls.today = Appointment.objects.create(
            doctor=doctor, patient=patient, reason='Today', appointment_date=cls.now - timedelta(hours=9),
        )
        cls.upcoming = Appointment.objects.create(
            doctor=doctor, patient=patient, reason='Upcoming', appointment_date=cls.now + timedelta(days=1),
        )

    def setUp(self):
        self.client.force_login(self.admin)
        self.url = reverse('admin:AppointmentApp_appointment_changelist')

    def test_bulk_confirmation_updates_only_selected_appointments(self):
        response = self.client.post(self.url, {
            'action': 'confirmed_appointment',
            '_selected_action': [self.today.pk, self.upcoming.pk],
        })
        self.assertRedirects(response, self.url)
        for appointment in (self.today, self.upcoming):
            appointment.refresh_from_db()
            self.assertEqual(appointment.status, Appointment.Status.CONFIRMED)
        self.past.refresh_from_db()
        self.assertEqual(self.past.status, Appointment.Status.PENDING)

    def test_staff_with_view_permission_cannot_confirm(self):
        viewer = get_user_model().objects.create_user('viewer', is_staff=True)
        viewer.user_permissions.add(Permission.objects.get(codename='view_appointment'))
        self.client.force_login(viewer)
        self.assertNotContains(self.client.get(self.url), 'value="confirmed_appointment"')
        self.client.post(self.url, {
            'action': 'confirmed_appointment',
            '_selected_action': [self.today.pk],
        })
        self.today.refresh_from_db()
        self.assertEqual(self.today.status, Appointment.Status.PENDING)

    def test_date_filter_uses_the_active_timezone_and_combines_with_status(self):
        with timezone.override('Africa/Tunis'), patch('django.utils.timezone.now', return_value=self.now):
            for period, appointment in (
                ('past', self.past), ('today', self.today), ('upcoming', self.upcoming),
            ):
                with self.subTest(period=period):
                    response = self.client.get(self.url, {'appointment_period': period})
                    self.assertEqual(list(response.context['cl'].queryset), [appointment])
            response = self.client.get(self.url, {
                'appointment_period': 'today',
                'status__exact': Appointment.Status.CONFIRMED,
            })
            self.assertFalse(response.context['cl'].queryset.exists())
