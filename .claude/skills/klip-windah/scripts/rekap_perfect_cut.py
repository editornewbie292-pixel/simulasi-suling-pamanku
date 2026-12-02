"""Sambung klip rekapan perfect cut dengan transisi hitam ala referensi top5_perfect_cut_9x16.mp4.

Pakai:
  python -I rekap_perfect_cut.py OUT.mp4 SFX.wav KLIP1.mp4 KLIP2.mp4 ... [--endcard FILE] [--teks-hitam "TEKS"]
Urutan klip = urutan tayang (hitung mundur, momen terkuat terakhir). Tiap klip dirender dulu dengan
`klip-windah render` (format tiktok, posisi_cam atas, porsi_game 0.604, tanpa_sfx, "endcard": "").

Transisi hasil ukur referensi (blackdetect + RMS per 0,05 dtk, 30 Nov 2026):
- setelah SETIAP klip (termasuk yang terakhir, sebelum endcard): layar hitam 28 frame @30 fps = 0,933 dtk,
  potong keras tanpa fade, suara klip langsung putus;
- SFX bass 45 Hz (harmonik 90/135 Hz) 0,60 dtk volume rata ±-13 dB RMS mulai di frame hitam pertama,
  lalu sunyi sampai hitam selesai;
- teks di layar hitam ("WINDAH PERFECT CUT CORE") opsional lewat --teks-hitam (bawaan kosong: pengguna isi sendiri).
Endcard (bawaan: file pertama di assets/endcard/) disambung utuh tanpa efek.
"""
import subprocess, sys, json
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
W, H, FPS = 1080, 1920, 30
HITAM_FRAME = 28


def durasi(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def main():
    a = sys.argv[1:]
    endcard, teks = None, ""
    if "--endcard" in a:
        i = a.index("--endcard"); endcard = a[i + 1]; del a[i:i + 2]
    if "--teks-hitam" in a:
        i = a.index("--teks-hitam"); teks = a[i + 1]; del a[i:i + 2]
    out, sfx, klip = a[0], a[1], a[2:]
    if endcard is None:
        calon = sorted(p for p in (SKILL / "assets/endcard").glob("*") if p.suffix.lower() in (".mp4", ".mov"))
        endcard = str(calon[0]) if calon else None
    if not endcard:
        print("PERINGATAN: tanpa endcard - belum boleh diposting.")
    dh = HITAM_FRAME / FPS
    args, fc, lab, k = [], [], "", 0
    vf_std = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black,fps={FPS},setsar=1,format=yuv420p"
    teks_f = ""
    if teks:
        font = "C\\:/Windows/Fonts/impact.ttf" if Path("C:/Windows/Fonts/impact.ttf").exists() else "Impact"
        teks_f = f",drawtext=fontfile='{font}':text='{teks}':fontcolor=yellow:fontsize=64:x=(w-tw)/2:y=(h-th)/2"
    bagian = []
    for kp in klip:
        bagian += [("klip", kp), ("hitam", None)]
    if endcard:
        bagian.append(("endcard", endcard))
    for jenis, p in bagian:
        if jenis == "hitam":
            args += ["-f", "lavfi", "-t", f"{dh:.4f}", "-i", f"color=black:s={W}x{H}:r={FPS}",
                     "-i", sfx]
            fc.append(f"[{k}:v]format=yuv420p,setsar=1{teks_f}[v{len(lab)}]")
            fc.append(f"[{k + 1}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{dh:.4f},"
                      f"apad=whole_dur={dh:.4f},asetpts=PTS-STARTPTS[a{len(lab)}]")
            k += 2
        else:
            args += ["-i", p]
            fc.append(f"[{k}:v]{vf_std}[v{len(lab)}]")
            fc.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a{len(lab)}]")
            k += 1
        lab += "x"
    n = len(lab)
    pairs = "".join(f"[v{i}][a{i}]" for i in range(n))
    fc.append(f"{pairs}concat=n={n}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", out], check=True)
    # versi upload (batas kirim HP 30 MiB)
    up = Path(out).with_name(Path(out).stem + "_upload.mp4")
    crf = 21
    while True:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
                        "-maxrate", "4500k", "-bufsize", "9000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", str(up)], check=True)
        if up.stat().st_size <= 29 * 1048576 or crf >= 29:
            break
        crf += 2
    # catat titik transisi
    t, peta = 0.0, []
    for jenis, p in bagian:
        d = dh if jenis == "hitam" else durasi(p)
        peta.append({"jenis": jenis, "file": p and Path(p).name, "mulai": round(t, 3), "selesai": round(t + d, 3)})
        t += d
    Path(out).with_suffix(".json").write_text(json.dumps(peta, indent=1), encoding="utf-8")
    print(f"Selesai: {out} ({durasi(out):.2f} dtk) | upload: {up} ({up.stat().st_size / 1048576:.0f} MB)")
    for e in peta:
        print(f"  {e['mulai']:7.2f}-{e['selesai']:7.2f}  {e['jenis']:7s} {e['file'] or ''}")


if __name__ == "__main__":
    main()
