"""Idempotent management command to seed initial Zids.id data."""

from django.core.management.base import BaseCommand

from core.models import FAQ, Profile, ProfileExperience, Service, SiteSettings
from portfolio.models import ProjectCategory, TechStack

INITIAL_SERVICES = [
    {
        'icon': '⌘',
        'title': 'Website & aplikasi web',
        'description': (
            'Website atau aplikasi yang dibuka melalui browser untuk mengelola data, '
            'pelanggan, transaksi, pendaftaran, dan kegiatan sehari-hari.'
        ),
        'order': 1,
    },
    {
        'icon': '▤',
        'title': 'Aplikasi administrasi',
        'description': (
            'Aplikasi untuk membantu mengurus data siswa, jadwal, stok barang, '
            'keuangan, anggota, atau kegiatan di tempat Anda.'
        ),
        'order': 2,
    },
    {
        'icon': '↗',
        'title': 'Otomatisasi pekerjaan',
        'description': (
            'Mengurangi pekerjaan yang harus dilakukan berulang dan menghubungkan '
            'aplikasi agar data tidak perlu dimasukkan berkali-kali.'
        ),
        'order': 3,
    },
]

INITIAL_FAQS = [
    {
        'question': 'Saya belum tahu harus membuat aplikasi seperti apa. Bisa bertanya dulu?',
        'answer': (
            'Tentu bisa. Ceritakan saja pekerjaan yang terasa sulit atau memakan waktu. '
            'Kita bahas bersama apakah aplikasi bisa membantu dan seperti apa bentuknya.'
        ),
        'order': 1,
    },
    {
        'question': 'Apakah bisa membuat aplikasi dari awal?',
        'answer': (
            'Bisa. Saya dapat membantu mulai dari merencanakan fitur, membuat tampilan, '
            'membangun aplikasi, sampai menyiapkannya agar bisa digunakan.'
        ),
        'order': 2,
    },
    {
        'question': 'Berapa biaya dan lama pembuatan aplikasi?',
        'answer': (
            'Biaya dan lama pengerjaan bergantung pada fitur dan tingkat kesulitan aplikasi. '
            'Setelah kebutuhan dibahas, saya akan memberikan perkiraan biaya dan waktu pengerjaan.'
        ),
        'order': 3,
    },
    {
        'question': 'Apakah aplikasi bisa ditambah fiturnya nanti?',
        'answer': (
            'Bisa. Setelah aplikasi digunakan, fitur baru atau perubahan dapat dibahas '
            'dan dikerjakan sebagai pengembangan berikutnya.'
        ),
        'order': 4,
    },
]

INITIAL_CATEGORIES = [
    {'name': 'Aplikasi Web', 'slug': 'aplikasi-web', 'order': 1},
    {'name': 'Sistem Administrasi', 'slug': 'sistem-administrasi', 'order': 2},
    {'name': 'Otomatisasi', 'slug': 'otomatisasi', 'order': 3},
    {'name': 'Website Profil & Bisnis', 'slug': 'website-profil-bisnis', 'order': 4},
]

INITIAL_TECH_STACKS = [
    {'name': 'Python', 'slug': 'python', 'group': TechStack.Group.BACKEND, 'order': 1},
    {'name': 'Django', 'slug': 'django', 'group': TechStack.Group.BACKEND, 'order': 2},
    {'name': 'REST API', 'slug': 'rest-api', 'group': TechStack.Group.BACKEND, 'order': 3},
    {'name': 'HTML & CSS', 'slug': 'html-css', 'group': TechStack.Group.FRONTEND, 'order': 4},
    {'name': 'JavaScript', 'slug': 'javascript', 'group': TechStack.Group.FRONTEND, 'order': 5},
    {'name': 'Tailwind CSS', 'slug': 'tailwind-css', 'group': TechStack.Group.FRONTEND, 'order': 6},
    {'name': 'PostgreSQL', 'slug': 'postgresql', 'group': TechStack.Group.DATABASE, 'order': 7},
    {'name': 'SQLite', 'slug': 'sqlite', 'group': TechStack.Group.DATABASE, 'order': 8},
    {'name': 'Git', 'slug': 'git', 'group': TechStack.Group.TOOLS, 'order': 9},
    {'name': 'Docker', 'slug': 'docker', 'group': TechStack.Group.TOOLS, 'order': 10},
]

