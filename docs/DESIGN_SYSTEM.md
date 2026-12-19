# Design System — EWS Kelulusan Fasilkom UNEJ

Dokumen ini menjelaskan bahasa visual yang dipakai aplikasi Streamlit EWS.
Gaya acuannya adalah **dense monitoring console**: kanvas gelap, kartu tipis
ber-border hairline, label kecil uppercase, angka monospace, dan grafik tanpa
gridline yang warnanya membawa makna.

Prinsip utamanya: **data dulu, chrome belakangan**. Setiap piksel yang tidak
membantu membaca angka dianggap pemborosan.

| Metadata | Nilai |
|---|---|
| Versi | 1.0 |
| Ruang lingkup | Dashboard DPA + Portal Simulasi Mahasiswa |
| Framework | Streamlit 1.58 |
| Mesin grafik | Altair 6.2.1 / Vega-Lite |
| Berkas terkait | `ui/theme.py`, `ui/components.py`, `ui/charts.py`, `.streamlit/config.toml` |
| Tanggal | 26 Oktober 2026 |

---

## 1. Prinsip

1. **Satu aksen, banyak abu-abu.** Teal hanya untuk aksi/aktif. Warna lain
   hanya boleh muncul sebagai identitas seri data atau status risiko.
2. **Border, bukan bayangan.** Kedalaman dibentuk oleh perbedaan satu tingkat
   kecerahan permukaan + garis 1px. Tidak ada drop shadow kartu.
3. **Angka adalah bintang.** Nilai metrik memakai JetBrains Mono dengan
   `font-variant-numeric: tabular-nums`, sehingga digit tidak "bergoyang".
4. **Label kecil, huruf renggang.** Eyebrow 9.5–10px, uppercase, tracking
   `.14em`. Tidak ada judul besar di dalam area data.
5. **Grafik tanpa pajangan.** Tanpa gridline, tanpa y-axis, tanpa legenda
   bawaan. Legenda dirender manual sebagai chip di atas grafik.
6. **Warna bukan satu-satunya penanda.** Status risiko selalu disertai teks
   (AMAN / PERINGATAN / HIGH RISK) dan ikon.

---

## 2. Token

Semua token didefinisikan di `ui/theme.py` (variabel CSS `:root`) dan
dicerminkan sebagai konstanta Python untuk dipakai grafik.

### Permukaan

| Token | Nilai | Pemakaian |
|---|---|---|
| `--bg` | `#08090B` | kanvas aplikasi |
| `--surface` | `#0F1115` | kartu, tile, panel |
| `--surface-2` | `#15181E` | input, tombol sekunder, hover |
| `--line` | `#1E232A` | border hairline |
| `--line-soft` | `rgba(255,255,255,.06)` | pemisah halus |

### Teks

| Token | Nilai | Pemakaian |
|---|---|---|
| `--text` | `#E8EBF0` | teks utama, angka |
| `--muted` | `#8A93A0` | label, caption, legenda |
| `--dim` | `#5C6572` | axis chart, meta, placeholder |

### Aksen & seri

| Token | Nilai | Pemakaian |
|---|---|---|
| `--accent` | `#2DD4BF` | tombol primary, tab aktif, focus ring |
| `--s1` | `#5EEAD4` | seri 1 — Visual / Spasial |
| `--s2` | `#F472B6` | seri 2 — Aural / Random Forest |
| `--s3` | `#A78BFA` | seri 3 — Read/Write / Kognitif |
| `--s4` | `#FBBF24` | seri 4 — Kinesthetic / Akademik |

### Semantik risiko

| Token | Nilai | Pemakaian |
|---|---|---|
| `--safe` | `#34D399` | Safe / On-track |
| `--warn` | `#FBBF24` | Warning |
| `--high` | `#FB7185` | High Risk |

> **Aturan:** warna semantik tidak boleh dipakai untuk dekorasi, dan warna seri
> tidak boleh dipakai untuk status risiko.

### Geometri & spasi

