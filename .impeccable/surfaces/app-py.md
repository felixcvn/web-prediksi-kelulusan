---
version: 1
slug: "app-py"
primary_target: "app.py"
related_targets: []
---

# Surface brief — EWS Kelulusan

Scope: seluruh aplikasi (`app.py`, `ui/theme.py`, `ui/components.py`, `ui/charts.py`, `.streamlit/config.toml`, `docs/DESIGN_SYSTEM.md`).
Mode: operate (dashboard DPA, portal simulasi, formulir responden).
Audience: dosen/peneliti (DPA), mahasiswa aktif, responden alumni.
Job: membaca kondisi kohort dengan cepat, menjalankan simulasi risiko, mengisi kuesioner penelitian.
Proof: data alumni aktual 1.111 baris, proyeksi soft-voting SVM+RF, VARK 6 indikator, metrik spasial komuter.
Constraints: logika riset beku; dua role tetap; tanpa dependensi baru; Altair; mode terang/gelap; aksesibilitas kontras dan fokus.
Open decisions: tidak ada untuk arah visual; implementasi code-led.

## Direction contract

THESIS: Aplikasi ini adalah lembar pemantauan hasil ukur, bukan dashboard SaaS gelap dengan kartu KPI generik. Setiap angka tampil sebagai hasil pengukuran yang disertai konteks, rentang acuan, dan batas validitasnya.

OWN-WORLD: Kertas off-white `#F7F5EF`, tinta `#1B1D1A`, aksen hijau klinis `#0F6B5C`, status aman `#2F6B4F`, waspada `#9A6414`, risiko tinggi `#A8323F`, garis rambut `#D8D4C8`. Tipografi Archivo untuk UI, Spline Sans Mono untuk nilai dan label ukur. Kepadatan tinggi, tabel garis tipis, pita rentang acuan, flag status, dan stempel "terukur / estimasi / belum tersedia". Mode gelap memakai kertas arsip gelap `#141512` dengan tinta `#EDEAE0`, tetap dunia yang sama.

STORY: Dosen langsung memahami ringkasan kohort dan batas datanya, lalu menelusuri bukti lewat tab. Mahasiswa menjalankan simulasi langkah demi langkah. Responden mengisi formulir dengan tenang. Ketiganya merasa sedang memakai alat penelitian yang serius, bukan prototipe.

FIRST VIEWPORT: Sidebar kiri berisi EWS mark, toggle tema, dan navigasi dua role. Area utama: header ringkas "EWS Kelulusan — Lembar Pemantauan Kohort", filter kohort dalam satu baris, lalu deretan lima hasil ukur dengan nilai mono besar, pita rentang/ambang tipis, dan catatan bukti. Di bawahnya dua panel: distribusi lama studi dan posisi terhadap batas target. Aksi utama: pilih role dan atur filter.

FORM: grounded candidate 6 of 7, seed:4fdfb5e2f9acc3c5

FINISH: "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
