# Product Requirements Document (PRD)
# Website Portfolio Dinamis — Zids.id

| Atribut | Detail |
| :--- | :--- |
| **Nama Produk** | Website Portfolio & Jasa Pengembangan Aplikasi **Zids.id** |
| **Versi Dokumen** | 1.0 |
| **Status** | Disetujui untuk Tahap Implementasi |
| **Tanggal** | 11 Desember 2026 |
| **Acuan UI Utama** | `ui-plan/index.html` |
| **Stack Utama** | Python, Django 5.2, SQLite (dev) / PostgreSQL (opsional prod), Custom CSS (Publik), **labb (`labb.io` / `labbui`)** untuk UI Dashboard Admin |

---

## 1. Ringkasan Eksekutif & Latar Belakang

### 1.1 Ringkasan Produk
**Zids.id** adalah website portfolio sekaligus halaman layanan pembuatan website dan aplikasi untuk membantu bisnis, sekolah, klinik, maupun organisasi menyelesaikan permasalahan operasional sehari-hari. Produk ini mengusung pendekatan komunikasi *problem-first* dan ramah non-teknis (*"Mulai dari ngobrol. Tidak perlu paham teknologi."*), namun tetap menampilkan bukti karya nyata, *tech stack*, serta kredibilitas personal pembuatnya secara profesional.

### 1.2 Evaluasi Baseline (`ui-plan/index.html`) & Kesenjangan
Rencana antarmuka halaman utama pada `ui-plan/index.html` sudah matang secara visual, tipografi, interaksi, dan struktur *copywriting*. Namun, sebagai berkas HTML statis, masih terdapat beberapa keterbatasan yang perlu diselesaikan melalui proyek Django ini:

1. **Belum Dinamis:** Seluruh konten (contoh proyek, layanan, FAQ, nomor & pesan WhatsApp) masih ditulis statis di HTML/JS sehingga perubahan membutuhkan edit kode manual.
2. **Belum Ada Menu Kontak pada Navbar:** Navigasi atas belum memiliki tautan khusus **Kontak** yang langsung mengarahkan pengunjung ke bagian `#kontak`.
3. **Belum Ada Halaman Khusus Portfolio:** Bagian `#proyek` di beranda hanya menampilkan 3 konsep statis; belum ada halaman khusus untuk mengunggah dan memamerkan seluruh hasil karya nyata beserta gambar, *tech stack*, dan tautan (*live demo* / *repository*).
4. **Belum Ada Halaman Tentang Saya:** Belum tersedia halaman khusus yang menampilkan identitas personal, foto profil, ringkasan latar belakang/keahlian, serta CV yang dapat dilihat dan diunduh.
5. **Belum Ada Panel Pengelolaan Mandiri:** Diperlukan **Dashboard Admin Kustom** di luar Django Admin bawaan yang mudah digunakan, responsif, dan dibangun menggunakan komponen UI dari **labb (`labb.io`)**.

### 1.3 Tujuan Bisnis & Produk
- **Konversi Klien yang Cepat:** Mempermudah calon klien memahami layanan, melihat bukti karya relevan, dan langsung memulai diskusi melalui WhatsApp tanpa hambatan formulir panjang.
- **Kredibilitas Profesional:** Menyediakan halaman **Portfolio** terstruktur (lengkap dengan *tech stack* dan tautan) serta halaman **Tentang Saya** (foto + CV PDF) bagi calon klien, mitra teknis, maupun *recruiter*.
- **Kemudahan Pemeliharaan Mandiri:** Memungkinkan pemilik situs menambah karya, mengganti foto/CV, memperbarui layanan/FAQ, dan mengubah pengaturan WhatsApp kapan saja melalui Dashboard Admin Kustom.

---

## 2. Target Pengguna & Persona

| Persona | Karakteristik & Kebutuhan | Alur Utama |
| :--- | :--- | :--- |
| **Calon Klien Non-Teknis** (Pemilik UMKM, Sekolah, Klinik, Organisasi) | Memiliki masalah operasional (data terpisah, pekerjaan manual berulang, laporan sulit dipantau), tidak memahami istilah teknis. Butuh kejelasan solusi dan kontak yang mudah. | Beranda → Membaca Pendekatan & Layanan → Melihat Proyek Unggulan / Portfolio → Klik Kontak / WhatsApp dengan topik siap pakai. |
| **Recruiter / Mitra Teknis** | Ingin menilai kemampuan teknis, kualitas hasil kerja, teknologi (*tech stack*) yang dikuasai, tautan aplikasi/kode sumber, dan latar belakang pembuatnya. | Navbar → Portfolio (filter *tech stack* → detail proyek → buka link demo/repo) → Tentang Saya (baca profil & unduh CV PDF). |
| **Pemilik Situs (Admin Zids.id)** | Pengelola tunggal situs yang ingin rutin mengunggah hasil karya baru, memperbarui CV/foto, dan menjaga informasi layanan/FAQ/WhatsApp selalu mutakhir. | Login `/dashboard/login/` → Dashboard Admin Kustom → Tambah/edit proyek, kelola *tech stack*, perbarui profil/CV, atur layanan/FAQ/WhatsApp. |

---

## 3. Ruang Lingkup Produk

