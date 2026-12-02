
from django.contrib import admin
from .models import Appointment


# =========================
# APPOINTMENT ADMIN
# =========================

@admin.register(Appointment)
class AppointmentAdminPerso(admin.ModelAdmin):

    list_display = (
        'id',
        'patient',
        'doctor',
        'appointment_date',
        'duration_minutes',
        'status',
    )

    list_filter = (
        'status',
        'appointment_date',
        'doctor',
    )

    search_fields = (
        'patient__first_name',
        'patient__last_name',
        'doctor__first_name',
        'doctor__last_name',
        'reason',
    )

    list_per_page = 2

    ordering = ('appointment_date',)
