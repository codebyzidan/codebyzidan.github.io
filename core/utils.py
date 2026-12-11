"""Shared utility helpers for slug generation and WhatsApp links."""

import re
from urllib.parse import quote

from django.utils.text import slugify


def generate_unique_slug(instance, source_text, slug_field_name='slug', max_length=120):
    """Generate a unique slug for a model instance with numeric suffix collision handling."""
    raw_value = getattr(instance, slug_field_name, '') or source_text or ''
    base_slug = slugify(raw_value) or slugify(source_text or '') or 'item'
    base_slug = base_slug[:max_length].strip('-') or 'item'

    model_class = instance.__class__
    qs = model_class.objects.all()
    if instance.pk is not None:
        qs = qs.exclude(pk=instance.pk)

    candidate = base_slug
    counter = 2
    while qs.filter(**{slug_field_name: candidate}).exists():
        suffix = f'-{counter}'
        trimmed = base_slug[: max_length - len(suffix)].rstrip('-') or 'item'
        candidate = f'{trimmed}{suffix}'
        counter += 1

    return candidate


def build_whatsapp_url(whatsapp_number, message=''):
    """Build a safe https://wa.me/<number>?text=<encoded> URL or return empty string if invalid."""
    cleaned = re.sub(r'\D', '', str(whatsapp_number or ''))
    if not re.match(r'^62\d{8,13}$', cleaned):
        return ''
    if message:
        return f'https://wa.me/{cleaned}?text={quote(message.strip())}'
    return f'https://wa.me/{cleaned}'