### 3.1 Termasuk dalam Cakupan (*In-Scope* — v1.0)
- **Halaman Beranda Dinamis (`/`):** Mempertahankan desain, tata letak, dan animasi `ui-plan/index.html`, dengan konten inti dinamis dari database (Layanan, 3 Portfolio Unggulan, FAQ, Pengaturan Situs & Kontak WhatsApp).
- **Pembaruan Navigasi Global (Navbar & Footer):** Penambahan menu **Portfolio**, **Tentang Saya**, dan **Kontak** (`/#kontak`), konsisten di seluruh halaman publik baik desktop maupun mobile.
- **Halaman Khusus Portfolio (`/portfolio/`) & Detail Proyek (`/portfolio/<slug>/`):** Filter kategori & *tech stack*, kartu karya dengan thumbnail, halaman studi kasus lengkap dengan galeri gambar, *tech stack*, serta link eksternal (*Live Demo*, *Repository*, tautan tambahan).
- **Halaman Khusus Tentang Saya (`/tentang/`):** Foto profil, bio, keahlian utama, ringkasan pengalaman/pendidikan/sertifikasi, serta fitur *preview* dan unduh file **CV (PDF)**.
- **Dashboard Admin Kustom (`/dashboard/`):** Panel pengelolaan di luar Django Admin bawaan, dibangun menggunakan komponen **labb (`labb.io` / `labbui`)**, dengan autentikasi aman dan CRUD lengkap untuk seluruh data dinamis.
- **Manajemen Media & Validasi Upload:** Unggah gambar (thumbnail proyek, galeri proyek, foto profil) dan dokumen CV PDF dengan validasi tipe serta batas ukuran file.

### 3.2 Di Luar Cakupan (*Out-of-Scope* — v1.0)
- Formulir kontak yang menyimpan pesan ke database atau mengirim email SMTP (komunikasi tetap *direct WhatsApp* sesuai prinsip desain `ui-plan/index.html`).
- Registrasi akun publik, sistem komentar, atau peran multi-editor.
- Fitur blog/artikel, sistem pembayaran, atau manajemen proyek klien (*client portal*).
- Dukungan multibahasa (v1.0 berfokus penuh pada Bahasa Indonesia; `LANGUAGE_CODE = 'id'`).

---

## 4. Arsitektur Informasi & Alur Navigasi

### 4.1 Peta Situs (*Sitemap*)

```mermaid
flowchart TD
  Home["Beranda (/)"]
  Portfolio["Daftar Portfolio (/portfolio/)"]
  Detail["Detail Proyek (/portfolio/slug/)"]
  About["Tentang Saya (/tentang/)"]
  Contact["Section Kontak (/#kontak)"]
  WA["WhatsApp (wa.me)"]

  DashLogin["Login Admin (/dashboard/login/)"]
  DashHome["Ringkasan Dashboard (/dashboard/)"]
  DashPortfolio["Kelola Portfolio (/dashboard/portfolio/)"]
  DashTax["Kategori & Tech Stack (/dashboard/taxonomies/)"]
  DashProfile["Profil, Pengalaman & CV (/dashboard/profile/)"]
  DashServices["Kelola Layanan (/dashboard/services/)"]
  DashFAQ["Kelola FAQ (/dashboard/faq/)"]
  DashSettings["Pengaturan Situs & WA (/dashboard/settings/)"]

  Home --> Portfolio
  Home --> About
  Home --> Contact
  Portfolio --> Detail
  Portfolio --> Contact
  About --> Contact
  Detail --> WA
  Contact --> WA

  DashLogin --> DashHome
  DashHome --> DashPortfolio
  DashHome --> DashTax
  DashHome --> DashProfile
  DashHome --> DashServices
  DashHome --> DashFAQ
  DashHome --> DashSettings
```

### 4.2 Struktur URL

| Jalur URL | Nama Rute | Akses | Fungsi |
| :--- | :--- | :--- | :--- |
| `/` | `core:home` | Publik | Halaman utama (landing page Zids.id) |
| `/portfolio/` | `portfolio:list` | Publik | Halaman daftar seluruh karya + filter kategori & *tech stack* |
| `/portfolio/<slug>/` | `portfolio:detail` | Publik | Halaman detail proyek (galeri, studi kasus, *tech stack*, link) |
| `/tentang/` | `core:about` | Publik | Halaman Tentang Saya (foto, bio, pengalaman/keahlian, CV PDF) |
| `/tentang/cv/download/` | `core:cv_download` | Publik | Endpoint unduh file CV PDF dengan header `Content-Disposition: attachment` |
| `/dashboard/login/` | `dashboard:login` | Publik (Guest) | Halaman login Dashboard Admin Kustom |
| `/dashboard/logout/` | `dashboard:logout` | Admin (`POST`) | Keluar sesi Dashboard Admin |
| `/dashboard/` | `dashboard:index` | Admin | Ringkasan statistik & pintasan pengelolaan |
| `/dashboard/portfolio/` | `dashboard:project_list` | Admin | Daftar, tambah, edit, hapus proyek & galeri gambar |
| `/dashboard/taxonomies/` | `dashboard:taxonomy_list` | Admin | Kelola Kategori Proyek & daftar Tech Stack |
| `/dashboard/profile/` | `dashboard:profile_edit` | Admin | Kelola Profil, Foto, Upload CV PDF, & Riwayat Pengalaman/Pendidikan |
| `/dashboard/services/` | `dashboard:service_list` | Admin | Kelola daftar Layanan beranda |
| `/dashboard/faq/` | `dashboard:faq_list` | Admin | Kelola daftar Pertanyaan Umum (FAQ) |
| `/dashboard/settings/` | `dashboard:settings_edit` | Admin | Kelola nomor WhatsApp, pesan pembuka, tautan sosial, & meta situs |

