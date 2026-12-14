
from django.contrib import admin, messages
from django.utils import timezone

from .models import Appointment


@admin.action(description='Confirmer', permissions=['change'])
def confirmed_appointment(modeladmin, request, queryset):
    now = timezone.now()
    updated = queryset.exclude(status=Appointment.Status.CONFIRMED).update(
        status=Appointment.Status.CONFIRMED,
        updated_at=now,
    )
    modeladmin.message_user(
        request,
        f'Rendez-vous confirmés : {updated}.',
        level=messages.SUCCESS,
    )


class DateAppointmentFilter(admin.SimpleListFilter):
    title = 'Date de rendez-vous'
    parameter_name = 'appointment_period'

    def lookups(self, request, model_admin):
        return (
            ('today', 'Today'),
            ('upcoming', 'Upcoming'),
            ('past', 'Past'),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()
        period = self.value()
        if period == 'today':
            return queryset.filter(appointment_date__date=today)
        if period == 'upcoming':
            return queryset.filter(appointment_date__date__gt=today)
        if period == 'past':
            return queryset.filter(appointment_date__date__lt=today)
        return queryset



@admin.register(Appointment)
class AppointmentAdminPerso(admin.ModelAdmin):

    actions = [confirmed_appointment]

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
        DateAppointmentFilter,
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
