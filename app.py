# -*- coding: utf-8 -*-
"""
=====================================================================
 EWS Kelulusan Fasilkom UNEJ
 Prediksi Ketepatan Kelulusan Mahasiswa Berbasis Gaya Belajar (VARK)
 dan Faktor Spasial Menggunakan Two-Layer Soft-Voting Ensemble
=====================================================================
 Prototipe web Early Warning System (Streamlit) untuk penelitian skripsi.

 Peta jalan implementasi (selaras metodologi KDD pada proposal):
   1. Data Cleansing / Integration / Transformation / Reduction
   2. Penanganan class imbalance dengan SMOTE (khusus train set)
   3. Analisis Spasial Komuter  -> jarak rute (km) & durasi tempuh (menit)
      Pin point lokasi ala Google Maps + distance matrix (OSRM/network)
   4. Profil kognitif VARK 6 indikator + Fleming's stepping threshold rule
   5. Two-Layer Soft-Voting Ensemble (SVM + Random Forest)
   6. Dashboard EWS interaktif (2 role: DPA & simulasi mandiri mahasiswa)

 Dua role pada sidebar:
   - 1. Dashboard DPA / Akademik    : monitoring kohort + peta + intervensi
   - 2. Portal Simulasi Mahasiswa   : pin point lokasi + kuesioner VARK +
                                      prediksi risiko mandiri

 Jalankan:  streamlit run app.py
 Dependensi pihak ketiga (lihat requirements.txt):
   streamlit, pandas, numpy, folium, streamlit-folium
 (opsional untuk model asli: scikit-learn, imbalanced-learn, joblib)
=====================================================================
"""

import hmac
import html
import json
import math
import re
import time
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

import db
from ui import charts
from ui import components as C
from ui.theme import ACCENT, DIM, MUTED, RISK_COLORS, SERIES, inject as inject_theme

# --- Peta interaktif (pin point ala Google Maps) -------------------
# Jika folium belum terpasang, aplikasi tetap berjalan tanpa crash
# dan pengguna dapat mengisi jarak/durasi secara manual.
try:
    import folium
    from streamlit_folium import st_folium

    HAS_FOLIUM = True
except Exception:  # pragma: no cover - dependensi opsional
    HAS_FOLIUM = False


# =========================
# 1. PAGE CONFIGURATION 
# =========================
st.set_page_config(
    page_title="EWS Kelulusan Fasilkom UNEJ",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------
# Tema global (dark monitoring console) - lihat ui/theme.py
# ---------------------------------------------------------------
theme_mode = "light" if st.session_state.get("theme_mode", False) else "dark"
inject_theme(theme_mode)

# ---------------------------------------------------------------
# Penyimpanan: Turso bila [turso] ada di secrets, selain itu SQLite lokal
# (data/ews.sqlite3). Kegagalan DB tidak boleh mematikan halaman.
# ---------------------------------------------------------------
db.init()
db.ensure_session()


# =========================================================
# 2. KONSTANTA PENELITIAN
# =========================================================
# Koordinat gedung Fakultas Ilmu Komputer UNEJ (Jl. Kalimantan No. 37,
# Kampus Tegalboto, Sumbersari, Jember) — hasil geocoding OpenStreetMap.
# Ganti nilai ini bila titik pusat ukur yang dipakai berbeda.
CAMPUS_NAME = "Fakultas Ilmu Komputer UNEJ"
CAMPUS_COORDS = (-8.1659173, 113.7168701)  # (lat, lon)

PRODI_LIST = ["Teknologi Informasi", "Informatika", "Sistem Informasi"]

_ALUMNI_LOCAL = Path(__file__).resolve().parent / "data" / "Lulusan 2021 - 2025.xls"
_ALUMNI_SIBLING = Path(__file__).resolve().parent.parent / "DATA" / "Lulusan 2021 - 2025.xls"
# Salinan di dalam folder repo diprioritaskan agar deployment cloud tetap
# menemukan file (folder DATA di luar repo tidak ikut ter-deploy).
ALUMNI_DATA_PATH = _ALUMNI_LOCAL if _ALUMNI_LOCAL.exists() else _ALUMNI_SIBLING
ALUMNI_DATA_AVAILABLE = ALUMNI_DATA_PATH.exists()

# --- VARK (Fleming) : 4 modalitas sensorik ---
VARK_MODALITIES = ["Visual", "Aural", "Read/Write", "Kinesthetic"]
VARK_COLORS = dict(zip(VARK_MODALITIES, SERIES))

VARK_META = {
    "Visual":      {"icon": "👁️", "desc": "Diagram, grafik, peta konsep, warna."},
    "Aural":       {"icon": "👂", "desc": "Penjelasan lisan, diskusi, rekaman audio."},
    "Read/Write":  {"icon": "📖", "desc": "Catatan tertulis, ringkasan, bacaan teks."},
    "Kinesthetic": {"icon": "🖐️", "desc": "Praktik langsung, lab, eksperimen, proyek."},
}

# --- Kuesioner VARK 6 indikator ---
# Satu butir = satu indikator dengan 4 pernyataan (satu per modalitas).
# Responden memilih satu pernyataan yang paling menggambarkan dirinya, jadi
# struktur skoring tetap sama: 1 jawaban = 1 modalitas.
# `order` menggilir posisi pernyataan agar tidak terjadi response bias posisi.
VARK_QUESTIONS = [
    {"q": "Kemampuan memproses informasi — pernyataan mana yang paling menggambarkan diri Anda?",
     "order": ["Visual", "Aural", "Read/Write", "Kinesthetic"],
     "opts": {
         "Visual": "Saya cepat memahami informasi jika disajikan secara visual.",
         "Aural": "Saya mudah memahami penjelasan yang disampaikan secara lisan.",
         "Read/Write": "Saya lebih suka belajar dari bacaan teks/tulisan.",
         "Kinesthetic": "Saya belajar lebih baik saat melibatkan gerakan tubuh."}},
    {"q": "Kemampuan mengingat — pernyataan mana yang paling menggambarkan diri Anda?",
     "order": ["Aural", "Read/Write", "Kinesthetic", "Visual"],
     "opts": {
         "Visual": "Gambar atau demonstrasi membantu saya mengingat materi.",
         "Aural": "Saya aktif terlibat dalam diskusi kelas.",
         "Read/Write": "Saya senang membaca buku dan artikel untuk belajar.",
         "Kinesthetic": "Saya memahami materi lebih cepat jika langsung dipraktekkan."}},
    {"q": "Media pembelajaran — pernyataan mana yang paling menggambarkan diri Anda?",
     "order": ["Read/Write", "Kinesthetic", "Visual", "Aural"],
     "opts": {
         "Visual": "Saya paling mudah belajar melalui video.",
         "Aural": "Presentasi dari dosen membantu saya belajar dengan cepat.",
         "Read/Write": "Saya mudah memahami bacaan dalam berbagai topik.",
         "Kinesthetic": "Saya senang belajar melalui eksperimen atau simulasi."}},
    {"q": "Kemampuan dalam pembelajaran — pernyataan mana yang paling menggambarkan diri Anda?",
     "order": ["Kinesthetic", "Visual", "Aural", "Read/Write"],
     "opts": {
         "Visual": "Saya bisa membayangkan bentuk dan ruang dengan jelas.",
         "Aural": "Cerita membantu saya mengingat isi pelajaran.",
         "Read/Write": "Saya rajin mencatat saat belajar.",
         "Kinesthetic": "Saya mudah mengikuti tugas yang butuh koordinasi tangan dan mata."}},
    {"q": "Daya ingat dan fokus selama pembelajaran — pernyataan mana yang paling menggambarkan diri Anda?",
     "order": ["Visual", "Aural", "Read/Write", "Kinesthetic"],
     "opts": {
         "Visual": "Saya ingat detail dari gambar yang pernah saya lihat.",
         "Aural": "Saya percaya diri saat berbicara di depan umum.",
         "Read/Write": "Saya bisa menyusun informasi dengan rapi dalam tulisan.",
         "Kinesthetic": "Saya cepat bosan jika harus duduk lama saat belajar."}},
    {"q": "Hambatan dan kesukaan — pernyataan mana yang paling menggambarkan diri Anda?",
     "order": ["Aural", "Read/Write", "Kinesthetic", "Visual"],
     "opts": {
         "Visual": "Saya bisa membaca dan memahami grafik dengan baik.",
         "Aural": "Kebisingan mengganggu konsentrasi saya saat belajar.",
         "Read/Write": "Saya senang mengikuti ceramah/presentasi yang alurnya terstruktur.",
         "Kinesthetic": "Saya merasa kesulitan memahami materi dari ceramah/presentasi yang panjang."}},
]

# --- Intensitas aktivitas luar kampus (organisasi / kerja sampingan) ---
AKTIVITAS_LEVELS = {
    "Tidak ada": 0,
    "Ringan (< 10 jam/minggu)": 1,
    "Sedang (10-20 jam/minggu)": 2,
    "Berat (> 20 jam/minggu)": 3,
}

# --- Konfigurasi perkiraan rute bila API jaringan tidak tersedia ---
ROAD_FACTOR = 1.35       # faktor pengali jarak lurus -> jarak rute jalan
AVG_SPEED_KMH = 24.0     # rata-rata kecepatan tempuh urban Jember (km/jam)
ROUTE_SERVICE_TIMEOUT = 6  # detik

# --- Status risiko ---
RISK_ORDER = ["Safe", "Warning", "High Risk"]


# =========================================================
# 3. MODUL SPASIAL (Analisis Spasial Komuter)
# =========================================================
def haversine_km(origin, destination) -> float:
    """
    Jarak lingkar besar (great-circle) dalam km.
    Dipakai sebagai fallback bila layanan routing jaringan tidak tersedia.
    """
    lat1, lon1 = origin
    lat2, lon2 = destination
    radius = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def fetch_route(origin, destination):
    """
    Ambil jarak rute jalan nyata (km), durasi tempuh (menit), dan geometri
    rute dari layanan OSRM (setara 'distance matrix' pada proposal).

    Mengembalikan dict atau None bila gagal (offline / rate limit).
    ---------------------------------------------------------------
    PRODUKSI: untuk analisis massal 1 lokasi -> banyak titik, gunakan
    OSRM /table (distance matrix) atau GraphHopper/Google Distance Matrix
    agar lebih efisien daripada N request /route.
    ---------------------------------------------------------------
    """
    try:
        coords = f"{origin[1]},{origin[0]};{destination[1]},{destination[0]}"
        url = (
            f"https://router.project-osrm.org/route/v1/driving/{coords}"
            "?overview=full&geometries=geojson"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "ews-fasilkom-unej/1.0"})
        with urllib.request.urlopen(req, timeout=ROUTE_SERVICE_TIMEOUT) as resp:
            data = json.load(resp)
        if not data.get("routes"):
            return None
        route = data["routes"][0]
        geom = route.get("geometry", {}).get("coordinates", [])  # [lon, lat]
        return {
            "jarak_km": route["distance"] / 1000.0,
            "durasi_menit": route["duration"] / 60.0,
            "geom_latlon": [(c[1], c[0]) for c in geom],
            "sumber": "Rute jaringan jalan (OSRM)",
        }
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def compute_spatial_metrics(lat: float, lon: float) -> dict:
    """
    Hitung metrik spasial komuter dari titik tempat tinggal -> kampus.

    Output (selaras variabel penelitian "jarak rute riil" & "durasi"):
      jarak_km, durasi_menit, mobility_load_index, sumber, geom_latlon
    """
    origin = (lat, lon)
    route = fetch_route(origin, CAMPUS_COORDS)

    if route is None:
        straight = haversine_km(origin, CAMPUS_COORDS)
        jarak_km = straight * ROAD_FACTOR
        durasi_menit = (jarak_km / AVG_SPEED_KMH) * 60.0
        return {
            "jarak_km": round(jarak_km, 2),
            "durasi_menit": round(durasi_menit, 1),
            "geom_latlon": [origin, CAMPUS_COORDS],
            "sumber": "Estimasi (jarak lurus x faktor jalan)",
            "mobility_load_index": round(mobility_load_index(jarak_km, durasi_menit), 3),
        }

    return {
        "jarak_km": round(route["jarak_km"], 2),
        "durasi_menit": round(route["durasi_menit"], 1),
        "geom_latlon": route["geom_latlon"] or [origin, CAMPUS_COORDS],
        "sumber": route["sumber"],
        "mobility_load_index": round(
            mobility_load_index(route["jarak_km"], route["durasi_menit"]), 3
        ),
    }


def mobility_load_index(jarak_km: float, durasi_menit: float) -> float:
    """
    Indeks beban mobilitas harian (0-1) hasil normalisasi min-max
    jarak (rute riil km) dan durasi tempuh (menit) komuter harian.
    Bobot 0.4 jarak + 0.6 durasi menit (durasi lebih mencerminkan
    commuting fatigue sesuai Guan et al., 2025).
    """
    j = min(max(jarak_km, 0), 40) / 40.0
    d = min(max(durasi_menit, 0), 120) / 120.0
    return 0.4 * j + 0.6 * d


def mock_distance_matrix(jarak_lurus_km: float) -> dict:
    """
    Distance matrix versi ringan untuk 250 data mock (tanpa hit API):
    jarak rute ≈ jarak lurus x ROAD_FACTOR, durasi dari kecepatan rata-rata
    dengan buffer kemacetan acak.
    """
    rng = np.random.default_rng(abs(int(jarak_lurus_km * 100)))
    jarak_km = jarak_lurus_km * ROAD_FACTOR
    durasi = (jarak_km / AVG_SPEED_KMH) * 60.0 * float(rng.uniform(0.9, 1.5))
    return {"jarak_km": jarak_km, "durasi_menit": durasi}


# =========================================================
# 4. MODUL KOGNITIF VARK (6 indikator + Fleming's stepping threshold)
# =========================================================
def score_vark(answers: dict) -> dict:
    """
    Skoring kuesioner VARK.
    `answers`: {indeks_butir: nama_modalitas} -> {modalitas: jumlah} (max 4/soal).
    """
    scores = {m: 0 for m in VARK_MODALITIES}
    for modality in answers.values():
        if modality in scores:
            scores[modality] += 1
    return scores


def classify_vark_profile(scores: dict, delta: int = 1):
    """
    Fleming's stepping threshold rule (versi operasional).

    Aturan: modalitas yang skornya berada dalam selisih `delta` poin dari
    skor tertinggi dimasukkan ke dalam profil. Jumlah modalitas terpilih
    menentukan tipe profil kognitif:
        1 -> Unimodal | 2 -> Bimodal | 3 -> Trimodal | 4 -> Multimodal.

    Mengembalikan (tipe_profil, daftar_modalitas_dominan, skor_dict).
    ---------------------------------------------------------------
    CATATAN: untuk reproduksi persis prosedur stepping threshold Fleming
    (dengan threshold absolut & penelusuran bertingkat), ganti bagian
    pemilihan `dominant` di bawah sesuai rule book VARK.
    ---------------------------------------------------------------
    """
    if scores is None:
        return "Unimodal", [], {m: 0 for m in VARK_MODALITIES}

    top = max(scores.values())
    if top <= 0:  # tidak ada jawaban valid
        return "Multimodal", list(VARK_MODALITIES), scores

    floor = max(1, top - delta)
    dominant = sorted(
        [m for m, s in scores.items() if s >= floor],
        key=lambda m: (-scores[m], VARK_MODALITIES.index(m)),
    )
    n = len(dominant)
    label = {1: "Unimodal", 2: "Bimodal", 3: "Trimodal", 4: "Multimodal"}[n]
    return label, dominant, scores


def vark_profile_string(profile_type: str, dominant: list) -> str:
    """Format ringkas profil, mis. 'Bimodal (V+A)' atau 'Unimodal (K)'."""
    initial = {"Visual": "V", "Aural": "A", "Read/Write": "R", "Kinesthetic": "K"}
    tag = "+".join(initial[m] for m in dominant) if dominant else "-"
    return f"{profile_type} ({tag})"