> **Catatan Django Admin (`/admin/`):** Pengelolaan operasional situs sepenuhnya berpusat pada `/dashboard/`. Rute `/admin/` bawaan Django tidak diekspos sebagai jalur utama dan dinonaktifkan pada konfigurasi produksi untuk memperkecil permukaan serangan (*attack surface*).

### 4.3 Spesifikasi Navigasi Global (Navbar & Footer)

**Susunan Navbar Publik (Desktop & Mobile Drawer):**
- **Brand (Kiri):** Logo geometris `zids.id` → mengarah ke `/` (`#beranda` jika sedang di beranda).
- **Menu Utama (Tengah/Kanan):**
  1. **Layanan** → `/#layanan` (scroll halus jika di beranda; pindah ke beranda + anchor jika dari halaman lain)
  2. **Portfolio** → `/portfolio/` *(state aktif saat berada di `/portfolio/` atau `/portfolio/<slug>/`)*
  3. **Proses Kerja** → `/#proses`
  4. **Tentang Saya** → `/tentang/` *(state aktif saat berada di `/tentang/`)*
  5. **Kontak** → `/#kontak` *(scroll halus ke section Kontak di beranda; pindah ke `/#kontak` jika dari halaman lain)*
- **CTA Utama (Kanan):** Tombol hijau WhatsApp **Diskusikan Proyek** (membuka `wa.me` dengan pesan pembuka dari `SiteSettings`).
- **Perilaku Active State:**
  - Di halaman Beranda (`/`), *IntersectionObserver* menyorot item anchor (`Layanan`, `Proses Kerja`, `Kontak`) sesuai section yang sedang terlihat.
  - Di halaman `/portfolio/*` dan `/tentang/`, tautan halaman aktif ditandai secara server-side melalui `request.resolver_match`.
- **Komponen Global Lain:**
  - **Scroll Progress Bar** (3px di bagian paling atas viewport).
  - **Floating Draggable WhatsApp Button** (tombol bulat melayang yang bisa digeser bebas dengan mouse/touch, mengambil nomor & pesan default dari `SiteSettings`).
  - **Footer** memuat logo `zids.id`, hak cipta dinamis, serta tautan cepat (`Layanan`, `Portfolio`, `Tentang Saya`, `Kontak`, `Kembali ke atas ↑`).

---

## 5. Spesifikasi Fungsional Halaman Publik

### 5.1 Halaman Beranda (`/`)
Halaman beranda mempertahankan struktur, proporsi, ritme warna gelap-terang, dan animasi dari `ui-plan/index.html`, dengan pemisahan jelas antara elemen statis dan dinamis:

| Section | ID Anchor | Sumber Konten | Ketentuan Fungsional |
| :--- | :--- | :--- | :--- |
| **Hero** | `#beranda` | Template Statis + Pengaturan WA | Mempertahankan headline gradien, 2 tombol CTA (`#kontak` & `#layanan`), kartu ilustrasi `system-card` interaktif (orbit, spotlight, subtle tilt, alur `Masuk → Diolah → Selesai`). |
| **Signal Strip** | — | Template Statis | Pita lime berisi 3 highlight utama (*Website & aplikasi*, *Sistem administrasi*, *Pekerjaan otomatis*). |
| **Pendekatan / Masalah** | `#pendekatan` | Template Statis | Grid 3 kolom masalah nyata (*01 / Data Terpisah*, *02 / Pekerjaan Berulang*, *03 / Sulit Memantau*) + baris solusi. Tetap dapat diakses lewat scroll maupun anchor `/#pendekatan`. |
| **Layanan** | `#layanan` | **Dinamis (`Service`)** | Menampilkan seluruh item `Service` yang berstatus `is_active=True`, diurutkan berdasarkan `order`. Grid responsif (3 kolom di desktop) mempertahankan hover navy & animasi ikon. |
| **Portfolio Unggulan** | `#proyek` | **Dinamis (`Project`)** | Menampilkan maksimal **3 proyek** dengan `status='published'` dan `is_featured=True` (urut `order` lalu terbaru) dalam tata letak grid asimetris (kartu pertama `span 2` baris lebih besar + 2 kartu pendamping). Setiap kartu menampilkan thumbnail gambar asli, kategori, judul, ringkasan singkat, maks. 3 badge *tech stack* utama, dan klik ke `/portfolio/<slug>/`. Di bagian header/bawah section tersedia tombol **"Lihat Semua Portfolio →"** menuju `/portfolio/`. **Fallback:** Jika belum ada proyek *featured* di database, tampilkan *fallback* rapi (tampilan konsep placeholder dari `ui-plan/index.html` beserta catatan konsep) agar section tidak kosong atau rusak. |
| **Proses Kerja** | `#proses` | Template Statis | 4 baris langkah kerja bernomor (`01 / DISKUSI` s.d. `04 / SERAHKAN`). |
| **FAQ** | `#faq` | **Dinamis (`FAQ`)** | Menampilkan seluruh item `FAQ` yang `is_active=True`, diurutkan berdasarkan `order`. Item pertama terbuka secara default (`aria-expanded="true"`), sisanya accordion aksesibel. |
| **Kontak** | `#kontak` | **Dinamis (`SiteSettings`)** | Tanpa form/pengumpulan data. Menampilkan 3 kartu topik (*Buat aplikasi baru*, *Kembangkan aplikasi*, *Konsultasi dulu*) + tombol *Chat langsung*. Seluruh link `wa.me` dirakit otomatis dari nomor WA dan template pesan pada `SiteSettings`. |

