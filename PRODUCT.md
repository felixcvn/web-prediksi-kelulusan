# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Dosen Pembimbing Akademik (DPA) / peneliti:** membuka dashboard untuk memeriksa data alumni aktual, tren kelulusan, profil akademik, kesiapan fitur, dan data responden formulir penelitian.
- **Mahasiswa aktif:** memakai Portal Simulasi Mahasiswa untuk mengisi profil akademik, menandai lokasi tempat tinggal, menjawab VARK 6 indikator, lalu melihat proyeksi risiko keterlambatan studi.
- **Responden alumni:** mengisi formulir penelitian lewat tautan `?form=1` untuk mengumpulkan identitas, aktivitas, lokasi, dan jawaban VARK.

## Product Purpose

Aplikasi web pendukung skripsi Early Warning System (EWS) Kelulusan Fasilkom UNEJ. Menyajikan analisis data alumni aktual, simulasi risiko studi mahasiswa berbasis gaya belajar VARK dan faktor spasial, serta formulir penelitian yang menyimpan respons ke basis data. Sukses berarti dosen/peneliti dapat membaca kondisi kohort dengan cepat dan mahasiswa/responden dapat menyelesaikan simulasi/kuesioner tanpa kebingungan.

## Positioning

Menggabungkan data alumni aktual, proyeksi risiko studi berbasis Two-Layer Soft-Voting Ensemble (SVM + Random Forest), profil kognitif VARK Fleming, dan metrik spasial komuter dalam satu prototipe penelitian yang transparan tentang batas validitas datanya.

## Operating Context

- Dipakai saat pengerjaan skripsi, bimbingan, dan sidang; sering dibuka di laptop/desktop, juga perlu layar sempit.
- Bahasa antarmuka Indonesia; istilah teknis penelitian (VARK, soft-voting, MLI, OSRM) dipertahankan.
- Data alumni berasal dari workbook `data/Lulusan 2021 - 2025.xls` (1.111 baris valid).
- Penyimpanan memakai Turso bila secrets `[turso]` tersedia, fallback SQLite lokal; data responden dilindungi PIN peneliti.
- Halaman formulir (`?form=1`) tidak menampilkan sidebar/topbar aplikasi.

## Capabilities and Constraints

- Dua role tetap: `1. Dashboard DPA / Akademik` dan `2. Portal Simulasi Mahasiswa`.
- Logika penelitian tidak boleh berubah: `score_vark`, `classify_vark_profile`, `compute_spatial_metrics`, `predict_with_detail`, `generate_mock_students`, `recommend_interventions`.
- Batas semester 6 hanya untuk Portal Simulasi; semester formulir alumni 6–16.
- Nama/NIM portal hanya personalisasi sesi, tidak ditulis ke tabel `runs`.
- Tidak ada simulasi spasial what-if.
- Tanpa dependensi baru; grafik memakai Altair.
- Streamlit 1.58, Python 3.11.
- Redesign boleh mengubah visual, layout, dan copy presentasi; fungsi, alur, role, dan logika riset tetap.

## Brand Commitments

- Nama: EWS Kelulusan / EWS Kelulusan Fasilkom UNEJ.
- Identitas institusi: Fakultas Ilmu Komputer, Universitas Jember.
- Nada bahasa: tenang, presisi, membumi; tidak hype, tanpa emoji dekoratif.
- Warna status risiko harus tetap terbaca sebagai teks + penanda, bukan warna saja.
- Mode terang dan gelap dipertahankan.

## Evidence on Hand

- `data/Lulusan 2021 - 2025.xls`: data alumni aktual.
- `data/ews.sqlite3`: fallback lokal.
- Respons nyata di Turso (4 responden per Desember 2026), termasuk versi instrumen lama `vark-16/2026-1`.
- `.streamlit/secrets.toml` berisi `[turso]` dan `[admin]` (jangan dibuka/di-commit isinya).
- Dokumentasi: `docs/DESIGN_SYSTEM.md`, `docs/DOKUMENTASI_TEKNOLOGI.md`, `docs/DATABASE.md`.

## Product Principles

1. Data dulu, chrome belakangan: setiap elemen visual harus membantu memahami angka atau menyelesaikan tugas.
2. Jujur pada batas data: jangan mengarang feature importance, prediksi, atau label yang belum tersedia.
3. Satu aplikasi, tiga ritme: dashboard untuk pemindaian cepat, portal untuk eksplorasi terarah, formulir untuk pengisian tenang.
4. Logika riset beku; presentasi boleh dirombak selama makna dan bukti tetap sama.
5. Profesional, akademik, presisi, dan modern tanpa efek dekoratif berlebihan.

## Accessibility & Inclusion

- Kontras teks utama dan sekunder memenuhi target keterbacaan; fokus keyboard terlihat pada kontrol.
- Status risiko tidak hanya disampaikan lewat warna.
- Responsif untuk desktop dan layar sempit.
