# Tahapan Implementasi (`task.md`) — Website Portfolio Dinamis Zids.id

Dokumen ini berisi rincian langkah implementasi bertahap berdasarkan spesifikasi pada `docs/prd.md` dan acuan desain `ui-plan/index.html`.

## Ringkasan Progres Fase

| Fase | Fokus Utama | Status |
| :--- | :--- | :--- |
| **Fase 1** | Fondasi Proyek Django, Model Data & Migrasi Beranda | Selesai |
| **Fase 2** | Halaman Publik Portfolio, Detail Proyek & Tentang Saya (Foto + CV) | Selesai |
| **Fase 3** | Dashboard Admin Kustom Berbasis `labb.io` (`labbui`) | Selesai |
| **Fase 4** | Seeding Data Awal, Pengujian Otomatis & Finalisasi | Selesai |

---

## Fase 1 — Fondasi Proyek Django, Model Data & Migrasi Beranda

**Target Keluaran:** Proyek Django terkonfigurasi rapi, seluruh model & migrasi database selesai, aset `ui-plan/index.html` termodularisasi, dan halaman Beranda (`/`) berjalan dinamis dengan navbar baru.

### 1.1 Dependensi & Konfigurasi Proyek
- [x] Instal paket `Pillow` (validasi & pemrosesan gambar) dan `labbui` (`django-cotton` + Tailwind CSS + daisyUI v5) ke dalam `.venv`.
- [x] Buat `requirements.txt` untuk mengunci dependensi proyek.
- [x] Perbarui/buat `.gitignore` agar mengecualikan `.venv/`, `media/`, `staticfiles/`, `db.sqlite3`, `.env`, dan `__pycache__/`.
- [x] Inisialisasi `labb` di proyek (`labb init --defaults` dan `labb setup`) dan verifikasi output aset CSS-nya terpisah dari aset publik.
- [x] Konfigurasi `config/settings.py`:
  - [x] Daftarkan `django_cotton`, `labb`, `core`, `portfolio`, dan `dashboard` di `INSTALLED_APPS`.
  - [x] Atur `LANGUAGE_CODE = 'id'` dan `TIME_ZONE = 'Asia/Jakarta'`.
  - [x] Atur `TEMPLATES[0]['DIRS'] = [BASE_DIR / 'templates']` dan tambahkan context processor global `core.context_processors.site_context`.
  - [x] Atur `STATICFILES_DIRS`, `STATIC_ROOT`, `MEDIA_URL = '/media/'`, dan `MEDIA_ROOT = BASE_DIR / 'media'`.
  - [x] Atur `LOGIN_URL = 'dashboard:login'`, `LOGIN_REDIRECT_URL = 'dashboard:index'`, dan `LOGOUT_REDIRECT_URL = 'dashboard:login'`.
  - [x] Siapkan pembacaan environment variable (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`) dengan fallback aman untuk lokal.

### 1.2 Inisialisasi Apps & Routing Dasar
- [x] Buat 3 Django apps: `core`, `portfolio`, dan `dashboard`.
- [x] Konfigurasi `config/urls.py` untuk mengarahkan rute `core`, `portfolio`, `dashboard`, serta penyajian `MEDIA_URL` saat `DEBUG=True`.
- [x] Nonaktifkan atau lepaskan rute `/admin/` bawaan Django sesuai keputusan PRD (manajemen penuh melalui `/dashboard/`).

### 1.3 Model Data, Validator & Migrasi Database
- [x] Buat validator file upload bersama (mis. `core/validators.py`):
  - [x] Validator gambar: ekstensi `.jpg`/`.jpeg`/`.png`/`.webp`, ukuran maks. 5 MB, dan verifikasi konten gambar via `Pillow`.
  - [x] Validator CV PDF: ekstensi `.pdf`, validasi header *magic bytes* `%PDF-`, dan ukuran maks. 5 MB.
  - [x] Validator nomor WhatsApp (`62...`, 10–15 digit angka).
- [x] Implementasikan model di `core/models.py`:
  - [x] `SiteSettings` (singleton via `get_solo()`, nomor WA, 4 template pesan pembuka WA, meta SEO default, tagline footer).
  - [x] `Profile` (singleton via `get_solo()`, nama, peran, lokasi, status ketersediaan, bio singkat & lengkap, `photo`, `cv_file`, `cv_updated_at`, email, link sosial).
  - [x] `ProfileExperience` (FK ke `Profile`, `entry_type`: `work`/`education`/`certification`, judul, instansi, periode, deskripsi, `order`, `is_active`).
  - [x] `Service` (ikon, judul, deskripsi, `order`, `is_active`).
  - [x] `FAQ` (pertanyaan, jawaban, `order`, `is_active`).
- [x] Implementasikan model di `portfolio/models.py`:
  - [x] `ProjectCategory` (nama, slug unik otomatis, `order`).
  - [x] `TechStack` (nama, slug unik otomatis, `group`, `show_on_profile`, `order`).
  - [x] `Project` (FK `category`, M2M `tech_stacks`, judul, slug unik otomatis, ringkasan, `problem_statement`, `solution_description`, `key_features`, `thumbnail`, `live_url`, `repo_url`, `extra_url`, `extra_url_label`, `client_or_type`, `role`, `year`, `status`, `is_featured`, `order`, timestamps).
  - [x] `ProjectImage` (FK `project`, `image`, `caption`, `order`).
- [x] Jalankan `makemigrations` dan `migrate`, lalu pastikan skema database bersih tanpa peringatan.

### 1.4 Layout Publik, Context Processor & Ekstraksi Aset `ui-plan/index.html`
- [x] Buat `core/context_processors.py` untuk menyuntikkan `site_settings` dan helper URL `wa.me` (umum, `new`, `improve`, `consult`) ke seluruh template publik.
- [x] Ekstrak seluruh CSS dari `ui-plan/index.html` ke `static/css/public.css` (pertahankan seluruh token warna, tipografi, animasi, dan breakpoint).
- [x] Ekstrak seluruh JavaScript interaktif dari `ui-plan/index.html` ke `static/js/public.js` (nav mobile, reveal observer, scroll progress, hero spotlight/tilt, animasi `flow-step`, active section observer, FAQ accordion, dan tombol floating WhatsApp *draggable* yang membaca URL WA dari data/atribut template).
- [x] Buat template dasar publik:
  - [x] `templates/base.html` (head SEO/Open Graph dinamis, `public.css`, scroll progress bar, navbar, floating WA, blok `content`, footer, `public.js`).
  - [x] `templates/partials/navbar.html` dengan susunan menu baru: **Layanan** (`/#layanan`), **Portfolio** (`/portfolio/`), **Proses Kerja** (`/#proses`), **Tentang Saya** (`/tentang/`), **Kontak** (`/#kontak`), serta tombol CTA hijau **Diskusikan Proyek** (direct WA) + state aktif otomatis lintas halaman.
  - [x] `templates/partials/footer.html` dengan tautan cepat (`Layanan`, `Portfolio`, `Tentang Saya`, `Kontak`, `Kembali ke atas ↑`) dan tahun dinamis.
  - [x] `templates/partials/wa_float.html` untuk tombol melayang WhatsApp.

### 1.5 Halaman Beranda Dinamis (`/`)
- [x] Buat view `home` di `core/views.py` yang mengambil:
  - [x] Daftar `Service` aktif terurut (`order`).
  - [x] Maksimal 3 `Project` berstatus `published` & `is_featured=True` (`select_related('category')`, `prefetch_related('tech_stacks')`).
  - [x] Daftar `FAQ` aktif terurut (`order`).
- [x] Buat `templates/core/home.html` mempertahankan seluruh struktur `ui-plan/index.html`:
  - [x] Section statis presisi: Hero (`#beranda`), Signal Strip, Pendekatan (`#pendekatan`), Proses Kerja (`#proses`).
  - [x] Section dinamis: Layanan (`#layanan`), Portfolio Unggulan (`#proyek` — grid asimetris 1 besar + 2 kecil, tombol *"Lihat Semua Portfolio →"*, serta fallback konsep rapi jika belum ada proyek *featured*), FAQ (`#faq`), dan Kontak (`#kontak` — 3 pilihan topik + tombol chat langsung dari `SiteSettings`).

### 1.6 Verifikasi Fase 1
- [x] Jalankan `.venv/bin/python manage.py check` dan pastikan tidak ada error.
- [x] Verifikasi tampilan `/` di browser (desktop & mobile) sesuai `ui-plan/index.html`, termasuk animasi, menu mobile, accordion FAQ, tombol WA *draggable*, dan klik menu **Kontak** ke `#kontak`.

---

## Fase 2 — Halaman Publik Portfolio, Detail Proyek & Tentang Saya

**Target Keluaran:** Seluruh halaman publik tambahan (`/portfolio/`, `/portfolio/<slug>/`, `/tentang/`, `/tentang/cv/download/`) berjalan lengkap, responsif, dan konsisten dengan sistem desain Zids.id.

### 2.1 Halaman Daftar Portfolio (`/portfolio/`)
- [x] Buat view `project_list` di `portfolio/views.py`:
  - [x] Tampilkan hanya proyek dengan `status='published'`, optimasi query (`select_related`, `prefetch_related`).
  - [x] Dukung filter query parameter `?kategori=<slug>`, `?tech=<slug>`, dan pencarian `?q=<kata_kunci>`.
  - [x] Terapkan pagination server-side (9 proyek per halaman) sambil mempertahankan parameter filter aktif pada link halaman.
- [x] Buat partial `templates/partials/project_card.html` (thumbnail 16:10 + fallback visual, kategori & tahun, judul, ringkasan, badge *tech stack* maks. 4 + `+N`, tautan detail, serta tautan cepat Live Demo & Repo dengan `target="_blank" rel="noopener noreferrer"`).
- [x] Buat `templates/portfolio/list.html` (header halaman bergaya Zids.id, bar filter kategori/tech stack/pencarian, grid kartu responsif, pagination, dan *empty state* dengan tombol reset filter).
- [x] Tambahkan gaya CSS halaman Portfolio pada `static/css/public.css`.

### 2.2 Halaman Detail Portfolio (`/portfolio/<slug>/`)
- [x] Buat view `project_detail` di `portfolio/views.py`:
  - [x] Ambil proyek berdasarkan `slug` lengkap dengan `images` dan `tech_stacks`.
  - [x] Proyek `draft` mengembalikan HTTP `404` untuk pengunjung publik, namun dapat diakses sebagai *preview* jika user adalah staff/superuser yang sedang login (disertai banner penanda *Draft Preview*).
  - [x] Ambil maks. 2–3 proyek terkait/lainnya yang berstatus `published`.
  - [x] Bangun tautan CTA WhatsApp kontekstual yang otomatis menyebut judul proyek.
- [x] Buat `templates/portfolio/detail.html`:
  - [x] Breadcrumb (`Beranda / Portfolio / <Judul>`), meta proyek (kategori, tahun, peran, klien/tipe), serta tombol tautan eksternal (**Live Demo**, **Repository**, **Tautan Tambahan**).
  - [x] Gambar sampul utama + galeri `ProjectImage` dengan caption.
  - [x] Uraian studi kasus terstruktur (*Masalah*, *Solusi*, *Fitur Utama* dalam bentuk daftar poin).
  - [x] Panel *Tech Stack* (klik badge menuju `/portfolio/?tech=<slug>`).
  - [x] Blok CTA WhatsApp kontekstual + bagian *"Karya Lainnya"*.
  - [x] Meta tag Open Graph dinamis (`og:title`, `og:description`, `og:image`).
- [x] Tambahkan fitur *lightbox modal* ringan di `static/js/public.js` (buka gambar galeri, tutup dengan klik overlay atau tombol `ESC`, aksesibel keyboard).

### 2.3 Halaman Tentang Saya (`/tentang/`) & Unduh CV (`/tentang/cv/download/`)
- [x] Buat view `about` di `core/views.py`:
  - [x] Ambil `Profile.get_solo()`, daftar `ProfileExperience` aktif (dikelompokkan `work` vs `education`/`certification`), serta `TechStack` dengan `show_on_profile=True` (dikelompokkan berdasarkan `group`).
- [x] Buat view `cv_download` di `core/views.py`:
  - [x] Kembalikan berkas CV PDF melalui `FileResponse` dengan header `Content-Disposition: attachment; filename="CV-Zids.pdf"` (kembalikan `404` jika file belum diunggah/tidak ada di disk).
- [x] Buat `templates/core/about.html`:
  - [x] Hero profil: foto profil (rasio proporsional + fallback inisial jika kosong), nama, peran/tagline, lokasi, badge status ketersediaan, bio lengkap, tombol **Unduh CV**, **Lihat CV**, **WhatsApp**, serta tautan profesional (Email, GitHub, LinkedIn, Website).
  - [x] Bagian Keahlian Utama (*Skills & Tech Stack*) terkelompok rapi.
  - [x] Bagian Timeline Pengalaman Kerja & Pendidikan/Sertifikasi.
  - [x] Bagian Kartu CV PDF: nama file, tanggal pembaruan (`cv_updated_at`), *embedded preview* responsif (`<iframe>`/`<object>`), tombol buka di tab baru, tombol unduh PDF, serta fallback sopan bila CV belum diunggah.
- [x] Tambahkan gaya CSS halaman Tentang Saya pada `static/css/public.css`.

### 2.4 Verifikasi Fase 2
- [x] Uji navigasi lintas halaman: klik **Kontak** dari `/portfolio/`, `/portfolio/<slug>/`, dan `/tentang/` harus mendarat tepat di `/#kontak`.
- [x] Uji filter kombinasi (`kategori` + `tech` + `q`), pagination, *lightbox* galeri, tautan eksternal proyek, serta preview & unduh CV PDF di desktop dan mobile.

---

## Fase 3 — Dashboard Admin Kustom Berbasis `labb.io` (`labbui`)

**Target Keluaran:** Panel `/dashboard/` berfungsi penuh di luar Django Admin bawaan dengan komponen `labb.io`, autentikasi aman, CRUD seluruh entitas dinamis, dan isolasi CSS penuh terhadap halaman publik.

### 3.1 Fondasi UI `labb.io` & Isolasi Gaya Dashboard
- [x] Konfigurasikan tema daisyUI kustom untuk `labb` agar selaras dengan identitas warna Zids.id (primary `#2F5BFF`, neutral `#0B0F14`, accent `#D4F53C`, permukaan bersih `#F5F6F8`/`#FFFFFF`).
- [x] Buat `templates/dashboard/base_dashboard.html` yang terpisah penuh dari `templates/base.html`:
  - [x] Muat `{% load lb_tags %}` dan `<c-lb.m.dependencies />`.
  - [x] Bangun layout responsif menggunakan `<c-lb.drawer>`, `<c-lb.drawer.side>`, `<c-lb.drawer.content>`, `<c-lb.navbar>`, dan `<c-lb.menu>`.
  - [x] Menu sidebar: Ringkasan (`/dashboard/`), Portfolio (`/dashboard/portfolio/`), Kategori & Tech Stack (`/dashboard/taxonomies/`), Profil & CV (`/dashboard/profile/`), Layanan (`/dashboard/services/`), FAQ (`/dashboard/faq/`), Pengaturan Situs (`/dashboard/settings/`), plus tautan *Lihat Situs Publik* dan tombol *Logout* (`POST`).
  - [x] Integrasikan `<c-lb.breadcrumbs>` dan sistem notifikasi `<c-lb.toast>` + `<c-lb.alert>` yang membaca `django.contrib.messages`.

### 3.2 Autentikasi & Otorisasi Dashboard
- [x] Buat mixin/decorator akses (`StaffRequiredMixin` / `staff_required`) yang mewajibkan `is_authenticated` dan (`is_staff` atau `is_superuser`).
- [x] Implementasikan view & template `/dashboard/login/` (`templates/dashboard/login.html`) menggunakan `<c-lb.card>`, `<c-lb.input>`, `<c-lb.button>`, dan `<c-lb.alert>`.
- [x] Implementasikan endpoint `/dashboard/logout/` khusus metode `POST` dengan proteksi CSRF.

### 3.3 Ringkasan Dashboard (`/dashboard/`)
- [x] Buat view & template `templates/dashboard/index.html`:
  - [x] Kartu statistik menggunakan `<c-lb.stat>`: total proyek (Published / Draft / Featured), jumlah Tech Stack, Layanan aktif, FAQ aktif.
  - [x] Kartu status kelengkapan situs: status Foto Profil, file CV PDF (+ tanggal update), dan Nomor WhatsApp.
  - [x] Tabel 5 proyek terakhir diubah (`<c-lb.table>`) beserta tombol aksi cepat (*Tambah Portfolio*, *Edit Profil & CV*, *Buka Situs*).

### 3.4 Modul CRUD Portfolio & Galeri (`/dashboard/portfolio/`)
- [x] Buat `ProjectForm` dan `ProjectImageForm` di `dashboard/forms.py` (termasuk validasi URL, upload thumbnail, dan multiple upload galeri).
- [x] Buat halaman daftar proyek (`templates/dashboard/portfolio/list.html`):
  - [x] Filter status (`Semua`, `Published`, `Draft`, `Featured`), filter kategori, dan pencarian judul.
  - [x] Tabel `<c-lb.table>` berisi thumbnail mini, judul, kategori, badge *tech stack* (`<c-lb.badge>`), status, toggle/indikator *Featured*, urutan, aksi (*Preview/Lihat*, *Edit*, *Hapus* via `<c-lb.modal>`).
  - [x] Pagination `<c-lb.pagination>`.
- [x] Buat halaman tambah & edit proyek (`templates/dashboard/portfolio/form.html`):
  - [x] Field lengkap dengan komponen `labb` (`<c-lb.input>`, `<c-lb.textarea>`, `<c-lb.select>`, `<c-lb.file-input>`, `<c-lb.checkbox>`, `<c-lb.toggle>`, `<c-lb.button>`).
  - [x] Pilihan multi *tech stack* + dukungan input cepat menambah *tech stack* baru (inline/endpoint).
  - [x] Preview thumbnail saat ini + opsi ganti gambar.
  - [x] Bagian manajemen galeri gambar (`ProjectImage`): unggah multiple gambar sekaligus, ubah caption/urutan, dan hapus gambar galeri satuan.
  - [x] Peringatan informatif saat jumlah proyek *Featured* melebihi 3 item (beranda menampilkan 3 urutan teratas).
- [x] Implementasikan penghapusan proyek (`POST` dari modal konfirmasi) dengan pembersihan file media terkait secara aman.

### 3.5 Modul CRUD Kategori & Tech Stack (`/dashboard/taxonomies/`)
- [x] Buat view & template bertab (`<c-lb.tabs>`) untuk **Kategori Proyek** dan **Tech Stack**.
- [x] Implementasikan tambah, edit, dan hapus (`POST` + `<c-lb.modal>`) untuk `ProjectCategory` dan `TechStack` (termasuk `group`, `show_on_profile`, dan `order`).
- [x] Tampilkan jumlah proyek yang menggunakan tiap kategori/*tech stack* sebelum penghapusan.

### 3.6 Modul Manajemen Tentang Saya, Foto, CV & Pengalaman (`/dashboard/profile/`)
- [x] Buat `ProfileForm` dan `ProfileExperienceForm` di `dashboard/forms.py`.
- [x] Buat halaman `templates/dashboard/profile/edit.html`:
  - [x] Form identitas & bio, status ketersediaan, serta tautan sosial/email.
  - [x] Upload/ganti **Foto Profil** lengkap dengan preview gambar aktif dan opsi hapus foto.
  - [x] Upload/ganti/hapus **CV (PDF)** lengkap dengan nama file, ukuran, tautan preview PDF, dan pembaruan otomatis `cv_updated_at`.
  - [x] Bagian daftar & CRUD **Riwayat Pengalaman, Pendidikan & Sertifikasi** (`ProfileExperience`) menggunakan `<c-lb.table>` + form tambah/edit + modal konfirmasi hapus.

### 3.7 Modul CRUD Layanan & FAQ (`/dashboard/services/`, `/dashboard/faq/`)
- [x] Buat CRUD lengkap untuk `Service` (`icon`, `title`, `description`, `order`, `is_active`) dengan tampilan tabel `<c-lb.table>` dan konfirmasi hapus `<c-lb.modal>`.
- [x] Buat CRUD lengkap untuk `FAQ` (`question`, `answer`, `order`, `is_active`) dengan tampilan tabel `<c-lb.table>` dan konfirmasi hapus `<c-lb.modal>`.

### 3.8 Modul Pengaturan Situs & WhatsApp (`/dashboard/settings/`)
- [x] Buat `SiteSettingsForm` dan halaman `templates/dashboard/settings/edit.html`:
  - [x] Input & validasi nomor WhatsApp internasional (`62...`).
  - [x] Edit 4 template pesan pembuka WA (Umum/Floating, Aplikasi Baru, Pengembangan, Konsultasi) beserta preview link `wa.me`.
  - [x] Edit nama situs, deskripsi meta SEO default, dan teks tagline footer.

### 3.9 Verifikasi Fase 3
- [x] Uji seluruh alur login/logout, penolakan user anonim/non-staff, dan notifikasi `<c-lb.toast>`.
- [x] Uji CRUD seluruh modul (tambah proyek dengan thumbnail + galeri + tech stack + link, upload foto profil & CV PDF, ubah layanan/FAQ/WA) dan pastikan langsung terlihat di halaman publik.
- [x] Pastikan file CSS hasil build `labb` tidak bocor ke halaman publik (`/` tetap identik dengan `ui-plan/index.html`).

---

## Fase 4 — Seeding Data Awal, Pengujian Otomatis & Finalisasi

**Target Keluaran:** Situs terisi data awal yang bersih, seluruh fitur inti terlindungi automated tests, aset produksi ter-build, dan dokumentasi penggunaan siap.

### 4.1 Seeding Data Awal
- [x] Buat management command `core/management/commands/seed_initial_data.py` yang idempoten untuk mengisi:
  - [x] Default `SiteSettings` (nomor WA & 4 pesan pembuka sesuai `ui-plan/index.html`).
  - [x] Default `Profile` dasar.
  - [x] 3 `Service` awal dan 4 `FAQ` awal sesuai teks `ui-plan/index.html`.
  - [x] Daftar awal `ProjectCategory` dan `TechStack` umum.

### 4.2 Pengujian Otomatis (`manage.py test`)
- [x] Unit test model & validator (`core/tests.py`, `portfolio/tests.py`):
  - [x] Singleton `SiteSettings` & `Profile`, pembuatan slug unik otomatis (termasuk penanganan bentrok), validasi gambar (format & batas 5 MB), validasi PDF (`%PDF-` & batas 5 MB), dan validasi nomor WhatsApp.
- [x] Integration test halaman publik:
  - [x] Status HTTP 200 untuk `/`, `/portfolio/`, `/portfolio/<slug>/`, `/tentang/`.
  - [x] Filter kategori, filter *tech stack*, pencarian, dan pagination di `/portfolio/`.
  - [x] Proyek `draft` mengembalikan 404 untuk publik dan 200 untuk admin login.
  - [x] Endpoint `/tentang/cv/download/` mengembalikan header attachment saat CV tersedia dan 404 saat kosong.
  - [x] Beranda `/` menampilkan maksimal 3 proyek *featured* dan fallback rapi bila kosong.
- [x] Integration test Dashboard Admin Kustom (`dashboard/tests.py`):
  - [x] Proteksi akses (pengunjung anonim redirect ke login, user non-staff ditolak, staff/superuser diterima).
  - [x] Login & logout (`POST`).
  - [x] Alur CRUD lengkap (Portfolio + upload thumbnail & galeri, Kategori, Tech Stack, Profil + upload foto & CV PDF, Pengalaman, Layanan, FAQ, Pengaturan Situs).
  - [x] Penolakan unggahan tidak valid (file non-PDF pada CV, file non-gambar atau >5 MB pada thumbnail/foto).
- [x] Jalankan `.venv/bin/python manage.py test` dan pastikan seluruh test lulus 100%.

### 4.3 Audit Akhir, Build Produksi & Dokumentasi
- [x] Jalankan build produksi `labb` (`labb build`) dan `collectstatic` (uji bebas error).
- [x] Audit visual & responsivitas seluruh halaman publik dan dashboard pada lebar layar desktop (`1280px+`), tablet (`900px`), dan mobile (`390px` & `360px`), termasuk pengujian `prefers-reduced-motion`.
- [x] Audit aksesibilitas dasar (kontras warna, navigasi keyboard, `aria-expanded`, `alt` gambar, `rel="noopener noreferrer"` pada link eksternal) dan meta SEO/Open Graph.
- [x] Buat `README.md` ringkas berisi panduan instalasi lokal, pembuatan superuser, menjalankan `seed_initial_data`, build `labb`, menjalankan test, serta daftar environment variable untuk deployment.