### 5.2 Halaman Daftar Portfolio (`/portfolio/`)
- **Header Halaman:** Mengadopsi gaya gelap hero Zids.id (eyebrow lime, judul tegas, deskripsi singkat, serta jumlah total karya yang dipublikasikan).
- **Bar Filter & Pencarian:**
  - Filter berdasarkan **Kategori** (*Semua* + daftar `ProjectCategory` yang memiliki proyek terpublikasi).
  - Filter berdasarkan **Tech Stack** (chip/dropdown `TechStack` yang aktif digunakan).
  - Input pencarian kata kunci opsional (mencocokkan judul, ringkasan, dan *tech stack*).
  - Filter berbasis query parameter URL (mis. `/portfolio/?kategori=web-app&tech=django`) agar tautan hasil filter bisa dibagikan (*shareable*) dan bekerja tanpa ketergantungan JS penuh.
- **Grid Kartu Proyek:**
  - Responsif: 3 kolom (desktop lebar), 2 kolom (tablet), 1 kolom (mobile).
  - Setiap kartu menampilkan:
    - Gambar sampul (*thumbnail*) dengan rasio konsisten (16:10) dan fallback visual jika gambar belum tersedia.
    - Label kategori & tahun proyek.
    - Judul proyek & ringkasan singkat (2–3 baris).
    - Daftar **Tech Stack** (badge ringkas; jika lebih dari 4, tampilkan indikator `+N`).
    - Baris aksi: tautan **Lihat Detail →** (`/portfolio/<slug>/`), plus tombol ikon cepat **Live Demo** (`live_url`) dan **Repository** (`repo_url`) jika diisi, keduanya terbuka di tab baru (`target="_blank" rel="noopener noreferrer"`).
- **Pagination & Empty State:**
  - Pagination server-side (9 proyek per halaman) sambil mempertahankan parameter filter aktif.
  - *Empty state* informatif apabila hasil filter tidak menemukan karya (dilengkapi tombol *"Reset Filter"*).

### 5.3 Halaman Detail Portfolio (`/portfolio/<slug>/`)
- **Hanya Proyek Published:** Proyek berstatus `draft` mengembalikan HTTP `404` bagi pengunjung publik (namun dapat dilihat *preview*-nya oleh admin yang sedang login di dashboard).
- **Informasi Header Proyek:**
  - Breadcrumb: `Beranda / Portfolio / <Judul Proyek>`.
  - Kategori, tahun pengerjaan, tipe/klien (opsional), peran, judul utama, dan ringkasan singkat.
  - Tombol aksi tautan eksternal yang menonjol:
    - **Kunjungi Website / Demo** (`live_url`, jika ada)
    - **Lihat Kode / Repo** (`repo_url`, jika ada)
    - **Tautan Lainnya** (`extra_url` dengan `extra_url_label`, jika ada)
- **Visual & Galeri Karya:**
  - Gambar sampul utama ukuran besar.
  - Galeri gambar tambahan (`ProjectImage`) yang bisa diklik untuk memperbesar (*lightbox modal* sederhana dengan navigasi tutup `ESC`/klik overlay) dan menampilkan `caption` jika diisi.
- **Uraian Studi Kasus & Tech Stack:**
  - Struktur konten terorganisir:
    - **Latar Belakang / Masalah** (`problem_statement`)
    - **Solusi yang Dibangun** (`solution_description`)
    - **Fitur Utama / Hasil** (`key_features`, dapat dirender sebagai daftar poin rapi)
  - Panel/sidebar **Tech Stack** menampilkan seluruh teknologi yang dipakai (klik pada badge *tech stack* mengarahkan ke `/portfolio/?tech=<slug>`).
- **CTA Kontekstual & Proyek Lainnya:**
  - Blok CTA: *"Butuh aplikasi dengan kebutuhan serupa?"* dengan tombol WhatsApp yang otomatis menyertakan nama proyek di pesan pembuka.
  - Bagian *"Karya Lainnya"* (maks. 2–3 proyek terpublikasi lain).

### 5.4 Halaman Tentang Saya (`/tentang/`)
- **Bagian Profil Utama (Hero Tentang Saya):**
  - **Foto Profil:** Bingkai tajam-modern bergaya Zids.id (rasio 3:4 atau 1:1, *object-fit: cover*, dengan fallback inisial jika foto belum diunggah).
  - **Identitas & Bio:** Nama lengkap, peran/tagline (mis. *Full-Stack Web Developer*), lokasi, badge status ketersediaan proyek (mis. *"Tersedia untuk proyek baru"*), dan uraian bio lengkap.
  - **Tautan Cepat:** Tombol **Unduh CV (PDF)**, **Lihat CV**, **Hubungi via WhatsApp**, serta ikon tautan profesional (Email, GitHub, LinkedIn, Instagram/Website lain sesuai yang diisi di profil).
- **Bagian Keahlian Utama (*Skills & Tech Stack*):**
  - Menampilkan daftar `TechStack` yang ditandai tampil di profil (`show_on_profile=True`) atau dikelompokkan berdasarkan grup (mis. *Backend*, *Frontend*, *Database & Tools*).
- **Bagian Ringkasan Pengalaman & Pendidikan:**
  - Timeline rapi berbasis `ProfileExperience` yang dikelompokkan menjadi **Pengalaman** (`work`) dan **Pendidikan / Sertifikasi** (`education` / `certification`), lengkap dengan posisi/gelar, instansi, periode, dan deskripsi singkat.
