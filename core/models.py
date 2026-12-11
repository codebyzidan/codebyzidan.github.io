"""Core models for Zids.id: site settings, personal profile, services, and FAQs."""

from django.db import models
from django.utils import timezone

from core.utils import build_whatsapp_url
from core.validators import (
    validate_http_url,
    validate_image_file,
    validate_pdf_file,
    validate_whatsapp_number,
)


class SiteSettings(models.Model):
    """Singleton global site settings and WhatsApp contact configuration."""

    site_name = models.CharField('Nama Situs', max_length=120, default='Zids.id')
    meta_description = models.TextField(
        'Deskripsi Meta SEO',
        default=(
            'Jasa pembuatan website dan aplikasi untuk membantu bisnis, sekolah, '
            'dan organisasi menyelesaikan pekerjaan sehari-hari.'
        ),
    )
    whatsapp_number = models.CharField(
        'Nomor WhatsApp',
        max_length=20,
        default='628211088539',
        validators=[validate_whatsapp_number],
        help_text='Format internasional tanpa + atau spasi, contoh: 6281234567890.',
    )
    wa_msg_default = models.TextField(
        'Pesan Pembuka Umum (Floating & Navbar)',
        default='Halo Zids.id, saya ingin bertanya tentang jasa pembuatan website atau aplikasi.',
    )
    wa_msg_new = models.TextField(
        'Pesan Pembuka — Buat Aplikasi Baru',
        default=(
            'Halo Zids.id, saya ingin membuat aplikasi baru. '
            'Saya punya ide atau kebutuhan yang ingin didiskusikan.'
        ),
    )
    wa_msg_improve = models.TextField(
        'Pesan Pembuka — Kembangkan Aplikasi',
        default=(
            'Halo Zids.id, saya sudah memiliki website atau aplikasi '
            'dan ingin mengembangkan atau memperbaikinya.'
        ),
    )
    wa_msg_consult = models.TextField(
        'Pesan Pembuka — Konsultasi Dulu',
        default=(
            'Halo Zids.id, saya ingin konsultasi terlebih dahulu. '
            'Saya memiliki kendala dalam pekerjaan dan ingin mencari solusi yang tepat.'
        ),
    )
    footer_tagline = models.CharField(
        'Tagline Footer',
        max_length=200,
        default='Membuat aplikasi untuk kebutuhan nyata.',
    )
    updated_at = models.DateTimeField('Terakhir Diperbarui', auto_now=True)

    class Meta:
        verbose_name = 'Pengaturan Situs'
        verbose_name_plural = 'Pengaturan Situs'

    def __str__(self):
        return f'Pengaturan Situs ({self.site_name})'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @classmethod
    def load(cls):
        return cls.get_solo()

    def get_wa_url(self, message=None):
        text = self.wa_msg_default if message is None else message
        return build_whatsapp_url(self.whatsapp_number, text)


class Profile(models.Model):
    """Singleton personal profile for the Tentang Saya page and CV management."""

    full_name = models.CharField('Nama Lengkap', max_length=150, default='Zids')
    role_title = models.CharField(
        'Peran / Headline',
        max_length=150,
        default='Full-Stack Web Developer',
    )
    location = models.CharField('Lokasi', max_length=120, blank=True, default='Indonesia')
    availability_text = models.CharField(
        'Status Ketersediaan',
        max_length=160,
        blank=True,
        default='Tersedia untuk proyek baru',
    )
    is_available = models.BooleanField('Tersedia untuk Proyek', default=True)
    short_bio = models.TextField(
        'Ringkasan Bio',
        blank=True,
        default=(
            'Membantu bisnis, sekolah, klinik, dan organisasi membangun website '
            'serta aplikasi yang menyelesaikan masalah operasional sehari-hari.'
        ),
    )
    full_bio = models.TextField('Bio Lengkap', blank=True)
    photo = models.ImageField(
        'Foto Profil',
        upload_to='profile/photos/',
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    cv_file = models.FileField(
        'File CV (PDF)',
        upload_to='profile/cv/',
        blank=True,
        null=True,
        validators=[validate_pdf_file],
    )
    cv_updated_at = models.DateTimeField('CV Terakhir Diperbarui', blank=True, null=True)
    email = models.EmailField('Email', blank=True)
    github_url = models.URLField('GitHub URL', blank=True, validators=[validate_http_url])
    linkedin_url = models.URLField('LinkedIn URL', blank=True, validators=[validate_http_url])
    website_url = models.URLField('Website / Sosial Lain', blank=True, validators=[validate_http_url])
    updated_at = models.DateTimeField('Terakhir Diperbarui', auto_now=True)

    class Meta:
        verbose_name = 'Profil Pemilik'
        verbose_name_plural = 'Profil Pemilik'

    def __str__(self):
        return self.full_name or 'Profil Zids.id'

    def save(self, *args, **kwargs):
        self.pk = 1
        previous_cv_name = ''
        if Profile.objects.filter(pk=1).exists():
            previous_cv_name = (
                Profile.objects.filter(pk=1).values_list('cv_file', flat=True).first() or ''
            )

        current_cv_name = self.cv_file.name if self.cv_file else ''
        if not current_cv_name:
            self.cv_updated_at = None
        elif current_cv_name != previous_cv_name or self.cv_updated_at is None:
            self.cv_updated_at = timezone.now()

        super().save(*args, **kwargs)

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @classmethod
    def load(cls):
        return cls.get_solo()

    @property
    def initials(self):
        parts = [part[0].upper() for part in (self.full_name or '').split() if part]
        return ''.join(parts[:2]) or 'Z'


class ProfileExperience(models.Model):
    """Work experience, education, or certification timeline entry."""

    class EntryType(models.TextChoices):
        WORK = 'work', 'Pengalaman Kerja / Proyek'
        EDUCATION = 'education', 'Pendidikan'
        CERTIFICATION = 'certification', 'Sertifikasi'

    profile = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='experiences',
        verbose_name='Profil',
    )
    entry_type = models.CharField(
        'Jenis Riwayat',
        max_length=20,
        choices=EntryType.choices,
        default=EntryType.WORK,
    )
    title = models.CharField('Posisi / Gelar / Judul', max_length=160)
    organization = models.CharField('Instansi / Perusahaan', max_length=160)
    period = models.CharField('Periode', max_length=80, help_text='Contoh: 2023 — Sekarang')
    description = models.TextField('Deskripsi Singkat', blank=True)
    order = models.IntegerField('Urutan', default=0)
    is_active = models.BooleanField('Tampilkan', default=True)

    class Meta:
        ordering = ['order', '-id']
        verbose_name = 'Riwayat Pengalaman / Pendidikan'
        verbose_name_plural = 'Riwayat Pengalaman & Pendidikan'

    def __str__(self):
        return f'{self.title} — {self.organization}'


class Service(models.Model):
    """Service cards displayed on the landing page."""

    icon = models.CharField('Ikon / Simbol', max_length=24, default='⌘')
    title = models.CharField('Judul Layanan', max_length=120)
    description = models.TextField('Deskripsi Singkat')
    order = models.IntegerField('Urutan', default=0)
    is_active = models.BooleanField('Aktif', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Layanan'
        verbose_name_plural = 'Layanan'

    def __str__(self):
        return self.title


class FAQ(models.Model):
    """Frequently Asked Questions displayed on the landing page."""

    question = models.CharField('Pertanyaan', max_length=255)
    answer = models.TextField('Jawaban')
    order = models.IntegerField('Urutan', default=0)
    is_active = models.BooleanField('Aktif', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQ'

    def __str__(self):
        return self.question
