"""Simpan satu momen ke koleksi bersama. Koleksi Kikir/Hihu Core DIHAPUS 1 Des 2026 (arsip: hasil-klip/_arsip/);
pakai skrip ini hanya bila pengguna meminta koleksi baru, dan isi "koleksi" secara eksplisit.

Pakai:
  python -I simpan_perfect_cut.py MOMEN.json
MOMEN.json:
  {
    "judul": "Kontainer misterius isinya cuma 1000",      # label daftar rekapan (pendek)
    "kutipan": "Semua akan terungkap misterinya... 1000. That's it.",
    "sumber": "https://www.youtube.com/live/QZQAyvjYiJc",  # link live/VOD
    "judul_live": "GTA 6 GAMEPLAY #14",
    "tanggal_live": "2026-11-28",
    "file": "hasil-klip/live14/3_kontainer_zonk.mp4",      # potongan yang sudah diunduh
    "mulai_file_di_vod": 5460,                             # detik VOD = detik 0 file
    "keep": [[51.5, 60.1], [102.8, 106.0], [109.5, 116.3]], # detik di dalam file
    "koleksi": "kikir-core"                                # opsional: folder di hasil-klip/ (bawaan kikir-core)
  }
Hasil: hasil-klip/<koleksi>/<awalan>_NNN_<slug>.mp4 (1920x1080 utuh, 60 fps, potongan saja, tanpa efek)
       + entri baru di hasil-klip/perfect-cut/koleksi.json (status "belum").
Rekapan dibuat bila ada >= 5 entri berstatus "belum" (lihat SKILL.md "Koleksi perfect cut").
"""
import json, re, subprocess, sys, datetime
from pathlib import Path

AKAR = Path(__file__).resolve().parents[4]          # repo klip-windah
AWALAN = {"kikir-core": "kikir", "hihu-core": "hihu", "perfect-cut": "pc"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]


def detik_ke_teks(t):
    t = int(round(t)); j, m, d = t // 3600, t % 3600 // 60, t % 60
    return f"jam {j} menit {m} detik {d} ({j}:{m:02d}:{d:02d})"


def main():
    m = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    nama = m.get("koleksi", "kikir-core")
    KOLEKSI_DIR = AKAR / "hasil-klip" / nama
    KOLEKSI = KOLEKSI_DIR / "koleksi.json"
    KOLEKSI_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(KOLEKSI.read_text(encoding="utf-8")) if KOLEKSI.exists() else {"momen": []}
    no = max([e["no"] for e in data["momen"]], default=0) + 1
    out = KOLEKSI_DIR / f"{AWALAN.get(nama, nama)}_{no:03d}_{slug(m['judul'])}.mp4"
    src = AKAR / m["file"]
    f, c = "", ""
    for i, (a, b) in enumerate(m["keep"]):
        d = b - a
        f += (f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];"
              f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,"
              f"afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}];")
        c += f"[v{i}][a{i}]"
    f += f"{c}concat=n={len(m['keep'])}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex", f,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    str(out)], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip())
    off = m["mulai_file_di_vod"]
    entri = {
        "no": no, "status": "belum", "judul": m["judul"], "kutipan": m.get("kutipan", ""),
        "sumber": m["sumber"], "judul_live": m.get("judul_live", ""), "tanggal_live": m.get("tanggal_live", ""),
        "file": out.relative_to(AKAR).as_posix(), "durasi": round(dur, 2),
        "keep_vod": [[round(off + a, 2), round(off + b, 2)] for a, b in m["keep"]],
        "waktu_vod": f"{detik_ke_teks(off + m['keep'][0][0])} – {detik_ke_teks(off + m['keep'][-1][1])}",
        "disimpan": datetime.date.today().isoformat(),
    }
    data["momen"].append(entri)
    KOLEKSI.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    belum = sum(e["status"] == "belum" for e in data["momen"])
    print(f"{out.relative_to(AKAR).as_posix()}  {dur:.1f} dtk  | koleksi {nama} belum dipakai: {belum}/5")


if __name__ == "__main__":
    main()
