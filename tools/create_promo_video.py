from __future__ import annotations

import math
import os
import random
import struct
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "output"
FRAME_DIR = OUT_DIR / "promo_frames_15"
OUT_DIR.mkdir(exist_ok=True)
FRAME_DIR.mkdir(exist_ok=True)

W, H = 1080, 1920
FPS = 15
TOTAL = 15.0

BG = "#08090B"
SURFACE = "#0F1115"
SURFACE2 = "#15181E"
LINE = "#1E232A"
TEXT = "#E8EBF0"
MUTED = "#8A93A0"
DIM = "#5C6572"
TEAL = "#2DD4BF"
TEAL2 = "#5EEAD4"
PINK = "#F472B6"
PURPLE = "#A78BFA"
YELLOW = "#FBBF24"
GREEN = "#34D399"
ROSE = "#FB7185"


def font(size: int, mono: bool = False, bold: bool = False):
    candidates = []
    if mono:
        candidates += [r"C:\Windows\Fonts\CascadiaMono.ttf", r"C:\Windows\Fonts\consolab.ttf"]
    elif bold:
        candidates += [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
    else:
        candidates += [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F = lambda s: font(s, False, False)
FB = lambda s: font(s, False, True)
FM = lambda s: font(s, True, False)


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def alpha_color(hex_color: str, a: int):
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4)) + (a,)


def rounded(draw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def text_center(draw, xy, s, f, fill=TEXT):
    box = draw.textbbox((0, 0), s, font=f)
    draw.text((xy[0] - (box[2] - box[0]) / 2, xy[1] - (box[3] - box[1]) / 2), s, font=f, fill=fill)


def wrap(draw, s, f, max_width):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=f)[2] <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def label(draw, x, y, s, color=TEAL, size=22):
    draw.text((x, y), s.upper(), font=FM(size), fill=color)


def base(t):
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    # soft teal glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -250, 1150, 850), fill=alpha_color(TEAL, 42))
    glow = glow.filter(ImageFilter.GaussianBlur(130))
    im = Image.alpha_composite(im, glow)
    d = ImageDraw.Draw(im)
    # subtle grid
    for x in range(40, W, 80):
        d.line((x, 0, x, H), fill=(18, 23, 28), width=1)
    for y in range(40, H, 80):
        d.line((0, y, W, y), fill=(18, 23, 28), width=1)
    d.text((64, 70), "EWS KELULUSAN", font=FM(20), fill=DIM)
    d.ellipse((64, 116, 76, 128), fill=TEAL)
    d.text((88, 103), "FASILKOM UNEJ", font=FB(21), fill=TEXT)
    d.text((64, 1800), "PREDIKSI • INSIGHT • INTERVENSI", font=FM(16), fill=DIM)
    d.text((905, 1800), f"{t:04.1f}s", font=FM(16), fill=DIM)
    return im


def draw_dashboard(d, y, scale=1.0):
    x, w = 58, 964
    rounded(d, (x, y, x + w, y + 890), 24, SURFACE, LINE, 2)
    d.rectangle((x, y, x + w, y + 76), fill="#0C0F14")
    d.ellipse((x + 28, y + 29, x + 40, y + 41), fill=TEAL)
    d.text((x + 55, y + 22), "DASHBOARD / MONITORING", font=FM(18), fill=MUTED)
    rounded(d, (x + 650, y + 18, x + 920, y + 56), 10, SURFACE2, LINE)
    d.text((x + 675, y + 27), "LIVE • DATA TERKINI", font=FM(15), fill=TEAL)
    # KPI tiles
    tiles = [("TOTAL MAHASISWA", "428", TEAL), ("RISIKO TINGGI", "12%", ROSE), ("SAFE", "68%", GREEN)]
    for i, (a, b, c) in enumerate(tiles):
        tx = x + 30 + i * 303
        rounded(d, (tx, y + 108, tx + 275, y + 228), 16, SURFACE2, LINE)
        d.text((tx + 20, y + 128), a, font=FM(14), fill=DIM)
        d.text((tx + 20, y + 162), b, font=FM(38), fill=c)
    # chart panel
    rounded(d, (x + 30, y + 260, x + 585, y + 560), 16, SURFACE2, LINE)
    d.text((x + 55, y + 286), "TREN RISIKO KELULUSAN", font=FM(15), fill=MUTED)
    pts = []
    for i in range(9):
        px = x + 55 + i * 56
        py = y + 500 - int(85 * math.sin(i * .65) - i * 7)
        pts.append((px, py))
    for gy in range(y + 350, y + 501, 50):
        d.line((x + 55, gy, x + 550, gy), fill=LINE, width=1)
    d.line(pts, fill=TEAL, width=5, joint="curve")
    for px, py in pts:
        d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=TEAL2)
    # risk distribution
    rounded(d, (x + 615, y + 260, x + 934, y + 560), 16, SURFACE2, LINE)
    d.text((x + 642, y + 286), "STATUS RISIKO", font=FM(15), fill=MUTED)
    for i, (name, val, col) in enumerate([("SAFE", 68, GREEN), ("WARNING", 20, YELLOW), ("HIGH RISK", 12, ROSE)]):
        yy = y + 360 + i * 56
        d.text((x + 642, yy), name, font=FM(14), fill=col)
        d.text((x + 855, yy), f"{val}%", font=FM(14), fill=TEXT)
        rounded(d, (x + 642, yy + 25, x + 900, yy + 35), 5, LINE)
        rounded(d, (x + 642, yy + 25, x + 642 + int(2.58 * val), yy + 35), 5, col)
    # intervention card
    rounded(d, (x + 30, y + 600, x + 934, y + 840), 16, "#10201F", "#1B4C48")
    d.text((x + 55, y + 628), "EARLY ACTION", font=FM(15), fill=TEAL)
    d.text((x + 55, y + 668), "Temukan sinyal sebelum terlambat.", font=FB(27), fill=TEXT)
    d.text((x + 55, y + 715), "Profil gaya belajar + data akademik + faktor spasial", font=F(18), fill=MUTED)
    rounded(d, (x + 55, y + 767, x + 300, y + 816), 12, TEAL)
    d.text((x + 82, y + 781), "LIHAT DETAIL →", font=FM(16), fill="#04211E")


