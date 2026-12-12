# Dokumentasi Teknologi — EWS Kelulusan Fasilkom UNEJ

Prototipe **Early Warning System (EWS) prediksi ketepatan kelulusan** berbasis
**gaya belajar VARK** dan **beban spasial komuter**, dengan pendekatan
**Two-Layer Soft-Voting Ensemble (SVM + Random Forest)** dan penanganan
*class imbalance* memakai **SMOTE**.

| Metadata | Nilai |
|---|---|
| Jenis artefak | Aplikasi web prototipe penelitian skripsi |
| Berkas utama | `app.py` (± 1.500 baris) + paket `ui/` |
| Framework web | Streamlit 1.58.0 |
| Bahasa | Python 3.11.7 |
| Platform uji | Windows, PowerShell 5.1 |
| Status model | **Mock / simulasi** (belum memuat model `.pkl` hasil training) |
| Design system | *Dense monitoring console* — lihat `docs/DESIGN_SYSTEM.md` |
| Tanggal dokumen | 26 Oktober 2026 |

---

## 1. Arsitektur Singkat

```
                 ┌─────────────────────────────────────────────┐
                 │              app.py (Streamlit)             │
                 │                                             │
   Browser  ───► │  Topbar + Role Selector ─┬ Dashboard DPA    │
                 │                          └ Portal Mahasiswa │
                 │                                             │
                 │  Lapisan presentasi (ui/):                  │
                 │   • theme.py       token + CSS global       │
                 │   • components.py  KPI/panel/badge/legend   │
                 │   • charts.py      tema Altair + grafik     │
                 │                                             │
                 │  Logika:                                    │
                 │   • Spasial  (OSRM / Haversine fallback)    │
                 │   • VARK    (6 indikator, Fleming threshold)│
                 │   • Model    (Soft-Voting SVM + RF, mock)   │
                 │   • Data     (mock 250 mahasiswa, seeded)   │
                 └───────────────┬─────────────────────────────┘
                                 │ HTTPS
              ┌──────────────────┼───────────────────────┐
              ▼                  ▼                       ▼
        OSRM Routing      OSM Map Tiles          Google Fonts
      (jarak & durasi)   (folium, CSS gelap)     (tipografi)
```

Tidak ada basis data maupun backend terpisah: seluruh data kohort dibangkitkan
di dalam proses Python, dan antarmuka dirender ulang oleh Streamlit setiap kali
pengguna berinteraksi. Lapisan presentasi dipisahkan ke paket `ui/` agar
`app.py` tetap fokus pada alur halaman dan logika penelitian.

---

## 2. Bahasa & Runtime

| Item | Versi / Keterangan |
|---|---|
| Bahasa | Python **3.11.7** |
| Framework web | Streamlit **1.58.0** (`layout="wide"`, sidebar diperluas) |
| Jaringan (HTTP) | `urllib.request` untuk routing OSRM; `requests` ke Turso (penyimpanan). Tanpa SDK tambahan |

---

## 3. Lapisan Antarmuka (UI / Front-end)

- **Streamlit** sebagai kerangka antarmuka; navigasi role memakai `st.radio` di
  sidebar (2 peran: **Dashboard DPA** dan **Portal Simulasi Mahasiswa**).
- **Topbar ringkas** menggantikan hero besar: mark, judul, dan chip status
  (model, fitur, akurasi, sumber data) dalam satu baris.
- **CSS kustom** disuntikkan lewat `st.markdown(..., unsafe_allow_html=True)`
  dari `ui/theme.py`, sehingga terbentuk *design system* sendiri: token warna,
  tipografi, kartu KPI, panel, badge risiko, tab pil, tombol, dan *empty state*.
- **Tipografi**: `Plus Jakarta Sans` (teks UI) dan `JetBrains Mono` (angka
  metrik, `tabular-nums`) dimuat dari **Google Fonts** via `@import`.
  Latar diberi tekstur *noise* SVG inline dan glow radial halus.
