from django.shortcuts import get_object_or_404, redirect
from django.views.generic import FormView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.db import connection
from io import StringIO
import csv
from .models import Event, Registration, FieldValue, CustomField
from .forms import DynamicRegistrationForm

from django.views.generic import TemplateView
class RegistrationView(LoginRequiredMixin, FormView):
    template_name = 'core/registration_form.html'
    success_url = '/success/'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        event_slug = self.kwargs['slug']
        self.event = get_object_or_404(Event, slug=event_slug)
        # Check if already registered
        if Registration.objects.filter(user=self.request.user, event=self.event).exists():
            return redirect('registration-success')
        kwargs['event'] = self.event
        return kwargs

    def get_form_class(self):
        return DynamicRegistrationForm

    def form_valid(self, form):
        registration = Registration.objects.create(
            user=self.request.user,
            event=form.event
        )
        form.save_responses(registration)
        return super().form_valid(form)

class ExportEventDataView(TemplateView):
    def get(self, request, *args, **kwargs):
        event_slug = self.kwargs['slug']
        event = get_object_or_404(Event, slug=event_slug)

        # Performance: Single query with prefetch
        registrations = Registration.objects.filter(event=event).prefetch_related('fieldvalue_set__custom_field')
        custom_fields = event.custom_fields.all()
        headers = ['User', 'Email'] + [cf.label for cf in custom_fields]

        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(headers)

        num_queries_start = len(connection.queries)
        for reg in registrations:
            row = [reg.user.username, reg.user.email]
            field_values = {fv.custom_field.label: fv.value for fv in reg.fieldvalue_set.all()}
            for cf in custom_fields:
                row.append(field_values.get(cf.label, ''))
            writer.writerow(row)
        num_queries_end = len(connection.queries)
        print(f"Export queries: {num_queries_end - num_queries_start}")  # Debug: expect low number

        response = HttpResponse(output.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{event.slug}_registrations.csv"'
        return response

# Simple success view
def registration_success(request):
    return redirect('/')  # Or template
