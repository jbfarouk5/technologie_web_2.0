from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Doctor, Patient, Speciality, User


# =========================
# DOCTOR ADMIN
# =========================

@admin.register(Doctor)
class DoctorAdminPerso(admin.ModelAdmin):

    list_display = (
        'id',
        'first_name',
        'last_name',
        'lisence_number',
        'phone_number',
    )

    list_filter = ('specialities',)

    search_fields = (
        'first_name',
        'last_name',
        'lisence_number',
    )

    list_per_page = 2

    ordering = ('last_name',)


# =========================
# PATIENT ADMIN
# =========================

@admin.register(Patient)
class PatientAdminPerso(admin.ModelAdmin):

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

@admin.register(Speciality)
class SpecialityAdminPerso(admin.ModelAdmin):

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