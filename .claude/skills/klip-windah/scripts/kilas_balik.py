"""Kilas balik "penghujung acara": pamitan Windah di intro live (mis. #17, #18 ...) + kenangan GTA 6 dari live-live
sebelumnya. Format disetujui pengguna 3 Des 2026 (live #17, v8): 4:3 polos 1440x1080 (crop rata kanan, cam asli),
label kecil "GTA 6 #N", watermark atas tengah, endcard 9:16 utuh di tengah.

Alur: video pamitan -> kalimat "…gua akan sangat rindu" tetap di video pamitan -> suara pamitan FADE perlahan ->
FLASH PUTIH -> kenangan 2-4 dtk tiap live (dipotong di JEDA KATA) dengan suara asli penuh (tidak mengecil),
kalimat pamitan tertentu tetap terdengar di atasnya -> endcard.

CEPAT DIREVISI: tiap kenangan, pamitan yang dipotong, dan endcard 4:3 disimpan di cache (kunci = isi parameter +
waktu ubah file sumber); revisi hanya mengolah yang berubah + SATU render gabungan (langsung versi upload < 30 MB).

Pakai (dari akar repo):
  python -I .claude/skills/klip-windah/scripts/kilas_balik.py KONFIG.json [--penuh]
  --penuh = juga buat versi kualitas tinggi (lebih lama).

KONFIG.json (semua detik):
{
  "output": "hasil-klip/kilas-balik/kilas_balik_17.mp4",
  "pamitan": "hasil-klip/kilas-balik/17_pamitan.mp4",   # unduhan intro pamitan live ini
  "buang": [[23.5, 27.1]],          # bagian pamitan yang dihapus (detik file pamitan) - kalimat yang tidak dipakai
  # detik di bawah ini = timeline SETELAH "buang":
  "fade_mulai": 26.15,              # akhir kalimat "…sangat rindu" -> suara pamitan mulai fade out
  "fade": 1.5,                      # lama fade out
  "flash": 26.8,                    # flash putih + kenangan mulai (biasanya fade_mulai + 0,65)
  "suara_tetap": [[36.9, 39.2], [41.7, 999]],   # kalimat pamitan yang tetap terdengar di atas kenangan
  "kenangan": "hasil-klip/kilas-balik/potong.json",   # [[file, mulai, selesai, "GTA 6 #N"], ...] urut kronologis
  "fb_db": 0                        # penguat suara kenangan (dB)
}
Titik potong kenangan dibuat dengan hasil-klip/kilas-balik/pilih_potong.py (Whisper per kata) lalu dicek visual.
"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path

AKAR = Path(__file__).resolve().parents[4]
SKILL = Path(__file__).resolve().parents[1]
WM = SKILL / "assets/watermark/motionklip.png"
FONT = SKILL / "assets/fonts/Anton-Regular.ttf"
ENDCARD_DIR = SKILL / "assets/endcard"
VERSI = 3  # naikkan bila cara mengolah potongan berubah (cache lama otomatis tidak dipakai)
V43 = "crop=1440:1080:480:0,fps=30,setsar=1"


def ff(*a):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], check=True, cwd=AKAR)


def kunci(*bagian):
    h = hashlib.sha1()
    for b in bagian:
        if isinstance(b, Path) or (isinstance(b, str) and (AKAR / b).is_file()):
            p = AKAR / b
            h.update(f"{p}|{p.stat().st_mtime_ns}|{p.stat().st_size}".encode())
        else:
            h.update(json.dumps(b, sort_keys=True).encode())
    return h.hexdigest()[:16]


def rel(p):
    return Path(p).resolve().relative_to(AKAR).as_posix()


def kenangan(cache, f, a, b, label):
    out = cache / f"k_{kunci(VERSI, f, a, b, label)}.mkv"
    if not out.exists():
        d = b - a
        font = rel(FONT)
        lab = (f"drawtext=fontfile={font}:text='{label}':x=28:y=24:fontsize=54:fontcolor=white:"
               f"borderw=4:bordercolor=black@0.85")
        ff("-ss", a, "-t", round(d, 3), "-i", f, "-vf", f"{V43},{lab}",
           "-af", f"aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-18:TP=-2,aresample=48000,"
                  f"afade=t=in:d=0.06,afade=t=out:st={d - 0.08:.3f}:d=0.08",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", out)
        print(f"  + kenangan baru: {label} {Path(f).name} {a}-{b}")
    return out


def pamitan_potong(cache, f, buang):
    out = cache / f"p_{kunci(VERSI, f, buang)}.mkv"
    if not out.exists():
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(AKAR / f)], capture_output=True, text=True).stdout)
        simpan, t = [], 0.0
        for a, b in sorted(buang):
            if a > t:
                simpan.append((t, a))
            t = b
        if t < dur:
            simpan.append((t, dur))
        fc, ins = [], ""
        for i, (a, b) in enumerate(simpan):
            fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,{V43}[v{i}];"
                      f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                      f"afade=t=in:d=0.04,afade=t=out:st={b - a - 0.04:.3f}:d=0.04[a{i}]")
            ins += f"[v{i}][a{i}]"
        fc.append(f"{ins}concat=n={len(simpan)}:v=1:a=1[v][a]")
        ff("-i", f, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", out)
        print("  + pamitan dipotong ulang")
    return out


def endcard(cache):
    calon = sorted(p for p in ENDCARD_DIR.glob("*") if p.suffix.lower() in (".mp4", ".mov"))
    if not calon:
        print("PERINGATAN: tidak ada endcard di assets/endcard - video BELUM boleh diposting.")
        return None
    out = cache / f"e_{kunci(VERSI, rel(calon[0]))}.mkv"
    if not out.exists():
        # endcard utuh tanpa efek: hanya diperkecil setinggi frame + sisi hitam (tanpa loudnorm/teks/watermark)
        ff("-i", calon[0], "-vf", "scale=-2:1080,pad=1440:1080:(ow-iw)/2:0:black,fps=30,setsar=1",
           "-af", "aresample=48000,aformat=channel_layouts=stereo",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("konfig")
    ap.add_argument("--penuh", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    k = json.loads(Path(a.konfig).read_text(encoding="utf-8"))
    out = AKAR / k["output"]
    cache = out.parent / "cache"
    cache.mkdir(parents=True, exist_ok=True)

    daftar = json.loads((AKAR / k["kenangan"]).read_text(encoding="utf-8"))
    potong = [kenangan(cache, f, s, e, lab) for f, s, e, lab in daftar]
    lst = cache / "daftar_kenangan.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in potong), encoding="utf-8")
    kil = cache / f"kilas_{kunci(VERSI, [p.name for p in potong])}.mkv"
    if not kil.exists():
        ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", kil)

    pam = pamitan_potong(cache, k["pamitan"], k.get("buang", []))
    end = endcard(cache)

    W2, F, A = k["fade_mulai"], k.get("fade", 1.5), k["flash"]
    tetap = "+".join(f"between(t,{x},{y})" for x, y in k.get("suara_tetap", [])) or "0"
    # suara pamitan: utuh sampai W2, lalu fade F dtk ke 0; sesudahnya hanya rentang suara_tetap
    vol = f"if(lt(t,{W2}),1,if(gt({tetap},0),1,max(0,1-(t-{W2})/{F})))"
    fl = A - 0.18
    fc = (f"[0:v]trim=0:{A},setpts=PTS-STARTPTS[va];[1:v]setpts=PTS-STARTPTS[vb];[va][vb]concat=n=2:v=1:a=0[v0];"
          f"[3:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st=0.22:d=0.45:alpha=1,setpts=PTS+{fl}/TB[fl];"
          f"[v0][fl]overlay=0:0:eof_action=pass[v1];"
          f"[2:v]scale=560:-1,format=rgba,colorchannelmixer=aa=0.88[wm];[v1][wm]overlay=(W-w)/2:14[vk];"
          f"[0:a]volume='{vol}':eval=frame[s];"
          f"[1:a]volume={k.get('fb_db', 0)}dB,adelay={int(A * 1000)}:all=1[f];"
          f"[s][f]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ak]")
    ins = ["-i", pam, "-i", kil, "-i", WM, "-f", "lavfi", "-i", "color=white:s=1440x1080:r=30:d=0.7"]
    if end:
        ins += ["-i", end]
        fc += ";[vk][ak][4:v][4:a]concat=n=2:v=1:a=1[v][a]"
    else:
        fc += ";[vk]null[v];[ak]anull[a]"
    up = out.with_name(out.stem + "_upload.mp4")
    # satu render: langsung versi upload (< 30 MB untuk ±80 dtk)
    ff(*ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
       "-crf", "22", "-maxrate", "2800k", "-bufsize", "5600k", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", up)
    if a.penuh:
        ff(*ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow",
           "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
           "-movflags", "+faststart", out)
    mb = up.stat().st_size / 1048576
    print(f"Selesai: {rel(up)} ({mb:.1f} MB) dalam {time.time() - t0:.0f} dtk")
    if mb > 29:
        print("PERINGATAN: > 29 MB, tidak bisa dikirim ke HP - turunkan maxrate.")


if __name__ == "__main__":
    main()
