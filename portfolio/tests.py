"""Tests for Phase 2 public portfolio views, filters, pagination, detail, and Tentang Saya / CV."""

import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from core.models import Profile, ProfileExperience
from portfolio.models import Project, ProjectCategory, ProjectImage, TechStack

User = get_user_model()


def make_image(name='thumb.png'):
    buf = BytesIO()
    Image.new('RGB', (40, 25), color=(47, 91, 255)).save(buf, format='PNG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/png')


class PortfolioPublicViewsTests(TestCase):
    def setUp(self):
        self.cat_web = ProjectCategory.objects.create(name='Aplikasi Web', order=1)
        self.cat_auto = ProjectCategory.objects.create(name='Otomatisasi', order=2)

        self.stack_django = TechStack.objects.create(
            name='Django', group=TechStack.Group.BACKEND, show_on_profile=True, order=1
        )
        self.stack_pg = TechStack.objects.create(
            name='PostgreSQL', group=TechStack.Group.DATABASE, show_on_profile=True, order=2
        )
        self.stack_js = TechStack.objects.create(
            name='JavaScript', group=TechStack.Group.FRONTEND, show_on_profile=True, order=3
        )
        self.stack_redis = TechStack.objects.create(
            name='Redis', group=TechStack.Group.TOOLS, show_on_profile=False, order=4
        )
        self.stack_docker = TechStack.objects.create(
            name='Docker', group=TechStack.Group.TOOLS, show_on_profile=True, order=5
        )

        self.published = Project.objects.create(
            category=self.cat_web,
            title='Sistem Informasi Akademik',
            summary='Aplikasi manajemen siswa, kelas, dan nilai rapor sekolah.',
            problem_statement='Data siswa tersebar di banyak file spreadsheet.',
            solution_description='Membangun aplikasi web terpusat dengan role admin dan guru.',
            key_features='Absensi digital\nRapor otomatis\nEkspor PDF',
            live_url='https://demo.zids.id/akademik',
            repo_url='https://github.com/zids/akademik',
            extra_url='https://docs.zids.id/akademik',
            extra_url_label='Dokumentasi',
            client_or_type='Sekolah Swasta',
            role='Full-Stack Developer',
            year=2026,
            status=Project.Status.PUBLISHED,
            is_featured=True,
            order=1,
        )
        self.published.tech_stacks.add(
            self.stack_django,
            self.stack_pg,
            self.stack_js,
            self.stack_redis,
            self.stack_docker,
        )

        self.other_pub = Project.objects.create(
            category=self.cat_auto,
            title='Bot Sinkronisasi Stok',
            summary='Otomatisasi sinkronisasi stok gudang ke toko online.',
            status=Project.Status.PUBLISHED,
            year=2025,
            order=2,
        )
        self.other_pub.tech_stacks.add(self.stack_django)

        self.draft = Project.objects.create(
            category=self.cat_web,
            title='Proyek Rahasia Draft',
            summary='Belum dipublikasikan.',
            status=Project.Status.DRAFT,
            order=3,
        )

    def test_portfolio_list_shows_only_published_and_supports_filters(self):
        url = reverse('portfolio:list')
        res = self.client.get(url)
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Sistem Informasi Akademik')
        self.assertContains(res, 'Bot Sinkronisasi Stok')
        self.assertNotContains(res, 'Proyek Rahasia Draft')
        # 5 tech stacks -> shows 4 + "+1"
        self.assertContains(res, '+1')
        # Active navbar state on Portfolio & contact link back to /#kontak
        self.assertContains(res, '/#kontak')
        self.assertNotContains(res, '/static/css/output.css')

        # Combined filter: kategori + tech + q
        res_filtered = self.client.get(
            url, {'kategori': 'aplikasi-web', 'tech': 'postgresql', 'q': 'Akademik'}
        )
        self.assertEqual(res_filtered.status_code, 200)
        self.assertContains(res_filtered, 'Sistem Informasi Akademik')
        self.assertNotContains(res_filtered, 'Bot Sinkronisasi Stok')

        # Empty state when filter matches nothing
        res_empty = self.client.get(url, {'q': 'tidak-ada-proyek-ini'})
        self.assertEqual(res_empty.status_code, 200)
        self.assertContains(res_empty, 'Reset Filter')

    def test_portfolio_pagination_preserves_query_params(self):
        for i in range(10):
            p = Project.objects.create(
                category=self.cat_web,
                title=f'Aplikasi Web #{i}',
                summary='Ringkasan',
                status=Project.Status.PUBLISHED,
                order=10 + i,
            )
            p.tech_stacks.add(self.stack_django)

        url = reverse('portfolio:list')
        res_p1 = self.client.get(url, {'kategori': 'aplikasi-web', 'tech': 'django'})
        self.assertEqual(res_p1.status_code, 200)
        self.assertEqual(len(res_p1.context['projects']), 9)
        self.assertContains(res_p1, 'kategori=aplikasi-web&amp;tech=django&amp;page=2')

        res_p2 = self.client.get(url, {'kategori': 'aplikasi-web', 'tech': 'django', 'page': 2})
        self.assertEqual(res_p2.status_code, 200)
        self.assertEqual(len(res_p2.context['projects']), 2)

    @override_settings(MEDIA_ROOT=tempfile.mkdtemp())
    def test_project_detail_public_gallery_links_and_draft_protection(self):
        self.published.thumbnail = make_image('cover.png')
        self.published.save()
        ProjectImage.objects.create(
            project=self.published,
            image=make_image('gal1.png'),
            caption='Tampilan Dashboard Nilai',
            order=1,
        )

        detail_url = reverse('portfolio:detail', kwargs={'slug': self.published.slug})
        res = self.client.get(detail_url)
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Sistem Informasi Akademik')
        self.assertContains(res, 'Tampilan Dashboard Nilai')
        self.assertContains(res, 'Absensi digital')
        self.assertContains(res, 'https://demo.zids.id/akademik')
        self.assertContains(res, 'https://github.com/zids/akademik')
        self.assertContains(res, 'Dokumentasi')
        self.assertContains(res, 'rel="noopener noreferrer"')
        self.assertContains(res, 'property="og:image"')
        self.assertContains(res, 'Bot Sinkronisasi Stok')  # related project
        self.assertContains(res, '/#kontak')

        # Draft returns 404 for anonymous visitor
        draft_url = reverse('portfolio:detail', kwargs={'slug': self.draft.slug})
        self.assertEqual(self.client.get(draft_url).status_code, 404)

        # Non-staff user still gets 404
        regular = User.objects.create_user(username='guest', password='password123')
        self.client.force_login(regular)
        self.assertEqual(self.client.get(draft_url).status_code, 404)

        # Staff user gets 200 draft preview banner
        staff = User.objects.create_user(username='admin', password='password123', is_staff=True)
        self.client.force_login(staff)
        res_preview = self.client.get(draft_url)
        self.assertEqual(res_preview.status_code, 200)
        self.assertContains(res_preview, 'Mode Preview Draft')