- **Bagian CV (PDF Preview & Download):**
  - Menampilkan kartu khusus **Curriculum Vitae (CV)** berisi informasi nama file & tanggal pembaruan terakhir (`cv_updated_at`).
  - **Preview CV:** Penampil PDF tersemat (`<iframe>` / `<object>` responsif untuk desktop + tombol buka di tab baru agar nyaman di mobile).
  - **Unduh CV:** Tombol langsung mengunduh berkas PDF melalui endpoint `/tentang/cv/download/` dengan nama berkas rapi (mis. `CV-Zids.pdf`).
  - **Fallback:** Jika file CV belum diunggah oleh admin, bagian preview/unduh disembunyikan dengan rapi atau menampilkan pesan sopan untuk meminta CV via WhatsApp.

---

## 6. Spesifikasi Fungsional Dashboard Admin Kustom (`/dashboard/`)

Dashboard Admin Kustom adalah antarmuka manajemen terpisah di luar Django Admin bawaan. Seluruh antarmuka dashboard dibangun menggunakan komponen **labb (`labb.io` / `labbui`)** (berbasis `django-cotton` + Tailwind CSS + daisyUI v5).

### 6.1 Autentikasi & Otorisasi
- **Halaman Login (`/dashboard/login/`):** Form login bersih menggunakan komponen `<c-lb.card>`, `<c-lb.input>`, `<c-lb.button>`, dan `<c-lb.alert>` untuk pesan error kredensial.
- **Proteksi Akses:** Seluruh view di bawah `/dashboard/` (kecuali `/dashboard/login/`) dilindungi decorator/mixin autentikasi yang mewajibkan `user.is_authenticated` **dan** (`user.is_staff` atau `user.is_superuser`). Pengunjung tak terautentikasi diarahkan ke `/dashboard/login/?next=...`.
- **Logout Aman:** Menggunakan metode `POST` dengan CSRF token, lalu redirect ke `/dashboard/login/` dengan notifikasi sukses.

### 6.2 Tata Letak & Komponen `labb.io` pada Dashboard
Untuk menjaga konsistensi kode dan kecepatan pengembangan, antarmuka dashboard memetakan elemen UI ke komponen resmi `labb`:

| Area Dashboard | Komponen `labb` (`labbui`) yang Digunakan |
| :--- | :--- |
| **Layout & Sidebar Responsif** | `<c-lb.drawer>`, `<c-lb.drawer.content>`, `<c-lb.drawer.side>`, `<c-lb.navbar>`, `<c-lb.menu>`, `<c-lb.menu.item>` |
| **Navigasi & Konteks Halaman** | `<c-lb.breadcrumbs>`, `<c-lb.tabs>` |
| **Kartu Ringkasan & Kontainer** | `<c-lb.stat>`, `<c-lb.card>`, `<c-lb.card.body>`, `<c-lb.card.title>` |
| **Tabel Daftar Data** | `<c-lb.table>`, `<c-lb.badge>`, `<c-lb.pagination>` |
| **Formulir Input & Upload** | `<c-lb.input>`, `<c-lb.textarea>`, `<c-lb.select>`, `<c-lb.file-input>`, `<c-lb.checkbox>`, `<c-lb.toggle>`, `<c-lb.button>` |
| **Dialog Konfirmasi & Feedback** | `<c-lb.modal>`, `<c-lb.modal.action>`, `<c-lb.alert>`, `<c-lb.toast>` (terhubung dengan `django.contrib.messages`) |

### 6.3 Modul Fitur Dashboard

1. **Ringkasan (`/dashboard/`):**
   - Statistik cepat: Jumlah Proyek (Published / Draft / Featured), Total Tech Stack, Layanan Aktif, FAQ Aktif, serta indikator status kelengkapan **Foto Profil**, **CV PDF**, dan **Nomor WhatsApp**.
   - Daftar 5 proyek terakhir diubah + tombol aksi cepat (*Tambah Portfolio*, *Perbarui CV*, *Lihat Situs Publik*).

2. **Manajemen Portfolio (`/dashboard/portfolio/`):**
   - **Daftar Proyek:** Tabel (`<c-lb.table>`) menampilkan thumbnail mini, judul, kategori, badge *tech stack*, status (`Published`/`Draft`), indikator *Featured* (beranda), urutan, dan tombol aksi (*Lihat*, *Edit*, *Hapus* dengan modal konfirmasi `<c-lb.modal>`).
   - **Filter & Cari:** Filter status (`Semua`, `Published`, `Draft`, `Featured`), kategori, dan pencarian judul.
   - **Tambah / Edit Proyek:**
     - Informasi inti: Judul, Slug (terisi otomatis dari judul, dapat disesuaikan), Kategori, Tahun, Klien/Tipe (opsional), Peran (opsional), Ringkasan singkat.
     - Studi kasus: Masalah, Solusi, Fitur Utama (1 baris = 1 poin).
     - **Tech Stack:** Multi-pilihan dari daftar `TechStack` yang tersedia, plus input cepat untuk menambah *tech stack* baru tanpa meninggalkan alur kerja (atau tautan cepat).
     - **Tautan Proyek:** URL Live Demo (`live_url`), URL Repository (`repo_url`), serta URL tambahan + labelnya (`extra_url`, `extra_url_label`).
     - **Media:** Upload/ganti **Gambar Sampul (*Thumbnail*)** dengan preview gambar saat ini, serta **Manajemen Galeri Gambar** (*multiple upload* gambar tambahan, caption per gambar, urutan, dan tombol hapus per gambar).
     - **Publikasi:** Status (`draft` / `published`), Toggle *Tampilkan di Beranda (`is_featured`)* (dengan informasi jika sudah lebih dari 3 proyek yang *featured*, sistem mengambil 3 urutan teratas), dan angka `order`.