| Token | Nilai |
|---|---|
| `--radius` | `12px` (kartu) |
| `--radius-sm` | `8px` (input, tombol, badge) |
| Skala spasi | `4 · 8 · 12 · 16 · 20 · 24 · 32` |
| Padding kartu | `13px 15px` (KPI), `.85rem .95rem` (panel) |
| Gap grid | `12px` |

---

## 3. Tipografi

| Peran | Font | Ukuran | Weight | Detail |
|---|---|---|---|---|
| Eyebrow / panel title | Plus Jakarta Sans | 9.5–10px | 700 | uppercase, tracking `.15em` |
| Angka KPI | JetBrains Mono | 27px | 500 | tracking `-.03em`, tabular |
| Angka hasil besar | JetBrains Mono | 54px | 500 | tracking `-.045em` |
| Body / paragraf | Plus Jakarta Sans | 12.5–13px | 400 | line-height 1.6 |
| Caption | Plus Jakarta Sans | 11.5px | 400 | `--muted` |
| Axis chart | JetBrains Mono | 9.5px | 400 | `--dim` |
| Delta | JetBrains Mono | 10.5px | 500 | hijau/rose sesuai arah |

Font dimuat dari Google Fonts. Bila offline, fallback ke `Segoe UI` dan
`Cascadia Mono`/`Consolas`.

---

## 4. Layout

```
┌ topbar 64px: mark · kicker + judul · chip status ─────────────────────────┐
├ section header: FILTER KOHORT                              meta kanan ────┤
├ filter row: prodi · risiko · tipe VARK · durasi ─────────────────────────┤
├ KPI rail: 6 tile (value + delta + sparkline) ────────────────────────────┤
├ panel row: Distribusi Risiko          │ Sebaran Durasi Komuter ──────────┤
├ tabs (segmented pill) ───────────────────────────────────────────────────┤
├ tabel dense / peta / chart VARK / feature importance / intervensi ───────┤
└ footer caption ──────────────────────────────────────────────────────────┘
```

Ketentuan:

- Lebar konten maksimum **1480px**; sidebar **262px**.
- Saat sidebar ditutup, slot 262px di kiri ikut dihapus (bukan hanya
  sidebar-nya yang digeser keluar layar) sehingga konten memakai lebar penuh
  sampai padding 40px. Ini menggantikan perilaku bawaan Streamlit 1.58 yang
  menyisakan kolom kosong.
- Hero besar tidak dipakai. Identitas aplikasi cukup topbar satu baris.
- Setiap kelompok data dibungkus `st.container(border=True, key="ews-card-...")`
  melalui helper `card("nama")` di `app.py`. Streamlit menambahkan class
  `st-key-ews-card-...` pada wrapper, dan class itulah yang digayakan di
  `ui/theme.py` (testid `stVerticalBlockBorderWrapper` sudah tidak ada di
  Streamlit 1.58).
- Di layar < 900px, topbar menumpuk vertikal dan kolom Streamlit otomatis
  menjadi satu kolom.
- Rail KPI: 6 kolom pada ≥1151px, 3 kolom pada 641–1150px, dan 2 kolom pada
  ≤640px. Label tidak pernah terpotong (diuji 1600/1280/1024/768/390px).
- Portal Mahasiswa: baris atas dua kolom — *Data akademik (Nama, NIM, prodi,
  IPK, semester 1–6, SKS, beasiswa) + Aktivitas* di kiri, *Lokasi & metrik
  spasial* di kanan. **SKS mengikuti semester**: slider `0 – 24 × semester`,
  default `20 × semester`, dan di-reset lewat callback saat semester berubah.
  Nama/NIM hanya untuk personalisasi hasil dan validasi tombol analisis;
  keduanya tidak ditulis ke tabel telemetri `runs`. Kuesioner VARK 6 indikator
  memakai pola **satu soal per layar** (kicker `PERTANYAAN nn`, radio tunggal,
  progress, tombol Sebelumnya/Lanjut) sehingga tidak butuh grid responsif dan
  tinggi section tetap ringkas.
