"""Subtitle PER KATA (muncul satu kata sekali), huruf kapital, warna bergantian, di-burn ke video 1080x1920.

Pakai:
  python -I subtitle_kata.py RENCANA.json [--pratinjau DETIK]
RENCANA.json:
  {"input": "video.mp4", "output": "hasil.mp4",
   "kata": "kata.json",                       # [[mulai, selesai, "kata"], ...] detik timeline video
   "koreksi": {"gerpcep": "gercep"},          # opsional: ganti kata (huruf kecil, tanpa tanda baca)
   "hapus": [[12.7, 13.4]],                   # opsional: buang kata yang MULAI di rentang ini
   "warna": ["#2EE66B", "#FFE600", "#FF3B3B", "#FFFFFF"],   # bawaan: hijau, kuning, merah, putih (pengguna 30 Nov 2026)
   "y": 900, "ukuran": 104, "batas_akhir": 72.3}           # batas_akhir: jangan tampil di endcard
Gaya: Anton kapital, outline hitam 7 px + bayangan, pop 115% -> 100% dalam 0,08 dtk, tanda baca dibuang.
Waktu kata bisa diambil dari subtitle otomatis YouTube (live.id.vtt) lalu dipetakan lewat potong/buang;
SELALU baca & koreksi daftar katanya dulu (subtitle otomatis sering salah dengar; kata yang tidak jelas: hapus).
"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
FONT = SKILL / "assets/fonts/Anton-Regular.ttf"


def ass_warna(h):
    h = h.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}&"


def jam(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def main():
    a = sys.argv[1:]
    pra = None
    if "--pratinjau" in a:
        i = a.index("--pratinjau"); pra = float(a[i + 1]); del a[i:i + 2]
    r = json.loads(Path(a[0]).read_text(encoding="utf-8"))
    kata = json.loads(Path(r["kata"]).read_text(encoding="utf-8"))
    kor = {k.lower(): v for k, v in r.get("koreksi", {}).items()}
    hapus = r.get("hapus", [])
    warna = r.get("warna", ["#2EE66B", "#FFE600", "#FF3B3B", "#FFFFFF"])
    y, uk, batas = r.get("y", 900), r.get("ukuran", 104), r.get("batas_akhir", 1e9)
    baris = []
    j = 0
    for i, (t0, t1, w) in enumerate(kata):
        if any(h0 <= t0 <= h1 for h0, h1 in hapus) or t0 >= batas:
            continue
        bersih = re.sub(r"[^\w\-]", "", w, flags=re.UNICODE).lower()
        bersih = kor.get(bersih, bersih)
        if not bersih:
            continue
        t1 = min(max(t1, t0 + 0.14), batas)
        nxt = next((k[0] for k in kata[i + 1:] if k[0] > t0), None)
        if nxt is not None:
            t1 = min(t1, nxt)
        c = ass_warna(warna[j % len(warna)])
        j += 1
        baris.append(f"Dialogue: 0,{jam(t0)},{jam(t1)},Kata,,0,0,0,,{{\\pos(540,{y})\\c{c}"
                     f"\\fscx115\\fscy115\\t(0,80,\\fscx100\\fscy100)}}{bersih.upper()}")
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kata,Anton,{uk},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,4,5,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(baris) + "\n"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "kata.ass").write_text(ass, encoding="utf-8")
        (td / "font").mkdir()
        shutil.copy(FONT, td / "font" / FONT.name)
        inp = str(Path(r["input"]).resolve())
        vf = "subtitles=kata.ass:fontsdir=font"
        if pra is not None:
            out = Path(r["output"]).resolve().with_name(Path(r["output"]).stem + f"_pratinjau_{pra}.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(pra), "-copyts", "-i", inp, "-vf", vf,
                            "-frames:v", "1", str(out)], check=True, cwd=td)
            print("Pratinjau:", out)
            return
        out = Path(r["output"]).resolve()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "16", "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True, cwd=td)
        up = out.with_name(out.stem + "_upload.mp4")
        crf = 21
        while True:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:v", "libx264", "-preset", "slow",
                            "-crf", str(crf), "-maxrate", "4500k", "-bufsize", "9000k", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(up)], check=True)
            if up.stat().st_size <= 29 * 1048576 or crf >= 29:
                break
            crf += 2
        print(f"{len(baris)} kata | Selesai: {out} | upload: {up} ({up.stat().st_size / 1048576:.0f} MB)")


if __name__ == "__main__":
    main()