3. **Manajemen Kategori & Tech Stack (`/dashboard/taxonomies/`):**
   - Tab **Kategori Proyek** (`ProjectCategory`) dan Tab **Tech Stack** (`TechStack`).
   - CRUD penuh (tambah, edit, hapus dengan peringatan jumlah proyek yang masih memakai item tersebut).
   - Pada `TechStack`, tersedia toggle `show_on_profile` dan pilihan grup (mis. *Backend*, *Frontend*, *Database*, *Tools*) agar langsung sinkron dengan halaman **Tentang Saya**.

4. **Manajemen Tentang Saya & CV (`/dashboard/profile/`):**
   - **Data Profil & Media:** Form edit nama lengkap, headline/peran, lokasi, status ketersediaan, bio singkat, bio lengkap, email, tautan GitHub/LinkedIn/sosial lain.
   - **Upload Foto Profil:** Upload/ganti foto dengan preview langsung.
   - **Upload CV (PDF):** Upload/ganti/hapus file PDF CV; menampilkan nama berkas, ukuran, tautan preview, dan otomatis memperbarui `cv_updated_at` saat file baru diunggah.
   - **Riwayat Pengalaman & Pendidikan (`ProfileExperience`):** CRUD daftar pengalaman kerja/proyek, pendidikan, atau sertifikasi (tipe, judul/posisi, instansi, periode, deskripsi, urutan).

5. **Manajemen Layanan (`/dashboard/services/`):**
   - CRUD kartu layanan yang tampil di beranda (`#layanan`): simbol/ikon, judul, deskripsi singkat, urutan tampil, dan toggle aktif/nonaktif.

6. **Manajemen FAQ (`/dashboard/faq/`):**
   - CRUD pertanyaan umum yang tampil di beranda: pertanyaan, jawaban, urutan tampil, dan toggle aktif/nonaktif.

7. **Pengaturan Situs & Kontak (`/dashboard/settings/`):**
   - Nomor WhatsApp format internasional tanpa tanda `+`/spasi (contoh: `6281234567890`) dengan validasi regex.
   - 4 template pesan pembuka WhatsApp:
     - Pesan umum / Floating WhatsApp & CTA Navbar
     - Topik `new` (*Membuat aplikasi baru*)
     - Topik `improve` (*Mengembangkan/memperbaiki aplikasi*)
     - Topik `consult` (*Konsultasi terlebih dahulu*)
   - Meta SEO default (judul situs, deskripsi meta) dan teks hak cipta footer.

---

## 7. Model Data & Struktur Database

### 7.1 Diagram Relasi Entitas (ERD)

```mermaid
erDiagram
  ProjectCategory ||--o{ Project : "mengelompokkan"
  Project ||--o{ ProjectImage : "memiliki_galeri"
  Project }o--o{ TechStack : "menggunakan"
  Profile ||--o{ ProfileExperience : "memiliki_riwayat"

  SiteSettings {
    int id PK
    string site_name
    string meta_description
    string whatsapp_number
    text wa_msg_default
    text wa_msg_new
    text wa_msg_improve
    text wa_msg_consult
    string footer_tagline
    datetime updated_at
  }

  Profile {
    int id PK
    string full_name
    string role_title
    string location
    string availability_text
    bool is_available
    text short_bio
    text full_bio
    string photo
    string cv_file
    datetime cv_updated_at
    string email
    string github_url
    string linkedin_url
    string website_url
    datetime updated_at
  }

  ProfileExperience {
    int id PK
    int profile_id FK
    string entry_type
    string title
    string organization
    string period
    text description
    int order
    bool is_active
  }

  ProjectCategory {
    int id PK
    string name
    string slug UK
    int order
  }

  TechStack {
    int id PK
    string name
    string slug UK
    string group
    bool show_on_profile
    int order
  }

  Project {
    int id PK
    int category_id FK
    string title
    string slug UK
    string summary
    text problem_statement
    text solution_description
    text key_features
    string thumbnail
    string live_url
    string repo_url
    string extra_url
    string extra_url_label
    string client_or_type
    string role
    int year
    string status
    bool is_featured
    int order
    datetime created_at
    datetime updated_at
  }

  ProjectImage {
    int id PK
    int project_id FK
    string image
    string caption
    int order
  }

  Service {
    int id PK
    string icon
    string title
    text description
    int order
    bool is_active
  }

  FAQ {
    int id PK
    string question
    text answer
    int order
    bool is_active
  }
```

### 7.2 Aturan Data Penting
- **Singleton Pattern (`SiteSettings` & `Profile`):** Menggunakan metode helper `get_solo()` / `load()` yang memastikan selalu tersedia tepat satu record (membuat default otomatis jika belum ada) sehingga template publik dan form dashboard tidak pernah gagal karena data kosong.
- **Slug Unik Otomatis:** `Project.slug`, `ProjectCategory.slug`, dan `TechStack.slug` dibuat otomatis via `slugify()` jika tidak diisi, dengan penanganan bentrok angka (mis. `sistem-sekolah-2`).
- **Urutan Tampil (`order`):** Integer default `0` (ascending), diikuti `-created_at` sebagai pengurutan sekunder agar admin dapat mengontrol posisi kartu secara presisi.
- **Penanganan Media:** Seluruh media disimpan terstruktur di bawah `MEDIA_ROOT`:
  - `projects/thumbnails/`
  - `projects/gallery/`
  - `profile/photos/`
  - `profile/cv/`