# =========================================================
# 5. MODUL PREDIKSI (Two-Layer Soft-Voting Ensemble: SVM + RF)
# =========================================================
# Bobot soft-voting (dapat diganti hasil validasi cross-validation
# pada tahap pemodelan, mis. acc_svm / (acc_svm + acc_rf)).
SOFT_VOTING_WEIGHTS = {"svm": 0.5, "rf": 0.5}

# Perkiraan metrik evaluasi (tempat menampilkan hasil nyata .pkl nanti)
MOCK_METRICS = {
    "SVM (RBF kernel)": {"Accuracy": 0.84, "Precision": 0.82, "Recall": 0.80, "F1-Score": 0.81, "ROC-AUC": 0.86},
    "Random Forest": {"Accuracy": 0.86, "Precision": 0.85, "Recall": 0.83, "F1-Score": 0.84, "ROC-AUC": 0.88},
    "Two-Layer Soft-Voting (SVM+RF)": {"Accuracy": 0.89, "Precision": 0.88, "Recall": 0.87, "F1-Score": 0.87, "ROC-AUC": 0.92},
}

# Matriks ini hanya fixture tampilan sampai y_true dan skor dari dataset nyata
# tersedia. Jangan gunakan sebagai hasil penelitian final.
MOCK_CONFUSION_MATRICES = {
    "SVM (RBF kernel)": [[142, 28], [12, 68]],
    "Random Forest": [[148, 22], [13, 67]],
    "Two-Layer Soft-Voting (SVM+RF)": [[153, 17], [10, 70]],
}

# Distribusi kelas sebelum/setelah SMOTE (menjelaskan penanganan imbalance)
MOCK_SMOTE_INFO = {"sebelum": {"Tepat Waktu": 0.68, "Terlambat": 0.32},
                   "sesudah": {"Tepat Waktu": 0.50, "Terlambat": 0.50}}

# Kontribusi relatif fitur -> menjawab rumusan masalah #3
# (kognitif VARK vs beban spasial komuter)
MOCK_FEATURE_IMPORTANCE = pd.DataFrame(
    [
        {"Fitur": "Durasi Komuter Harian (min)", "Kelompok": "Spasial Komuter", "Importance": 0.21},
        {"Fitur": "Jarak Rute Tempat Tinggal (km)", "Kelompok": "Spasial Komuter", "Importance": 0.14},
        {"Fitur": "Indeks Beban Mobilitas", "Kelompok": "Spasial Komuter", "Importance": 0.08},
        {"Fitur": "Gaya Belajar VARK: Kinesthetic", "Kelompok": "Kognitif (VARK)", "Importance": 0.09},
        {"Fitur": "Tipe Profil VARK (Uni/Bi/Multi)", "Kelompok": "Kognitif (VARK)", "Importance": 0.07},
        {"Fitur": "Gaya Belajar VARK: Visual", "Kelompok": "Kognitif (VARK)", "Importance": 0.05},
        {"Fitur": "IPK Kumulatif", "Kelompok": "Akademik", "Importance": 0.18},
        {"Fitur": "Progres SKS / Semester", "Kelompok": "Akademik", "Importance": 0.10},
        {"Fitur": "Intensitas Aktivitas Luar Kampus", "Kelompok": "Aktivitas", "Importance": 0.05},
        {"Fitur": "Status Penerima Beasiswa", "Kelompok": "Akademik", "Importance": 0.03},
    ]
)


def _svm_branch(feats: dict) -> float:
    """
    Layer 1 — Basis classifier SVM (RBF): komponen kontinu berbasis margin.
    """
    ipk_gap = (4.0 - feats["ipk"]) / 2.5
    durasi_load = min(feats["durasi_menit"], 120) / 120.0
    jarak_load = min(feats["jarak_km"], 40) / 40.0
    aktivitas_load = feats["aktivitas_int"] / 3.0
    # kesesuaian gaya belajar: kinesthetic tanpa akses praktik => risiko naik
    vark_penalty = 0.15 if feats["dominant_vark"] == "Kinesthetic" else 0.0

    score = (
        0.45 * ipk_gap
        + 0.20 * durasi_load
        + 0.10 * jarak_load
        + 0.10 * aktivitas_load
        + 0.05 * (0 if feats["beasiswa"] else 1)
        + vark_penalty
    )
    return float(np.clip(score, 0.0, 1.0))


def _rf_branch(feats: dict) -> float:
    """
    Layer 1 — Basis classifier Random Forest: komponen piecewise/threshold
    (meniru keputusan sekumpulan decision tree pada fitur kategori & numerik).
    """
    score = 0.0
    if feats["ipk"] < 2.75:
        score += 0.40
    if feats["progres_sks_ratio"] < 0.55:      # progres SKS di bawah ekspektasi
        score += 0.20
    if feats["durasi_menit"] > 60:
        score += 0.12
    if feats["durasi_menit"] > 90:
        score += 0.10
    if feats["jarak_km"] > 15:
        score += 0.08
    if feats["aktivitas_int"] >= 2:            # aktivitas luar kampus padat
        score += 0.08
    if feats["dominant_vark"] == "Kinesthetic" and feats["durasi_menit"] > 45:
        score += 0.07                          # interaksi kognitif x spasial
    if not feats["beasiswa"] and feats["ipk"] < 3.0:
        score += 0.05
    return float(np.clip(score, 0.0, 1.0))


def predict_with_detail(feats: dict) -> dict:
    """
    Layer 2 — Soft-Voting Combination.

    Nilai probabilitas kelas dari tiap base classifier dirata-ratakan
    (soft voting) untuk menghasilkan probabilitas risiko akhir.

    -----------------------------------------------------------------
    PRODUKSI (model .pkl hasil training asli):

        import joblib
        # model: Pipeline(StandardScaler + ColumnTransformer(OneHotEncoder))
        #        -> VotingClassifier(voting="soft", estimators=[SVM, RF])
        model = joblib.load("models/ews_soft_voting_svm_rf.pkl")

        X = build_feature_frame(feats)          # HARUS memakai encoder &
                                                # scaler identik saat training
        p_tepat = model.predict_proba(X)[0][1]  # probabilitas "tepat waktu"
        risk = 1 - p_tepat
        # (SMOTE hanya diterapkan pada data latih, bukan pada data ini)

    Pertahankan bentuk keluaran dict di bawah agar seluruh tampilan
    dashboard & portal tetap bekerja tanpa perubahan.
    -----------------------------------------------------------------
    """
    p_svm = _svm_branch(feats)
    p_rf = _rf_branch(feats)
    risk = (
        SOFT_VOTING_WEIGHTS["svm"] * p_svm
        + SOFT_VOTING_WEIGHTS["rf"] * p_rf
    )
    risk = float(np.clip(risk, 0.02, 0.97))
    return {
        "svm": round(p_svm, 4),
        "rf": round(p_rf, 4),
        "risk_probability": round(risk, 4),
        "label": "Risiko Terlambat" if risk >= 0.5 else "Berpotensi Tepat Waktu",
    }


def classify_risk(p: float) -> str:
    """
    Pemetaan probabilitas risiko ke 3 tier aksi EWS.

    Ambang ditetapkan relatif terhadap batas keputusan soft-voting (0.50
    = probabilitas kelas "terlambat" mayoritas):
      - >= 0.50 : High Risk  -> risiko terlambat sudah dominan
      - >= 0.25 : Warning    -> pita peringatan dini (lead time intervensi,
                                jauh sebelum probabilitas menyeberang 0.50)
      - <  0.25 : Safe
    """
    if p >= 0.50:
        return "High Risk"
    if p >= 0.25:
        return "Warning"
    return "Safe"


def build_features(ipk, semester, prog_sks_ratio, beasiswa, aktivitas_int,
                   scores_vark, dominant_vark, jarak_km, durasi_menit) -> dict:
    """Normalisasi input mentah dari widget menjadi vektor fitur model.

    Urutan fitur harus konsisten dengan urutan saat training model asli
    (satu-satunya bagian yang perlu disamakan ketika mengganti mock model).
    """
    return {
        "ipk": float(ipk),
        "semester": int(semester),
        "progres_sks_ratio": float(prog_sks_ratio),
        "beasiswa": bool(beasiswa),
        "aktivitas_int": int(aktivitas_int),
        "vark_v": scores_vark.get("Visual", 0),
        "vark_a": scores_vark.get("Aural", 0),
        "vark_r": scores_vark.get("Read/Write", 0),
        "vark_k": scores_vark.get("Kinesthetic", 0),
        "dominant_vark": dominant_vark or "Visual",
        "jarak_km": float(jarak_km),
        "durasi_menit": float(durasi_menit),
    }


# =========================================================
# 6. DATA MOCK (pengganti dataset alumni + SIAKAD)
# =========================================================
@st.cache_data(show_spinner=False)
def load_alumni_data() -> pd.DataFrame:
    """Baca dan normalkan data alumni aktual dari workbook penelitian.

    Dataset alumni belum memuat VARK, lokasi, komuter, atau label target
    prediksi. Kolom-kolom tersebut sengaja tidak diisi secara sintetis di
    loader ini agar data observasi tidak tercampur dengan data simulasi.
    """
    if not ALUMNI_DATA_PATH.exists():
        return pd.DataFrame()

    raw = pd.read_excel(ALUMNI_DATA_PATH, sheet_name=0, engine="xlrd")
    raw.columns = raw.columns.astype(str).str.strip()
    if "No" in raw.columns:
        raw = raw[pd.to_numeric(raw["No"], errors="coerce").notna()].copy()

    raw["tanggal_ujian"] = pd.to_datetime(raw["TANGGAL UJIAN"], dayfirst=True, errors="coerce")
    raw["tahun_lulus"] = raw["tanggal_ujian"].dt.year.astype("Int64")
    raw["ipk"] = pd.to_numeric(raw["IPK"], errors="coerce")
    raw["sks"] = pd.to_numeric(raw["SKS"], errors="coerce")

    def parse_duration(value):
        text = str(value).split("/")[0].strip().lower()
        match = re.search(r"(\d+)\s+tahun\s+(\d+)\s+bulan\s+(\d+)\s+hari", text)
        if not match:
            return np.nan
        years, months, days = (int(part) for part in match.groups())
        return round(years * 12 + months + days / 30.4375, 2)

    raw["lama_studi_bulan"] = raw["LAMA STUDI/ LAMA TUGAS AKHIR"].map(parse_duration)
    raw["nama"] = raw["NAMA"].astype(str).str.strip()
    raw["nim"] = raw["NIM"].astype(str).str.strip()
    raw["prodi"] = raw["PROGRAM STUDI"].astype(str).str.strip()
    raw["jenis_kelamin"] = raw["JENIS KELAMIN"].astype(str).str.strip()
    raw["predikat"] = raw["PREDIKAT"].astype(str).str.strip()
    return raw


def mask_nim(value: str) -> str:
    """Tampilkan sebagian NIM saja pada tabel dashboard."""
    text = str(value)
    return f"{text[:3]}••••{text[-3:]}" if len(text) > 6 else "••••"


def render_alumni_data_tab(alumni: pd.DataFrame) -> None:
    """Tampilkan data alumni aktual tanpa mencampurnya dengan prediksi mock."""
    C.section("Data alumni aktual", "sumber penelitian")
    if alumni.empty:
        st.error(
            "File alumni belum ditemukan pada folder DATA. Dashboard menggunakan data sintetis sebagai fallback.",
            icon="⚠️",
        )
        return

    st.caption(
        f"Sumber: `{ALUMNI_DATA_PATH.name}` · {len(alumni):,} baris valid. "
        "Data ini berisi hasil lulusan aktual dan belum memiliki variabel VARK, lokasi, atau label prediksi."
    )
    valid_duration = alumni["lama_studi_bulan"].dropna()
    m1, m2, m3, m4 = st.columns(4, gap="small")
    m1.metric("Alumni valid", f"{len(alumni):,}")
    m2.metric("Rata-rata IPK", f"{alumni['ipk'].mean():.2f}")
    m3.metric("Median lama studi", f"{valid_duration.median() / 12:.1f} thn")
    m4.metric("Rentang kelulusan", f"{int(alumni['tahun_lulus'].min())}–{int(alumni['tahun_lulus'].max())}")

    c1, c2, c3 = st.columns([1, 1, 1.15], gap="small")
    with c1:
        with card("alumni-year"):
            C.panel_head("Lulusan per tahun", "tanggal ujian")
            year_df = alumni["tahun_lulus"].value_counts().sort_index().rename_axis("tahun").reset_index(name="jumlah")
            charts.render(charts.vbar(year_df, "tahun", "jumlah", color=SERIES[0], height=150, fmt=",.0f"))
    with c2:
        with card("alumni-prodi"):
            C.panel_head("Komposisi program studi", "jumlah alumni")
            prodi_df = alumni["prodi"].value_counts().rename_axis("prodi").reset_index(name="jumlah")
            charts.render(charts.hbar(prodi_df, "prodi", "jumlah", color=SERIES[2], height=150, fmt=",.0f"))
    with c3:
        with card("alumni-predikat"):
            C.panel_head("Predikat kelulusan", "jumlah alumni")
            pred_df = alumni["predikat"].value_counts().rename_axis("predikat").reset_index(name="jumlah")
            charts.render(charts.hbar(pred_df, "predikat", "jumlah", color=SERIES[1], height=150, fmt=",.0f"))

    with st.expander("Validasi dan batasan data", expanded=False):
        quality = pd.DataFrame(
            {
                "Pemeriksaan": [
                    "Baris valid",
                    "IPK kosong",
                    "SKS kosong",
                    "Tanggal ujian kosong",
                    "Lama studi berhasil diurai",
                    "Kolom VARK tersedia",
                    "Kolom lokasi/komuter tersedia",
                ],
                "Hasil": [
                    f"{len(alumni):,}",
                    f"{int(alumni['ipk'].isna().sum())}",
                    f"{int(alumni['sks'].isna().sum())}",
                    f"{int(alumni['tanggal_ujian'].isna().sum())}",
                    f"{int(valid_duration.notna().sum()):,}/{len(alumni):,}",
                    "Belum tersedia",
                    "Belum tersedia",
                ],
            }
        )
        st.dataframe(quality, width="stretch", hide_index=True)
        st.info(
            "Sebelum membuat label tepat waktu/terlambat, tetapkan dulu batas resmi penelitian "
            "(misalnya berdasarkan masa studi kurikulum). Jangan memakai lama studi sebagai fitur prediksi "
            "jika lama studi juga dipakai untuk membentuk target, karena dapat menyebabkan data leakage.",
            icon="ℹ️",
        )

    table = alumni[["nim", "nama", "prodi", "jenis_kelamin", "ipk", "sks", "tahun_lulus", "lama_studi_bulan", "predikat"]].copy()
    table["nim"] = table["nim"].map(mask_nim)
    table = table.rename(
        columns={
            "nim": "NIM (tersamar)", "nama": "Nama", "prodi": "Program Studi",
            "jenis_kelamin": "Jenis Kelamin", "ipk": "IPK", "sks": "SKS",
            "tahun_lulus": "Tahun Lulus", "lama_studi_bulan": "Lama Studi (bulan)",
            "predikat": "Predikat",
        }
    )
    with st.expander("Pratinjau data alumni", expanded=True):
        st.dataframe(
            table,
            width="stretch",
            height=420,
            hide_index=True,
            column_config={"IPK": st.column_config.NumberColumn(format="%.2f"), "Lama Studi (bulan)": st.column_config.NumberColumn(format="%.2f")},
        )
        st.download_button(
            "⬇️ Unduh data alumni tersamar (CSV)",
            data=table.to_csv(index=False).encode("utf-8"),
            file_name="data_alumni_tersamar.csv",
            mime="text/csv",
        )