- **Aksen spasial portal**: peta menampilkan cincin radius 2/5/10 km dari
  kampus; panel metrik berisi jarak rute, durasi PP harian, indeks beban
  mobilitas (MLI), dan kelas beban deskriptif (`mobility_class`: <0.20 Ringan,
  0.20–0.45 Sedang, ≥0.45 Berat) plus estimasi jam komuter per minggu
  (`durasi × 5 / 60`). Semua turunan tampilan; `compute_spatial_metrics` tidak
  berubah.
- Halaman formulir responden (`?form=1`) tidak merender sidebar/topbar sehingga
  konten langsung terisi penuh. Karena tidak ada sidebar, tombol expand sidebar
  tidak pernah muncul dan tidak ada state yang bergantung pada `localStorage`.
  Formulir memakai kartu yang sama (`card()`) dengan pola kuis yang sama.
- **Kerangka formulir** (`?form=1`): halaman survei editorial bergaya lembar
  penelitian. Block container 980px, masthead `EWS` + kicker survei + chip
  `Langkah n / 6`, lalu **stepper bernomor** (`rf-step`) dengan garis progres dan
  status selesai/aktif. Judul langkah memakai serif `Instrument Serif` 42px
  dengan kicker `Bagian nn`; deskripsi dibatasi 64ch.
- **Kartu isian** memakai permukaan gradien, border tipis, radius 18px, dan
  label field monospace uppercase. Halaman persetujuan memakai grid dua kolom:
  ringkasan penelitian di kiri, fakta singkat di kanan, lalu checkbox
  persetujuan selebar kartu di bawahnya. Identitas akademik dikelompokkan
  `rf-group` dengan catatan `rf-note` di dalam kartu. Formulir tetap memakai
  `html.escape`.
- **Opsi pilihan** adalah kartu kustom tanpa radio native: huruf A–D di kiri,
  indikator pilihan di kanan, state hover/checked/focus-visible. Aktivitas
  disusun 2×2 di desktop dan 1 kolom di mobile. VARK tetap satu indikator per
  layar dengan nomor besar `rf-qno` (disembunyikan di ≤700px), bar progres, dan
  hitungan `nn / 06`.
- **Kontrol formulir**: checkbox dan wrapper `stElementContainer`-nya dibuat
  selebar penuh (`width:100% !important`) agar sejajar kartu dan tombol. Tombol
  primary nonaktif memakai latar teal gelap `#153B39` dengan teks `#8FB5B1`
  agar tetap terbaca; jarak atas mobile dinaikkan ke 2.2rem.
- Ringkasan akhir memakai grid 2 kolom `rf-review-row` + blok profil aksen;
  halaman selesai memakai segel centang, judul serif, dan kartu kode responden.
  Di ≤700px stepper tetap menampilkan label, kartu lebih rapat, semua kolom
  isian/ringkasan menjadi satu kolom. Semua selector didahului
  `body:has(.ews-form-page)` sehingga dashboard/portal tidak ikut berubah.

---

## 5. Katalog komponen

Semua komponen ada di `ui/components.py`.

### `kpi_tile(label, value, unit="", delta=None, delta_kind="neutral", note="", spark=None, color=ACCENT)`

Kartu metrik dengan sparkline SVG inline.

```python
C.kpi_tile(
    "High risk", f"{hr:.1f}", unit="%",
    delta="+3.1pp", delta_kind="bad",
    note="vs kohort", spark=by_sem["high"].tolist(),
    color=RISK_COLORS["High Risk"],
)
```

- `delta_kind`: `good` (hijau), `bad` (rose), `neutral` (abu).
- `spark`: list angka; minimal 2 titik. Warna sparkline mengikuti `color`.

### `topbar(kicker, title, chips, live)`

Satu baris identitas + chip status. `chips` menerima string atau tuple
`(label, nilai)`.

### `panel_head(title, meta=None, sub=None)`

Header di dalam kartu: judul uppercase kecil + meta kanan.

### `section(title, meta=None)`

Pemisah antar-blok dengan garis bawah; `meta` tampil rata kanan.

