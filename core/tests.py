"""Tests for Phase 1 core models, validators, routing, and dynamic home page."""

from io import BytesIO, StringIO

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from core.models import FAQ, Profile, ProfileExperience, Service, SiteSettings
from core.validators import (
    validate_image_file,
    validate_pdf_file,
    validate_whatsapp_number,
)
from portfolio.models import Project, ProjectCategory, TechStack


def make_test_image(name='sample.png', fmt='PNG', size=(20, 20), color=(47, 91, 255)):
    buf = BytesIO()
    Image.new('RGB', size, color=color).save(buf, format=fmt)
    return SimpleUploadedFile(name, buf.getvalue(), content_type=f'image/{fmt.lower()}')


class ValidatorTests(TestCase):
    def test_whatsapp_number_validator(self):
        validate_whatsapp_number('6281234567890')
        validate_whatsapp_number('628211088539')
        for bad in ['08123456789', '+628123456789', '62812', '62abc1234567', '6212345678901234']:
            with self.assertRaises(ValidationError):
                validate_whatsapp_number(bad)

    def test_image_validator_accepts_valid_and_rejects_invalid(self):
        valid_img = make_test_image('ok.png', 'PNG')
        validate_image_file(valid_img)

        bad_ext = SimpleUploadedFile('evil.gif', b'GIF89a', content_type='image/gif')
        with self.assertRaises(ValidationError):
            validate_image_file(bad_ext)

        fake_png = SimpleUploadedFile('fake.png', b'not-an-image', content_type='image/png')
        with self.assertRaises(ValidationError):
            validate_image_file(fake_png)

        too_large = SimpleUploadedFile('big.png', b'x' * (5 * 1024 * 1024 + 1), content_type='image/png')
        with self.assertRaises(ValidationError):
            validate_image_file(too_large)

    def test_pdf_validator_accepts_valid_and_rejects_invalid(self):
        valid_pdf = SimpleUploadedFile('cv.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf')
        validate_pdf_file(valid_pdf)

        bad_ext = SimpleUploadedFile('cv.txt', b'%PDF-1.4\n', content_type='application/pdf')
        with self.assertRaises(ValidationError):
            validate_pdf_file(bad_ext)

        fake_pdf = SimpleUploadedFile('cv.pdf', b'not-a-pdf', content_type='application/pdf')
        with self.assertRaises(ValidationError):
            validate_pdf_file(fake_pdf)

        wrong_mime = SimpleUploadedFile('cv.pdf', b'%PDF-1.4\n', content_type='text/plain')
        with self.assertRaises(ValidationError):
            validate_pdf_file(wrong_mime)

        too_large = SimpleUploadedFile('cv.pdf', b'%PDF-' + b'0' * (5 * 1024 * 1024), content_type='application/pdf')
        with self.assertRaises(ValidationError):
            validate_pdf_file(too_large)


class ModelBehaviorTests(TestCase):
    def test_singletons(self):
        s1 = SiteSettings.get_solo()
        s2 = SiteSettings.load()
        self.assertEqual(s1.pk, 1)
        self.assertEqual(s1.pk, s2.pk)
        self.assertEqual(SiteSettings.objects.count(), 1)

        p1 = Profile.get_solo()
        p2 = Profile.load()
        self.assertEqual(p1.pk, 1)
        self.assertEqual(p1.pk, p2.pk)
        self.assertEqual(Profile.objects.count(), 1)

    def test_unique_slug_collision_handling(self):
        c1 = ProjectCategory.objects.create(name='Aplikasi Web')
        c2 = ProjectCategory.objects.create(name='Aplikasi Web')
        self.assertEqual(c1.slug, 'aplikasi-web')
        self.assertEqual(c2.slug, 'aplikasi-web-2')

        t1 = TechStack.objects.create(name='Django')
        t2 = TechStack.objects.create(name='Django')
        self.assertEqual(t1.slug, 'django')
        self.assertEqual(t2.slug, 'django-2')

        p1 = Project.objects.create(title='Sistem Sekolah', summary='Ringkasan 1')
        p2 = Project.objects.create(title='Sistem Sekolah', summary='Ringkasan 2')
        self.assertEqual(p1.slug, 'sistem-sekolah')
        self.assertEqual(p2.slug, 'sistem-sekolah-2')

    def test_profile_experience_relationship(self):
        profile = Profile.get_solo()
        exp = ProfileExperience.objects.create(
            profile=profile,
            entry_type=ProfileExperience.EntryType.WORK,
            title='Web Developer',
            organization='Zids.id',
            period='2024 — Sekarang',
        )
        self.assertEqual(profile.experiences.count(), 1)
        self.assertEqual(str(exp), 'Web Developer — Zids.id')


