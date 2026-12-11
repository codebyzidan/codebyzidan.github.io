"""Portfolio models: categories, tech stacks, projects, and project gallery images."""

from django.db import models
from django.urls import reverse

from core.utils import generate_unique_slug
from core.validators import validate_http_url, validate_image_file


class ProjectCategory(models.Model):
    """Category for organizing portfolio projects."""

    name = models.CharField('Nama Kategori', max_length=100)
    slug = models.SlugField('Slug', max_length=120, unique=True, blank=True)
    order = models.IntegerField('Urutan', default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Kategori Proyek'
        verbose_name_plural = 'Kategori Proyek'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.slug = generate_unique_slug(self, self.name, max_length=120)
        super().save(*args, **kwargs)


class TechStack(models.Model):
    """Technology tags used on portfolio projects and optionally on Tentang Saya."""

    class Group(models.TextChoices):
        BACKEND = 'backend', 'Backend'
        FRONTEND = 'frontend', 'Frontend'
        DATABASE = 'database', 'Database'
        TOOLS = 'tools', 'Tools & Lainnya'

    name = models.CharField('Nama Teknologi', max_length=80)
    slug = models.SlugField('Slug', max_length=100, unique=True, blank=True)
    group = models.CharField(
        'Kelompok',
        max_length=30,
        choices=Group.choices,
        default=Group.BACKEND,
    )
    show_on_profile = models.BooleanField('Tampilkan di Halaman Tentang Saya', default=True)
    order = models.IntegerField('Urutan', default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Tech Stack'
        verbose_name_plural = 'Tech Stack'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.slug = generate_unique_slug(self, self.name, max_length=100)
        super().save(*args, **kwargs)


class Project(models.Model):
    """Portfolio project with case study details, media, links, and tech stacks."""

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'

    category = models.ForeignKey(
        ProjectCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='projects',
        verbose_name='Kategori',
    )
    tech_stacks = models.ManyToManyField(
        TechStack,
        blank=True,
        related_name='projects',
        verbose_name='Tech Stack',
    )
    title = models.CharField('Judul Proyek', max_length=180)
    slug = models.SlugField('Slug', max_length=200, unique=True, blank=True)
    summary = models.CharField('Ringkasan Singkat', max_length=320)
    problem_statement = models.TextField('Latar Belakang / Masalah', blank=True)
    solution_description = models.TextField('Solusi yang Dibangun', blank=True)
    key_features = models.TextField(
        'Fitur Utama / Hasil',
        blank=True,
        help_text='Tulis satu poin fitur per baris.',
    )
    thumbnail = models.ImageField(
        'Gambar Sampul (Thumbnail)',
        upload_to='projects/thumbnails/',
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    live_url = models.URLField('URL Live Demo / Website', blank=True, validators=[validate_http_url])
    repo_url = models.URLField('URL Repository / Kode', blank=True, validators=[validate_http_url])
    extra_url = models.URLField('Tautan Tambahan', blank=True, validators=[validate_http_url])
    extra_url_label = models.CharField(
        'Label Tautan Tambahan',
        max_length=80,
        blank=True,
        help_text='Contoh: Dokumentasi, Studi Kasus, Video Demo',
    )
    client_or_type = models.CharField('Klien / Tipe Proyek', max_length=120, blank=True)
    role = models.CharField('Peran', max_length=120, blank=True)
    year = models.PositiveSmallIntegerField('Tahun', blank=True, null=True)
    status = models.CharField(
        'Status Publikasi',
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    is_featured = models.BooleanField(
        'Tampilkan di Beranda (Unggulan)',
        default=False,
        db_index=True,
    )
    order = models.IntegerField('Urutan', default=0)
    created_at = models.DateTimeField('Dibuat Pada', auto_now_add=True)
    updated_at = models.DateTimeField('Diperbarui Pada', auto_now=True)

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = 'Proyek Portfolio'
        verbose_name_plural = 'Proyek Portfolio'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.slug = generate_unique_slug(self, self.title, max_length=200)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('portfolio:detail', kwargs={'slug': self.slug})

    @property
    def feature_list(self):
        items = []
        for raw_line in (self.key_features or '').splitlines():
            cleaned = raw_line.strip().lstrip('-•* ').strip()
            if cleaned:
                items.append(cleaned)
        return items


class ProjectImage(models.Model):
    """Additional gallery images belonging to a portfolio project."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='Proyek',
    )
    image = models.ImageField(
        'Gambar Galeri',
        upload_to='projects/gallery/',
        validators=[validate_image_file],
    )
    caption = models.CharField('Keterangan Gambar', max_length=200, blank=True)
    order = models.IntegerField('Urutan', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Gambar Galeri Proyek'
        verbose_name_plural = 'Gambar Galeri Proyek'

    def __str__(self):
        return f'{self.project.title} — Gambar #{self.order}'
