"""Comprehensive integration tests for Custom Admin Dashboard (labb.io)."""

import os
import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from core.models import FAQ, Profile, ProfileExperience, Service, SiteSettings
from portfolio.models import Project, ProjectCategory, ProjectImage, TechStack

User = get_user_model()


def make_image_file(name='img.png', fmt='PNG', size=(32, 20), color=(47, 91, 255)):
    buf = BytesIO()
    Image.new('RGB', size, color=color).save(buf, format=fmt)
    return SimpleUploadedFile(name, buf.getvalue(), content_type=f'image/{fmt.lower()}')


def make_pdf_file(name='cv.pdf'):
    return SimpleUploadedFile(
        name,
        b'%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF',
        content_type='application/pdf',
    )


class DashboardAccessAndAuthTests(TestCase):
    def setUp(self):
        self.regular_user = User.objects.create_user(
            username='regular', password='password123', is_staff=False
        )
        self.staff_user = User.objects.create_user(
            username='admin', password='password123', is_staff=True
        )

    def test_anonymous_redirected_to_login_on_all_dashboard_pages(self):
        protected_urls = [
            reverse('dashboard:index'),
            reverse('dashboard:project_list'),
            reverse('dashboard:project_create'),
            reverse('dashboard:taxonomy_list'),
            reverse('dashboard:profile_edit'),
            reverse('dashboard:service_list'),
            reverse('dashboard:faq_list'),
            reverse('dashboard:settings_edit'),
        ]
        for url in protected_urls:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 302)
            self.assertIn(reverse('dashboard:login'), res.url)

    def test_non_staff_user_gets_403_and_cannot_login_to_dashboard(self):
        # Attempting login with non-staff credentials shows error
        res_login = self.client.post(
            reverse('dashboard:login'),
            {'username': 'regular', 'password': 'password123'},
        )
        self.assertEqual(res_login.status_code, 200)
        self.assertContains(res_login, 'tidak memiliki izin akses')

        # Even if logged in via session, dashboard views return 403
        self.client.force_login(self.regular_user)
        self.assertEqual(self.client.get(reverse('dashboard:index')).status_code, 403)
        self.assertEqual(self.client.get(reverse('dashboard:project_list')).status_code, 403)

    def test_staff_login_overview_isolation_and_post_logout(self):
        # Login page loads labb output.css and NOT public.css
        res_get = self.client.get(reverse('dashboard:login'))
        self.assertEqual(res_get.status_code, 200)
        self.assertContains(res_get, '/static/css/output.css')
        self.assertNotContains(res_get, '/static/css/public.css')

        # Wrong password rejected
        res_bad = self.client.post(
            reverse('dashboard:login'),
            {'username': 'admin', 'password': 'wrong'},
        )
        self.assertEqual(res_bad.status_code, 200)
        self.assertContains(res_bad, 'tidak valid')

        # Valid login redirects to dashboard index
        res_ok = self.client.post(
            reverse('dashboard:login'),
            {'username': 'admin', 'password': 'password123'},
            follow=True,
        )
        self.assertEqual(res_ok.status_code, 200)
        self.assertContains(res_ok, 'Ringkasan Dashboard')
        self.assertContains(res_ok, '/static/css/output.css')
        self.assertNotContains(res_ok, '/static/css/public.css')

        # GET logout is not allowed (405)
        self.assertEqual(self.client.get(reverse('dashboard:logout')).status_code, 405)

        # POST logout logs out and redirects to login
        res_logout = self.client.post(reverse('dashboard:logout'), follow=True)
        self.assertEqual(res_logout.status_code, 200)
        self.assertContains(res_logout, 'telah keluar')
        self.assertEqual(self.client.get(reverse('dashboard:index')).status_code, 302)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class DashboardCRUDTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username='admin', password='password123', is_staff=True, is_superuser=True
        )
        self.client.force_login(self.staff_user)

    def test_portfolio_crud_with_thumbnail_gallery_and_quick_tech_stack(self):
        cat = ProjectCategory.objects.create(name='Aplikasi Web')
        stack1 = TechStack.objects.create(name='Django', group=TechStack.Group.BACKEND)

        # Quick add tech stack endpoint
        res_quick = self.client.post(
            reverse('dashboard:quick_tech_stack'),
            {'name': 'Tailwind CSS', 'group': 'frontend'},
        )
        self.assertEqual(res_quick.status_code, 201)
        quick_data = res_quick.json()
        self.assertTrue(quick_data['ok'])
        stack2_id = quick_data['id']

        # Create project form must not pre-check tech stacks or is_featured, and must have numeric values
        res_create_get = self.client.get(reverse('dashboard:project_create'))
        self.assertEqual(res_create_get.status_code, 200)
        self.assertContains(res_create_get, f'name="tech_stacks" value="{stack1.pk}"')
        self.assertNotContains(res_create_get, f'name="tech_stacks" value="{stack1.pk}" checked')

        # Create project with thumbnail + 2 gallery images
        res_create = self.client.post(
            reverse('dashboard:project_create'),
            {
                'title': 'Aplikasi Antrean Klinik',
                'slug': '',
                'category': cat.pk,
                'year': 2026,
                'client_or_type': 'Klinik Pratama',
                'role': 'Full-Stack Developer',
                'summary': 'Sistem manajemen antrean pasien dan rekam kunjungan.',
                'problem_statement': 'Antrean manual menyebabkan penumpukan.',
                'solution_description': 'Layar antrean real-time dan loket pendaftaran digital.',
                'key_features': 'Nomor antrean otomatis\nLaporan kunjungan harian',
                'tech_stacks': [stack1.pk, stack2_id],
                'thumbnail': make_image_file('clinic-thumb.png'),
                'gallery_images': [
                    make_image_file('clinic-gal-1.png'),
                    make_image_file('clinic-gal-2.png'),
                ],
                'live_url': 'https://klinik.zids.id',
                'repo_url': 'https://github.com/zids/klinik',
                'extra_url': '',
                'extra_url_label': '',
                'status': Project.Status.PUBLISHED,
                'is_featured': 'on',
                'order': 1,
            },
            follow=True,
        )
        self.assertEqual(res_create.status_code, 200)
        project = Project.objects.get(title='Aplikasi Antrean Klinik')
        self.assertEqual(project.slug, 'aplikasi-antrean-klinik')
        self.assertEqual(project.tech_stacks.count(), 2)
        self.assertEqual(project.images.count(), 2)
        self.assertTrue(bool(project.thumbnail.name))
        thumb_path = project.thumbnail.path
        gal_paths = [img.image.path for img in project.images.all()]
        self.assertTrue(os.path.exists(thumb_path))

        # Immediately visible on public Home and Portfolio Detail
        self.assertContains(self.client.get(reverse('core:home')), 'Aplikasi Antrean Klinik')
        self.assertContains(
            self.client.get(reverse('portfolio:detail', kwargs={'slug': project.slug})),
            'Nomor antrean otomatis',
        )

        # Update gallery image caption & order
        first_img = project.images.first()
        res_img_upd = self.client.post(
            reverse('dashboard:project_image_update', args=[project.pk, first_img.pk]),
            {'caption': 'Layar Antrean Ruang Tunggu', 'order': 5},
            follow=True,
        )
        self.assertEqual(res_img_upd.status_code, 200)
        first_img.refresh_from_db()
        self.assertEqual(first_img.caption, 'Layar Antrean Ruang Tunggu')
        self.assertEqual(first_img.order, 5)

        # Delete single gallery image
        res_img_del = self.client.post(
            reverse('dashboard:project_image_delete', args=[project.pk, first_img.pk]),
            follow=True,
        )
        self.assertEqual(res_img_del.status_code, 200)
        self.assertEqual(project.images.count(), 1)

        # Filter in dashboard portfolio list
        res_list = self.client.get(
            reverse('dashboard:project_list'), {'status': 'featured', 'q': 'Klinik'}
        )
        self.assertEqual(res_list.status_code, 200)
        self.assertContains(res_list, 'Aplikasi Antrean Klinik')

        # Delete project & verify media cleanup
        res_del = self.client.post(
            reverse('dashboard:project_delete', args=[project.pk]), follow=True
        )
        self.assertEqual(res_del.status_code, 200)
        self.assertFalse(Project.objects.filter(pk=project.pk).exists())
        self.assertFalse(os.path.exists(thumb_path))
        for gp in gal_paths:
            self.assertFalse(os.path.exists(gp))

    def test_portfolio_rejects_invalid_uploads(self):
        # Reject invalid thumbnail (non-image file disguised as .png)
        res_bad_thumb = self.client.post(
            reverse('dashboard:project_create'),
            {
                'title': 'Proyek Gagal',
                'summary': 'Ringkasan',
                'status': 'draft',
                'order': 0,
                'thumbnail': SimpleUploadedFile('bad.png', b'not an image', content_type='image/png'),
            },
        )
        self.assertEqual(res_bad_thumb.status_code, 200)
        self.assertFalse(Project.objects.filter(title='Proyek Gagal').exists())
        self.assertIn('thumbnail', res_bad_thumb.context['form'].errors)
        self.assertContains(res_bad_thumb, 'Unggah gambar yang valid')

        # Reject invalid gallery upload (>5MB)
        oversized = SimpleUploadedFile('huge.png', b'0' * (5 * 1024 * 1024 + 10), content_type='image/png')
        res_bad_gal = self.client.post(
            reverse('dashboard:project_create'),
            {
                'title': 'Proyek Galeri Besar',
                'summary': 'Ringkasan',
                'status': 'draft',
                'order': 0,
                'gallery_images': [oversized],
            },
        )
        self.assertEqual(res_bad_gal.status_code, 200)
        self.assertFalse(Project.objects.filter(title='Proyek Galeri Besar').exists())
        self.assertContains(res_bad_gal, 'maksimal 5 MB')

    def test_taxonomy_category_and_tech_stack_crud(self):
        # Create category
        self.client.post(
            reverse('dashboard:category_save'),
            {'name': 'Sistem Sekolah', 'slug': '', 'order': 1},
        )
        cat = ProjectCategory.objects.get(name='Sistem Sekolah')
        # Edit category
        self.client.post(
            reverse('dashboard:category_save'),
            {'pk': cat.pk, 'name': 'Pendidikan', 'slug': 'pendidikan', 'order': 2},
        )
        cat.refresh_from_db()
        self.assertEqual(cat.name, 'Pendidikan')

        # Create tech stack
        self.client.post(
            reverse('dashboard:tech_save'),
            {'name': 'PostgreSQL', 'slug': '', 'group': 'database', 'show_on_profile': 'on', 'order': 1},
        )
        stack = TechStack.objects.get(name='PostgreSQL')
        self.assertTrue(stack.show_on_profile)

        # View taxonomy page — Kategori tab active by default, Tech tab active when ?tab=tech
        res_tax = self.client.get(reverse('dashboard:taxonomy_list'))
        self.assertEqual(res_tax.status_code, 200)
        self.assertContains(res_tax, 'Pendidikan')
        self.assertContains(res_tax, 'PostgreSQL')
        self.assertContains(res_tax, 'name="taxonomy_tabs"')
        self.assertContains(res_tax, 'checked="checked"')
        res_tax_tech = self.client.get(f"{reverse('dashboard:taxonomy_list')}?tab=tech")
        self.assertEqual(res_tax_tech.status_code, 200)
        self.assertContains(res_tax_tech, 'checked="checked"')

        # Delete both
        self.client.post(reverse('dashboard:category_delete', args=[cat.pk]))
        self.client.post(reverse('dashboard:tech_delete', args=[stack.pk]))
        self.assertFalse(ProjectCategory.objects.filter(pk=cat.pk).exists())
        self.assertFalse(TechStack.objects.filter(pk=stack.pk).exists())

    def test_profile_photo_cv_upload_validation_and_experiences_crud(self):
        # Reject non-PDF CV
        res_bad_cv = self.client.post(
            reverse('dashboard:profile_edit'),
            {
                'full_name': 'Zidan',
                'role_title': 'Developer',
                'cv_file': SimpleUploadedFile('fake.pdf', b'not-pdf-header', content_type='application/pdf'),
            },
        )
        self.assertEqual(res_bad_cv.status_code, 200)
        self.assertContains(res_bad_cv, 'bukan dokumen PDF yang valid')

        # Valid profile update with photo & CV PDF
        res_ok = self.client.post(
            reverse('dashboard:profile_edit'),
            {
                'full_name': 'Zidan Alfarizi',
                'role_title': 'Full-Stack Web Developer',
                'location': 'Bandung, Indonesia',
                'availability_text': 'Tersedia untuk proyek baru',
                'is_available': 'on',
                'short_bio': 'Membangun aplikasi operasional yang rapi.',
                'full_bio': 'Berpengalaman membangun sistem web dengan Django.',
                'email': 'halo@zids.id',
                'github_url': 'https://github.com/codebyzidan',
                'linkedin_url': 'https://linkedin.com/in/zids',
                'website_url': 'https://zids.id',
                'photo': make_image_file('avatar.png'),
                'cv_file': make_pdf_file('CV-Zidan.pdf'),
            },
            follow=True,
        )
        self.assertEqual(res_ok.status_code, 200)
        profile = Profile.get_solo()
        self.assertEqual(profile.full_name, 'Zidan Alfarizi')
        self.assertTrue(bool(profile.photo.name))
        self.assertTrue(bool(profile.cv_file.name))
        self.assertIsNotNone(profile.cv_updated_at)

        # Experience CRUD
        self.client.post(
            reverse('dashboard:experience_save'),
            {
                'entry_type': 'work',
                'title': 'Founder & Developer',
                'organization': 'Zids.id',
                'period': '2023 — Sekarang',
                'description': 'Membangun solusi digital untuk UMKM dan sekolah.',
                'order': 1,
                'is_active': 'on',
            },
        )
        exp = ProfileExperience.objects.get(title='Founder & Developer')

        # Verify immediately visible on public /tentang/ & CV download works
        res_about = self.client.get(reverse('core:about'))
        self.assertContains(res_about, 'Zidan Alfarizi')
        self.assertContains(res_about, 'Founder &amp; Developer')
        res_cv = self.client.get(reverse('core:cv_download'))
        self.assertEqual(res_cv.status_code, 200)
        res_cv.close()

        # Delete experience
        self.client.post(reverse('dashboard:experience_delete', args=[exp.pk]))
        self.assertFalse(ProfileExperience.objects.filter(pk=exp.pk).exists())

    def test_services_faq_and_site_settings_crud(self):
        # Service CRUD
        self.client.post(
            reverse('dashboard:service_save'),
            {
                'icon': '★',
                'title': 'Sistem Kasir & Stok',
                'description': 'Catat transaksi dan stok barang otomatis.',
                'order': 1,
                'is_active': 'on',
            },
        )
        srv = Service.objects.get(title='Sistem Kasir & Stok')
        self.assertContains(self.client.get(reverse('core:home')), 'Sistem Kasir &amp; Stok')
        self.client.post(reverse('dashboard:service_delete', args=[srv.pk]))
        self.assertFalse(Service.objects.filter(pk=srv.pk).exists())

        # FAQ CRUD
        self.client.post(
            reverse('dashboard:faq_save'),
            {
                'question': 'Apakah ada garansi pemeliharaan?',
                'answer': 'Ya, tersedia dukungan pemeliharaan sesuai kesepakatan.',
                'order': 1,
                'is_active': 'on',
            },
        )
        faq = FAQ.objects.get(question='Apakah ada garansi pemeliharaan?')
        self.assertContains(self.client.get(reverse('core:home')), 'Apakah ada garansi pemeliharaan?')
        self.client.post(reverse('dashboard:faq_delete', args=[faq.pk]))
        self.assertFalse(FAQ.objects.filter(pk=faq.pk).exists())

        # Settings invalid WA rejected
        res_bad_wa = self.client.post(
            reverse('dashboard:settings_edit'),
            {
                'site_name': 'Zids.id',
                'meta_description': 'Desc',
                'whatsapp_number': '081234567890',
                'wa_msg_default': 'Halo',
                'wa_msg_new': 'Baru',
                'wa_msg_improve': 'Improve',
                'wa_msg_consult': 'Consult',
                'footer_tagline': 'Tagline',
            },
        )
        self.assertEqual(res_bad_wa.status_code, 200)
        self.assertContains(res_bad_wa, 'diawali 62')

        # Settings valid update reflects immediately on public home
        res_ok_wa = self.client.post(
            reverse('dashboard:settings_edit'),
            {
                'site_name': 'Zids.id',
                'meta_description': 'Deskripsi Baru SEO',
                'whatsapp_number': '6281234567899',
                'wa_msg_default': 'Halo Zids Baru',
                'wa_msg_new': 'Buat Baru',
                'wa_msg_improve': 'Perbaiki App',
                'wa_msg_consult': 'Konsultasi Dulu',
                'footer_tagline': 'Tagline Footer Baru.',
            },
            follow=True,
        )
        self.assertEqual(res_ok_wa.status_code, 200)
        home_res = self.client.get(reverse('core:home'))
        self.assertContains(home_res, 'https://wa.me/6281234567899?text=Halo%20Zids%20Baru')
        self.assertContains(home_res, 'Tagline Footer Baru.')