class HomePagePhase1Tests(TestCase):
    def test_admin_route_is_disabled(self):
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 404)

    def test_home_page_renders_with_fallback_and_isolated_css(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/static/css/public.css')
        self.assertContains(response, '/static/js/public.js')
        self.assertNotContains(response, '/static/css/output.css')
        # Navbar items required by PRD
        self.assertContains(response, 'Layanan')
        self.assertContains(response, 'Portfolio')
        self.assertContains(response, 'Proses Kerja')
        self.assertContains(response, 'Tentang Saya')
        self.assertContains(response, 'Kontak')
        self.assertContains(response, 'Diskusikan Proyek')
        # Fallback concept cards when no featured projects exist
        self.assertContains(response, 'Sistem Informasi Sekolah')
        self.assertContains(response, 'Lihat Semua Portfolio')
        # Dynamic WhatsApp link from SiteSettings
        self.assertContains(response, 'https://wa.me/628211088539?text=')

    def test_home_page_renders_dynamic_services_faqs_and_max_3_featured_projects(self):
        Service.objects.create(icon='★', title='Layanan Kustom A', description='Desc A', order=1, is_active=True)
        Service.objects.create(icon='✕', title='Layanan Nonaktif', description='Desc X', order=2, is_active=False)

        FAQ.objects.create(question='Pertanyaan Dinamis 1?', answer='Jawaban Dinamis 1.', order=1, is_active=True)
        FAQ.objects.create(question='FAQ Tersembunyi?', answer='Tidak tampil.', order=2, is_active=False)

        cat = ProjectCategory.objects.create(name='Web App')
        stack = TechStack.objects.create(name='Django')
        for idx in range(1, 5):
            proj = Project.objects.create(
                category=cat,
                title=f'Proyek Unggulan {idx}',
                summary=f'Ringkasan proyek {idx}',
                status=Project.Status.PUBLISHED,
                is_featured=True,
                order=idx,
            )
            proj.tech_stacks.add(stack)
        Project.objects.create(
            category=cat,
            title='Proyek Draft Unggulan',
            summary='Tidak boleh tampil',
            status=Project.Status.DRAFT,
            is_featured=True,
            order=0,
        )

        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Layanan Kustom A')
        self.assertNotContains(response, 'Layanan Nonaktif')
        self.assertContains(response, 'Pertanyaan Dinamis 1?')
        self.assertNotContains(response, 'FAQ Tersembunyi?')
        self.assertContains(response, 'Proyek Unggulan 1')
        self.assertContains(response, 'Proyek Unggulan 2')
        self.assertContains(response, 'Proyek Unggulan 3')
        self.assertNotContains(response, 'Proyek Unggulan 4')
        self.assertNotContains(response, 'Proyek Draft Unggulan')
        self.assertNotContains(response, 'gambaran konsep, bukan proyek klien')


class SeedInitialDataCommandTests(TestCase):
    def test_seed_initial_data_is_idempotent(self):
        from django.core.management import call_command

        call_command('seed_initial_data', stdout=StringIO())
        counts_first = (
            SiteSettings.objects.count(),
            Profile.objects.count(),
            ProfileExperience.objects.count(),
            Service.objects.count(),
            FAQ.objects.count(),
            ProjectCategory.objects.count(),
            TechStack.objects.count(),
        )
        self.assertEqual(counts_first[0], 1)
        self.assertEqual(counts_first[1], 1)
        self.assertGreaterEqual(counts_first[2], 1)
        self.assertEqual(counts_first[3], 3)
        self.assertEqual(counts_first[4], 4)
        self.assertGreaterEqual(counts_first[5], 4)
        self.assertGreaterEqual(counts_first[6], 8)

        # Running a second time must not duplicate records
        call_command('seed_initial_data', stdout=StringIO())
        counts_second = (
            SiteSettings.objects.count(),
            Profile.objects.count(),
            ProfileExperience.objects.count(),
            Service.objects.count(),
            FAQ.objects.count(),
            ProjectCategory.objects.count(),
            TechStack.objects.count(),
        )
        self.assertEqual(counts_first, counts_second)
