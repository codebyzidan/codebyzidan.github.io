"""Shared validators for uploaded media, documents, URLs, and WhatsApp numbers."""

import os
import re

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from PIL import Image, UnidentifiedImageError

MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_IMAGE_FORMATS = {'JPEG', 'PNG', 'WEBP'}
ALLOWED_PDF_EXTENSIONS = {'.pdf'}
PDF_MAGIC_BYTES = b'%PDF-'
WHATSAPP_REGEX = re.compile(r'^62\d{8,13}$')

validate_http_url = URLValidator(
    schemes=['http', 'https'],
    message='Masukkan URL yang valid dengan awalan http:// atau https://.',
)


def validate_whatsapp_number(value):
    """Validate Indonesian/international WhatsApp number starting with 62 (10-15 digits)."""
    if not value:
        return
    cleaned = str(value).strip()
    if not WHATSAPP_REGEX.match(cleaned):
        raise ValidationError(
            'Nomor WhatsApp harus diawali 62 dan terdiri dari 10–15 digit angka tanpa tanda + atau spasi (contoh: 6281234567890).'
        )


def validate_image_file(file):
    """Validate image extension, max 5 MB size, and genuine image content via Pillow."""
    if not file:
        return

    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            'Format gambar tidak didukung. Gunakan file .jpg, .jpeg, .png, atau .webp.'
        )

    if file.size > MAX_UPLOAD_SIZE_BYTES:
        raise ValidationError('Ukuran gambar maksimal 5 MB.')

    position = file.tell() if hasattr(file, 'tell') else 0
    try:
        if hasattr(file, 'seek'):
            file.seek(0)
        with Image.open(file) as img:
            img_format = (img.format or '').upper()
            img.verify()
        if img_format not in ALLOWED_IMAGE_FORMATS:
            raise ValidationError(
                'Konten file bukan gambar JPG, PNG, atau WEBP yang valid.'
            )
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValidationError('File yang diunggah bukan gambar yang valid atau file rusak.')
    finally:
        if hasattr(file, 'seek'):
            file.seek(position)


def validate_pdf_file(file):
    """Validate PDF extension, MIME type (when present), %PDF- magic header, and max 5 MB size."""
    if not file:
        return

    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_PDF_EXTENSIONS:
        raise ValidationError('File CV harus berformat PDF (.pdf).')

    if file.size > MAX_UPLOAD_SIZE_BYTES:
        raise ValidationError('Ukuran file CV maksimal 5 MB.')

    content_type = getattr(file, 'content_type', None)
    if content_type and content_type.lower() not in ('application/pdf', 'application/x-pdf'):
        raise ValidationError('Tipe MIME file CV harus application/pdf.')

    position = file.tell() if hasattr(file, 'tell') else 0
    try:
        if hasattr(file, 'seek'):
            file.seek(0)
        header = file.read(len(PDF_MAGIC_BYTES))
    finally:
        if hasattr(file, 'seek'):
            file.seek(position)

    if header != PDF_MAGIC_BYTES:
        raise ValidationError('File yang diunggah bukan dokumen PDF yang valid.')