- **Grafik**: seluruh grafik memakai **Altair 6.2.1 / Vega-Lite** melalui
  `ui/charts.py` (tema transparan, tanpa gridline/y-axis, area fade, tooltip).
  `st.bar_chart` tidak lagi dipakai.
- **Kartu panel**: `st.container(border=True, key="ews-card-...")` lewat helper
  `card()`; class `st-key-ews-card-*` yang dihasilkan Streamlit menjadi sasaran
  CSS (Streamlit 1.58 tidak lagi memakai testid `stVerticalBlockBorderWrapper`).
- **Peta**: `folium` dengan tile OpenStreetMap yang diinversi melalui CSS pada
  tile-pane sehingga tampil gelap tanpa memerlukan API key basemap.
- **Navigasi peran**: sidebar selalu terbuka (`initial_sidebar_state="expanded"`)
  agar pemilih *Dashboard DPA / Akademik* dan *Portal Mahasiswa* langsung
  terlihat. Streamlit menyimpan status buka/tutup di `localStorage`
  (`stSidebarCollapsed-`), sehingga tombol buka sidebar (`stExpandSidebarButton`)
  sengaja tidak ikut disembunyikan; yang disembunyikan hanya aksi toolbar lain
  (menu, Deploy, indikator status). Saat sidebar ditutup, konten memakai lebar
  penuh karena slot 262px di kiri ikut dihapus.
- **Portal Mahasiswa**: baris atas dua kolom (data akademik + aktivitas |
  peta + metrik spasial), lalu kuesioner VARK 6 indikator dengan pola **satu soal
  per layar** (kicker `PERTANYAAN nn`, radio tunggal, progress, tombol
  Sebelumnya/Lanjut). Formulir responden `?form=1` memakai pola kuis yang sama.
  Desain ini memangkas tinggi section dan tidak butuh grid responsif.
- **Penyimpanan**: `db.py` memakai Turso (libSQL via HTTP) bila `[turso]`
  tersedia di secrets, selain itu SQLite lokal `data/ews.sqlite3`. Empat tabel:
  `sessions`, `events`, `runs`, `responses`. Detail ada di
  [DATABASE.md](DATABASE.md).
- **Formulir responden**: halaman terpisah lewat `?form=1` (query param).
  Router melewati sidebar/topbar sehingga tampil bersih; alurnya 6 langkah
  (persetujuan, identitas, aktivitas, lokasi, VARK, kirim). Kirim ulang dengan
  NIM sama memperbarui baris, bukan menggandakan.
- **Tab Data Responden**: ada di Dashboard DPA, dibuka dengan PIN peneliti
  (`[admin] pin`), menampilkan tabel serta ekspor xlsx anonim/lengkap.

### API / widget Streamlit yang dipakai

`set_page_config`, `sidebar`, `radio`, `multiselect`, `slider`, `selectbox`,
`text_input`, `checkbox`, `toggle`, `columns`, `container(border=True)`, `tabs`,
`metric`, `dataframe`
(+ `column_config` `NumberColumn`/`ProgressColumn`/`TextColumn`),
`altair_chart`, `progress`, `expander`, `download_button`, `button`,
`warning`/`info`/`success`/`error`, `spinner`, `caption`, `divider`, `rerun`,
`session_state`, `cache_data`, `cache_resource`, `query_params`, `secrets`.

### Palet warna (design system)

| Token | Nilai | Pemakaian |
|---|---|---|
| `--accent` | `#2DD4BF` | aksen utama (teal), tombol primary |
| `--bg` | `#08090B` | kanvas aplikasi |
| `--surface` | `#0F1115` | kartu, tile, panel |
| `--surface-2` | `#15181E` | input, tombol sekunder |
| `--text` | `#E8EBF0` | teks utama |
| `--line` | `#1E232A` | garis/border hairline |
| `--s1` … `--s4` | `#5EEAD4` `#F472B6` `#A78BFA` `#FBBF24` | seri grafik |
| aman (safe) | `#34D399` | label risiko rendah |
| peringatan (warning) | `#FBBF24` | label pita peringatan |
| bahaya (risk) | `#FB7185` | label risiko tinggi |

