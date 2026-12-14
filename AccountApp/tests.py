from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Doctor, Patient, Specialty


class SpecialtyViewsTests(TestCase):
    def test_home_and_personalized_greeting(self):
        self.assertContains(self.client.get(reverse('home')), 'Hello, welcome to the Home page!')
        self.assertContains(self.client.get(reverse('homeWithName', args=['Ahmed'])), 'Hello, Ahmed!')

    def test_both_lists_link_to_details_and_handle_missing_records(self):
        self.client.force_login(get_user_model().objects.create_user(username='specialty-reader'))
        for route in ('listSpecialties', 'listSpecialtiesFBV'):
            self.assertContains(self.client.get(reverse(route)), 'Liste vide')

        specialty = Specialty.objects.create(name='Cardiologie')
        detail_url = reverse('detailsSpecialty', args=[specialty.pk])
        for route in ('listSpecialties', 'listSpecialtiesFBV'):
            response = self.client.get(reverse(route))
            self.assertTemplateUsed(response, 'accounts/list_specialty.html')
            self.assertContains(response, f'<a href="{detail_url}">Cardiologie</a>')

        response = self.client.get(detail_url)
        self.assertContains(response, 'Créée le')
        self.assertEqual(response.context['specialty'], specialty)
        self.assertEqual(self.client.get(reverse('detailsSpecialty', args=[specialty.pk + 1])).status_code, 404)

    def test_create_specialty_requires_csrf_and_validates_name(self):
        self.client.force_login(get_user_model().objects.create_user(username='specialty-editor'))
        self.client.handler.enforce_csrf_checks = True
        url = reverse('createSpecialty')
        self.assertEqual(self.client.post(url, {'name': 'Cardiologie'}).status_code, 403)
        response = self.client.get(url)
        token = response.cookies['csrftoken'].value
        invalid = self.client.post(url, {'name': ' ', 'csrfmiddlewaretoken': token})
        self.assertIn('name', invalid.context['form'].errors)
        self.assertFalse(Specialty.objects.exists())

        response = self.client.post(url, {'name': 'Cardiologie', 'csrfmiddlewaretoken': token})
        self.assertRedirects(response, reverse('listSpecialties'))
        specialty = Specialty.objects.get(name='Cardiologie')
        self.assertIsNotNone(specialty.created_at)
        self.assertIsNotNone(specialty.updated_at)


class SpecialtyEditDeleteTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(name='Cardiologie')
        self.doctor = Doctor.objects.create(
            username='doctor', license_number='123456', phone='12345678',
        )
        self.doctor.specialties.add(self.specialty)
        self.client.force_login(self.doctor)
        self.client.handler.enforce_csrf_checks = True

    def test_update_prefills_validates_and_preserves_doctor_associations(self):
        url = reverse('updateSpecialty', args=[self.specialty.pk])
        self.assertEqual(self.client.post(url, {'name': 'Neurologie'}).status_code, 403)
        response = self.client.get(url)
        self.assertContains(response, 'value="Cardiologie"')
        token = response.cookies['csrftoken'].value
        invalid = self.client.post(url, {'name': ' ', 'csrfmiddlewaretoken': token})
        self.assertIn('name', invalid.context['form'].errors)
        self.specialty.refresh_from_db()
        self.assertEqual(self.specialty.name, 'Cardiologie')

        created_at = self.specialty.created_at
        updated_at = self.specialty.updated_at
        response = self.client.post(url, {'name': 'Neurologie', 'csrfmiddlewaretoken': token})
        self.assertRedirects(response, reverse('listSpecialties'))
        self.specialty.refresh_from_db()
        self.assertEqual(self.specialty.name, 'Neurologie')
        self.assertEqual(self.specialty.created_at, created_at)
        self.assertGreater(self.specialty.updated_at, updated_at)
        self.assertEqual(self.doctor.specialties.get(), self.specialty)
        self.assertEqual(Specialty.objects.count(), 1)

    def test_delete_requires_post_and_csrf_and_keeps_doctor(self):
        url = reverse('deleteSpecialty', args=[self.specialty.pk])
        response = self.client.get(url)
        self.assertTemplateUsed(response, 'accounts/confirm_delete_specialty.html')
        self.assertContains(response, 'Cardiologie')
        self.assertTrue(Specialty.objects.filter(pk=self.specialty.pk).exists())
        self.assertEqual(self.client.post(url).status_code, 403)
        self.assertTrue(Specialty.objects.filter(pk=self.specialty.pk).exists())
        token = response.cookies['csrftoken'].value
        response = self.client.post(url, {'csrfmiddlewaretoken': token})
        self.assertRedirects(response, reverse('listSpecialties'))
        self.assertFalse(Specialty.objects.filter(pk=self.specialty.pk).exists())
        self.assertTrue(Doctor.objects.filter(pk=self.doctor.pk).exists())
        self.assertFalse(self.doctor.specialties.exists())

    def test_action_links_and_missing_specialties(self):
        for route in ('listSpecialties', 'listSpecialtiesFBV', 'detailsSpecialty'):
            args = [self.specialty.pk] if route == 'detailsSpecialty' else []
            response = self.client.get(reverse(route, args=args))
            for action in ('updateSpecialty', 'deleteSpecialty'):
                self.assertContains(response, reverse(action, args=[self.specialty.pk]))
        for action in ('updateSpecialty', 'deleteSpecialty'):
            self.assertEqual(self.client.get(reverse(action, args=[self.specialty.pk + 1])).status_code, 404)


class LoginTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.password = 'C4binet!ExamplePass'
        cls.user = get_user_model().objects.create_user(username='login-test', password=cls.password)

    def setUp(self):
        self.client.handler.enforce_csrf_checks = True

    def test_specialty_list_requires_login_and_returns_after_login(self):
        list_url = reverse('listSpecialties')
        response = self.client.get(list_url)
        self.assertRedirects(response, f'{reverse("login")}?next={list_url}')
        response = self.client.post(reverse('login'), {**self.login_data(), 'next': list_url})
        self.assertRedirects(response, list_url)

    def login_data(self):
        response = self.client.get(reverse('login'))
        return {
            'username': self.user.username,
            'password': self.password,
            'csrfmiddlewaretoken': response.cookies['csrftoken'].value,
        }

    def test_login_page_renders_shared_design_and_preserves_next(self):
        response = self.client.get(reverse('login'), {'next': reverse('createSpecialty')})
        self.assertTemplateUsed(response, 'base.html')
        self.assertTemplateUsed(response, 'accounts/login_form.html')
        self.assertContains(response, '/static/accounts/specialty-form.css')
        self.assertContains(response, 'class="login-layout"')
        self.assertContains(response, 'type="password"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, f'name="next" value="{reverse("createSpecialty")}"')

    def test_login_requires_csrf_and_rejects_wrong_credentials(self):
        self.assertEqual(self.client.post(reverse('login'), {
            'username': self.user.username, 'password': self.password,
        }).status_code, 403)
        response = self.client.post(reverse('login'), {**self.login_data(), 'password': 'incorrect'})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].non_field_errors())
        self.assertContains(response, 'role="alert"')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_successful_login_redirects_to_specialties_and_logout_uses_post(self):
        response = self.client.post(reverse('login'), self.login_data())
        self.assertRedirects(response, reverse('listSpecialties'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.user.pk)
        self.assertContains(self.client.get(reverse('listSpecialties')), f'action="{reverse("logout")}"')
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertEqual(self.client.post(reverse('logout')).status_code, 403)
        token = self.client.cookies['csrftoken'].value
        response = self.client.post(reverse('logout'), {'csrfmiddlewaretoken': token})
        self.assertRedirects(response, reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_next_redirects_locally_and_rejects_external_destinations(self):
        for destination, expected in (
            (reverse('createSpecialty'), reverse('createSpecialty')),
            ('https://example.org/', reverse('listSpecialties')),
        ):
            with self.subTest(destination=destination):
                response = self.client.post(reverse('login'), {**self.login_data(), 'next': destination})
                self.assertRedirects(response, expected)

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save(update_fields=['is_active'])
        response = self.client.post(reverse('login'), self.login_data())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].non_field_errors())
        self.assertNotIn('_auth_user_id', self.client.session)


class AccountProfileAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser('admin')
        cls.specialty = Specialty.objects.create(name='Cardiologie')

    def setUp(self):
        self.client.force_login(self.admin)

    def test_admin_hashes_passwords_and_preserves_them_on_profile_edits(self):
        password = 'C4binet!ExamplePass'
        profiles = (
            (Doctor, {'license_number': '123456', 'specialties': [self.specialty.pk]}),
            (Patient, {'national_id': '87654321', 'birth_date': '1990-05-10'}),
        )
        for model, profile_data in profiles:
            with self.subTest(model=model):
                username = model._meta.model_name
                data = {'username': username, 'phone': '12345678', **profile_data}
                add_url = reverse(f'admin:AccountApp_{username}_add')
                invalid = self.client.post(add_url, {
                    **data, 'password1': password, 'password2': 'different',
                })
                self.assertIn('password2', invalid.context['adminform'].form.errors)
                self.assertFalse(model.objects.filter(username=username).exists())

                response = self.client.post(add_url, {
                    **data, 'password1': password, 'password2': password,
                })
                self.assertEqual(response.status_code, 302)
                profile = model.objects.get(username=username)
                password_hash = profile.password
                self.assertNotEqual(password_hash, password)
                self.assertTrue(get_user_model().objects.get(pk=profile.pk).check_password(password))
                if model is Doctor:
                    self.assertEqual(profile.specialties.get(), self.specialty)

                change_url = reverse(f'admin:AccountApp_{username}_change', args=[profile.pk])
                change_form = self.client.get(change_url).context['adminform'].form
                self.assertNotIn('password', change_form.fields)
                self.assertNotIn('password1', change_form.fields)
                response = self.client.post(change_url, {
                    **data, 'first_name': 'Test', 'password': 'ignored',
                })
                self.assertEqual(response.status_code, 302)
                profile.refresh_from_db()
                self.assertEqual(profile.first_name, 'Test')
                self.assertEqual(profile.password, password_hash)
