# Penyimpanan Data & Formulir Responden

Dokumen ini menjelaskan lapisan penyimpanan (`db.py`) dan halaman formulir
pengganti Google Form (`?form=1`).

## 1. Dua backend, satu API

| Kondisi | Backend | Lokasi data |
|---|---|---|
| `[turso]` ada di `.streamlit/secrets.toml` / Secrets Cloud | Turso (libSQL over HTTP) | cloud, persisten |
| Tidak ada blok `[turso]` | SQLite (`sqlite3` stdlib) | `data/ews.sqlite3` |

Pemilihan otomatis lewat `db.backend()`. Semua pemanggilan memakai API yang
sama: `execute`, `read_rows`, `read_df`, `init`, `ensure_session`,
`log_event`, `log_run`, `save_response`.

Turso dipakai karena Streamlit Community Cloud memakai filesystem ephemeral:
file SQLite hilang setiap redeploy. Turso diakses dengan `requests` ke
`/v2/pipeline` sehingga tidak perlu SDK tambahan.

## 2. Skema

| Tabel | Isi |
|---|---|
| `sessions` | satu baris per kunjungan: `id` (UUID acak, bukan IP), waktu, peran, user-agent |
| `events` | log append-only: `ts`, `kind`, `step`, `payload` JSON |
| `runs` | jejak prediksi portal: input akademik/spasial/VARK, kelas, probabilitas |
| `responses` | data responden formulir: identitas, akademik, spasial, 16 jawaban VARK, skor, durasi |

Kunci penting:

- `responses.nim` **UNIQUE** → kirim ulang memperbarui baris (`updated_at`),
  bukan menambah baris ganda.
- `responses.kode_responden` (`RSP-xxxxxxxx`) tidak berubah saat update, dipakai
  untuk ekspor anonim di bab analisis.
- `responses.instrument_version` mencatat versi instrumen VARK. Ubah nilainya
  bila teks butir diubah agar data lama tidak tercampur.
- Waktu disimpan dalam WIB (UTC+7), ISO-8601.

## 3. Event yang dicatat

`app_open`, `role_switch`, `form_submit`, dan `smoke` (uji). Log ditulis per
aksi eksplisit, **bukan** per rerun Streamlit, agar tidak membanjiri DB.
Jawaban VARK tidak dikirim per butir — dikumpulkan lalu disimpan sekali saat
submit.

## 4. Alur formulir `?form=1`

Router memeriksa `st.query_params`. Bila `form=1`, sidebar dan topbar tidak
dirender sama sekali (`FORM_MODE`) sehingga halaman bersih tanpa CSS hack.

Langkah: persetujuan → identitas & akademik → aktivitas → lokasi (pin peta) →
VARK 6 indikator (satu soal per layar) → tinjau & kirim. Responden adalah **alumni**, jadi
angkatan dibatasi 2017–2021 dan yang diisi adalah semester, IPK, serta SKS
**saat lulus** (`instrument_version` = `vark-6/2026-3` untuk data mulai versi
ini).

Catatan implementasi: Streamlit menghapus state widget yang tidak dirender
pada langkah berikutnya. Karena itu setiap langkah menyalin nilai ke kunci
non-widget (`rf_data`, `rf_answers`) sebelum pindah halaman. Jangan membaca
`st.session_state["rf_nama"]` langsung dari langkah 5.

## 5. Mengaktifkan Turso

```bash
turso auth signup
turso db create ews-kelulusan --region aws-ap-southeast-1
turso db show ews-kelulusan --http-url
turso db tokens create ews-kelulusan
```

Lalu isi `.streamlit/secrets.toml` (lihat `secrets.toml.example`):

```toml
[turso]
url = "https://ews-kelulusan-<org>.aws-ap-southeast-1.turso.io"
token = "..."

[admin]
pin = "pin-peneliti"
```

URL dari dashboard berbentuk `libsql://...`; `db.py` otomatis mengubahnya
menjadi `https://...` untuk endpoint `/v2/pipeline`. Token harus token **database
itu sendiri** (tombol *Create Token* di tab Tokens), bukan token platform
`api.turso.tech` — token platform akan ditolak HTTP 401.

Skema dibuat otomatis saat aplikasi start (`db.init()` → `CREATE TABLE IF NOT
EXISTS`). Tidak ada migrasi/alembic.

## 6. Deploy ke Streamlit Community Cloud

1. Repo GitHub berisi `app.py`, `db.py`, `ui/`, `data/Lulusan 2021 - 2025.xls`.
2. Buat app di share.streamlit.io, main file `app.py`, Python 3.11.
3. Advanced settings → Secrets: paste isi `secrets.toml`.
4. Tautan responden: `https://<app>.streamlit.app/?form=1`.

`requirements.txt` sudah memuat `requests` (Turso) dan `openpyxl` (ekspor
xlsx). `.gitignore` menjaga `secrets.toml` dan `data/ews.sqlite3` tidak ikut
commit.

## 7. Tab "Data Responden"

Ada di Dashboard DPA, dibuka dengan PIN (`[admin] pin`). Isi: jumlah responden,
sebaran modalitas dominan, tabel anonim, ekspor xlsx **anonim** dan **lengkap**
(nama + NIM), serta 100 event terakhir.

Bila PIN belum diatur, tab menampilkan peringatan dan tidak membuka data
(default-deny).

## 8. Privasi & batasan

- Nama/NIM hanya untuk mencegah pengisian ganda; ekspor default anonim.
- Tidak menyimpan IP atau fingerprint perangkat.
- `payload` event tidak memuat nama/NIM.
- Refresh browser di tengah pengisian menghapus progres (belum ada draft).
- SQLite lokal hanya untuk pengembangan; untuk pengambilan data nyata gunakan
  Turso atau VPS dengan disk persisten.
- Backup: Turso → `turso db dump ews-kelulusan > backup.sql`; SQLite → salin
  `data/ews.sqlite3` saat aplikasi berhenti.

## 9. Cek cepat

```bash
python tools/check_db.py          # logika SQLite, tanpa jaringan
python tools/check_turso.py       # kontrak HTTP Turso (server tiruan)
python tools/check_turso_live.py  # koneksi Turso nyata: skema, float/int, upsert
```

`check_db.py` menguji encoding parameter/decoding sel, pembuatan skema, upsert
NIM, dan log event pada SQLite sementara (memaksa backend SQLite walau `[turso]`
ada, jadi database penelitian tidak tersentuh).