---

## 8. Panduan Desain UI/UX & Isolasi Sistem Gaya

### 8.1 Halaman Publik — Kesetiaan Penuh terhadap `ui-plan/index.html`
Seluruh halaman publik (`Beranda`, `Portfolio`, `Detail Proyek`, `Tentang Saya`) **wajib** memakai satu bahasa desain kohesif berbasis token CSS dari `ui-plan/index.html`:

| Token | Nilai | Penggunaan |
| :--- | :--- | :--- |
| `--ink` | `#0B0F14` | Teks utama, section gelap (Hero, Portfolio, Footer) |
| `--navy` | `#0B1A5C` | Gradien gelap, hover kartu layanan |
| `--royal` | `#2F5BFF` | Aksen utama, eyebrow, ikon, tautan aktif |
| `--lime` | `#D4F53C` | Aksen kontras tinggi, tombol primer gelap, signal strip |
| `--paper` | `#F5F6F8` | Latar section terang sekunder |
| `--muted` | `#737B88` | Teks deskripsi sekunder |
| `--line` | `#DDE1E7` | Garis pemisah tipis editorial |
| WhatsApp Green | `#20C765` / `#16AE55` | CTA WhatsApp di navbar, kontak, dan tombol melayang |
| Tipografi | `"HarmonyOS Sans", "Manrope", "Inter", sans-serif` | Heading bold rapat (`letter-spacing` negatif), body nyaman dibaca |
| Radius | `--radius-sm: 5px`, `--radius-md: 8px` | Sudut tegas-minimalis |
| Breakpoint | `900px`, `700px`, `380px` | Responsif desktop, tablet, dan mobile kecil |

### 8.2 Dashboard Admin Kustom — Berbasis `labb` (`labb.io`)
- **Framework Komponen:** Menggunakan **`labbui`** (`django-cotton` + Tailwind CSS + daisyUI v5).
- **Tema Visual Dashboard:** Menggunakan tema daisyUI kustom (berbasis tema terang bersih + aksen warna Zids.id: primary `#2F5BFF`, neutral `#0B0F14`, accent `#D4F53C`, base `#F5F6F8`/`#FFFFFF`, radius konsisten `0.5rem`) agar terasa menyatu dengan brand Zids.id namun tetap ringkas dan fungsional untuk pekerjaan administrasi.
- **Isolasi CSS Publik vs. Dashboard (Kritis):**
  - Template publik (`templates/base.html`) **hanya** memuat stylesheet kustom Zids.id (`static/css/public.css`) dan script interaktif (`static/js/public.js`).
  - Template dashboard (`templates/dashboard/base_dashboard.html`) terpisah dan memuat `<c-lb.m.dependencies />` serta hasil build CSS Tailwind/daisyUI dari `labb`.
  - Dengan isolasi ini, *preflight reset* Tailwind/daisyUI **tidak akan memengaruhi atau merusak** presisi piksel dari `ui-plan/index.html` di halaman publik.

---

## 9. Arsitektur Teknis & Konfigurasi Django 5.2

### 9.1 Struktur Aplikasi yang Direkomendasikan

```text
Website Portfolio/
├── config/                  # Pengaturan proyek Django (settings, urls, wsgi/asgi)
├── core/                    # Beranda, Tentang Saya, SiteSettings, Profile, Service, FAQ, context processors
├── portfolio/               # Project, ProjectCategory, TechStack, ProjectImage, views daftar & detail
├── dashboard/               # Dashboard Admin Kustom berbasis labb.io (auth, views CRUD, forms)
├── templates/
│   ├── base.html            # Layout publik (Header, Scroll progress, Floating WA, Footer)
│   ├── partials/            # Komponen partial publik (navbar, footer, wa_float, project_card)
│   ├── core/                # home.html, about.html
│   ├── portfolio/           # list.html, detail.html
│   └── dashboard/           # base_dashboard.html (labb.io), login.html, index.html, modul CRUD
├── static/
│   ├── css/                 # public.css (ekstraksi & ekspansi dari ui-plan/index.html), labb output CSS
│   └── js/                  # public.js (nav, reveal, hero spotlight/tilt, FAQ, draggable WA, lightbox)
├── media/                   # File unggahan lokal (diabaikan oleh git / .gitignore)
├── docs/
│   ├── prd.md               # Spesifikasi produk (dokumen ini)
│   └── task.md              # Daftar tugas & tahapan implementasi
└── ui-plan/
    └── index.html           # Referensi desain awal
```

### 9.2 Dependensi & Penyesuaian Pengaturan
- **Dependensi Python tambahan (di atas Django 5.2.20):**
  - `Pillow` — wajib untuk `ImageField` serta validasi & pemrosesan gambar unggahan.
  - `labbui` (menyertakan `django-cotton` & CLI `labb`) — komponen UI Dashboard Admin Kustom.
  - *(Opsional produksi)* `whitenoise` (penyajian file statis) & `python-dotenv` / `django-environ` (manajemen rahasia via `.env`).
