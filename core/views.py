"""Public views for core pages (Home, Tentang Saya, CV download)."""

import os

from django.http import FileResponse, Http404
from django.shortcuts import render

from core.models import FAQ, Profile, ProfileExperience, Service, SiteSettings
from portfolio.models import Project, TechStack

DEFAULT_HOME_SERVICES = [
    {
        'icon': '⌘',
        'title': 'Website & aplikasi web',
        'description': (
            'Website atau aplikasi yang dibuka melalui browser untuk mengelola data, '
            'pelanggan, transaksi, pendaftaran, dan kegiatan sehari-hari.'
        ),
    },
    {
        'icon': '▤',
        'title': 'Aplikasi administrasi',
        'description': (
            'Aplikasi untuk membantu mengurus data siswa, jadwal, stok barang, '
            'keuangan, anggota, atau kegiatan di tempat Anda.'
        ),
    },
    {
        'icon': '↗',
        'title': 'Otomatisasi pekerjaan',
        'description': (
            'Mengurangi pekerjaan yang harus dilakukan berulang dan menghubungkan '
            'aplikasi agar data tidak perlu dimasukkan berkali-kali.'
        ),
    },
]

DEFAULT_HOME_FAQS = [
    {
        'question': 'Saya belum tahu harus membuat aplikasi seperti apa. Bisa bertanya dulu?',
        'answer': (
            'Tentu bisa. Ceritakan saja pekerjaan yang terasa sulit atau memakan waktu. '
            'Kita bahas bersama apakah aplikasi bisa membantu dan seperti apa bentuknya.'
        ),
    },
    {
        'question': 'Apakah bisa membuat aplikasi dari awal?',
        'answer': (
            'Bisa. Saya dapat membantu mulai dari merencanakan fitur, membuat tampilan, '
            'membangun aplikasi, sampai menyiapkannya agar bisa digunakan.'
        ),
    },
    {
        'question': 'Berapa biaya dan lama pembuatan aplikasi?',
        'answer': (
            'Biaya dan lama pengerjaan bergantung pada fitur dan tingkat kesulitan aplikasi. '
            'Setelah kebutuhan dibahas, saya akan memberikan perkiraan biaya dan waktu pengerjaan.'
        ),
    },
    {
        'question': 'Apakah aplikasi bisa ditambah fiturnya nanti?',
        'answer': (
            'Bisa. Setelah aplikasi digunakan, fitur baru atau perubahan dapat dibahas '
            'dan dikerjakan sebagai pengembangan berikutnya.'
        ),
    },
]


def home(request):
    """Render dynamic landing page `/` following ui-plan/index.html design."""
    services = list(Service.objects.filter(is_active=True).order_by('order', 'id'))
    if not services and not Service.objects.exists():
        services = DEFAULT_HOME_SERVICES

    featured_projects = list(
        Project.objects.filter(
            status=Project.Status.PUBLISHED,
            is_featured=True,
        )
        .select_related('category')
        .prefetch_related('tech_stacks')
        .order_by('order', '-created_at')[:3]
    )

    faqs = list(FAQ.objects.filter(is_active=True).order_by('order', 'id'))
    if not faqs and not FAQ.objects.exists():
        faqs = DEFAULT_HOME_FAQS

    context = {
        'services': services,
        'featured_projects': featured_projects,
        'faqs': faqs,
        'is_home_page': True,
    }
    return render(request, 'core/home.html', context)


def _format_file_size(num_bytes):
    if num_bytes < 1024:
        return f'{num_bytes} B'
    if num_bytes < 1024 * 1024:
        return f'{num_bytes / 1024:.1f} KB'
    return f'{num_bytes / (1024 * 1024):.2f} MB'


def about(request):
    """Render Tentang Saya page with profile photo, bio, skills, timeline, and CV viewer."""
    profile = Profile.get_solo()
    experiences = list(profile.experiences.filter(is_active=True).order_by('order', '-id'))
    work_experiences = [
        e for e in experiences if e.entry_type == ProfileExperience.EntryType.WORK
    ]
    education_experiences = [
        e
        for e in experiences
        if e.entry_type
        in (ProfileExperience.EntryType.EDUCATION, ProfileExperience.EntryType.CERTIFICATION)
    ]

    profile_stacks = list(
        TechStack.objects.filter(show_on_profile=True).order_by('order', 'name')
    )
    skill_groups = []
    for group_value, group_label in TechStack.Group.choices:
        items = [s for s in profile_stacks if s.group == group_value]
        if items:
            skill_groups.append({'key': group_value, 'label': group_label, 'items': items})

    cv_available = False
    cv_filename = ''
    cv_size_display = ''
    if profile.cv_file and profile.cv_file.name:
        if profile.cv_file.storage.exists(profile.cv_file.name):
            cv_available = True
            cv_filename = os.path.basename(profile.cv_file.name)
            try:
                cv_size_display = _format_file_size(profile.cv_file.size)
            except OSError:
                cv_size_display = ''

    site_settings = SiteSettings.get_solo()
    wa_cv_request_url = site_settings.get_wa_url(
        f'Halo {site_settings.site_name}, bolehkah saya meminta salinan CV terbaru Anda?'
    )

    og_image_url = ''
    if profile.photo:
        og_image_url = request.build_absolute_uri(profile.photo.url)

    context = {
        'profile': profile,
        'work_experiences': work_experiences,
        'education_experiences': education_experiences,
        'skill_groups': skill_groups,
        'cv_available': cv_available,
        'cv_filename': cv_filename,
        'cv_size_display': cv_size_display,
        'wa_cv_request_url': wa_cv_request_url,
        'og_image_url': og_image_url,
    }
    return render(request, 'core/about.html', context)


def cv_download(request):
    """Serve the uploaded CV PDF file as an attachment or return 404 if absent."""
    profile = Profile.get_solo()
    if not profile.cv_file or not profile.cv_file.name:
        raise Http404('File CV belum tersedia.')

    if not profile.cv_file.storage.exists(profile.cv_file.name):
        raise Http404('File CV tidak ditemukan di server.')

    return FileResponse(
        profile.cv_file.open('rb'),
        as_attachment=True,
        filename='CV-Zids.pdf',
        content_type='application/pdf',
    )