---

## 4. Pengolahan Data

| Library | Versi | Fungsi |
|---|---|---|
| **pandas** | 2.2.3 | DataFrame, filter/agregasi, `Styler.format`, ekspor CSV |
| **numpy** | 2.2.6 | Pembangkitan data mock (RNG ber-*seed*), operasi vektor & skor |

- **Tanpa basis data.** Data kohort dibangkitkan in-memory oleh
  `generate_mock_students(n=250, seed=42)` dan disimpan di cache
  `@st.cache_data`.
- **State interaktif** disimpan di `st.session_state`: `pin` (titik lokasi
  pengguna), `route_geom` (geometri rute), `result` (hasil inferensi terakhir).

---

## 5. Modul Geospasial (Spasial Komuter)

| Teknologi | Versi | Fungsi |
|---|---|---|
| **folium** | 0.20.0 | Membangun peta Leaflet (marker kampus/rumah, `CircleMarker`, `PolyLine` rute, `LayerControl`) |
| **streamlit-folium** | 0.27.4 | Menyematkan peta ke Streamlit dan menangkap klik pengguna (`last_clicked`) |
| **OSRM API** | publik | `https://router.project-osrm.org/route/v1/driving/...` → jarak rute jalan (km), durasi (menit), geometri GeoJSON |
| **OpenStreetMap** | — | Tile peta (`tiles="OpenStreetMap"`) dan basis data jalan |
| **Nominatim (OSM)** | waktu pengembangan | Geocoding koordinat kampus Fasilkom UNEJ — tidak dipanggil saat runtime |

**Algoritma internal:**

- `haversine_km` — jarak lurus (fallback bila OSRM tak tersedia).
- `ROAD_FACTOR = 1.35` dan `AVG_SPEED_KMH = 24` — estimasi jalan/durasi cadangan.
- `mobility_load_index` (MLI) = `0.4 × jarak_normal + 0.6 × durasi_normal`.
- Koordinat kampus: `(-8.1659173, 113.7168701)`.

---

## 6. Machine Learning

**Arsitektur (sesuai proposal):** *Two-Layer Soft-Voting Ensemble* —
**SVM (kernel RBF)** + **Random Forest**, dengan **SMOTE** menangani
ketidakseimbangan kelas.

| Library | Versi | Status |
|---|---|---|
| **scikit-learn** | 1.7.2 | terpasang — untuk model asli (SVC, RandomForestClassifier, VotingClassifier, scaler/encoder) |
| **imbalanced-learn** | 0.14.2 | terpasang — untuk SMOTE |
| **joblib** | 1.5.1 | terpasang — untuk memuat model `.pkl` |

> **Catatan status:** inferensi saat ini masih **MOCK** — disimulasikan murni
> dengan Python/NumPy (`_svm_branch`, `_rf_branch`, `predict_with_detail`)
> sehingga aplikasi dapat berjalan tanpa berkas model. Bobot soft-voting:
> `svm = 0.5`, `rf = 0.5`. Titik penggantian ke model asli sudah ditandai
> komentar `# PRODUKSI` pada fungsi `predict_with_detail()`.

**Ambang keputusan risiko (`classify_risk`):**

| Kategori | Syarat |
|---|---|
| High Risk | probabilitas ≥ 0.50 (batas keputusan soft-voting) |
| Warning | 0.25 ≤ probabilitas < 0.50 (pita peringatan dini) |
| Safe | probabilitas < 0.25 |