- **Setup `labb`:**
  - `INSTALLED_APPS` menambahkan `"django_cotton"`, `"labb"`, `"core"`, `"portfolio"`, `"dashboard"`.
  - Inisialisasi via `labb init --defaults` dan `labb setup`, serta build CSS produksi (`labb build`) sebelum deploy.
- **Konfigurasi Django (`config/settings.py`):**
  - `LANGUAGE_CODE = 'id'` dan `TIME_ZONE = 'Asia/Jakarta'`.
  - `TEMPLATES[0]['DIRS'] = [BASE_DIR / 'templates']`.
  - `STATICFILES_DIRS = [BASE_DIR / 'static']`, `STATIC_ROOT = BASE_DIR / 'staticfiles'`.
  - `MEDIA_URL = '/media/'`, `MEDIA_ROOT = BASE_DIR / 'media'`.
  - Context processor global (`core.context_processors.site_context`) untuk menyuntikkan `site_settings` dan helper URL WhatsApp ke seluruh halaman publik secara efisien.
  - Pengaturan lingkungan (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`) disiapkan agar dapat dibaca dari environment variable di produksi.

---

## 10. Persyaratan Non-Fungsional

### 10.1 Keamanan & Validasi File Upload
- **Validasi Gambar (Thumbnail, Galeri, Foto Profil):**
  - Ekstensi diizinkan: `.jpg`, `.jpeg`, `.png`, `.webp`.
  - Validasi konten gambar nyata (melalui `Pillow` / Django `ImageField`, bukan hanya memeriksa nama ekstensi).
  - Batas ukuran file: maksimal **5 MB** per gambar.
- **Validasi Dokumen CV:**
  - Ekstensi diizinkan: hanya `.pdf`.
  - Validasi *magic bytes* header PDF (`%PDF-`) serta MIME type `application/pdf`.
  - Batas ukuran file: maksimal **5 MB**.
- **Keamanan Aplikasi Web:**
  - Proteksi CSRF aktif pada seluruh form dan tombol hapus/logout (`POST`).
  - Auto-escaping template Django aktif untuk mencegah XSS (tidak merender input mentah dengan `|safe`).
  - Validasi URL (`URLField` dengan skema `http`/`https` saja) untuk mencegah injeksi `javascript:` pada link proyek & profil.
  - Pembatasan akses dashboard hanya untuk akun `is_staff`/`is_superuser`.
  - Seluruh tautan eksternal menggunakan `rel="noopener noreferrer"`.

### 10.2 Performa & Pengalaman Pengguna
- Penggunaan `select_related('category')` dan `prefetch_related('tech_stacks', 'images')` pada query daftar/detail portfolio untuk mencegah masalah *N+1 query*.
- Atribut `loading="lazy"` pada gambar galeri & kartu portfolio (kecuali gambar *above-the-fold*).
- Dukungan penuh `prefers-reduced-motion` pada seluruh animasi publik (mempertahankan perilaku `ui-plan/index.html`).

### 10.3 Aksesibilitas & SEO
- HTML semantik (`<header>`, `<main>`, `<nav>`, `<section>`, `<article>`, `<footer>`), atribut `aria-label`, `aria-expanded`, dan navigasi keyboard yang jelas (termasuk menu mobile, accordion FAQ, dan modal).
- Meta tag `<title>` dan `<meta name="description">` dinamis per halaman (Beranda, Portfolio, Detail Proyek, Tentang Saya), serta tag Open Graph dasar (`og:title`, `og:description`, `og:image`) agar tautan portfolio tampil menarik saat dibagikan ke WhatsApp/LinkedIn.

---

## 11. Kriteria Penerimaan (*Acceptance Criteria*)

1. **Kesetiaan Visual Beranda:** Halaman `/` menampilkan seluruh section dan interaksi dari `ui-plan/index.html` secara responsif (desktop, tablet, mobile) tanpa regresi gaya.
2. **Navbar Lengkap:** Navbar memuat menu **Layanan**, **Portfolio**, **Proses Kerja**, **Tentang Saya**, **Kontak**, dan tombol **Diskusikan Proyek**; klik **Kontak** dari halaman mana pun membawa pengguna langsung ke section `#kontak` di beranda.
3. **Konten Beranda Dinamis:** Mengubah Layanan, FAQ, Nomor/Pesan WhatsApp, atau menandai proyek sebagai *Featured* di dashboard langsung memperbarui tampilan beranda tanpa mengubah kode.
4. **Portfolio & Detail Proyek Berfungsi Penuh:** Admin dapat mengunggah karya baru lengkap dengan gambar sampul, galeri gambar, *tech stack*, dan link (*Live Demo* / *Repository*); pengunjung dapat memfilter karya berdasarkan kategori & *tech stack* serta membuka halaman detail proyek.
5. **Tentang Saya & CV Berfungsi Penuh:** Admin dapat mengunggah/mengganti foto profil, mengisi ringkasan profil/pengalaman, dan mengunggah file CV PDF; pengunjung dapat melihat profil, mem-preview CV, dan mengunduh file PDF CV.
6. **Dashboard Admin Kustom Berbasis `labb.io`:** Seluruh modul manajemen di `/dashboard/` dapat diakses setelah login, dibangun dengan komponen `labbui`, menampilkan feedback validasi/notifikasi toast, dan tidak mencemari CSS halaman publik.
7. **Pengujian Terverifikasi:** Automated test Django (`manage.py test`) mencakup model, views publik, filter portfolio, unduh CV, proteksi login dashboard, CRUD dashboard, serta validasi file upload (format & ukuran).
