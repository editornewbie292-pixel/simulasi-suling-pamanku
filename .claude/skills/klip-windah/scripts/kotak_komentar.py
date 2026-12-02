"""Pasang kotak komentar (live chat) mengambang bergaya neon + SFX di atas video jadi 1080x1920.

Pakai:
  python -I kotak_komentar.py RENCANA.json [--pratinjau DETIK]
RENCANA.json:
  {"input": "video.mp4", "output": "hasil.mp4",
   "kotak": {"x": 24, "y_bawah": 1430, "lebar": 560, "neon": ["#b026ff", "#ff2fa8"],
             "ayun_px": 7, "ayun_dtk": 2.4, "denyut_dtk": 1.1},             # semua opsional
   "item": [
     {"mulai": 0.0, "selesai": 5.2, "file": "ss2.jpg", "crop": [1568, 157, 844, 785]},             # gambar diam
     {"mulai": 8.4, "selesai": 12.6, "file": "rec1.mp4", "dari": 5.7, "crop": [1248, 125, 672, 625]}  # video
   ],
   "sfx": [["sfx/whoosh.mp3", 0.0, 0.8], ["sfx/pengguna/1-fatality.mp3", 32.9, 0.8]],   # [file, detik, volume]
   "musik": [["sfx/pengguna/02_shop-channel-audiotrimmer.mp3", 23.2, 32.8, 0.22]]        # [file, mulai, selesai, vol]
  }
- crop = area panel chat di file sumber [x, y, w, h] (rekaman layar HP replay YouTube: panel di kanan).
- Item bersambung (selesai == mulai berikutnya) = satu kotak; fade 0,12 dtk hanya di ujung rangkaian.
- Gaya (pengguna 30 Nov 2026): kotak MENGAMBANG (naik-turun pelan) dengan bingkai NEON ungu->pink yang berdenyut,
  kiri bawah gambar (menutupi minimap), bawah kotak di y 1430 (safe zone TikTok: hindari 480 px terbawah).
- SFX/musik: path relatif folder skill (sfx/...) atau path biasa. Tiap SFX dinormalkan ke puncak -3 dBFS lalu
  dikali volume; hasil akhir dibatasi limiter -1 dBTP. Pastikan semua item & SFX selesai sebelum endcard.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

SKILL = Path(__file__).resolve().parents[1]


def jalur(p):
    q = Path(p)
    return str(q if q.exists() else SKILL / p)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def puncak_db(p):
    o = subprocess.run(["ffmpeg", "-i", p, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.search(r"max_volume: (-?[\d.]+) dB", o)
    return float(m.group(1)) if m else 0.0


def bingkai_neon(bw, bh, warna, pad, tebal=6):
    """PNG: glow neon (gradien ungu->pink) + garis neon tegas + isi hitam di dalam."""
    c1, c2 = hex_rgb(warna[0]), hex_rgb(warna[1])
    W, H = bw + 2 * pad, bh + 2 * pad
    grad = Image.new("RGBA", (W, H))
    px = grad.load()
    for x in range(W):
        for y in range(H):
            u = (x / W + y / H) / 2
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * u) for i in range(3)) + (255,)
    def topeng(lebar_garis, blur=0):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle([pad, pad, pad + bw - 1, pad + bh - 1], radius=18,
                                            outline=255, width=lebar_garis)
        return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow.paste(grad, (0, 0), topeng(tebal + 22, 20))
    glow2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow2.paste(grad, (0, 0), topeng(tebal + 8, 8))
    out = Image.alpha_composite(Image.alpha_composite(glow, glow), glow2)
    isi = Image.new("L", (W, H), 0)
    ImageDraw.Draw(isi).rounded_rectangle([pad + tebal // 2, pad + tebal // 2, pad + bw - tebal // 2,
                                           pad + bh - tebal // 2], radius=14, fill=255)
    out.paste(Image.new("RGBA", (W, H), (8, 8, 12, 255)), (0, 0), isi)
    garis = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    garis.paste(grad, (0, 0), topeng(tebal))
    putih = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    putih.putalpha(topeng(2))
    return Image.alpha_composite(Image.alpha_composite(out, garis), putih)


def topeng_sudut(w, h, path, radius=12):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    m.save(path)


def main():
    a = sys.argv[1:]
    pra = None
    if "--pratinjau" in a:
        i = a.index("--pratinjau"); pra = float(a[i + 1]); del a[i:i + 2]
    r = json.loads(Path(a[0]).read_text(encoding="utf-8"))
    k = {"x": 24, "y_bawah": 1430, "lebar": 560, "neon": ["#b026ff", "#ff2fa8"], "ayun_px": 7, "ayun_dtk": 2.4,
         "denyut_dtk": 1.1, "tebal": 8, **r.get("kotak", {})}
    items = sorted(r["item"], key=lambda e: e["mulai"])
    cw, tb = k["lebar"], k["tebal"]
    ayun = f"{k['ayun_px']}*sin(2*PI*t/{k['ayun_dtk']})"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        args = ["-i", r["input"]]
        fc, cur, n = [], "0:v", 1
        grup = []
        for e in items:
            if grup and abs(grup[-1][-1]["selesai"] - e["mulai"]) < 0.05:
                grup[-1].append(e)
            else:
                grup.append([e])
        for g in grup:
            g0, g1 = g[0]["mulai"], g[-1]["selesai"]
            h_max = max(round(cw * e["crop"][3] / e["crop"][2] / 2) * 2 for e in g)
            bw, bh = cw + 2 * tb, h_max + 2 * tb
            pad = 30
            png = td / f"neon_{n}.png"
            bingkai_neon(bw, bh, k["neon"], pad, tb).save(png)
            ox, oy = k["x"] - pad, k["y_bawah"] - bh - pad
            args += ["-loop", "1", "-framerate", "30", "-t", f"{g1 - g0 + 0.5:.3f}", "-i", str(png)]
            fc.append(f"[{n}:v]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
                      f"a='alpha(X,Y)*(0.78+0.22*sin(2*PI*T/{k['denyut_dtk']}))',"
                      f"fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={g1 - g0 - 0.12:.3f}:d=0.12:alpha=1,"
                      f"setpts=PTS-STARTPTS+{g0}/TB[bg{n}]")
            fc.append(f"[{cur}][bg{n}]overlay=x={ox}:y='{oy}+{ayun}':enable='between(t,{g0},{g1})'"
                      f":eof_action=pass[o{n}]")
            cur = f"o{n}"; n += 1
            for e in g:
                x, y, w, h = e["crop"]
                ch = round(cw * h / w / 2) * 2
                d = e["selesai"] - e["mulai"]
                if Path(e["file"]).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                    args += ["-loop", "1", "-framerate", "30", "-t", f"{d:.3f}", "-i", e["file"]]
                    src = f"[{n}:v]"
                else:
                    args += ["-ss", f"{e.get('dari', 0):.3f}", "-i", e["file"]]
                    src = f"[{n}:v]fps=30,tpad=stop_mode=clone:stop_duration={d:.3f},trim=duration={d:.3f},"
                mpath = td / f"sudut_{n}.png"
                topeng_sudut(cw, ch, mpath)
                args += ["-loop", "1", "-framerate", "30", "-t", f"{d:.3f}", "-i", str(mpath)]
                fc.append(f"[{n + 1}:v]format=gray[m{n}]")
                f = (f"{src}crop={w}:{h}:{x}:{y},scale={cw}:{ch}:flags=lanczos,format=rgba[r{n}];"
                     f"[r{n}][m{n}]alphamerge,format=rgba")
                if e is g[0]:
                    f += ",fade=t=in:st=0:d=0.12:alpha=1"
                if e is g[-1]:
                    f += f",fade=t=out:st={d - 0.12:.3f}:d=0.12:alpha=1"
                f += f",setpts=PTS-STARTPTS+{e['mulai']}/TB[c{n}]"
                fc.append(f)
                cy = k["y_bawah"] - bh + tb + (h_max - ch) // 2
                fc.append(f"[{cur}][c{n}]overlay=x={k['x'] + tb}:y='{cy}+{ayun}'"
                          f":enable='between(t,{e['mulai']},{e['selesai']})':eof_action=pass[o{n}]")
                cur = f"o{n}"; n += 2
        fc.append(f"[{cur}]format=yuv420p[v]")
        if pra is not None:
            out = Path(r["output"]).with_name(Path(r["output"]).stem + f"_pratinjau_{pra}.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", "[v]",
                            "-ss", str(pra), "-frames:v", "1", str(out)], check=True)
            print("Pratinjau:", out)
            return
        # audio: suara asli + SFX + musik pendek
        lab = ["[0:a]"]
        for j, (fp, t, vol) in enumerate(r.get("sfx", [])):
            fp = jalur(fp)
            g = -3 - puncak_db(fp)
            args += ["-i", fp]
            ms = int(t * 1000)
            fc.append(f"[{n}:a]aresample=44100,aformat=channel_layouts=stereo,volume={g:.2f}dB,volume={vol},"
                      f"adelay={ms}|{ms}[s{n}]")
            lab.append(f"[s{n}]"); n += 1
        for fp, t0, t1, vol in r.get("musik", []):
            fp = jalur(fp)
            g = -3 - puncak_db(fp)
            d = t1 - t0
            args += ["-stream_loop", "-1", "-i", fp]
            ms = int(t0 * 1000)
            fc.append(f"[{n}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{d:.3f},volume={g:.2f}dB,"
                      f"volume={vol},afade=t=in:d=0.3,afade=t=out:st={d - 0.5:.3f}:d=0.5,adelay={ms}|{ms}[s{n}]")
            lab.append(f"[s{n}]"); n += 1
        if len(lab) > 1:
            fc.append(f"{''.join(lab)}amix=inputs={len(lab)}:duration=first:normalize=0,"
                      f"alimiter=limit=0.89:level=false[a]")
            amap = ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
        else:
            amap = ["-map", "0:a", "-c:a", "copy"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", "[v]",
                        *amap, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                        "-movflags", "+faststart", r["output"]], check=True)
        out = Path(r["output"])
        up = out.with_name(out.stem + "_upload.mp4")
        crf = 21
        while True:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:v", "libx264", "-preset", "slow",
                            "-crf", str(crf), "-maxrate", "4500k", "-bufsize", "9000k", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(up)], check=True)
            if up.stat().st_size <= 29 * 1048576 or crf >= 29:
                break
            crf += 2
        print(f"Selesai: {out} | upload: {up} ({up.stat().st_size / 1048576:.0f} MB)")


if __name__ == "__main__":
    main()