**Modul VARK:** 6 indikator (24 pernyataan, 4 per indikator — masing-masing
bertag Visual / Auditori / Reading-Writing / Kinestetik). Responden memilih satu
pernyataan per indikator. `VARK_QUESTIONS` menyimpan teks pernyataan; posisi
opsi digilir untuk menghindari *response bias*. `score_vark` dan
`classify_vark_profile` (aturan *Fleming's stepping threshold*, `delta = 1`)
menghasilkan profil **Unimodal / Bimodal / Trimodal / Multimodal**.

---

## 7. Layanan Eksternal (butuh koneksi internet)

1. **OSRM** — perhitungan jarak & durasi rute jalan.
2. **OpenStreetMap tiles** — tampilan peta.
3. **Google Fonts** — tipografi.

Perilaku saat offline: perhitungan rute otomatis *fallback* ke estimasi
Haversine (`ROAD_FACTOR`), font jatuh ke `Segoe UI`, dan bila `folium` tidak
terpasang akan muncul peringatan (dijaga oleh flag `HAS_FOLIUM`).

---

## 8. Konfigurasi & Aset

| Berkas | Isi |
|---|---|
| `.streamlit/config.toml` | Tema gelap: `base "dark"`, `primaryColor "#2DD4BF"`, `backgroundColor "#08090B"`, `secondaryBackgroundColor "#0F1115"`, `textColor "#E8EBF0"`, `chartCategoricalColors`, `gatherUsageStats = false` |
| `requirements.txt` | Dependensi inti: `streamlit`, `pandas`, `numpy`, `folium`, `streamlit-folium`; dependensi model asli dikomentari (`scikit-learn`, `imbalanced-learn`, `joblib`) |

> Konfigurasi tema dibaca **saat startup**, sehingga perubahan
> `config.toml` baru berlaku setelah aplikasi di-*restart* (dan browser
> di-*hard refresh* dengan `Ctrl+F5`).

---

## 9. Struktur Berkas

```
Web Streamlit/
├── app.py                          # router + halaman + logika penelitian
├── ui/
│   ├── __init__.py
│   ├── theme.py                    # token warna + seluruh CSS global
│   ├── components.py               # KPI tile, panel, badge, legend, callout
│   └── charts.py                   # tema Altair + jenis grafik
├── requirements.txt                # daftar dependensi
├── .streamlit/
│   └── config.toml                 # tema dark & opsi runtime
└── docs/
    ├── DOKUMENTASI_TEKNOLOGI.md    # dokumen ini
    └── DESIGN_SYSTEM.md            # spesifikasi token/komponen/grafik
```

---

## 10. Cara Menjalankan

```powershell
# 1) (sekali saja) pasang dependensi
pip install -r requirements.txt

# 2) jalankan aplikasi
streamlit run app.py
```

Aplikasi terbuka otomatis di peramban (biasanya `http://localhost:8501`).
Untuk memastikan tema terpasang, lakukan *hard refresh* (`Ctrl+F5`).

---

## 11. Daftar Versi Terpasang (ringkas)

| Paket | Versi | Peran |
|---|---|---|
| streamlit | 1.58.0 | framework UI |
| pandas | 2.2.3 | pengolahan data |
| numpy | 2.2.6 | komputasi numerik & data mock |
| folium | 0.20.0 | peta |
| streamlit-folium | 0.27.4 | jembatan peta ↔ Streamlit |
| altair | 6.2.1 | mesin grafik (dipakai langsung via `ui/charts.py`) |
| scikit-learn | 1.7.2 | model asli (opsional) |
| imbalanced-learn | 0.14.2 | SMOTE (opsional) |
| joblib | 1.5.1 | muat model `.pkl` (opsional) |

---

## 12. Ringkasan Satu Baris

Python 3.11 + Streamlit 1.58 (tema gelap *monitoring console* di `ui/theme.py`) ·
pandas/numpy (data) · folium + OSRM + OSM (spasial, tile diinversi via CSS) ·
Altair/Vega-Lite (grafik bertema di `ui/charts.py`) ·
scikit-learn + imbalanced-learn + joblib (rencana model Soft-Voting SVM+RF,
kini masih mock) · Google Fonts + tema `config.toml`.