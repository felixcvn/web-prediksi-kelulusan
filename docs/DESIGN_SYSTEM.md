# Design System — EWS Kelulusan Fasilkom UNEJ

Bahasa visual aplikasi adalah **Lembar pemantauan**: setiap angka tampil sebagai
hasil ukur yang disertai konteks, rentang acuan, dan batas validitasnya. Kertas
arsip terang menjadi tampilan utama; mode gelap adalah ruang arsip gelap dengan
dunia yang sama.

| Metadata | Nilai |
|---|---|
| Versi | 2.0 |
| Ruang lingkup | Dashboard DPA, Portal Simulasi Mahasiswa, formulir `?form=1` |
| Framework | Streamlit 1.58 |
| Mesin grafik | Altair 6.2.1 / Vega-Lite |
| Berkas terkait | `ui/theme.py`, `ui/components.py`, `ui/charts.py`, `.streamlit/config.toml` |
| Arah | grounded candidate 6/7, seed `4fdfb5e2f9acc3c5` |

## 1. Prinsip

1. **Data dulu, chrome belakangan.** Setiap elemen membantu membaca angka atau
   menyelesaikan tugas; tanpa hero, tanpa dekorasi.
2. **Jujur pada batas data.** Label "terukur", "retrospektif", dan "bukan label
   prediksi" menandai apa yang benar-benar dihitung.
3. **Satu aksen klinis.** Hijau `#0F6B5C` hanya untuk aksi, fokus, dan penanda
   aktif. Warna lain membawa identitas seri atau status risiko.
4. **Garis rambut, bukan bayangan.** Kedalaman dari perbedaan permukaan dan
   border 1px.
5. **Tiga ritme.** Dashboard padat untuk pemindaian, portal terarah untuk
   eksplorasi, formulir tenang untuk pengisian.

## 2. Token terang (default)

| Token | Nilai | Pakai |
|---|---|---|
| `--bg` | `#F7F5EF` | kanvas kertas |
| `--surface` | `#FFFDF7` | panel, kartu, input |
| `--surface-2` | `#EFECE2` | track, catatan, hover |
| `--line` / `--line-strong` | `#D8D4C8` / `#B9B4A5` | border rambut |
| `--text` / `--muted` / `--dim` | `#1B1D1A` / `#57574F` / `#7C7A6E` | tinta utama, sekunder, metadata |
| `--accent` / `--accent-ink` | `#0F6B5C` / `#FFFFFF` | aksi utama, fokus |
| `--safe` / `--warn` / `--high` | `#2F6B4F` / `#9A6414` / `#A8323F` | status risiko |

Mode gelap (`DARK_CSS`) memakai `--bg:#141512`, `--surface:#1B1C18`,
`--surface-2:#24251F`, `--text:#EDEAE0`, `--accent:#69C2A6`,
`--safe:#72C08F`, `--warn:#D8A651`, `--high:#DB7B86`.
Dataframe Streamlit diinversi saat mode gelap agar menyatu dengan kanvas.

## 3. Tipografi

- **Archivo** — UI, judul, label, isi.
- **Spline Sans Mono** — angka hasil ukur, label ukur, metadata, kode, tabular.
- Judul topbar 19px/600, judul lead formulir 34px/600, pertanyaan VARK 19px/600.
- Nilai ukur 26px mono, tabular-nums; unit 11.5px warna muted.
- Lebar baca 60–70ch.

## 4. Komponen inti

- **Topbar** — mark `EWS`, judul, kicker institusi, chip sumber/baris/status,
  indikator live. Garis bawah 1.5px tinta.
- **Measurement strip** (`C.measure_strip`) — lima sel hasil ukur: label, tag,
  nilai mono, pita rentang acuan (`fill` relatif), penanda target (`marker`),
  catatan kiri/kanan. Grid 5 kolom → 3 → 2 pada layar sempit.
- **Panel** — `card(key)` + `C.panel_head(judul, meta, sub)`; border rambut,
  radius 10px, tanpa bayangan.
- **Badge status** — dot + teks (Aman / Peringatan / High risk); warna bukan
  satu-satunya penanda.
- **Callout & note** — kotak mono netral untuk ambang/interpretasi.
- **Tabs** — garis bawah aksen pada tab aktif; tanpa pill.
- **Input** — latar surface, border kuat, fokus ring aksen 2px.
- **Tombol** — primer hijau solid; sekunder kertas bergaris; fokus outline 2px.

## 5. Grafik (Altair)

- Latar transparan, tanpa gridline/domain/ticks, sumbu nilai disembunyikan.
- Font sumbu kategori **Archivo**, label nilai **Spline Sans Mono**.
- Seri: teal `#1B8A7A`, rose `#C25B75`, violet `#6C70C4`, amber `#B57A22`.
- Risiko: Safe `#2F8F66`, Warning `#C28A1E`, High Risk `#C94D5C`.
- `hbar` untuk distribusi kategori; `vbar` untuk tren tahunan; `hist` batang
  binned dengan label rentang (maks 6 tick) untuk sebaran kontinu.
- Data kosong menghasilkan pesan "Tidak ada data pada filter ini" di dalam
  kanvas, bukan grafik nol palsu.
- Legenda dirender manual via `C.legend`; tooltip tetap aktif.

## 6. Formulir responden (`?form=1`)

- Tanpa sidebar/topbar aplikasi; kolom maks 980px di atas kanvas kertas.
- Header: mark, judul, kicker, durasi, langkah; stepper 6 simpul dengan track
  progres.
- Lead: judul dulu, lalu meta "Bagian 0X · nama", lalu deskripsi.
- Kartu isian surface dengan padding 26–30px; grup field berlabel mono.
- Opsi radio bergaya lembar A/B/C/D dengan huruf di kiri dan penanda pilihan
  di kanan.
- Halaman selesai: segel centang, kode responden mono.

## 7. Aksesibilitas & responsif

- Kontras teks utama/sekunder memenuhi target keterbacaan; status risiko
  selalu teks + penanda.
- Fokus keyboard terlihat pada tombol, radio, checkbox, input.
- Sidebar otomatis terlipat pada layar sempit; tombol buka sidebar tetap ada.
- Strip ukur, grid formulir, dan review menyesuaikan ke 1–2 kolom.
- `prefers-reduced-motion` mematikan transisi.

## 8. Batas yang dijaga

- Dua role tetap: `1. Dashboard DPA / Akademik` dan `2. Portal Simulasi Mahasiswa`.
- Logika riset tidak berubah: `score_vark`, `classify_vark_profile`,
  `compute_spatial_metrics`, `predict_with_detail`, `generate_mock_students`,
  `recommend_interventions`.
- Batas semester 6 hanya untuk portal; formulir alumni 6–16.
- Nama/NIM portal hanya sesi, tidak ditulis ke `runs`.
- Tanpa dependensi baru; grafik tetap Altair.
