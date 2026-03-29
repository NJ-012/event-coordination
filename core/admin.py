from django.contrib import admin
from .models import Event, CustomField, Registration, FieldValue

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'date')
    prepopulated_fields = {'slug': ('title',)}

@admin.register(CustomField)
class CustomFieldAdmin(admin.ModelAdmin):
    list_display = ('label', 'field_type', 'is_required', 'event')

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'event', 'created_at')
    list_filter = ('event', 'created_at')

admin.site.register(FieldValue)
