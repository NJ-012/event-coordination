from django import forms
from .models import CustomField, FieldValue

class DynamicRegistrationForm(forms.Form):
    def __init__(self, *args, event=None, **kwargs):
        self.event = event
        self.registration = None  # Will be set on save
        super().__init__(*args, **kwargs)
        if event:
            for custom_field in event.custom_fields.all():
                field_kwargs = {'label': custom_field.label, 'required': custom_field.is_required}
                if custom_field.field_type == 'text':
                    self.fields[custom_field.label] = forms.CharField(**field_kwargs)
                elif custom_field.field_type == 'number':
                    self.fields[custom_field.label] = forms.FloatField(**field_kwargs)
                elif custom_field.field_type == 'dropdown':
                    # Assume choices defined elsewhere or default; for demo, example choices
                    self.fields[custom_field.label] = forms.ChoiceField(choices=[('s', 'Small'), ('m', 'Medium'), ('l', 'Large')], **field_kwargs)

    def save_responses(self, registration):
        """
        Save dynamic field values to FieldValue instances.
        """
        self.registration = registration
        for custom_field in self.event.custom_fields.all():
            field_name = custom_field.label
            if field_name in self.cleaned_data:
                value = self.cleaned_data[field_name]
                FieldValue.objects.create(
                    content_object=registration,
                    custom_field=custom_field,
                    value=str(value)
                )
