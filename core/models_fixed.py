from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.conf import settings

User = get_user_model()

class Event(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    date = models.DateField()

    class Meta:
        verbose_name_plural = 'Events'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class CustomField(models.Model):
    FIELD_TYPES = [
        ('text', 'Text'),
        ('number', 'Number'),
        ('dropdown', 'Dropdown'),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='custom_fields')
    label = models.CharField(max_length=100)
    field_type = models.CharField(max_length=10, choices=FIELD_TYPES)
    is_required = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.label} ({self.field_type}) - {self.event}"

class Registration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')

    def __str__(self):
        return f"{self.user.username} - {self.event}"

class FieldValue(models.Model):
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    custom_field = models.ForeignKey(CustomField, on_delete=models.CASCADE)
    value = models.TextField()

    class Meta:
        pass  # unique constraint via custom clean() if needed

    def __str__(self):
        return f"{self.custom_field.label}: {self.value[:50]}"
