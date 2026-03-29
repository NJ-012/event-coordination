# Dynamic Event Registration System

## Architecture Overview
This Django app implements a high-performance dynamic event registration system using:
- **Dynamic Schema**: CustomField for form fields per Event, FieldValue with GenericForeignKey (ContentType) to Registration for flexible key-value storage without fixed columns.
- **Dynamic Forms**: DynamicRegistrationForm builds fields at runtime from CustomField.
- **Performance CSV Export**: Uses `prefetch_related` to avoid N+1 queries, prints query count for verification.

## Setup
1. `venv\\Scripts\\activate.bat` (Windows)
2. `pip install -r requirements.txt`
3. `python manage.py makemigrations`
4. `python manage.py migrate`
5. `python manage.py createsuperuser`
6. `python manage.py runserver`

## Usage
1. Admin: Create Event, add CustomFields (e.g. T-shirt Size dropdown).
2. Login (Django auth).
3. Visit `/register/event-slug/` → Dynamic form → Submit.
4. Export: `/export/event-slug/` → CSV download.

## Performance Note
Export uses:
```python
registrations = Registration.objects.filter(event=event).prefetch_related('fieldvalue_set__custom_field')
```
Test with:
```python
from django.test import TestCase
from django.db import connection
# ... assert len(connection.queries) < expected
```
Proves no N+1 (single query fetches all).