@st.cache_data(show_spinner=False)
def generate_mock_students(n: int = 250, seed: int = 42) -> pd.DataFrame:
    """
    Bangkitkan kohort mahasiswa sintetis (skema fitur identik dengan
    rancangan dataset penelitian) agar prototipe dapat dijalankan
    tanpa file eksternal.

    PRODUKSI: ganti fungsi ini dengan pembacaan dataset terintegrasi:
        df = pd.read_csv("data/alumni_fasilkom_integrated.csv")
    (hasil join kuesioner VARK + koordinat lokasi + data SIAKAD by NIM).
    """
    rng = np.random.default_rng(seed)

    nama_depan = ["Andi", "Budi", "Citra", "Dewi", "Eko", "Fitri", "Galih", "Hana",
                  "Iqbal", "Joko", "Kartika", "Lutfi", "Maya", "Nanda", "Oscar",
                  "Putri", "Rizky", "Sinta", "Tomi", "Umi", "Vina", "Wahyu", "Yoga", "Zahra"]
    nama_belakang = ["Pratama", "Santoso", "Wijaya", "Lestari", "Nugroho", "Anggraini"]

    rows = []
    for i in range(1, n + 1):
        # --- faktor laten kerentanan akademik ---
        # Pada data nyata, rendahnya IPK, lambatnya progres SKS, tingginya
        # beban aktivitas, dan panjangnya komuter cenderung BERKORELASI
        # (mahasiswa dengan hambatan eksternal berat juga tertinggal secara
        # akademik). Faktor laten ini mereproduksi korelasi tersebut agar
        # sebaran kelas realistis (ada kelompok High Risk yang jelas).
        vuln = max(float(rng.normal(0, 1)), 0.0)  # hanya sisi rentan

        # --- akademik ---
        ipk = float(np.clip(rng.normal(3.35 - 0.45 * vuln, 0.34), 1.5, 4.0))
        semester = int(rng.choice([4, 5, 6, 7, 8, 9], p=[.08, .12, .20, .28, .22, .10]))
        # progres SKS relatif terhadap ekspektasi (semester x ~20 SKS)
        expected_sks = semester * 20
        faktor_progres = float(np.clip(rng.normal(1.0 - 0.20 * vuln, 0.12), 0.55, 1.15))
        sks = int(np.clip(expected_sks * faktor_progres, 20, 150))
        progres = float(np.clip(sks / max(expected_sks, 1), 0.0, 1.2)) / 1.2
        beasiswa = bool(rng.random() < max(0.05, 0.45 - 0.20 * vuln))
        aktivitas_int = int(np.clip(np.round(vuln * 1.4 + rng.uniform(-0.4, 1.1)), 0, 3))

        # --- kognitif VARK (skor 0-4 per modalitas) ---
        # mahasiswa rentan sedikit lebih banyak bergaya kinesthetic
        raw = rng.dirichlet(np.array([1.3, 1.15, 1.25, 1.0 + 0.12 * vuln]))
        counts = np.floor(raw * 16).astype(int)
        while counts.sum() < 16:  # pastikan total 16 butir
            counts[int(rng.integers(0, 4))] += 1
        counts = counts[:4]
        scores = {m: int(c) for m, c in zip(VARK_MODALITIES, counts)}
        profile_type, dominant, _ = classify_vark_profile(scores)

        # --- spasial komuter (jarak lurus dari titik lokasi acak di Jember) ---
        # mahasiswa rentan cenderung berdomisili lebih jauh dari kampus
        sigma = 0.018 + 0.030 * vuln
        lat = CAMPUS_COORDS[0] + float(rng.normal(0, sigma))
        lon = CAMPUS_COORDS[1] + float(rng.normal(0, sigma))
        jarak_lurus = haversine_km((lat, lon), CAMPUS_COORDS)
        dm = mock_distance_matrix(jarak_lurus)

        feats = build_features(
            ipk=ipk, semester=semester, prog_sks_ratio=progres, beasiswa=beasiswa,
            aktivitas_int=aktivitas_int, scores_vark=scores,
            dominant_vark=dominant[0] if dominant else "Visual",
            jarak_km=dm["jarak_km"], durasi_menit=dm["durasi_menit"],
        )
        pred = predict_with_detail(feats)

        rows.append({
            "nim": f"2{i:011d}",
            "nama": f"{rng.choice(nama_depan)} {rng.choice(nama_belakang)}",
            "prodi": rng.choice(PRODI_LIST, p=[0.40, 0.35, 0.25]),
            "angkatan": int(rng.choice([2019, 2020, 2021, 2022], p=[.2, .3, .3, .2])),
            "semester": semester,
            "ipk": round(ipk, 2),
            "sks": sks,
            "beasiswa": "Ya" if beasiswa else "Tidak",
            "aktivitas": list(AKTIVITAS_LEVELS.keys())[aktivitas_int],
            "vark_profile": vark_profile_string(profile_type, dominant),
            "vark_tipe": profile_type,
            "vark_dominan": dominant[0] if dominant else "-",
            "vark_V": scores["Visual"], "vark_A": scores["Aural"],
            "vark_R": scores["Read/Write"], "vark_K": scores["Kinesthetic"],
            "lat": round(lat, 5), "lon": round(lon, 5),
            "jarak_km": round(dm["jarak_km"], 2),
            "durasi_menit": round(dm["durasi_menit"], 1),
            "mobility_index": round(mobility_load_index(dm["jarak_km"], dm["durasi_menit"]), 3),
            "svm_score": pred["svm"],
            "rf_score": pred["rf"],
            "risk_score": pred["risk_probability"],
        })

    df = pd.DataFrame(rows)
    df["status_risiko"] = df["risk_score"].apply(classify_risk)
    return df


# =========================================================
# 7. REKOMENDASI INTERVENSI OTOMATIS
# =========================================================
def recommend_interventions(row) -> list:
    """
    Pemetaan aturan (rule-based) dari kombinasi fitur ke skema intervensi
    pendampingan. Pada pengembangan lanjut, bagian ini dapat digantikan
    oleh analisis SHAP/LIME atas model soft-voting.
    """
    actions = []
    if row.get("ipk", 4.0) < 2.75:
        actions.append("📚 Pendampingan akademik intensif (tutor sebaya) untuk 2 mata kuliah dengan nilai terendah.")
    if row.get("sks", 999) and row["sks"] < row.get("semester", 1) * 14:
        actions.append("🗓️ Audit rencana studi: sinkronkan beban SKS dengan target 144 SKS & skripsi.")
    if row.get("durasi_menit", 0) > 90:
        actions.append("🏠 Durasi komuter ekstrem: tawarkan izin tinggal asrama/kost dekat kampus saat periode ujian.")
    elif row.get("durasi_menit", 0) > 60:
        actions.append("🚌 Durasi komuter tinggi: fasilitasi opsi carpool/shuttle kampus atau jadwal kuliah terpadu 3 hari.")
    if row.get("jarak_km", 0) > 15:
        actions.append("🗺️ Jarak rute jauh: prioritaskan penjadwalan kelas pagi/langsung berurutan.")
    if row.get("aktivitas_int", 0) >= 2 or row.get("aktivitas", "") in ("Sedang (10-20 jam/minggu)", "Berat (> 20 jam/minggu)"):
        actions.append("⚖️ Beban aktivitas luar kampus padat: bantu negosiasi ulang jam kerja/organisasi.")
    if row.get("vark_dominan") == "Kinesthetic":
        actions.append("🔬 Gaya belajar kinesthetic: arahkan ke mata kuliah berbasis proyek/lab & asistensi praktikum.")
    elif row.get("vark_dominan") == "Aural":
        actions.append("🎧 Gaya belajar aural: dorong keikutsertaan kelompok diskusi & sesi tanya-jawab.")
    elif row.get("vark_dominan") == "Visual":
        actions.append("📐 Gaya belajar visual: sertakan modul diagram/peta konsep pada materi penguatan.")
    if row.get("beasiswa", "Tidak") == "Tidak" and row.get("ipk", 0) >= 3.0:
        actions.append("💰 IPK memenuhi syarat: rekomendasikan pendaftaran beasiswa prestasi semester depan.")
    if not actions:
        actions.append("✅ Performa baik — jadikan mentor sebaya bagi mahasiswa berisiko lain.")
    return actions