def draw_vark(d, y):
    x = 58
    rounded(d, (x, y, x + 964, y + 640), 24, SURFACE, LINE, 2)
    d.text((x + 36, y + 34), "PROFIL GAYA BELAJAR", font=FM(18), fill=MUTED)
    d.text((x + 36, y + 74), "VARK", font=FB(58), fill=TEXT)
    d.text((x + 210, y + 94), "Visual • Aural • Read/Write • Kinesthetic", font=F(18), fill=MUTED)
    data = [("VISUAL", 72, TEAL), ("AURAL", 56, PINK), ("READ / WRITE", 44, PURPLE), ("KINESTHETIC", 64, YELLOW)]
    for i, (name, val, col) in enumerate(data):
        yy = y + 195 + i * 84
        d.text((x + 40, yy), name, font=FM(15), fill=col)
        rounded(d, (x + 240, yy + 2, x + 890, yy + 25), 10, LINE)
        rounded(d, (x + 240, yy + 2, x + 240 + val * 8, yy + 25), 10, col)
        d.text((x + 900, yy - 2), str(val), font=FM(16), fill=TEXT)
    rounded(d, (x + 36, y + 535, x + 928, y + 585), 12, "#10201F", "#1B4C48")
    d.text((x + 62, y + 550), "REKOMENDASI: belajar berbasis visual + praktik langsung", font=F(18), fill=TEAL2)


def draw_result(d, y, progress):
    x = 58
    rounded(d, (x, y, x + 964, y + 610), 24, SURFACE, LINE, 2)
    label(d, x + 38, y + 34, "HASIL SIMULASI", TEAL, 17)
    d.text((x + 38, y + 78), "Prediksi ketepatan kelulusan", font=FB(30), fill=TEXT)
    # donut
    cx, cy, r = x + 245, y + 330, 150
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=LINE, width=35)
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + int(360 * progress), fill=TEAL, width=35)
    text_center(d, (cx, cy - 10), f"{int(progress * 100)}%", FM(58), TEAL2)
    text_center(d, (cx, cy + 55), "PROBABILITAS SAFE", FM(14), MUTED)
    # insight list
    insights = [("SINYAL", "cukup aman", GREEN), ("FOCUS", "konsistensi akademik", YELLOW), ("NEXT", "ikuti rekomendasi", TEAL)]
    for i, (a, b, col) in enumerate(insights):
        yy = y + 190 + i * 105
        d.ellipse((x + 510, yy + 5, x + 528, yy + 23), fill=col)
        d.text((x + 552, yy), a, font=FM(14), fill=col)
        d.text((x + 552, yy + 28), b, font=F(22), fill=TEXT)
        d.line((x + 510, yy + 65, x + 900, yy + 65), fill=LINE, width=1)


