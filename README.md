# Website Portfolio Dinamis — Zids.id

Website portfolio & layanan pengembangan website dan aplikasi **Zids.id** berbasis **Django 5.2**, dilengkapi halaman publik yang menjaga presisi desain `ui-plan/index.html` (CSS kustom terisolasi) serta **Dashboard Admin Kustom (`/dashboard/`)** berbasis komponen **labb (`labb.io` / `labbui`)** (`django-cotton` + Tailwind CSS v4 + daisyUI v5).

---

## Fitur Utama

- **Halaman Beranda Dinamis (`/`):** Hero interaktif, signal strip, pendekatan masalah, daftar layanan dinamis, hingga 3 portfolio unggulan (dengan fallback konsep rapi), proses kerja, accordion FAQ dinamis, kontak WhatsApp per topik, dan tombol WhatsApp melayang *draggable*.
- **Portfolio (`/portfolio/`) & Detail Proyek (`/portfolio/<slug>/`):** Filter kategori, filter *tech stack*, pencarian kata kunci, pagination server-side, studi kasus lengkap, galeri gambar dengan *lightbox* aksesibel, tautan eksternal (*Live Demo*, *Repository*, tautan tambahan), serta *Draft Preview* khusus admin.
- **Tentang Saya (`/tentang/`) & Unduh CV (`/tentang/cv/download/`):** Foto profil (dengan fallback inisial), bio, status ketersediaan, *skills* terkelompok, timeline pengalaman & pendidikan/sertifikasi, serta *preview* dan unduh CV PDF.
- **Dashboard Admin Kustom (`/dashboard/`):** Panel manajemen terpisah di luar Django Admin bawaan (`/admin/` dinonaktifkan), autentikasi aman khusus `is_staff`/`is_superuser`, CRUD lengkap Portfolio + galeri gambar, Kategori & Tech Stack, Profil + Foto + CV + Riwayat, Layanan, FAQ, dan Pengaturan Situs/WhatsApp dengan isolasi CSS penuh.

---

## Prasyarat

- Python 3.12+ (teruji pada Python 3.14 & Django 5.2.20)
- Node.js & npm (diperlukan oleh CLI `labb` untuk build Tailwind CSS v4 + daisyUI v5)

---

## Instalasi Lokal

1. **Aktifkan virtual environment & instal dependensi Python:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Siapkan aset CSS `labb` untuk Dashboard Admin Kustom:**
   ```bash
   labb setup --install-deps
   labb scan
   labb build
   ```
   *(Saat pengembangan aktif template dashboard, Anda dapat menjalankan `labb dev` untuk mode watch otomatis.)*

3. **Jalankan migrasi database:**
   ```bash
   python manage.py migrate
   ```

4. **Isi data awal secara idempoten:**
   ```bash
   python manage.py seed_initial_data
   ```
   Perintah ini mengisi `SiteSettings`, `Profile` dasar + contoh riwayat, 3 `Service`, 4 `FAQ`, daftar awal `ProjectCategory`, dan `TechStack` tanpa menggandakan data jika dijalankan ulang.

5. **Buat akun admin (superuser):**
   ```bash
   python manage.py createsuperuser
   ```

6. **Jalankan server pengembangan:**
   ```bash
   python manage.py runserver
   ```
   - Halaman Publik: `http://127.0.0.1:8000/`
   - Portfolio: `http://127.0.0.1:8000/portfolio/`
   - Tentang Saya: `http://127.0.0.1:8000/tentang/`
   - Dashboard Admin Kustom: `http://127.0.0.1:8000/dashboard/login/`

---

## Pengujian Otomatis & Build Produksi

- **System check & validasi migrasi:**
  ```bash
  python manage.py check
  python manage.py makemigrations --check --dry-run
  ```
- **Menjalankan seluruh automated test:**
  ```bash
  python manage.py test
  ```
- **Build CSS produksi `labb` & `collectstatic`:**
  ```bash
  labb scan
  labb build
  python manage.py collectstatic --noinput
  ```

---

## Environment Variables (Deployment)

`config/settings.py` mendukung konfigurasi berbasis environment variable dengan nilai fallback aman untuk pengembangan lokal:

| Variable | Contoh Produksi | Keterangan |
| :--- | :--- | :--- |
| `SECRET_KEY` | `<string-acak-panjang>` | Wajib diganti dengan kunci rahasia kuat di produksi |
| `DEBUG` | `False` | Atur `False` pada server produksi |
| `ALLOWED_HOSTS` | `zids.id,www.zids.id` | Daftar host yang diizinkan, dipisahkan koma |
| `CSRF_TRUSTED_ORIGINS` | `https://zids.id,https://www.zids.id` | Daftar origin HTTPS terpercaya untuk CSRF, dipisahkan koma |

> **Catatan Media & Static:** File statis dikumpulkan ke `staticfiles/` melalui `collectstatic`. File unggahan (thumbnail proyek, galeri, foto profil, CV PDF) disimpan di `media/` dan divalidasi ukuran (maks. 5 MB) serta format kontennya (`Pillow` untuk gambar, *magic bytes* `%PDF-` untuk CV).