INITIAL_EXPERIENCES = [
    {
        'entry_type': ProfileExperience.EntryType.WORK,
        'title': 'Full-Stack Web Developer & Founder',
        'organization': 'Zids.id',
        'period': '2023 — Sekarang',
        'description': (
            'Merancang dan membangun website, sistem administrasi, serta otomatisasi '
            'proses kerja untuk bisnis, sekolah, klinik, dan organisasi.'
        ),
        'order': 1,
    },
]


class Command(BaseCommand):
    help = 'Mengisi data awal Zids.id secara idempoten (SiteSettings, Profile, Service, FAQ, Kategori, TechStack).'

    def handle(self, *args, **options):
        # 1. Singleton SiteSettings
        site_settings, settings_created = SiteSettings.objects.get_or_create(pk=1)
        self.stdout.write(
            f"SiteSettings: {'dibuat' if settings_created else 'sudah ada'} ({site_settings.site_name})"
        )

        # 2. Singleton Profile
        profile, profile_created = Profile.objects.get_or_create(
            pk=1,
            defaults={
                'full_name': 'Zids',
                'role_title': 'Full-Stack Web Developer',
                'location': 'Indonesia',
                'availability_text': 'Tersedia untuk proyek baru',
                'is_available': True,
                'short_bio': (
                    'Saya membantu bisnis, sekolah, klinik, dan organisasi membangun website '
                    'serta aplikasi yang menyelesaikan masalah pekerjaan sehari-hari.'
                ),
                'full_bio': (
                    'Pendekatan saya selalu dimulai dari memahami alur kerja nyata di lapangan — '
                    'bukan langsung menawarkan istilah teknis yang rumit.\n\n'
                    'Dengan memadukan perencanaan fitur yang jelas, antarmuka yang bersih, dan '
                    'fondasi teknologi web yang andal seperti Python & Django, saya membangun '
                    'aplikasi yang nyaman dipakai oleh tim non-teknis maupun mudah dikembangkan di masa depan.'
                ),
            },
        )
        self.stdout.write(
            f"Profile: {'dibuat' if profile_created else 'sudah ada'} ({profile.full_name})"
        )

        # 2b. Default ProfileExperience (only if none exist yet)
        exp_created = 0
        if not profile.experiences.exists():
            for exp_data in INITIAL_EXPERIENCES:
                ProfileExperience.objects.create(profile=profile, **exp_data)
                exp_created += 1
        self.stdout.write(f'ProfileExperience: {exp_created} baru ditambahkan')

        # 3. Initial Services (idempotent by title)
        srv_created = 0
        for item in INITIAL_SERVICES:
            _, created = Service.objects.get_or_create(
                title=item['title'],
                defaults={
                    'icon': item['icon'],
                    'description': item['description'],
                    'order': item['order'],
                    'is_active': True,
                },
            )
            if created:
                srv_created += 1
        self.stdout.write(f'Service: {srv_created} baru ditambahkan (total {Service.objects.count()})')

        # 4. Initial FAQs (idempotent by question)
        faq_created = 0
        for item in INITIAL_FAQS:
            _, created = FAQ.objects.get_or_create(
                question=item['question'],
                defaults={
                    'answer': item['answer'],
                    'order': item['order'],
                    'is_active': True,
                },
            )
            if created:
                faq_created += 1
        self.stdout.write(f'FAQ: {faq_created} baru ditambahkan (total {FAQ.objects.count()})')

        # 5. Project Categories (idempotent by slug)
        cat_created = 0
        for item in INITIAL_CATEGORIES:
            _, created = ProjectCategory.objects.get_or_create(
                slug=item['slug'],
                defaults={'name': item['name'], 'order': item['order']},
            )
            if created:
                cat_created += 1
        self.stdout.write(
            f'ProjectCategory: {cat_created} baru ditambahkan (total {ProjectCategory.objects.count()})'
        )

        # 6. Tech Stacks (idempotent by slug)
        stack_created = 0
        for item in INITIAL_TECH_STACKS:
            _, created = TechStack.objects.get_or_create(
                slug=item['slug'],
                defaults={
                    'name': item['name'],
                    'group': item['group'],
                    'show_on_profile': True,
                    'order': item['order'],
                },
            )
            if created:
                stack_created += 1
        self.stdout.write(
            f'TechStack: {stack_created} baru ditambahkan (total {TechStack.objects.count()})'
        )

        self.stdout.write(self.style.SUCCESS('Seeding data awal Zids.id selesai (idempoten).'))