def frame(t):
    im = base(t)
    d = ImageDraw.Draw(im)
    if t < 3.1:
        p = ease(min(1, t / .7))
        d.text((70, 400 + int((1 - p) * 30)), "Kelulusan tidak", font=FB(66), fill=TEXT)
        d.text((70, 480 + int((1 - p) * 30)), "harus jadi kejutan.", font=FB(66), fill=TEAL2)
        d.text((70, 620), "Kenali risikonya lebih awal.", font=F(29), fill=MUTED)
        rounded(d, (70, 750, 1010, 930), 22, SURFACE, LINE, 2)
        d.text((110, 790), "EARLY WARNING SYSTEM", font=FM(20), fill=TEAL)
        d.text((110, 836), "untuk perjalanan kuliah yang lebih terarah", font=F(30), fill=TEXT)
        # floating signal bars
        for i, (h, c) in enumerate([(100, TEAL), (160, YELLOW), (220, ROSE)]):
            xx = 760 + i * 70
            d.rounded_rectangle((xx, 1060 - h, xx + 40, 1060), 12, fill=c)
        d.text((70, 1160), "EWS KELULUSAN FASILKOM UNEJ", font=FB(30), fill=TEXT)
    elif t < 6.0:
        p = ease((t - 3.1) / .9)
        d.text((70, 250), "Satu dashboard.", font=FB(54), fill=TEXT)
        d.text((70, 315), "Banyak sinyal penting.", font=FB(54), fill=TEAL2)
        draw_dashboard(d, 500 - int((1 - p) * 110))
    elif t < 9.2:
        p = ease((t - 6.0) / .8)
        d.text((70, 250), "Bukan cuma nilai.", font=FB(54), fill=TEXT)
        d.text((70, 315), "Kenali cara belajarmu.", font=FB(54), fill=TEAL2)
        draw_vark(d, 530 - int((1 - p) * 100))
        # tiny location chip
        rounded(d, (70, 1280, 1010, 1350), 14, SURFACE2, LINE)
        d.text((102, 1300), "+ lokasi komuter   •   faktor akademik   •   rekomendasi intervensi", font=FM(17), fill=MUTED)
    elif t < 12.4:
        p = .68 + ease((t - 9.2) / 1.4) * .14
        d.text((70, 250), "Dapatkan insight.", font=FB(54), fill=TEXT)
        d.text((70, 315), "Ambil langkah berikutnya.", font=FB(54), fill=TEAL2)
        draw_result(d, 530, p)
    else:
        p = ease((t - 12.4) / 1.0)
        d.text((70, 320), "Siap cek", font=FB(72), fill=TEXT)
        d.text((70, 410), "peluangmu?", font=FB(72), fill=TEAL2)
        d.text((70, 560), "Mulai simulasi prediksi kelulusan", font=F(29), fill=MUTED)
        rounded(d, (70, 700, 1010, 830), 20, TEAL)
        text_center(d, (540, 765), "COBA SEKARANG  →", FM(30), "#04211E")
        d.text((70, 970), "EWS KELULUSAN FASILKOM UNEJ", font=FB(30), fill=TEXT)
        d.text((70, 1030), "Prediksi lebih awal. Intervensi lebih tepat.", font=F(24), fill=MUTED)
        # status pills
        for i, (s, c) in enumerate([("SAFE", GREEN), ("WARNING", YELLOW), ("HIGH RISK", ROSE)]):
            xx = 70 + i * 300
            rounded(d, (xx, 1200, xx + 240, 1260), 30, alpha_color(c, 28), c, 2)
            text_center(d, (xx + 120, 1230), s, FM(17), c)
    return im.convert("RGB")


def make_audio(path: Path):
    sr = 44100
    n = int(TOTAL * sr)
    rng = random.Random(7)
    samples = []
    for i in range(n):
        t = i / sr
        beat = int(t * 4) % 4
        kick_t = (t * 4) % 1
        kick = math.sin(2 * math.pi * (100 - 65 * min(1, kick_t * 8)) * kick_t) * math.exp(-kick_t * 14) if beat == 0 else 0
        bass = 0.08 * math.sin(2 * math.pi * 110 * t) + 0.05 * math.sin(2 * math.pi * 165 * t)
        tick = 0.025 * math.sin(2 * math.pi * 880 * t) if int(t * 8) % 2 == 0 else 0
        env = min(1, t * 4) * min(1, (TOTAL - t) * 4)
        v = max(-1, min(1, (kick * .35 + bass + tick) * env))
        samples.append(struct.pack("<h", int(v * 32767)))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(b"".join(samples))


def main():
    for p in list(FRAME_DIR.glob("*.png")) + list(FRAME_DIR.glob("*.jpg")):
        p.unlink()
    for i in range(int(TOTAL * FPS)):
        frame(i / FPS).save(FRAME_DIR / f"frame_{i:04d}.jpg", quality=92, optimize=True)
    audio = OUT_DIR / "promo_audio.wav"
    make_audio(audio)
    out = OUT_DIR / "ews_kelulusan_promo_15s.mp4"
    ffmpeg = r"C:\Program Files\BlueStacks_nxt\ffmpeg.exe"
    cmd = [ffmpeg, "-y", "-framerate", str(FPS), "-i", str(FRAME_DIR / "frame_%04d.jpg"), "-i", str(audio), "-c:v", "libopenh264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(out)


if __name__ == "__main__":
    main()