### `legend(items)`

`items` = `[(label, warna), ...]`. Wajib dipakai sebagai pengganti legenda
bawaan Altair.

### `callout(text, value=None, color=MUTED)`

Kotak anotasi kecil ala dashboard monitoring, mis. ambang keputusan.

### `badge(status)` / `badge_html(status)`

Badge status risiko: latar 10% warna, border 35%, teks penuh warna.

### `pill(text, tone)` / `status_pill(status)`

Pil monospace untuk status di dalam tabel/list.

### `empty_state(icon, title, message)` dan `step_header(number, title)`

Kondisi kosong dan header langkah form.

### `card(key)` — helper di `app.py`

Pembungkus `st.container(border=True, key=f"ews-card-{key}")`. Key wajib unik
per halaman; class `st-key-ews-card-*` yang dihasilkan Streamlit menjadi sasaran
CSS kartu (permukaan `--surface`, border hairline, radius 12px, padding 13/15).

---

## 6. Aturan grafik

`ui/charts.py` menyediakan `hbar`, `vbar`, `area_line`, `hist`, `scatter`, dan
`render`.

Aturan yang sudah diterapkan otomatis:

| Aspek | Ketentuan |
|---|---|
| Latar | transparan |
| Gridline | tidak ada |
| Domain/ticks sumbu | tidak ada |
| Y-axis | disembunyikan |
| Sumbu X | maksimal ~5 label, font mono 9.5px |
| Garis | 1.5px, `monotone` untuk area/histogram |
| Area | opacity 0.14, fade ke latar |
| Legenda | dimatikan; pakai `C.legend()` |
| Tooltip | aktif, format angka konsisten |
| Urutan bar | eksplisit menurun berdasarkan nilai; `sort="none"` untuk urutan semantik (mis. SVM → RF → soft-voting) |
| Warna | `SERIES` / `RISK_COLORS`, bukan warna acak |

Contoh pemakaian:

```python
C.legend([("durasi pulang-pergi (menit)", SERIES[0])])
charts.render(
    charts.hist(view["durasi_menit"], bins=18, color=SERIES[0], x_title="menit")
)
```

### Yang harus dihindari

- Jangan pakai `st.bar_chart` / `st.line_chart`: tema bawaan Streamlit
  menambahkan gridline dan legenda yang merusak tampilan.
- Jangan memberi judul besar di dalam kartu; cukup `panel_head`.
- Jangan memakai lebih dari 4 warna seri dalam satu grafik.
- Jangan menaruh warna semantik risiko pada grafik non-risiko.

---

## 7. Aksesibilitas

- Teks body memakai `--text` atau `--muted`; `--dim` hanya untuk axis/meta.
- Status risiko tidak pernah hanya warna: selalu ada teks + ikon.
- Focus ring 2px teal pada semua kontrol.
- Kontras target: teks utama ≥ 7:1, teks sekunder ≥ 4.5:1.
- Grafik menyertakan tooltip sehingga nilai tidak hanya terbaca dari posisi.

---

## 8. Penerapan teknis

### `.streamlit/config.toml`

```toml
[theme]
base = "dark"
primaryColor = "#2DD4BF"
backgroundColor = "#08090B"
secondaryBackgroundColor = "#0F1115"
textColor = "#E8EBF0"
chartCategoricalColors = ["#5EEAD4", "#F472B6", "#A78BFA", "#FBBF24", "#34D399", "#8A93A0"]
```

Perubahan tema hanya berlaku setelah **restart** `streamlit run` + hard refresh
(`Ctrl+F5`).

### Injeksi CSS

```python
from ui.theme import inject as inject_theme
inject_theme()
```

Letakkan tepat setelah `st.set_page_config`.

### Kerangka halaman

```python
st.set_page_config(layout="wide", initial_sidebar_state="expanded")
```

Sidebar selalu terbuka agar pemilih peran (*Bagian Akademik* / *Portal
Mahasiswa*) langsung terlihat di semua ukuran layar. Di layar kecil sidebar
menimpa konten dan bisa ditutup lewat kontrol `«`.

