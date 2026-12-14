from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm
from django.utils.decorators import method_decorator
from django.views.decorators.debug import sensitive_post_parameters

from .models import Doctor, Patient, Specialty, User


class AccountProfileAdmin(admin.ModelAdmin):
    def get_fields(self, request, obj=None):
        fields = super().get_fields(request, obj)
        if obj is None:
            return (*fields, 'password1', 'password2')
        return fields

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            kwargs.setdefault('form', UserCreationForm)
        return super().get_form(request, obj, **kwargs)

    @method_decorator(sensitive_post_parameters('password1', 'password2'))
    def add_view(self, request, form_url='', extra_context=None):
        return super().add_view(request, form_url, extra_context)



@admin.register(Doctor)
class DoctorAdminPerso(AccountProfileAdmin):

    fields = (
        'username', 'first_name', 'last_name', 'email',
        'license_number', 'phone', 'specialties',
    )
    list_display = (
        'id',
        'first_name',
        'last_name',
        'license_number',
        'phone',
    )

    list_filter = ('specialties',)

    search_fields = (
        'first_name',
        'last_name',
        'license_number',
    )

    list_per_page = 2

    ordering = ('last_name',)


# =========================
# PATIENT ADMIN
# =========================

@admin.register(Patient)
class PatientAdminPerso(AccountProfileAdmin):

    fields = (
        'username', 'first_name', 'last_name', 'email',
        'national_id', 'phone', 'birth_date',
    )
    list_display = (
        'id',
        'first_name',
        'last_name',
        'national_id',
        'phone',
        'birth_date',
    )

    list_filter = ('birth_date',)

    search_fields = (
        'first_name',
        'last_name',
        'national_id',
    )

    list_per_page = 2

    ordering = ('last_name',)


# =========================
# SPECIALITY ADMIN
# =========================

@admin.register(Specialty)
class SpecialtyAdminPerso(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
    )

    search_fields = ('name',)

    list_per_page = 2

    ordering = ('name',)


# =========================
# USER ADMIN
# =========================

admin.site.register(User, UserAdmin)
