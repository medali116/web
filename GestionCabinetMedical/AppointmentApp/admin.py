from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment


# --- Inline : historique des rendez-vous dans la fiche du patient ----------

class AppointmentInline(admin.StackedInline):
    """Déclaré ici et importé dans AccountApp/admin.py (PatientAdmin.inlines)."""
    model = Appointment
    extra = 0
    fields = ('doctor', 'appointment_date', 'duration_minutes', 'status',
              'reason', 'prescription')
    ordering = ('-appointment_date',)


# --- Filtre personnalisé sur la date du rendez-vous ------------------------

class DateRangeFilter(admin.SimpleListFilter):
    title = "date du rendez-vous"
    parameter_name = 'periode'

    def lookups(self, request, model_admin):
        return (
            ('today', "Aujourd'hui"),
            ('week', "Cette semaine"),
            ('upcoming', "À venir"),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == 'today':
            return queryset.filter(appointment_date__date=today)
        if self.value() == 'week':
            monday = today - timedelta(days=today.weekday())
            return queryset.filter(
                appointment_date__date__gte=monday,
                appointment_date__date__lt=monday + timedelta(days=7),
            )
        if self.value() == 'upcoming':
            return queryset.filter(appointment_date__gte=timezone.now())
        return queryset


# --- Actions en masse --------------------------------------------------------
# queryset.update() : une seule requête SQL, sans save() ni clean(),
# donc applicable aussi à un rendez-vous déjà passé.

@admin.action(description="Confirmer les rendez-vous sélectionnés")
def confirmer_rendez_vous(modeladmin, request, queryset):
    n = queryset.update(status=Appointment.Status.CONFIRMED)
    modeladmin.message_user(request, f"{n} rendez-vous confirmé(s).")


@admin.action(description="Annuler les rendez-vous sélectionnés")
def annuler_rendez_vous(modeladmin, request, queryset):
    n = queryset.update(status=Appointment.Status.CANCELLED)
    modeladmin.message_user(request, f"{n} rendez-vous annulé(s).")


# --- Appointment -------------------------------------------------------------

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_date', 'doctor', 'patient', 'duration_minutes', 'status')
    list_filter = ('status', 'doctor', DateRangeFilter)
    search_fields = ('patient__last_name', 'patient__national_id',
                     'doctor__last_name', 'doctor__license_number')
    ordering = ('-appointment_date',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ("Participants", {"fields": ("doctor", "patient")}),
        ("Planification", {"fields": ("appointment_date", "duration_minutes", "status")}),
        ("Dossier", {"fields": ("reason", "prescription")}),
        ("Suivi", {"fields": ("created_at", "updated_at")}),
    )
    actions = [confirmer_rendez_vous, annuler_rendez_vous]

    # Pour aller plus loin
    autocomplete_fields = ('doctor', 'patient')
    list_per_page = 20