Status buka/tutup sidebar disimpan Streamlit di `localStorage` dengan key
`stSidebarCollapsed-`, sehingga `initial_sidebar_state="expanded"` bisa
diabaikan setelah sidebar pernah ditutup. Karena itu toolbar Streamlit tidak
boleh disembunyikan seluruhnya: `[data-testid="stToolbarActions"]`,
`[data-testid="stMainMenu"]`, dan `[data-testid="stStatusWidget"]` yang
disembunyikan, sedangkan `[data-testid="stExpandSidebarButton"]` dibiarkan
tampil (diberi border agar jelas) supaya sidebar selalu bisa dibuka kembali.

Saat `aria-expanded="false"`, `section[data-testid="stSidebar"]` di-`display:none`
dan `.block-container` memakai `max-width:100%` dengan padding 40px, sehingga
tidak ada kolom kosong di kiri.

### Peta gelap tanpa API key

`new_dark_map()` memakai tile OpenStreetMap standar, lalu tile-pane diinversi
lewat CSS (`invert(1) hue-rotate(180deg) brightness(.82)`). Marker, garis rute,
dan kontrol Leaflet berada di pane berbeda sehingga tidak ikut terinversi.
Pendekatan ini tidak membutuhkan API key layanan basemap.

Garis rute kampus ↔ tempat tinggal digambar sebagai `folium.PolyLine` dari
geometri OSRM (`geom_latlon`), dengan `weight=3` dan warna aksen teal. Geometri
dihitung **sebelum** `st_folium()` dipanggil, sehingga garis muncul pada render
yang sama — bukan satu rerun kemudian. Bila OSRM gagal, garis menjadi lurus
antara pin dan kampus dan caption menandai sumbernya sebagai estimasi.

### Batasan yang perlu diingat

1. Selector DOM Streamlit bisa berubah antar versi. Semua override terkumpul
   di `ui/theme.py` agar mudah diperbaiki di satu tempat.
2. `st.dataframe` (Glide Grid) mengikuti tema lewat `base="dark"`; hindari
   memaksa warna cell satu per satu.
3. Komponen `st_folium` dirender di dalam iframe; styling iframe dibatasi
   radius + border saja, isi peta diatur oleh CSS yang disuntikkan ke Leaflet.
4. Jangan menambah shadow/gradien kartu: itu langsung merusak karakter
   "monitoring console".

---

## 9. Struktur berkas

```
Web Streamlit/
├── app.py                  # halaman + logika bisnis
├── ui/
│   ├── __init__.py
│   ├── theme.py            # token + seluruh CSS
│   ├── components.py       # KPI, panel, badge, legend, callout, dll.
│   └── charts.py           # tema Altair + jenis grafik
├── .streamlit/config.toml  # tema dark
└── docs/
    ├── DOKUMENTASI_TEKNOLOGI.md
    └── DESIGN_SYSTEM.md    # dokumen ini
```

### Menambah komponen baru

1. Tambahkan class CSS di `ui/theme.py` memakai token yang sudah ada.
2. Tambahkan fungsi render di `ui/components.py` yang mengembalikan markup.
3. Bila butuh grafik baru, tambahkan helper di `ui/charts.py` dan selalu
   lewat `_theme()`.
4. Jangan menaruh CSS baru langsung di `app.py`.

---

## 10. Checklist sebelum rilis

- [ ] Tidak ada elemen berlatar terang (tabel, input, expander, peta).
- [ ] Semua grafik tanpa gridline dan tanpa y-axis.
- [ ] Legenda grafik dirender manual (`C.legend`).
- [ ] Warna hanya dari token; tidak ada hex baru di `app.py`.
- [ ] Status risiko punya teks + ikon, bukan warna saja.
- [ ] Angka metrik memakai mono dan tidak bergoyang saat bernilai dinamis.
- [ ] Layout tidak melompat saat rerun.
- [ ] `streamlit run app.py` berjalan tanpa dependensi tambahan.