class AboutAndCVTests(TestCase):
    @override_settings(MEDIA_ROOT=tempfile.mkdtemp())
    def test_about_page_and_cv_download_with_and_without_cv(self):
        profile = Profile.get_solo()
        profile.full_name = 'Zidan Pratama'
        profile.role_title = 'Full-Stack Web Developer'
        profile.location = 'Jakarta, Indonesia'
        profile.full_bio = 'Membangun sistem web modern.\n\nBerfokus pada kemudahan pakai.'
        profile.github_url = 'https://github.com/codebyzidan'
        profile.save()

        ProfileExperience.objects.create(
            profile=profile,
            entry_type=ProfileExperience.EntryType.WORK,
            title='Lead Web Developer',
            organization='Zids.id',
            period='2023 — Sekarang',
            description='Membangun aplikasi kustom.',
            order=1,
        )
        ProfileExperience.objects.create(
            profile=profile,
            entry_type=ProfileExperience.EntryType.EDUCATION,
            title='S1 Teknik Informatika',
            organization='Universitas Contoh',
            period='2019 — 2023',
            order=1,
        )
        TechStack.objects.create(name='Python', group=TechStack.Group.BACKEND, show_on_profile=True)

        # Without CV: /tentang/ shows fallback & /tentang/cv/download/ returns 404
        res = self.client.get(reverse('core:about'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Zidan Pratama')
        self.assertContains(res, 'Lead Web Developer')
        self.assertContains(res, 'S1 Teknik Informatika')
        self.assertContains(res, 'Python')
        self.assertContains(res, 'Minta CV via WhatsApp')
        self.assertContains(res, '/#kontak')
        self.assertNotContains(res, '/static/css/output.css')

        res_dl_404 = self.client.get(reverse('core:cv_download'))
        self.assertEqual(res_dl_404.status_code, 404)

        # Upload valid CV PDF
        pdf = SimpleUploadedFile('resume.pdf', b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF', content_type='application/pdf')
        profile.cv_file = pdf
        profile.save()
        self.assertIsNotNone(profile.cv_updated_at)

        res_with_cv = self.client.get(reverse('core:about'))
        self.assertEqual(res_with_cv.status_code, 200)
        self.assertContains(res_with_cv, 'Unduh CV (PDF)')
        self.assertContains(res_with_cv, '<iframe')

        res_dl = self.client.get(reverse('core:cv_download'))
        self.assertEqual(res_dl.status_code, 200)
        self.assertEqual(res_dl['Content-Type'], 'application/pdf')
        self.assertIn('attachment; filename="CV-Zids.pdf"', res_dl['Content-Disposition'])
        res_dl.close()