def render_model_evaluation() -> None:
    """Render ringkasan evaluasi model dan checklist validasi eksperimen."""
    C.section("Evaluasi model", "perbandingan classifier")
    st.caption(
        "Panel ini menyiapkan format evaluasi untuk eksperimen penelitian. "
        "Angka yang tampil saat ini masih fixture prototipe dan harus diganti "
        "dengan hasil test set dataset nyata."
    )

    metric_order = ["Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]
    metrics = (
        pd.DataFrame.from_dict(MOCK_METRICS, orient="index")
        .loc[:, metric_order]
        .rename_axis("Model")
        .reset_index()
    )
    best_model = metrics.loc[metrics["F1-Score"].idxmax(), "Model"]
    best_row = metrics.loc[metrics["F1-Score"].idxmax()]

    with card("evaluation-hero"):
        hero_left, hero_right = st.columns([1.05, 1.6], gap="large")
        with hero_left:
            st.markdown(
                '<div class="ews-eval-eyebrow">MODEL TERBAIK SEMENTARA</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="ews-eval-model">{best_model}</div>'
                f'<div class="ews-eval-context">berdasarkan F1-score fixture prototipe</div>',
                unsafe_allow_html=True,
            )
        with hero_right:
            hero_metrics = st.columns(3)
            for col, label, key in zip(
                hero_metrics,
                ("F1-score", "Recall", "ROC-AUC"),
                ("F1-Score", "Recall", "ROC-AUC"),
            ):
                with col:
                    st.metric(label, f"{best_row[key]:.2f}")

    with card("model-evaluation-summary"):
        C.panel_head("Ringkasan metrik", "semakin tinggi semakin baik")
        st.dataframe(
            metrics.style.format({metric: "{:.2f}" for metric in metric_order}),
            width="stretch",
            hide_index=True,
        )
        C.callout(
            "F1-score tertinggi pada fixture",
            f"{best_model} · {metrics.loc[metrics['F1-Score'].idxmax(), 'F1-Score']:.2f}",
            color=ACCENT,
        )

    st.caption(
        "Interpretasi singkat: Recall penting untuk menangkap mahasiswa yang berisiko "
        "terlambat, sedangkan ROC-AUC menilai kemampuan model membedakan dua kelas "
        "di berbagai threshold."
    )

    st.markdown("#### Confusion matrix")
    st.caption(
        "Matriks dibaca dari kiri ke kanan: kondisi aktual dibandingkan dengan hasil prediksi. "
        "Untuk early warning, perhatikan jumlah **FN** karena itu adalah kasus terlambat yang luput terdeteksi."
    )
    matrix_cols = st.columns(3, gap="small")
    for index, (col, model_name) in enumerate(zip(matrix_cols, MOCK_CONFUSION_MATRICES)):
        with col:
            with card(f"cm-{index}"):
                C.panel_head(model_name, "aktual × prediksi")
                tn, fp = MOCK_CONFUSION_MATRICES[model_name][0]
                fn, tp = MOCK_CONFUSION_MATRICES[model_name][1]
                total = tn + fp + fn + tp
                correct = tn + tp
                st.markdown(
                    f"""
                    <div class="ews-cm-grid" aria-label="Confusion matrix {model_name}">
                        <div class="ews-cm-corner"></div>
                        <div class="ews-cm-axis">Pred. tepat</div>
                        <div class="ews-cm-axis">Pred. terlambat</div>
                        <div class="ews-cm-axis ews-cm-row-axis">Aktual tepat</div>
                        <div class="ews-cm-cell ews-cm-correct"><b>{tn}</b><small>TN · benar</small></div>
                        <div class="ews-cm-cell ews-cm-alert"><b>{fp}</b><small>FP · alarm berlebih</small></div>
                        <div class="ews-cm-axis ews-cm-row-axis">Aktual terlambat</div>
                        <div class="ews-cm-cell ews-cm-miss"><b>{fn}</b><small>FN · luput</small></div>
                        <div class="ews-cm-cell ews-cm-correct"><b>{tp}</b><small>TP · terdeteksi</small></div>
                    </div>
                    <div class="ews-cm-foot"><b>{correct}/{total}</b> prediksi benar · <b>{fn}</b> kasus terlambat luput</div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown(
        '<div class="ews-cm-legend">'
        '<span><i class="ews-dot ews-dot-good"></i>Prediksi benar</span>'
        '<span><i class="ews-dot ews-dot-warn"></i>Alarm berlebih (FP)</span>'
        '<span><i class="ews-dot ews-dot-miss"></i>Kasus luput (FN)</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.expander("Checklist pencegahan data leakage", expanded=True):
        st.markdown(
            "- Bagi data menjadi train/test **sebelum** preprocessing dan SMOTE.\n"
            "- Fit scaler, encoder, dan imputasi hanya pada data train; test hanya ditransformasi.\n"
            "- Terapkan SMOTE hanya pada train/fold training, tidak pada validation atau test.\n"
            "- Jangan masukkan fitur yang baru diketahui setelah kelulusan, misalnya status akhir studi.\n"
            "- Jika tersedia tahun/angkatan, pertimbangkan split berbasis waktu untuk menguji generalisasi.\n"
            "- Simpan seed, jumlah data tiap kelas, dan konfigurasi threshold bersama hasil eksperimen."
        )
        st.warning(
            "Status saat ini: evaluasi belum terhubung ke y_true dan probabilitas hasil test set. "
            "Ganti MOCK_METRICS dan MOCK_CONFUSION_MATRICES setelah pipeline training final tersedia.",
            icon="⚠️",
        )


# =========================================================
# 8. HELPER TAMPILAN & SIDEBAR NAVIGATION
# =========================================================
# Komponen presentasi kini tinggal di ui/components.py; alias dipertahankan
# agar pemanggilan di dalam halaman tetap ringkas.
empty_state = C.empty_state
step_header = C.step_header


def card(key: str, **kwargs):
    """Kartu panel bergaris.

    `key` dipakai Streamlit untuk menambahkan class `st-key-ews-card-<key>`
    pada wrapper container. Class itulah yang menjadi sasaran CSS di
    ui/theme.py — testid `stVerticalBlockBorderWrapper` sudah tidak ada di
    Streamlit 1.58.
    """
    return st.container(border=True, key=f"ews-card-{key}", **kwargs)


FORM_MODE = st.query_params.get("form") == "1"

if not FORM_MODE:
    with st.sidebar:
        st.markdown(
            """
            <div class="ews-brand">
                <div class="ews-brand-mark">🎓</div>
                <div>
                    <div class="ews-brand-title">EWS Kelulusan</div>
                    <div class="ews-brand-sub">Fasilkom · UNEJ</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()
        st.toggle(
            "Gunakan mode terang",
            key="theme_mode",
            help="Aktifkan tema dengan latar terang dan kontras teks yang lebih tinggi.",
        )
        st.caption("Tema aktif: " + ("terang" if st.session_state.theme_mode else "gelap"))
        st.divider()
        role = st.radio(
            "Navigasi",
            ["1. Dashboard DPA / Akademik", "2. Portal Simulasi Mahasiswa"],
            label_visibility="collapsed",
            key="nav_role",
        )
        if st.session_state.get("_role_logged") != role:
            st.session_state._role_logged = role
            try:
                db.log_event("role_switch", payload={"role": role})
            except Exception:
                pass
        st.divider()
        with st.expander("⚙️ Info Model & Metode", expanded=False):
            st.markdown(
                "- **Arsitektur:** Two-Layer Soft-Voting Ensemble\n"
                "- **Base classifier:** SVM (RBF) + Random Forest\n"
                "- **Class imbalance:** SMOTE (train set)\n"
                "- **Fitur kognitif:** VARK 6 indikator (Fleming)\n"
                "- **Fitur spasial:** jarak rute (km) & durasi (menit)\n"
                "- **Kampus acuan:** Fasilkom UNEJ\n"
                f"  `{CAMPUS_COORDS[0]:.5f}, {CAMPUS_COORDS[1]:.5f}`\n"
                "- **Routing:** OSRM / distance matrix"
            )
        st.caption("Prototipe penelitian skripsi • Streamlit")

    # Shared header — topbar ringkas, bukan hero besar
    C.topbar(
        kicker="Fakultas Ilmu Komputer · Universitas Jember",
        title="EWS Kelulusan — Cohort Monitor",
        chips=[
            ("sumber", "Alumni aktual" if ALUMNI_DATA_AVAILABLE else "Data sintetis"),
            ("variabel", "IPK · SKS · Lama studi"),
            ("status", "Analisis historis"),
        ],
        live="alumni aktual + simulasi" if ALUMNI_DATA_AVAILABLE else "data sintetis",
    )


# =========================================================
# 9. ROLE 1 — DASHBOARD DPA / AKADEMIK
# =========================================================
def render_feature_contribution_tab(alumni: pd.DataFrame) -> None:
    """Tampilkan peta kesiapan fitur tanpa mengarang feature importance."""
    C.section("Kontribusi fitur", "pemetaan variabel penelitian")
    st.caption(
        "Feature importance baru dapat dihitung setelah target kelulusan ditetapkan dan model dilatih. "
        "Panel ini memetakan kesiapan setiap kelompok fitur dari data alumni aktual."
    )

    feature_map = pd.DataFrame(
        [
            {"Fitur": "IPK kumulatif", "Kelompok": "Akademik", "Status": "Tersedia", "Cakupan": float(alumni["ipk"].notna().mean()), "Peran": "Prediktor akademik"},
            {"Fitur": "Total SKS", "Kelompok": "Akademik", "Status": "Tersedia", "Cakupan": float(alumni["sks"].notna().mean()), "Peran": "Progres studi"},
            {"Fitur": "Program studi", "Kelompok": "Akademik", "Status": "Tersedia", "Cakupan": float(alumni["prodi"].notna().mean()), "Peran": "Konteks kelompok"},
            {"Fitur": "Lama studi", "Kelompok": "Outcome", "Status": "Tersedia sebagai outcome", "Cakupan": float(alumni["lama_studi_bulan"].notna().mean()), "Peran": "Kandidat target"},
            {"Fitur": "VARK Visual / Aural / Read-Write / Kinesthetic", "Kelompok": "Kognitif", "Status": "Belum tersedia", "Cakupan": 0.0, "Peran": "Kontributor yang direncanakan"},
            {"Fitur": "Jarak dan durasi komuter", "Kelompok": "Spasial", "Status": "Belum tersedia", "Cakupan": 0.0, "Peran": "Kontributor yang direncanakan"},
            {"Fitur": "Aktivitas luar kampus", "Kelompok": "Aktivitas", "Status": "Belum tersedia", "Cakupan": 0.0, "Peran": "Kontributor yang direncanakan"},
        ]
    )
    available = int((feature_map["Cakupan"] > 0).sum())
    missing = int((feature_map["Cakupan"] == 0).sum())
    m1, m2, m3 = st.columns(3, gap="small")
    m1.metric("Kelompok fitur", f"{feature_map['Kelompok'].nunique()}")
    m2.metric("Fitur tersedia", f"{available}")
    m3.metric("Fitur yang perlu dilengkapi", f"{missing}")

    c1, c2 = st.columns([1, 1.25], gap="small")
    with c1:
        with card("feature-coverage"):
            C.panel_head("Ketersediaan fitur", "cakupan data")
            coverage = feature_map[["Fitur", "Cakupan"]].copy()
            charts.render(charts.hbar(coverage, "Fitur", "Cakupan", color=SERIES[0], height=230, fmt=".0%", x_max=1.08))
            st.caption("Cakupan menunjukkan ketersediaan kolom, bukan besarnya pengaruh terhadap prediksi.")
    with c2:
        with card("feature-map"):
            C.panel_head("Peta variabel penelitian", "status integrasi")
            st.dataframe(
                feature_map[["Fitur", "Kelompok", "Status", "Peran"]],
                width="stretch",
                hide_index=True,
            )

    st.warning(
        "Kontribusi numerik VARK, spasial, akademik, dan aktivitas belum dapat dihitung dari file alumni ini saja. "
        "Lama studi tidak boleh dipakai sebagai fitur ketika dipakai untuk membentuk target, karena berisiko data leakage.",
        icon="⚠️",
    )
    with st.expander("Rancangan kontribusi fitur setelah data lengkap", expanded=False):
        st.markdown(
            "1. Bentuk target tepat waktu/terlambat dari aturan masa studi yang disetujui penelitian.\n"
            "2. Gabungkan data akademik, VARK, dan spasial berdasarkan NIM dengan validasi duplikasi.\n"
            "3. Pisahkan train/test sebelum preprocessing dan SMOTE.\n"
            "4. Hitung permutation importance atau SHAP hanya pada test set/model final.\n"
            "5. Tampilkan kontribusi global dan penjelasan individual pada halaman DPA."
        )


def render_dashboard_dpa():
    df = generate_mock_students()
    alumni = load_alumni_data()

    # ---------------- Filter interaktif ----------------
    C.section("Filter kohort", f"{len(df):,} mahasiswa terpantau")
    f1, f2, f3, f4 = st.columns([1.4, 1.4, 1.2, 1.0])
    with f1:
        prodi_filter = st.multiselect("Program Studi", PRODI_LIST, default=PRODI_LIST)
    with f2:
        risk_filter = st.multiselect("Status Risiko", RISK_ORDER, default=RISK_ORDER)
    with f3:
        vark_filter = st.multiselect(
            "Tipe Profil VARK", ["Unimodal", "Bimodal", "Trimodal", "Multimodal"],
            default=["Unimodal", "Bimodal", "Trimodal", "Multimodal"],
        )
    with f4:
        durasi_max = st.slider("Durasi komuter ≤ (menit)", 0, 180, 180, 5)

    view = df[
        df["prodi"].isin(prodi_filter)
        & df["status_risiko"].isin(risk_filter)
        & df["vark_tipe"].isin(vark_filter)
        & (df["durasi_menit"] <= durasi_max)
    ].copy()

    # ---------------- KPI rail (6 tile) ----------------
    total = len(df)
    high_risk = int((df["status_risiko"] == "High Risk").sum())
    warn_risk = int((df["status_risiko"] == "Warning").sum())
    on_track = int((df["status_risiko"] == "Safe").sum())
    acc = MOCK_METRICS["Two-Layer Soft-Voting (SVM+RF)"]["Accuracy"]
    f1_score = MOCK_METRICS["Two-Layer Soft-Voting (SVM+RF)"]["F1-Score"]
    median_komuter = float(df["durasi_menit"].median())
    avg_mli = float(df["mobility_index"].mean())

    by_sem = (
        df.groupby("semester")
        .agg(
            kohort=("nim", "count"),
            high=("status_risiko", lambda s: (s == "High Risk").mean() * 100),
            warn=("status_risiko", lambda s: (s == "Warning").mean() * 100),
            safe=("status_risiko", lambda s: (s == "Safe").mean() * 100),
            durasi=("durasi_menit", "median"),
            mli=("mobility_index", "mean"),
        )
        .sort_index()
    )

    view_share = (
        view["status_risiko"].value_counts(normalize=True) if len(view) else pd.Series(dtype=float)
    )
    hr_view = float(view_share.get("High Risk", 0.0))
    warn_view = float(view_share.get("Warning", 0.0))
    safe_view = float(view_share.get("Safe", 0.0))

    def _delta_pp(full_share: float, view_share_value: float, up_is_bad: bool = True) -> tuple:
        diff = (view_share_value - full_share) * 100
        if abs(diff) < 0.05:
            return "0.0pp", "neutral"
        kind = ("bad" if diff > 0 else "good") if up_is_bad else ("good" if diff > 0 else "bad")
        return f"{diff:+.1f}pp", kind

    d_high = _delta_pp(high_risk / total, hr_view, up_is_bad=True)
    d_warn = _delta_pp(warn_risk / total, warn_view, up_is_bad=True)
    d_safe = _delta_pp(on_track / total, safe_view, up_is_bad=False)
    d_med = float(view["durasi_menit"].median()) if len(view) else median_komuter
    d_med_txt = f"{d_med - median_komuter:+.0f} mnt" if abs(d_med - median_komuter) >= 0.5 else "0 mnt"

    k1, k2, k3, k4, k5, k6 = st.columns(6, gap="small")
    with k1:
        C.kpi_tile(
            "Kohort", f"{total:,}", delta=f"{len(view):,}/{total:,}",
            note="terfilter", spark=by_sem["kohort"].tolist(),
        )
    with k2:
        C.kpi_tile(
            "High risk", f"{hr_view * 100:.1f}", unit="%", delta=d_high[0], delta_kind=d_high[1],
            note="vs kohort", spark=by_sem["high"].tolist(), color=RISK_COLORS["High Risk"],
        )
    with k3:
        C.kpi_tile(
            "Warning", f"{warn_view * 100:.1f}", unit="%", delta=d_warn[0], delta_kind=d_warn[1],
            note="pita dini", spark=by_sem["warn"].tolist(), color=RISK_COLORS["Warning"],
        )
    with k4:
        C.kpi_tile(
            "On-track", f"{safe_view * 100:.1f}", unit="%", delta=d_safe[0], delta_kind=d_safe[1],
            note="status aman", spark=by_sem["safe"].tolist(), color=RISK_COLORS["Safe"],
        )
    with k5:
        C.kpi_tile(
            "Komuter", f"{d_med:.0f}", unit="mnt", delta=d_med_txt,
            delta_kind="bad" if d_med > median_komuter + 0.5 else "neutral",
            note="median", spark=by_sem["durasi"].tolist(), color=SERIES[0],
        )
    with k6:
        C.kpi_tile(
            "Mobilitas", f"{avg_mli:.2f}", note="indeks 0–1",
            spark=by_sem["mli"].tolist(), color=SERIES[2],
        )

    # ---------------- Ringkasan visual (2 panel) ----------------
    C.section("Ringkasan kohort", f"akurasi {acc:.2f} · F1 {f1_score:.2f} · menampilkan {len(view):,}/{total:,}")

    left, right = st.columns([1.05, 1.0], gap="small")
    with left:
        with card("risk-dist"):
            C.panel_head("Distribusi risiko", f"n={len(view):,}")
            C.legend([(s, RISK_COLORS[s]) for s in RISK_ORDER])
            view_counts = view["status_risiko"].value_counts() if len(view) else pd.Series(dtype=int)
            dist = pd.DataFrame(
                {
                    "status": RISK_ORDER,
                    "jumlah": [int(view_counts.get(s, 0)) for s in RISK_ORDER],
                }
            )
            charts.render(
                charts.hbar(
                    dist, "status", "jumlah", color_field="status",
                    color_map=RISK_COLORS, height=132, fmt=",.0f",
                )
            )
            C.callout("Ambang keputusan soft-voting", "P ≥ 0.50", color=RISK_COLORS["High Risk"])

    with right:
        with card("duration-dist"):
            C.panel_head("Sebaran durasi komuter", f"median {median_komuter:.0f} mnt")
            C.legend([("durasi pulang-pergi (menit)", SERIES[0])])
            if len(view):
                charts.render(
                    charts.hist(
                        view["durasi_menit"], bins=18, color=SERIES[0],
                        x_title="menit", height=132,
                    )
                )
            else:
                empty_state("—", "Tidak ada data", "Longgarkan filter untuk melihat sebaran.")
            C.callout("Ambang intervensi", "> 60 mnt", color=SERIES[3])

    # ---------------- Tabs analisis ----------------
    t_data, t_alumni, t_map, t_vark, t_feat, t_interv, t_eval = st.tabs(
        ["Data & Risk Score", "Data Alumni", "Peta Komuter", "Profil VARK",
         "Kontribusi Fitur", "Intervensi", "Evaluasi Model"]
    )

    # ----- Tab 1: tabel data -----
    with t_data:
        if view.empty:
            empty_state(
                "🔍",
                "Tidak ada mahasiswa yang cocok dengan filter",
                "Longgarkan filter program studi, status risiko, tipe VARK, atau batas durasi komuter untuk menampilkan data.",
            )
        else:
            table = view[
                ["nim", "nama", "prodi", "semester", "ipk", "sks", "beasiswa", "aktivitas",
                 "vark_profile", "jarak_km", "durasi_menit", "mobility_index",
                 "svm_score", "rf_score", "risk_score", "status_risiko"]
            ].sort_values("risk_score", ascending=False).reset_index(drop=True)

            st.dataframe(
                table,
                width="stretch",
                height=420,
                column_config={
                    "ipk": st.column_config.NumberColumn("IPK", format="%.2f"),
                    "jarak_km": st.column_config.NumberColumn("Jarak (km)", format="%.1f"),
                    "durasi_menit": st.column_config.NumberColumn("Durasi (mnt)", format="%.0f"),
                    "mobility_index": st.column_config.NumberColumn("Beban Mobilitas", format="%.2f"),
                    "svm_score": st.column_config.NumberColumn("P(SVM)", format="%.2f"),
                    "rf_score": st.column_config.NumberColumn("P(RF)", format="%.2f"),
                    "risk_score": st.column_config.ProgressColumn(
                        "Risk Score", min_value=0.0, max_value=1.0, format="%.2f"
                    ),
                    "status_risiko": st.column_config.TextColumn("Status"),
                },
                hide_index=True,
            )
            st.download_button(
                "⬇️ Unduh hasil filter (CSV)",
                data=view.to_csv(index=False).encode("utf-8"),
                file_name="ews_hasil_filter.csv",
                mime="text/csv",
            )

        with st.expander("Preprocessing & penanganan class imbalance (SMOTE)"):
            c1, c2 = st.columns(2, gap="small")
            smote_map = {"Tepat Waktu": SERIES[0], "Terlambat": RISK_COLORS["High Risk"]}
            for col, key, judul, meta in (
                (c1, "sebelum", "Sebelum SMOTE", "data alumni mentah"),
                (c2, "sesudah", "Sesudah SMOTE", "train set seimbang"),
            ):
                with col:
                    with card(f"smote-{key}"):
                        C.panel_head(judul, meta)
                        d = pd.DataFrame(
                            {
                                "kelas": list(MOCK_SMOTE_INFO[key].keys()),
                                "proporsi": [v * 100 for v in MOCK_SMOTE_INFO[key].values()],
                            }
                        )
                        C.legend([(k, v) for k, v in smote_map.items()])
                        charts.render(
                            charts.hbar(
                                d, "kelas", "proporsi", color_field="kelas",
                                color_map=smote_map, height=96, fmt=".0f",
                            )
                        )
            st.caption(
                "SMOTE membangkitkan sampel sintetis pada kelas minoritas (*terlambat*) "
                "hanya pada data latih, sesuai Ridwan et al. (2026)."
            )

    # ----- Tab 1b: data alumni aktual -----
    with t_alumni:
        render_alumni_data_tab(alumni)

    # ----- Tab 2: peta sebaran spasial -----
    with t_map:
        st.caption(
            "Titik lokasi tempat tinggal/kos mahasiswa relatif terhadap kampus. "
            "Warna menandai status risiko; garis menghubungkan kasus High Risk ke kampus."
        )
        if not HAS_FOLIUM:
            st.warning("Paket `folium` & `streamlit-folium` belum terpasang — peta tidak tersedia. "
                       "Instal dengan: `pip install folium streamlit-folium`", icon="🗺️")
        else:
            st_folium(
                build_cohort_map(view),
                height=460,
                use_container_width=True,
                key="cohort_map",
                returned_objects=[],
            )
            # Ringkasan spasial per prodi
            spa = (
                view.groupby("prodi")[["jarak_km", "durasi_menit", "mobility_index"]]
                .mean().round(2)
            )
            C.section("Rata-rata beban spasial per prodi", f"n={len(view):,}")
            st.dataframe(spa, width="stretch")
            st.caption(
                "Rumus beban mobilitas: `0.4 x jarak + 0.6 x durasi` (dinormalisasi) — "
                "durasi berbobot lebih besar karena merepresentasikan kelelahan komuter."
            )

    # ----- Tab 3: profil VARK -----
    with t_vark:
        st.caption("Komposisi profil gaya belajar kohort (Fleming's stepping threshold rule).")
        c1, c2 = st.columns([1, 1.2], gap="small")
        with c1:
            with card("vark-type"):
                C.panel_head("Tipe profil kognitif", f"n={len(df):,}")
                tipe = df["vark_tipe"].value_counts().rename_axis("tipe").reset_index(name="jumlah")
                charts.render(
                    charts.hbar(tipe, "tipe", "jumlah", color=SERIES[2], height=124, fmt=",.0f")
                )
            with card("vark-dom"):
                C.panel_head("Modalitas paling dominan")
                C.legend(list(VARK_COLORS.items()))
                dom = df["vark_dominan"].value_counts().rename_axis("modalitas").reset_index(name="jumlah")
                charts.render(
                    charts.hbar(
                        dom, "modalitas", "jumlah", color_field="modalitas",
                        color_map=VARK_COLORS, height=124, fmt=",.0f",
                    )
                )
        with c2:
            with card("vark-avg"):
                C.panel_head("Rata-rata skor modalitas", "skala 0–4")
                avg_scores = df[["vark_V", "vark_A", "vark_R", "vark_K"]].mean().round(2)
                avg_df = pd.DataFrame(
                    {"modalitas": VARK_MODALITIES, "skor": avg_scores.to_numpy()}
                )
                charts.render(
                    charts.hbar(
                        avg_df, "modalitas", "skor", color_field="modalitas",
                        color_map=VARK_COLORS, height=132, fmt=".2f", x_max=4.4,
                    )
                )
            with card("vark-dur"):
                C.panel_head("Rata-rata durasi komuter per modalitas", "menit")
                sp = (
                    df.groupby("vark_dominan")["durasi_menit"].mean().round(1)
                    .rename_axis("modalitas").reset_index(name="durasi")
                )
                charts.render(
                    charts.hbar(
                        sp, "modalitas", "durasi", color_field="modalitas",
                        color_map=VARK_COLORS, height=132, fmt=".0f",
                    )
                )
            st.caption(
                "Tautan kognitif–spasial: modalitas kinesthetic cenderung menghadapi "
                "komuter lebih panjang dan lolos ke layer risiko lebih tinggi."
            )

        C.section("Rata-rata risk score & komuter per tipe profil")
        agg = df.groupby("vark_tipe").agg(
            jumlah=("nim", "count"),
            mean_risk=("risk_score", "mean"),
            mean_durasi=("durasi_menit", "mean"),
        ).round(2)
        st.dataframe(agg, width="stretch")

    # ----- Tab 4: kontribusi fitur (rumusan masalah #3) -----
    with t_feat:
        st.caption("Kontribusi relatif faktor kognitif (VARK) vs beban spasial komuter.")
        group_colors = {
            "Spasial Komuter": SERIES[0],
            "Akademik": SERIES[3],
            "Kognitif (VARK)": SERIES[2],
            "Aktivitas": RISK_COLORS["Safe"],
        }
        c1, c2 = st.columns([1, 1.2], gap="small")
        with c1:
            with card("feat-group"):
                C.panel_head("Agregat per kelompok fitur", "importance")
                grp = MOCK_FEATURE_IMPORTANCE.groupby("Kelompok")["Importance"].sum().round(3)
                grp_df = grp.rename_axis("kelompok").reset_index(name="importance")
                C.legend([(k, group_colors.get(k, MUTED)) for k in grp_df["kelompok"]])
                charts.render(
                    charts.hbar(
                        grp_df, "kelompok", "importance", color_field="kelompok",
                        color_map=group_colors, height=132, fmt=".0%", x_max=float(grp.max()) * 1.25,
                    )
                )
            st.dataframe(
                grp.rename("Total Importance").to_frame().style.format("{:.1%}"),
                width="stretch",
            )
        with c2:
            with card("feat-detail"):
                C.panel_head("Feature importance per fitur", "soft-voting ensemble")
                detail = MOCK_FEATURE_IMPORTANCE.sort_values("Importance", ascending=False)
                charts.render(
                    charts.hbar(
                        detail, "Fitur", "Importance", color_field="Kelompok",
                        color_map=group_colors, height=286, fmt=".0%",
                        x_max=float(detail["Importance"].max()) * 1.2,
                    )
                )
            with st.expander("Tabel detail feature importance"):
                st.dataframe(detail, width="stretch", hide_index=True)

        kogn = grp.get("Kognitif (VARK)", 0)
        spasi = grp.get("Spasial Komuter", 0)
        st.markdown(
            f'<div class="ews-note">🔎 <b>Interpretasi:</b> beban spasial komuter menyumbang '
            f'<b>{spasi:.0%}</b> keputusan model, sementara faktor kognitif VARK <b>{kogn:.0%}</b>. '
            f'Dominasi spasial mengindikasikan hambatan mobilitas harian merupakan prediktor '
            f'utama risiko keterlambatan pada kohort ini.</div>',
            unsafe_allow_html=True,
        )

    # ----- Tab 5: intervensi otomatis -----
    with t_interv:
        focus = view[view["status_risiko"] == "High Risk"].sort_values("risk_score", ascending=False)
        if focus.empty:
            st.success("Tidak ada mahasiswa High Risk pada kombinasi filter saat ini.")
        else:
            C.note(
                f"<b>{len(focus)} mahasiswa High Risk</b> teridentifikasi pada filter aktif. "
                "Urutan di bawah mengikuti risk score tertinggi."
            )
            top = focus.iloc[0]
            with card("interv-top"):
                C.panel_head("Prioritas 1 · pendampingan", f"risk {top['risk_score']:.2f}")
                st.markdown(
                    f"**{top['nama']}** ({top['nim']}) · {top['prodi']} · "
                    f"semester {top['semester']} · IPK {top['ipk']:.2f} · "
                    f"komuter {top['durasi_menit']:.0f} mnt ({top['jarak_km']:.1f} km) · "
                    f"profil {top['vark_profile']}"
                )
                for i, action in enumerate(recommend_interventions(top), 1):
                    st.markdown(f"{i}. {action}")

            C.section("Antrean kasus High Risk", f"{len(focus)} mahasiswa")
            for _, r in focus.iterrows():
                with st.expander(
                    f"{r['nama']} ({r['nim']}) · {r['prodi']} · risk {r['risk_score']:.2f} · "
                    f"{r['jarak_km']:.1f} km / {r['durasi_menit']:.0f} mnt"
                ):
                    cols = st.columns(4)
                    cols[0].metric("IPK", f"{r['ipk']:.2f}")
                    cols[1].metric("Profil VARK", r["vark_profile"].split(" ")[0])
                    cols[2].metric("Komuter", f"{r['durasi_menit']:.0f} mnt")
                    cols[3].metric("P(SVM) / P(RF)", f"{r['svm_score']:.2f} / {r['rf_score']:.2f}")
                    for a in recommend_interventions(r):
                        st.markdown(f"- {a}")

    # ----- Tab 6: evaluasi model & leakage checklist -----
    with t_eval:
        render_model_evaluation()


def render_dashboard_dpa():
    """Dashboard utama berbasis data alumni aktual.

    Tidak membuat risk score sintetis: dataset alumni adalah data outcome
    historis dan belum berisi seluruh fitur yang dibutuhkan model prediktif.
    """
    alumni = load_alumni_data()
    if alumni.empty:
        C.section("Data alumni", "sumber belum tersedia")
        st.error(
            f"File data alumni tidak ditemukan: {ALUMNI_DATA_PATH}",
            icon="⚠️",
        )
        return

    C.section("Analisis data alumni", f"{len(alumni):,} lulusan aktual")
    st.caption(
        "Dashboard ini sekarang menggunakan data alumni aktual. Status di sini adalah "
        "ringkasan hasil kelulusan historis, bukan prediksi risiko mahasiswa aktif."
    )

    f1, f2, f3 = st.columns([1.5, 1.2, 1.2], gap="small")
    with f1:
        prodi_filter = st.multiselect("Program Studi", sorted(alumni["prodi"].unique()), default=sorted(alumni["prodi"].unique()))
    with f2:
        years = sorted(int(y) for y in alumni["tahun_lulus"].dropna().unique())
        year_filter = st.multiselect("Tahun Lulus", years, default=years)
    with f3:
        predikat_filter = st.multiselect("Predikat", sorted(alumni["predikat"].unique()), default=sorted(alumni["predikat"].unique()))

    view = alumni[
        alumni["prodi"].isin(prodi_filter)
        & alumni["tahun_lulus"].isin(year_filter)
        & alumni["predikat"].isin(predikat_filter)
    ].copy()

    target_months = st.number_input(
        "Batas durasi target (bulan)", min_value=24, max_value=84, value=48, step=1,
        help="Dipakai hanya untuk ringkasan retrospektif. Tetapkan sesuai definisi resmi penelitian sebelum membentuk label model.",
    )
    view["status_durasi"] = np.where(
        view["lama_studi_bulan"].le(target_months), "Dalam target", "Di atas target"
    )

    valid = view["lama_studi_bulan"].dropna()
    in_target = int((valid <= target_months).sum()) if len(valid) else 0
    total = len(view)
    k1, k2, k3, k4, k5 = st.columns(5, gap="small")
    k1.metric("Alumni terfilter", f"{total:,}")
    k2.metric("Rata-rata IPK", f"{view['ipk'].mean():.2f}" if total else "—")
    k3.metric("Median lama studi", f"{valid.median() / 12:.1f} thn" if len(valid) else "—")
    k4.metric("Dalam target", f"{in_target / len(valid):.1%}" if len(valid) else "—")
    k5.metric("Rata-rata SKS", f"{view['sks'].mean():.1f}" if total else "—")

    C.section("Ringkasan alumni", f"batas retrospektif {int(target_months)} bulan")
    c1, c2 = st.columns([1, 1.15], gap="small")
    with c1:
        with card("actual-duration"):
            C.panel_head("Distribusi lama studi", "bulan")
            if len(valid):
                charts.render(charts.hist(valid, bins=18, color=SERIES[0], x_title="bulan", height=170))
            else:
                empty_state("—", "Data tidak tersedia", "Tidak ada durasi studi pada filter ini.")
            C.callout("Batas ringkasan", f"{int(target_months)} bulan", color=SERIES[3])
    with c2:
        with card("actual-status"):
            C.panel_head("Posisi terhadap batas durasi", "bukan label prediksi")
            status_counts = view["status_durasi"].value_counts().reindex(["Dalam target", "Di atas target"], fill_value=0).rename_axis("status").reset_index(name="jumlah")
            charts.render(charts.hbar(status_counts, "status", "jumlah", color_field="status", color_map={"Dalam target": RISK_COLORS["Safe"], "Di atas target": RISK_COLORS["Warning"]}, height=170, fmt=",.0f"))
            st.caption("Kategori ini hanya membandingkan lama studi aktual dengan batas yang dipilih.")

    t_data, t_trend, t_profile, t_contrib, t_readiness, t_responden = st.tabs(["Data Alumni", "Tren Kelulusan", "Profil Akademik", "Kontribusi Fitur", "Kesiapan Model", "Data Responden"])

    with t_data:
        if view.empty:
            empty_state("🔍", "Tidak ada alumni yang cocok", "Longgarkan filter program studi, tahun, atau predikat.")
        else:
            table = view[["nim", "nama", "prodi", "jenis_kelamin", "ipk", "sks", "tahun_lulus", "lama_studi_bulan", "predikat", "status_durasi"]].copy()
            table["nim"] = table["nim"].map(mask_nim)
            table = table.rename(columns={"nim": "NIM (tersamar)", "nama": "Nama", "prodi": "Program Studi", "jenis_kelamin": "Jenis Kelamin", "ipk": "IPK", "sks": "SKS", "tahun_lulus": "Tahun Lulus", "lama_studi_bulan": "Lama Studi (bulan)", "predikat": "Predikat", "status_durasi": "Posisi Durasi"})
            st.dataframe(table, width="stretch", height=430, hide_index=True, column_config={"IPK": st.column_config.NumberColumn(format="%.2f"), "Lama Studi (bulan)": st.column_config.NumberColumn(format="%.2f")})
            st.download_button("⬇️ Unduh alumni terfilter (CSV)", data=table.to_csv(index=False).encode("utf-8"), file_name="alumni_terfilter_tersamar.csv", mime="text/csv")

    with t_trend:
        by_year = view.groupby("tahun_lulus").agg(jumlah=("nim", "count"), mean_ipk=("ipk", "mean"), median_studi=("lama_studi_bulan", "median")).reset_index()
        c1, c2 = st.columns(2, gap="small")
        with c1:
            with card("actual-year-count"):
                C.panel_head("Jumlah lulusan per tahun", "data aktual")
                charts.render(charts.vbar(by_year, "tahun_lulus", "jumlah", color=SERIES[0], height=190, fmt=",.0f"))
        with c2:
            with card("actual-year-ipk"):
                C.panel_head("Rata-rata IPK per tahun", "data aktual")
                charts.render(charts.vbar(by_year, "tahun_lulus", "mean_ipk", color=SERIES[2], height=190, fmt=".2f"))
        st.dataframe(by_year.rename(columns={"tahun_lulus": "Tahun", "jumlah": "Jumlah", "mean_ipk": "Rata-rata IPK", "median_studi": "Median Studi (bulan)"}).style.format({"Rata-rata IPK": "{:.2f}", "Median Studi (bulan)": "{:.2f}"}), width="stretch", hide_index=True)

    with t_profile:
        c1, c2 = st.columns(2, gap="small")
        with c1:
            with card("actual-ipk"):
                C.panel_head("Sebaran IPK", "alumni aktual")
                charts.render(charts.hist(view["ipk"], bins=16, color=SERIES[2], x_title="IPK", height=190))
        with c2:
            with card("actual-predikat"):
                C.panel_head("Predikat kelulusan", "jumlah alumni")
                pred = view["predikat"].value_counts().rename_axis("predikat").reset_index(name="jumlah")
                charts.render(charts.hbar(pred, "predikat", "jumlah", color=SERIES[1], height=190, fmt=",.0f"))

    with t_contrib:
        render_feature_contribution_tab(alumni)

    with t_readiness:
        with card("actual-readiness"):
            C.panel_head("Kelengkapan untuk model prediktif", "status integrasi")
            readiness = pd.DataFrame({"Variabel": ["IPK", "SKS", "Program studi", "Tanggal/lama studi", "VARK", "Lokasi/komuter", "Label tepat waktu/terlambat"], "Status": ["Tersedia", "Tersedia", "Tersedia", "Tersedia", "Belum tersedia", "Belum tersedia", "Belum ditetapkan"]})
            st.dataframe(readiness, width="stretch", hide_index=True)
            st.warning("Data alumni sudah menjadi sumber dashboard, tetapi model prediksi belum boleh dilatih dari tampilan ini sebelum definisi target dan sumber fitur VARK/spasial ditetapkan.", icon="⚠️")
            st.markdown("**Yang sudah bisa dilakukan:** analisis deskriptif alumni, pemeriksaan kualitas data, perbandingan prodi/tahun, dan penentuan kandidat label berdasarkan aturan penelitian.")

    with t_responden:
        render_respondent_tab()


def new_dark_map(location, zoom_start: int = 12):
    """
    Peta Leaflet bertema gelap tanpa API key.

    Basemap memakai tile OpenStreetMap standar lalu diinversi lewat CSS pada
    tile-pane (trik standar peta gelap). Marker/garis tidak terpengaruh karena
    berada di pane Leaflet yang berbeda.
    """
    fmap = folium.Map(
        location=list(location), zoom_start=zoom_start, tiles="OpenStreetMap",
        prefer_canvas=True, control_scale=False,
    )
    dark_css = """
    <style>
      .leaflet-tile-pane{
        filter: invert(1) hue-rotate(180deg) brightness(.82) contrast(.95) saturate(.6);
      }
      .leaflet-container{ background:#0B0D11; font-family:'Plus Jakarta Sans',sans-serif; }
      .leaflet-control-attribution{
        background:rgba(15,17,21,.88) !important; color:#8A93A0 !important;
        border-radius:4px; padding:2px 6px; font-size:10px;
      }
      .leaflet-control-attribution a{ color:#2DD4BF !important; }
      .leaflet-bar a{
        background:#15181E !important; color:#E8EBF0 !important;
        border-color:#1E232A !important;
      }
      .leaflet-bar a:hover{ background:#1D222A !important; color:#5EEAD4 !important; }
      .leaflet-popup-content-wrapper, .leaflet-popup-tip{
        background:#15181E; color:#E8EBF0; border:1px solid #1E232A;
        box-shadow:0 12px 28px -18px rgba(0,0,0,.9);
      }
      .leaflet-popup-content{ font-size:11.5px; line-height:1.55; }
      .leaflet-popup-content b{ color:#fff; }
      .leaflet-container a.leaflet-popup-close-button{ color:#8A93A0; }
      .leaflet-control-layers{
        background:#15181E !important; color:#E8EBF0 !important;
        border:1px solid #1E232A !important; border-radius:8px;
      }
    </style>
    """
    fmap.get_root().header.add_child(folium.Element(dark_css))
    return fmap


def build_cohort_map(view: pd.DataFrame):
    """
    Peta sebaran spasial kohort (folium) dengan pin point kampus
    dan garis rute untuk mahasiswa High Risk.
    """
    center = [CAMPUS_COORDS[0], CAMPUS_COORDS[1]]
    fmap = new_dark_map(center, zoom_start=12)

    # Pin point kampus
    folium.Marker(
        location=center,
        popup=CAMPUS_NAME,
        tooltip="Kampus Fasilkom UNEJ",
        icon=folium.Icon(color="blue", icon="graduation-cap", prefix="fa"),
    ).add_to(fmap)

    color_map = {"Safe": "#34D399", "Warning": "#FBBF24", "High Risk": "#FB7185"}
    sample = view if len(view) <= 300 else view.sample(300, random_state=0)

    for _, r in sample.iterrows():
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=4,
            color=color_map.get(r["status_risiko"], "#8A93A0"),
            weight=1,
            fill=True,
            fill_opacity=0.7,
            popup=folium.Popup(
                f"<b>{r['nama']}</b><br>NIM {r['nim']}<br>{r['prodi']}<br>"
                f"IPK {r['ipk']:.2f} • {r['vark_profile']}<br>"
                f"Komuter {r['jarak_km']:.1f} km / {r['durasi_menit']:.0f} mnt<br>"
                f"Risk Score {r['risk_score']:.2f} — {r['status_risiko']}",
                max_width=250,
            ),
        ).add_to(fmap)

    for radius_km, color in ((2, "#5EEAD4"), (5, "#FBBF24"), (10, "#FB7185")):
        folium.Circle(
            location=center,
            radius=radius_km * 1000,
            color=color, weight=1, opacity=0.5,
            fill=False, dash_array="4 4",
            tooltip=f"Radius {radius_km} km dari kampus",
        ).add_to(fmap)

    # Garis rute kasus High Risk -> kampus
    fg = folium.FeatureGroup(name="Rute High Risk")
    for _, r in sample[sample["status_risiko"] == "High Risk"].iterrows():
        folium.PolyLine(
            locations=[[r["lat"], r["lon"]], center],
            color="#FB7185", weight=1.2, opacity=0.45, dash_array="5",
        ).add_to(fg)
    fg.add_to(fmap)
    folium.LayerControl(collapsed=True).add_to(fmap)
    return fmap


# =========================================================
# 10. ROLE 2 — PORTAL SIMULASI MAHASISWA
# =========================================================
def mobility_class(mli: float) -> str:
    """Kelas beban komuter deskriptif dari Mobility Load Index (0–1)."""
    if mli < 0.20:
        return "Ringan"
    if mli < 0.45:
        return "Sedang"
    return "Berat"


MOBILITY_CLASSES = ["Ringan", "Sedang", "Berat"]


def _portal_on_semester_change():
    # SKS mengikuti semester: reset ke default saat semester diubah agar
    # nilai lama tidak melewati batas maksimum slider baru.
    sem = int(st.session_state.get("portal_sem", 6))
    st.session_state["portal_sks"] = min(20 * sem, 24 * sem)


def render_student_portal():
    C.section("Simulasi analisis risiko studi mandiri", "portal mahasiswa")
    st.caption(
        "Isi profil akademik, **tandai lokasi tempat tinggal pada peta**, dan jawab "
        "kuesioner gaya belajar VARK (6 indikator). Sistem akan menghitung metrik spasial "
        "komuter secara otomatis lalu memproyeksikan risiko keterlambatan studi."
    )

    left, right = st.columns([1.05, 1.0], gap="large")

    # ---------------- KIRI: input akademik, aktivitas, VARK ----------------
    with left:
        step_header(1, "Data akademik")
        n1, n2 = st.columns(2)
        with n1:
            nama = st.text_input("Nama lengkap", key="portal_nama", placeholder="Nama Anda")
        with n2:
            nim = st.text_input("NIM", key="portal_nim", max_chars=15, placeholder="8–15 digit")
        prodi = st.selectbox("Program Studi", PRODI_LIST)
        c1, c2 = st.columns(2)
        with c1:
            ipk = st.slider("IPK Saat Ini", 0.0, 4.0, 3.20, 0.01, help="IPK kumulatif terakhir (SIAKAD)")
        with c2:
            semester = st.slider(
                "Semester Saat Ini", 1, 6, 6, 1, key="portal_sem",
                on_change=_portal_on_semester_change,
                help="Simulasi dibatasi sampai semester 6.",
            )
        c3, c4 = st.columns(2)
        with c3:
            sks_max = 24 * semester
            sks_default = 20 * semester
            sks = st.slider(
                "Total SKS Ditempuh", 0, sks_max, sks_default, 1, key="portal_sks",
                help=f"SKS lulus; maksimum {sks_max} untuk semester {semester} (±24 SKS/semester).",
            )
        with c4:
            beasiswa = st.selectbox("Status Beasiswa", ["Tidak", "Ya"], help="KIP, Bidikmuda, prestasi, dsb.")

        step_header(2, "Aktivitas luar kampus")
        aktivitas = st.selectbox(
            "Intensitas organisasi / kerja sampingan",
            list(AKTIVITAS_LEVELS.keys()),
            index=1,
            help="Beban non-akademik harian yang menggerus waktu belajar mandiri",
        )

    # ---------------- KANAN: pin point lokasi + metrik spasial ----------------
    with right:
        step_header(3, "Lokasi tempat tinggal (pin point)")
        st.caption(
            "Klik pada peta untuk menandai lokasi tempat tinggal/kos Anda "
            "(atau geser pin). Jarak rute & durasi tempuh dihitung otomatis "
            "terhadap Kampus Fasilkom UNEJ."
        )

        if "pin" not in st.session_state:
            # default: ~3 km dari kampus agar peta langsung terisi
            st.session_state.pin = (CAMPUS_COORDS[0] + 0.018, CAMPUS_COORDS[1] - 0.012)

        # Hitung metrik + geometri rute lebih dulu agar garis rute tergambar
        # pada render yang sama, bukan satu rerun kemudian.
        pin_lat, pin_lon = st.session_state.pin
        spatial = compute_spatial_metrics(round(pin_lat, 5), round(pin_lon, 5))

        if HAS_FOLIUM:
            fmap = new_dark_map(CAMPUS_COORDS, zoom_start=13)
            folium.Marker(
                location=list(CAMPUS_COORDS),
                popup=CAMPUS_NAME,
                tooltip="Kampus (titik acuan)",
                icon=folium.Icon(color="blue", icon="graduation-cap", prefix="fa"),
            ).add_to(fmap)
            folium.Marker(
                location=list(st.session_state.pin),
                tooltip="Lokasi tempat tinggal Anda",
                draggable=False,
                icon=folium.Icon(color="red", icon="home", prefix="fa"),
            ).add_to(fmap)

            # garis rute kampus <-> tempat tinggal (polyline OSRM, atau garis
            # lurus bila layanan rute gagal)
            route_geom = spatial.get("geom_latlon") or []
            if len(route_geom) > 1:
                folium.PolyLine(
                    route_geom, color="#2DD4BF", weight=3, opacity=0.9
                ).add_to(fmap)

            for radius_km, color in ((2, "#5EEAD4"), (5, "#FBBF24"), (10, "#FB7185")):
                folium.Circle(
                    location=list(CAMPUS_COORDS),
                    radius=radius_km * 1000,
                    color=color, weight=1, opacity=0.55,
                    fill=False, dash_array="4 4",
                    tooltip=f"Radius {radius_km} km dari kampus",
                ).add_to(fmap)

            clicked = st_folium(
                fmap, height=340, use_container_width=True, key="pin_map",
                returned_objects=["last_clicked"],
            )
            last = getattr(clicked, "last_clicked", None) or (
                clicked.get("last_clicked") if isinstance(clicked, dict) else None
            )
            if last and (last["lat"], last["lng"]) != st.session_state.pin:
                st.session_state.pin = (float(last["lat"]), float(last["lng"]))
                st.rerun()
        else:
            st.warning("Paket peta belum terpasang. Instal `folium` & `streamlit-folium`, "
                       "atau gunakan input jarak/durasi manual di bawah.", icon="🗺️")

        # fallback/manual override bila layanan rute tidak tersedia
        manual = st.toggle("Sesuaikan metrik spasial secara manual", value=False)
        if manual:
            mc1, mc2 = st.columns(2)
            jarak_km = mc1.number_input("Jarak rute (km)", 0.0, 150.0, float(spatial["jarak_km"]), 0.5)
            durasi_menit = mc2.number_input("Durasi komuter harian (menit, PP)", 0.0, 300.0, float(spatial["durasi_menit"]), 5.0)
        else:
            jarak_km = spatial["jarak_km"]
            durasi_menit = spatial["durasi_menit"]

        mli = mobility_load_index(jarak_km, durasi_menit)
        kelas = mobility_class(mli)
        jam_mingguan = durasi_menit * 5 / 60
        sc1, sc2, sc3, sc4 = st.columns(4)
        sc1.metric("Jarak rute", f"{jarak_km:.1f} km")
        sc2.metric("Durasi", f"{durasi_menit:.0f} mnt")
        sc3.metric("Beban", f"{mli:.2f}")
        sc4.metric("Kelas", kelas)
        st.caption(
            f"Estimasi komuter **{jam_mingguan:.1f} jam/minggu** (5 hari kuliah). "
            f"Durasi = pulang-pergi harian. Kelas beban: <0.20 Ringan · 0.20–0.45 Sedang · ≥0.45 Berat."
        )
        st.caption(f"Sumber perhitungan: **{spatial['sumber']}** • koordinat pin "
                   f"`{pin_lat:.5f}, {pin_lon:.5f}`")

    # ---------------- Kuesioner VARK: satu soal per layar ----------------
    # Jawaban disimpan di session_state supaya tetap ada setiap kali Streamlit
    # melakukan rerun setelah pengguna menekan tombol navigasi.
    step_header(4, "Kuesioner gaya belajar VARK (6 indikator)")
    st.caption("Pilih satu jawaban yang paling menggambarkan diri Anda. Pertanyaan berikutnya akan muncul setelah Anda melanjutkan.")

    if "vark_answers" not in st.session_state:
        st.session_state.vark_answers = {}
    # buang jawaban dari versi instrumen lama (mis. 16 butir) yang masih
    # tertinggal di session_state setelah reload
    if any(k >= len(VARK_QUESTIONS) for k in st.session_state.vark_answers):
        st.session_state.vark_answers = {}
    if "vark_current" not in st.session_state:
        st.session_state.vark_current = 0

    answers = st.session_state.vark_answers
    current = int(np.clip(st.session_state.vark_current, 0, len(VARK_QUESTIONS) - 1))
    item = VARK_QUESTIONS[current]
    options = [(m, item["opts"][m]) for m in item["order"]]
    selected_before = answers.get(current)
    selected_index = next(
        (idx for idx, (modality, _) in enumerate(options) if modality == selected_before),
        None,
    )

    progress = len(answers) / len(VARK_QUESTIONS)
    progress_col, progress_label = st.columns([4, 1])
    with progress_col:
        st.progress(progress)
    with progress_label:
        st.markdown(
            f'<div class="ews-quiz-progress-label">{len(answers):02d} / {len(VARK_QUESTIONS):02d} selesai</div>',
            unsafe_allow_html=True,
        )

    with card("vark-form"):
        st.markdown(
            f'<div class="ews-quiz-kicker">PERTANYAAN {current + 1:02d} <span>·</span> pilih satu jawaban</div>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="ews-quiz-question">{item["q"]}</div>', unsafe_allow_html=True)
        choice = st.radio(
            "Pilihan jawaban",
            options=[m for m, _ in options],
            index=selected_index,
            format_func=lambda m, opts=dict(options): (
                f"{VARK_META.get(m, {}).get('icon', '•')}  {opts.get(m, m)}"
            ),
            key=f"vark_choice_{current}",
            label_visibility="collapsed",
        )
        if choice:
            answers[current] = choice

        nav_left, nav_right = st.columns([1, 1], gap="small")
        with nav_left:
            if current > 0 and st.button("← Sebelumnya", key="vark_prev", width="stretch"):
                st.session_state.vark_current = current - 1
                st.rerun()
        with nav_right:
            next_label = "Lihat hasil →" if current == len(VARK_QUESTIONS) - 1 else "Lanjut →"
            if st.button(next_label, key="vark_next", type="primary", width="stretch"):
                if not choice:
                    st.warning("Pilih satu jawaban terlebih dahulu untuk melanjutkan.")
                elif current < len(VARK_QUESTIONS) - 1:
                    st.session_state.vark_current = current + 1
                    st.rerun()

    completed = len(answers) == len(VARK_QUESTIONS)
    if completed:
        scores = score_vark(answers)
        p_type, dominant, _ = classify_vark_profile(scores)
        profile_str = vark_profile_string(p_type, dominant)

        step_header(5, "Ringkasan profil kognitif Anda")
        v1, v2, v3, v4, v5 = st.columns(5)
        v1.metric("Visual", scores["Visual"])
        v2.metric("Aural", scores["Aural"])
        v3.metric("Read/Write", scores["Read/Write"])
        v4.metric("Kinesthetic", scores["Kinesthetic"])
        v5.metric("Profil", p_type)
        st.caption(
            f"Profil kognitif: **{profile_str}** — "
            + " | ".join(f"{VARK_META[m]['icon']} {m}" for m in dominant)
        )
    else:
        scores = score_vark(answers)
        p_type, dominant, _ = classify_vark_profile(scores)
        profile_str = vark_profile_string(p_type, dominant)
        st.markdown(
            f'<div class="ews-quiz-awaiting">Jawab semua pertanyaan untuk melihat profil kognitif Anda. '
            f'<b>{len(VARK_QUESTIONS) - len(answers)} soal</b> masih tersisa.</div>',
            unsafe_allow_html=True,
        )

    st.divider()

    # ---------------- Tombol aksi utama ----------------
    nama_ok = len((nama or "").strip()) >= 3
    nim_ok = bool(re.fullmatch(r"\d{8,15}", (nim or "").strip()))
    analyze = st.button(
        "Jalankan analisis risiko studi",
        type="primary",
        width="stretch",
        disabled=not (completed and nama_ok and nim_ok),
    )

    if not completed:
        st.caption(
            f"Analisis akan tersedia setelah seluruh {len(VARK_QUESTIONS)} "
            "jawaban tersimpan."
        )
    elif not nama_ok or not nim_ok:
        st.caption("Lengkapi nama lengkap (minimal 3 karakter) dan NIM (8–15 digit) untuk menjalankan analisis.")

    if analyze:
        progressive_ratio = float(np.clip(sks / max(semester * 20, 1), 0.0, 1.2)) / 1.2
        feats = build_features(
            ipk=ipk, semester=semester, prog_sks_ratio=progressive_ratio,
            beasiswa=(beasiswa == "Ya"), aktivitas_int=AKTIVITAS_LEVELS[aktivitas],
            scores_vark=scores, dominant_vark=dominant[0] if dominant else "Visual",
            jarak_km=jarak_km, durasi_menit=durasi_menit,
        )
        with st.spinner("🧠 Menjalankan Two-Layer Soft-Voting Ensemble (SVM + Random Forest)..."):
            st.session_state.result = {
                "pred": predict_with_detail(feats),
                "profile": profile_str,
                "dominant": dominant,
                "scores": scores,
                "ipk": ipk, "sks": sks, "semester": semester, "beasiswa": beasiswa,
                "aktivitas": aktivitas, "prodi": prodi,
                "jarak_km": jarak_km, "durasi_menit": durasi_menit, "mli": mli,
                "kelas_beban": kelas,
                "nama": nama.strip(), "nim": nim.strip(),
                "feats": feats,
            }

        # Jejak eksekusi untuk reproduksibilitas; kegagalan DB tidak memblokir UI.
        # Nama/NIM sengaja tidak ditulis ke runs agar telemetri tetap anonim.
        try:
            pred = st.session_state.result["pred"]
            db.log_run({
                "ipk": ipk, "semester": semester, "sks": sks,
                "beasiswa": beasiswa == "Ya", "aktivitas": aktivitas,
                "jarak_km": jarak_km, "durasi_menit": durasi_menit,
                "scores": scores, "dominant": dominant[0] if dominant else None,
                "prediction": classify_risk(pred["risk_probability"]),
                "prob": pred["risk_probability"],
            })
        except Exception:
            pass

    # ---------------- Render hasil (persisten antar rerun) ----------------
    if "result" in st.session_state:
        render_student_result(st.session_state.result)


def render_student_result(res: dict):
    """Tampilkan hasil inferensi: badge risiko, breakdown voting, feedback."""
    pred = res["pred"]
    risk = pred["risk_probability"]
    status = classify_risk(risk)
    tone = RISK_COLORS[status]

    C.section(
        f"Hasil proyeksi risiko — {res.get('nama', 'Mahasiswa')}",
        f"soft-voting ensemble · {status}",
    )
    with card("result"):
        c1, c2 = st.columns([1, 1.35], gap="large")
        with c1:
            st.markdown(
                f"""
                <div style="padding:.1rem 0 .3rem;">
                    {C.badge_html(status)}
                    <div style="font-family:var(--mono);font-size:54px;line-height:1;
                                letter-spacing:-.045em;color:{tone};margin:.65rem 0 .15rem;">
                        {risk * 100:.0f}<span style="font-size:19px;color:var(--muted);">%</span>
                    </div>
                    <div style="font-size:9.5px;color:var(--dim);text-transform:uppercase;
                                letter-spacing:.14em;font-weight:700;">
                        probabilitas keterlambatan studi
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.caption(
                f"NIM **{res.get('nim', '-')}** • semester **{res['semester']}** • "
                f"{res['sks']} SKS • profil **{res['profile']}** • komuter "
                f"**{res['jarak_km']:.1f} km / {res['durasi_menit']:.0f} mnt** • "
                f"beban **{res['mli']:.2f}** ({res.get('kelas_beban', mobility_class(res['mli']))})"
            )
        with c2:
            C.panel_head("Komposisi soft-voting", "ambang 0.50")
            vote = pd.DataFrame(
                {
                    "komponen": ["SVM (RBF)", "Random Forest", "Soft-voting"],
                    "probabilitas": [pred["svm"], pred["rf"], risk],
                }
            )
            C.legend([("probabilitas risiko keterlambatan", SERIES[2])])
            charts.render(
                charts.hbar(
                    vote, "komponen", "probabilitas",
                    color_field="komponen",
                    color_map={
                        "SVM (RBF)": SERIES[2],
                        "Random Forest": SERIES[1],
                        "Soft-voting": ACCENT,
                    },
                    height=104, fmt=".2f", x_max=1.0, sort="none",
                )
            )
            st.caption(
                "P ≥ 0.50 → High Risk · 0.25–0.50 → Warning · < 0.25 → Safe. "
                "Hasil mengacu pada input saat tombol analisis dijalankan."
            )

    # Feedback personal
    C.section("Saran personal", "berdasarkan fitur yang paling berpengaruh")
    feedback = {
        "Safe": [
            "🎉 Profil studimu saat ini tergolong **aman** — pertahankan ritme belajar dan pola komuter.",
            f"📅 Jaga progres SKS ({res['sks']} SKS pada semester {res['semester']}) agar tetap sejalan dengan target 144 SKS + skripsi.",
        ],
        "Warning": [
            "⚠️ Terdapat beberapa sinyal yang perlu diantisipasi, namun masih **sangat bisa diperbaiki**.",
            f"🎯 Targetkan kenaikan IPK bertahap menuju ≥ 3.00 (saat ini {res['ipk']:.2f}).",
        ],
        "High Risk": [
            "🚨 Simulasi menunjukkan risiko tinggi. Jangan panik — **bertindak sekarang** sangat menentukan kelulusan tepat waktu.",
            "🧑‍🏫 Segera temui DPA/dosen wali untuk menyusun rencana pemulihan studi semester ini.",
        ],
    }   
    for line in feedback[status]:
        st.markdown(f"- {line}")

    # Tips berbasis fitur (kognitif + spasial + aktivitas)
    tips = []
    s = res["scores"]
    dom = res["dominant"]
    if res["ipk"] < 3.0:
        tips.append("📚 Prioritaskan dua mata kuliah dengan nilai terendah; ikuti tutor sebaya atau kelompok belajar intensif.")
    if res["sks"] < res["semester"] * 16:
        tips.append("🗓️ Progres SKS di bawah ekspektasi — pertimbangkan semester pendek atau perbaikan Rencana Studi.")
    if "Kinesthetic" in dom:
        tips.append("🖐️ Gaya belajar kinesthetic: pilih mata kuliah berbasis proyek/lab dan pelajari materi lewat praktik langsung.")
    if "Visual" in dom:
        tips.append("👁️ Gaya belajar visual: buat mind-map/diagram alur tiap materi; minta slide visual dari dosen.")
    if "Aural" in dom:
        tips.append("👂 Gaya belajar aural: rekam penjelasan dosen, ulang secara lisan, dan aktif di sesi diskusi.")
    if "Read/Write" in dom:
        tips.append("📖 Gaya belajar read/write: rangkum materi dengan metode Cornell notes sebelum ujian.")
    if res["durasi_menit"] >= 90:
        tips.append("🏠 Komuter sangat berat — pertimbangkan kost/asrama dekat kampus atau kuliah terpadu 3–4 hari per minggu.")
    elif res["durasi_menit"] >= 60:
        tips.append("🚌 Durasi komuter tinggi — manfaatkan waktu perjalanan untuk membaca/audio pembelajaran, atau atur carpool.")
    if res["jarak_km"] >= 15:
        tips.append("🗺️ Jarak rute jauh — hindari jadwal kelas terpencar; ajukan penjadwalan kelas berurutan pada hari yang sama.")
    if res["aktivitas"] in ("Sedang (10-20 jam/minggu)", "Berat (> 20 jam/minggu)"):
        tips.append("⚖️ Beban organisasi/kerja padat — negosiasikan ulang jam kegiatan agar tidak menabrak waktu belajar mandiri.")
    if res["beasiswa"] == "Tidak" and res["ipk"] >= 3.0:
        tips.append("💰 IPK-mu memenuhi syarat — cek alur pendaftaran beasiswa prestasi di BKSA Fasilkom.")

    C.section("Tips berdasarkan profil Anda")
    for t in tips[:6]:
        st.markdown(f"- {t}")

    st.caption("⚠️ Hasil ini adalah simulasi edukatif berbasis prototipe penelitian, bukan keputusan akademik resmi.")


# =========================================================
# 11. FORMULIR RESPONDEN (?form=1) — pengganti Google Form
# =========================================================
INSTRUMENT_VERSION = "vark-6/2026-3"
RF_STEPS = ["Persetujuan", "Identitas", "Aktivitas", "Lokasi", "VARK", "Kirim"]


def _admin_pin():
    try:
        return str(st.secrets["admin"]["pin"])
    except Exception:
        return None


def _idx(options, value, default=None):
    """Index opsi untuk widget; None bila nilai lama tidak ada."""
    try:
        return options.index(value)
    except (ValueError, TypeError):
        return default


def _rf_shell(step: int, done: bool = False):
    """Header formulir: identitas penelitian + stepper bernomor."""
    total = len(RF_STEPS)
    done = done or step >= total
    steps = "".join(
        '<div class="rf-step '
        + ("is-done" if done or i < step else "is-active" if i == step else "")
        + '"><span class="rf-step-node">'
        + ("✓" if done or i < step else f"{i + 1:02d}")
        + f'</span> <span class="rf-step-label">{html.escape(label)}</span></div>'
        for i, label in enumerate(RF_STEPS)
    )
    fill = 100 if done else step / (total - 1) * 100
    current = total if done else step + 1
    meta = "Selesai" if done else f"Langkah {current}<b>/{total}</b>"
    st.markdown(
        '<div class="ews-form-page"></div>'
        '<div class="rf-head">'
        '<div class="rf-brand"><span class="rf-mark">EWS</span>'
        '<div class="rf-brandtext"><span class="rf-kicker">Survei alumni · Fasilkom UNEJ</span> '
        '<span class="rf-title">Kuesioner Penelitian</span></div></div>'
        '<div class="rf-headmeta"><span class="rf-duration">±6 menit</span> '
        f'<span class="rf-meta">{meta}</span></div>'
        '</div>'
        f'<div class="rf-steps" role="progressbar" aria-label="Langkah {current} dari {total}" '
        f'aria-valuemin="1" aria-valuemax="{total}" aria-valuenow="{current}">'
        f'<span class="rf-steps-track"><i style="width:{fill:.1f}%"></i></span>'
        f'{steps}</div>',
        unsafe_allow_html=True,
    )


def _rf_lead(title: str, desc: str):
    step = max(0, min(int(st.session_state.get("rf_step", 0)), len(RF_STEPS) - 1))
    st.markdown(
        f'<div class="rf-lead"><div class="rf-kicker"><b>Bagian {step + 1:02d}</b> '
        f'<i></i> {html.escape(RF_STEPS[step])}</div>'
        f'<h1>{html.escape(title)}</h1><p>{html.escape(desc)}</p></div>',
        unsafe_allow_html=True,
    )


def render_research_form():
    """Formulir pengambilan data penelitian, tanpa sidebar/topbar."""
    ss = st.session_state
    ss.setdefault("rf_step", 0)
    if "rf_started" not in ss:
        ss.rf_started = time.time()

    if ss.get("rf_done"):
        _rf_shell(len(RF_STEPS), done=True)
        with card("form-done"):
            st.markdown(
                '<div class="rf-done"><div class="rf-done-seal">✓</div>'
                '<div class="rf-done-kicker">Jawaban tersimpan</div>'
                '<h2>Terima kasih atas partisipasi Anda</h2>'
                '<p>Simpan kode responden berikut bila panitia meminta verifikasi.</p>'
                '<div class="rf-codebox"><span>Kode responden</span>'
                f'<b class="rf-code">{html.escape(str(ss.rf_done))}</b></div>'
                '<p class="rf-done-note">Halaman ini boleh ditutup. Pengisian ulang dengan '
                'NIM yang sama akan memperbarui jawaban sebelumnya.</p></div>',
                unsafe_allow_html=True,
            )
        return

    step = max(0, min(int(ss.rf_step), len(RF_STEPS) - 1))
    _rf_shell(step)

    # ---------------- 0. Persetujuan ----------------
    if step == 0:
        _rf_lead(
            "Persetujuan partisipasi",
            "Pengisian sekitar 5–7 menit. Baca ringkasan penelitian berikut "
            "sebelum melanjutkan.",
        )
        with card("form-consent"):
            c_main, c_side = st.columns([1.7, 1], gap="medium")
            with c_main:
                st.markdown(
                    '<div class="rf-copy"><h3>Tujuan penelitian</h3>'
                    '<p>Penelitian memetakan hubungan gaya belajar (VARK), beban komuter, '
                    'dan aktivitas luar kampus selama kuliah terhadap ketepatan waktu '
                    'kelulusan. Hasil analisis dilaporkan secara agregat untuk skripsi '
                    'EWS Kelulusan Fasilkom UNEJ.</p>'
                    '<h3>Yang perlu Anda ketahui</h3>'
                    '<ul class="rf-list">'
                    '<li>Responden adalah <b>alumni Fasilkom UNEJ</b>; isi data kondisi '
                    '<b>saat lulus</b>.</li>'
                    '<li>Nama dan NIM disimpan <b>hanya</b> untuk mencegah pengisian ganda.</li>'
                    '<li>Identitas tidak dipublikasikan dalam bentuk apa pun.</li>'
                    '<li>Anda boleh berhenti kapan saja tanpa konsekuensi akademik.</li>'
                    '<li>Refresh halaman di tengah pengisian akan menghapus progres.</li></ul>'
                    '</div>',
                    unsafe_allow_html=True,
                )
            with c_side:
                st.markdown(
                    '<div class="rf-side-title">Sekilas</div>'
                    '<div class="rf-facts rf-facts-side">'
                    '<div><span>Durasi</span><b>±6 menit</b></div>'
                    '<div><span>Bagian</span><b>6 langkah</b></div>'
                    '<div><span>Hasil</span><b>Agregat &amp; anonim</b></div>'
                    '</div>',
                    unsafe_allow_html=True,
                )
            ok = st.checkbox("Saya sudah membaca dan setuju berpartisipasi.", key="rf_consent")
        if not ok:
            st.caption("Centang persetujuan untuk mengaktifkan tombol.")
        if st.button("Mulai mengisi", type="primary", width="stretch", disabled=not ok):
            ss.rf_step = 1
            st.rerun()
        return

    # ---------------- 1. Identitas & akademik ----------------
    if step == 1:
        _rf_lead(
            "Data diri & akademik",
            "Isi sesuai kondisi Anda saat dinyatakan lulus, bukan kondisi saat ini.",
        )
        saved = ss.get("rf_data", {})
        with card("form-ident"):
            st.markdown(
                '<div class="rf-group"><span>01</span><b>Identitas</b>'
                '<i>nama sesuai ijazah</i></div>',
                unsafe_allow_html=True,
            )
            c1, c2 = st.columns(2)
            c1.text_input("Nama lengkap", value=saved.get("nama", ""), key="rf_nama", placeholder="Sesuai ijazah")
            c2.text_input("NIM", value=saved.get("nim", ""), key="rf_nim", max_chars=15, placeholder="8–15 digit")
            st.markdown(
                '<div class="rf-group"><span>02</span><b>Riwayat akademik</b>'
                '<i>kondisi saat lulus</i></div>',
                unsafe_allow_html=True,
            )
            c3, c4 = st.columns(2)
            c3.selectbox("Program Studi", PRODI_LIST, index=_idx(PRODI_LIST, saved.get("prodi"), 0), key="rf_prodi")
            # Responden adalah alumni, jadi angkatan dibatasi 2017–2021.
            angkatan_opts = list(range(2017, 2022))
            c4.selectbox("Angkatan", angkatan_opts, index=_idx(angkatan_opts, saved.get("angkatan"), 4), key="rf_angkatan")
            c5, c6 = st.columns(2)
            c5.slider(
                "Semester saat lulus", 6, 16, int(saved.get("semester") or 8),
                key="rf_semester",
                help="Semester ke- saat dinyatakan lulus. 8 = 4 tahun, 10 = 5 tahun.",
            )
            beasiswa_opts = ["Tidak", "Ya"]
            c6.selectbox(
                "Pernah menerima beasiswa?", beasiswa_opts,
                index=_idx(beasiswa_opts, saved.get("beasiswa"), 0), key="rf_beasiswa",
            )
            c7, c8 = st.columns(2)
            c7.slider("IPK saat lulus", 0.0, 4.0, float(saved.get("ipk") or 3.20), 0.01, key="rf_ipk")
            c8.slider("Total SKS lulus", 0, 200, int(saved.get("sks") or 144), 1, key="rf_sks")
            st.markdown(
                '<div class="rf-note">Kirim ulang dengan NIM yang sama akan '
                'memperbarui jawaban sebelumnya.</div>',
                unsafe_allow_html=True,
            )

        b1, b2 = st.columns([1, 1.6], gap="small")
        if b1.button("← Kembali", key="rf_back_1", width="stretch"):
            ss.rf_step = 0
            st.rerun()
        if b2.button("Lanjut →", key="rf_next_1", type="primary", width="stretch"):
            nama = (ss.get("rf_nama") or "").strip()
            nim = (ss.get("rf_nim") or "").strip()
            if len(nama) < 3:
                st.error("Nama minimal 3 karakter.")
            elif not re.fullmatch(r"\d{8,15}", nim):
                st.error("NIM harus 8–15 digit angka.")
            else:
                # Salin ke kunci non-widget: Streamlit menghapus state widget
                # yang tidak dirender lagi pada langkah berikutnya.
                ss.rf_data = {
                    "nama": nama, "nim": nim,
                    "prodi": ss.get("rf_prodi"), "angkatan": ss.get("rf_angkatan"),
                    "semester": ss.get("rf_semester"), "ipk": ss.get("rf_ipk"),
                    "sks": ss.get("rf_sks"), "beasiswa": ss.get("rf_beasiswa"),
                }
                ss.rf_step = 2
                st.rerun()
        return

    # ---------------- 2. Aktivitas ----------------
    if step == 2:
        _rf_lead(
            "Aktivitas di luar kampus",
            "Pilih intensitas organisasi atau kerja sampingan yang paling mendekati "
            "kebiasaan Anda selama kuliah.",
        )
        akt_opts = list(AKTIVITAS_LEVELS.keys())
        saved_akt = (ss.get("rf_data") or {}).get("aktivitas")
        with card("form-activity"):
            st.radio(
                "Intensitas organisasi / kerja sampingan",
                akt_opts,
                index=_idx(akt_opts, saved_akt),
                key="rf_aktivitas",
                help="Beban non-akademik harian yang menggerus waktu belajar mandiri.",
                width="stretch",
            )
        b1, b2 = st.columns([1, 1.6], gap="small")
        if b1.button("← Kembali", key="rf_back_2", width="stretch"):
            ss.rf_step = 1
            st.rerun()
        if b2.button("Lanjut →", key="rf_next_2", type="primary", width="stretch"):
            if not ss.get("rf_aktivitas"):
                st.error("Pilih salah satu tingkat aktivitas.")
            else:
                data = dict(ss.get("rf_data") or {})
                data["aktivitas"] = ss.get("rf_aktivitas")
                ss.rf_data = data
                ss.rf_step = 3
                st.rerun()
        return

    # ---------------- 3. Lokasi ----------------
    if step == 3:
        _rf_lead(
            "Lokasi tempat tinggal",
            "Tandai lokasi kos atau tempat tinggal Anda selama kuliah. Jarak rute dan "
            "durasi tempuh ke kampus dihitung otomatis.",
        )
        ss.setdefault("rf_pin", (CAMPUS_COORDS[0] + 0.018, CAMPUS_COORDS[1] - 0.012))

        # Hitung lebih dulu: geometri rute dipakai untuk menggambar polyline
        # pada render yang sama.
        pin_lat, pin_lon = ss.rf_pin
        spatial = compute_spatial_metrics(round(pin_lat, 5), round(pin_lon, 5))
        ss.rf_spatial = spatial
        route_geom = spatial.get("geom_latlon") or []

        with card("form-loc"):
            if HAS_FOLIUM:
                fmap = new_dark_map(CAMPUS_COORDS, zoom_start=13)
                folium.Marker(
                    location=list(CAMPUS_COORDS), popup=CAMPUS_NAME,
                    tooltip="Kampus (titik acuan)",
                    icon=folium.Icon(color="blue", icon="graduation-cap", prefix="fa"),
                ).add_to(fmap)
                folium.Marker(
                    location=list(ss.rf_pin), tooltip="Lokasi tempat tinggal Anda",
                    icon=folium.Icon(color="red", icon="home", prefix="fa"),
                ).add_to(fmap)
                # garis rute kampus <-> tempat tinggal
                if len(route_geom) > 1:
                    folium.PolyLine(
                        route_geom, color="#2DD4BF", weight=3, opacity=0.9
                    ).add_to(fmap)
                clicked = st_folium(
                    fmap, height=320, use_container_width=True, key="rf_map",
                    returned_objects=["last_clicked"],
                )
                last = getattr(clicked, "last_clicked", None) or (
                    clicked.get("last_clicked") if isinstance(clicked, dict) else None
                )
                if last and (float(last["lat"]), float(last["lng"])) != ss.rf_pin:
                    ss.rf_pin = (float(last["lat"]), float(last["lng"]))
                    st.rerun()
                st.caption("Klik peta untuk memindahkan pin ke lokasi tempat tinggal/kos.")
            else:
                c1, c2 = st.columns(2)
                lat = c1.number_input("Latitude", -90.0, 90.0, float(ss.rf_pin[0]), format="%.5f")
                lon = c2.number_input("Longitude", -180.0, 180.0, float(ss.rf_pin[1]), format="%.5f")
                ss.rf_pin = (lat, lon)
                pin_lat, pin_lon = ss.rf_pin
                spatial = compute_spatial_metrics(round(pin_lat, 5), round(pin_lon, 5))
                ss.rf_spatial = spatial

            s1, s2, s3 = st.columns(3)
            s1.metric("Jarak rute", f"{spatial['jarak_km']:.1f} km")
            s2.metric("Durasi harian", f"{spatial['durasi_menit']:.0f} mnt")
            s3.metric("Beban mobilitas", f"{spatial['mobility_load_index']:.2f}")
            st.caption(
                f"Sumber: **{spatial['sumber']}** · koordinat `{pin_lat:.5f}, {pin_lon:.5f}`"
            )
            st.checkbox(
                "Lokasi di atas sudah sesuai tempat tinggal saya saat kuliah.",
                key="rf_loc_ok",
            )

        b1, b2 = st.columns([1, 1.6], gap="small")
        if b1.button("← Kembali", key="rf_back_3", width="stretch"):
            ss.rf_step = 2
            st.rerun()
        if b2.button("Lanjut →", key="rf_next_3", type="primary", width="stretch",
                     disabled=not ss.get("rf_loc_ok")):
            if not ss.get("rf_loc_ok"):
                st.error("Centang konfirmasi lokasi sebelum melanjutkan.")
            else:
                ss.rf_step = 4
                st.rerun()
        return

    # ---------------- 4. VARK 6 indikator: satu soal per layar ----------------
    if step == 4:
        _rf_lead(
            "Gaya belajar (VARK)",
            "Pilih satu pernyataan yang paling menggambarkan diri Anda pada setiap "
            "indikator. Tidak ada jawaban benar atau salah.",
        )
        answers = dict(ss.get("rf_answers") or {})
        total = len(VARK_QUESTIONS)
        idx = max(0, min(int(ss.get("rf_vark_idx", 0)), total - 1))
        item = VARK_QUESTIONS[idx]
        options = [(m, item["opts"][m]) for m in item["order"]]
        modalities = [m for m, _ in options]

        answered = sum(1 for i in range(total) if answers.get(i))
        st.markdown(
            '<div class="rf-qhead">'
            f'<div class="rf-qprog"><span style="width:{answered / total * 100:.0f}%"></span></div>'
            f'<div class="rf-qcount"><b>{idx + 1:02d}</b> / {total:02d}'
            f'<span>{answered} terjawab</span></div></div>',
            unsafe_allow_html=True,
        )

        with card("vark-form"):
            st.markdown(
                f'<span class="rf-qno">{idx + 1:02d}</span>'
                f'<div class="rf-qkicker">Indikator {idx + 1:02d} dari {total:02d}</div>'
                f'<div class="rf-question">{html.escape(item["q"])}</div>',
                unsafe_allow_html=True,
            )
            choice = st.radio(
                "Pilihan jawaban",
                modalities,
                index=_idx(modalities, answers.get(idx)),
                format_func=lambda m, opts=dict(options): opts.get(m, m),
                key=f"rf_vark_{idx}",
                label_visibility="collapsed",
                width="stretch",
            )

        b1, b2 = st.columns([1, 1.6], gap="small")
        if b1.button("← Sebelumnya", key="rf_vark_prev", width="stretch"):
            answers[idx] = choice or answers.get(idx)
            ss.rf_answers = answers
            if idx == 0:
                ss.rf_step = 3          # kembali ke langkah lokasi
            else:
                ss.rf_vark_idx = idx - 1
            st.rerun()
        last = idx == total - 1
        if b2.button(
            "Tinjau jawaban →" if last else "Lanjut →",
            key="rf_vark_next", type="primary", width="stretch",
        ):
            if not choice:
                st.error("Pilih satu jawaban terlebih dahulu untuk melanjutkan.")
            else:
                answers[idx] = choice
                ss.rf_answers = answers
                if last:
                    ss.rf_step = 5
                else:
                    ss.rf_vark_idx = idx + 1
                st.rerun()
        return

    # ---------------- 5. Tinjau & kirim ----------------
    if step == 5:
        _rf_lead(
            "Tinjau jawaban",
            "Periksa ringkasan berikut sebelum dikirim. Anda masih bisa kembali "
            "untuk memperbaiki isian.",
        )
        data = ss.get("rf_data") or {}
        answers = {
            k: v for k, v in (ss.get("rf_answers") or {}).items()
            if k < len(VARK_QUESTIONS)
        }
        if not data.get("nim") or len(answers) < len(VARK_QUESTIONS):
            st.warning("Data langkah sebelumnya tidak lengkap. Ulangi dari langkah identitas.")
            if st.button("Kembali ke langkah identitas", type="primary"):
                ss.rf_step = 1
                st.rerun()
            return

        scores = score_vark(answers)
        p_type, dominant, _ = classify_vark_profile(scores)
        profile = vark_profile_string(p_type, dominant)
        spatial = ss.get("rf_spatial") or compute_spatial_metrics(*ss.rf_pin)

        def rv(label, value):
            return (
                '<div class="rf-review-row">'
                f'<span>{label}</span><b>{html.escape(str(value))}</b></div>'
            )

        with card("form-review"):
            st.markdown(
                '<div class="rf-review-head"><span>Ringkasan data</span>'
                f'<b>{len(answers)}/{len(VARK_QUESTIONS)} indikator VARK</b></div>'
                '<div class="rf-review">'
                + rv("Nama / NIM", f"{data['nama']} · {data['nim']}")
                + rv("Program studi", data.get("prodi", ""))
                + rv(
                    "Angkatan / semester lulus",
                    f"{data.get('angkatan', '')} / {data.get('semester', '')}",
                )
                + rv("IPK saat lulus", f"{float(data.get('ipk') or 0):.2f}")
                + rv("Total SKS lulus", data.get("sks", 0))
                + rv("Pernah menerima beasiswa", data.get("beasiswa", ""))
                + rv("Aktivitas luar kampus", data.get("aktivitas", ""))
                + rv("Koordinat tempat tinggal", f"{ss.rf_pin[0]:.5f}, {ss.rf_pin[1]:.5f}")
                + rv("Jarak rute / durasi", f"{spatial['jarak_km']:.1f} km / {spatial['durasi_menit']:.0f} menit")
                + '</div>'
                + '<div class="rf-review-vark">'
                f'<span>Profil gaya belajar</span><b>{html.escape(profile)}</b>'
                f'<div class="rf-vark-scores">V {scores["Visual"]} · A {scores["Aural"]} '
                f'· R {scores["Read/Write"]} · K {scores["Kinesthetic"]}</div></div>',
                unsafe_allow_html=True,
            )
        confirm = st.checkbox("Data di atas sudah benar dan boleh disimpan.", key="rf_confirm")

        b1, b2 = st.columns([1, 1.6], gap="small")
        if b1.button("← Kembali", key="rf_back_5", width="stretch"):
            ss.rf_step = 4
            ss.rf_vark_idx = len(VARK_QUESTIONS) - 1
            st.rerun()
        if b2.button("Kirim jawaban", key="rf_submit", type="primary",
                     width="stretch", disabled=not confirm):
            rec = {
                "nim": data["nim"],
                "nama": data["nama"],
                "prodi": data.get("prodi"),
                "angkatan": data.get("angkatan"),
                "semester": data.get("semester"),
                "ipk": data.get("ipk"),
                "sks": data.get("sks"),
                "beasiswa": data.get("beasiswa") == "Ya",
                "aktivitas": data.get("aktivitas"),
                "lat": ss.rf_pin[0], "lon": ss.rf_pin[1],
                "jarak_km": spatial["jarak_km"], "durasi_menit": spatial["durasi_menit"],
                "answers": answers,
                "vark_v": scores["Visual"], "vark_a": scores["Aural"],
                "vark_r": scores["Read/Write"], "vark_k": scores["Kinesthetic"],
                "vark_profile": profile,
                "vark_dominant": dominant[0] if dominant else None,
                "instrument_version": INSTRUMENT_VERSION,
                "duration_seconds": int(max(time.time() - ss.rf_started, 0)),
            }
            try:
                kode = db.save_response(rec)
                try:
                    db.log_event("form_submit", step=5, payload={"kode": kode})
                except Exception:
                    pass
                ss.rf_done = kode
                st.rerun()
            except Exception as exc:
                st.error(f"Gagal menyimpan: {exc}. Jawaban masih ada di halaman ini — coba kirim lagi.")
        return


# =========================================================
# 12. TAB PENELITI — data responden di Dashboard DPA
# =========================================================
def _xlsx_bytes(frame: pd.DataFrame) -> bytes:
    buf = BytesIO()
    frame.to_excel(buf, index=False)
    return buf.getvalue()


def render_respondent_tab():
    C.section("Data responden", "formulir penelitian")
    pin = _admin_pin()
    if not pin:
        st.warning(
            "PIN peneliti belum diatur. Tambahkan `[admin]` dengan `pin = \"...\"` "
            "di `.streamlit/secrets.toml` (lokal) atau di Secrets app (Streamlit Cloud)."
        )
        return

    if not st.session_state.get("admin_ok"):
        entered = st.text_input("PIN peneliti", type="password", key="admin_pin_input")
        if st.button("Buka data responden", type="primary"):
            if hmac.compare_digest(entered, pin):
                st.session_state.admin_ok = True
                st.rerun()
            else:
                st.error("PIN salah.")
        return

    try:
        df = db.read_df("SELECT * FROM responses ORDER BY updated_at DESC")
    except Exception as exc:
        st.error(f"Gagal membaca database: {exc}")
        return

    if df.empty:
        empty_state("📭", "Belum ada responden", "Bagikan tautan `?form=1` ke calon responden.")
        return

    m1, m2, m3 = st.columns(3, gap="small")
    m1.metric("Responden", f"{len(df):,}")
    m2.metric("Submit terakhir", str(df["updated_at"].max())[:16])
    m3.metric("VARK lengkap", f"{int(df['vark_json'].notna().sum()):,}")

    with card("respondent-vark"):
        C.panel_head("Sebaran modalitas dominan", "VARK")
        counts = df["vark_dominant"].fillna("-").value_counts().rename_axis("modalitas").reset_index(name="jumlah")
        charts.render(charts.hbar(counts, "modalitas", "jumlah", color=SERIES[1], height=180, fmt=",.0f"))

    raw = df.copy()
    anon = raw.drop(columns=[c for c in ("nama", "nim") if c in raw.columns])
    st.dataframe(anon, width="stretch", height=300, hide_index=True)
    c1, c2 = st.columns(2, gap="small")
    c1.download_button(
        "⬇️ Ekspor anonim (xlsx)", data=_xlsx_bytes(anon),
        file_name="responden_anonim.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    c2.download_button(
        "⬇️ Ekspor lengkap — berisi nama & NIM", data=_xlsx_bytes(raw),
        file_name="responden_lengkap.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    with st.expander("Log aktivitas terakhir", expanded=False):
        try:
            ev = db.read_df("SELECT ts, kind, step, session_id FROM events ORDER BY id DESC LIMIT 100")
            st.dataframe(ev, width="stretch", height=280, hide_index=True)
        except Exception as exc:
            st.error(f"Gagal membaca log: {exc}")


# =========================================================
# 13. ROUTER
# =========================================================
if FORM_MODE:
    render_research_form()
elif role == "1. Dashboard DPA / Akademik":
    render_dashboard_dpa()
else:
    render_student_portal()

if not FORM_MODE:
    st.divider()
    st.caption(
        "EWS Kelulusan Fasilkom UNEJ • Prediksi Ketepatan Kelulusan Mahasiswa Berbasis "
        "Gaya Belajar dan Faktor Spasial Menggunakan Ensemble Learning • Prototipe Streamlit"
    )
