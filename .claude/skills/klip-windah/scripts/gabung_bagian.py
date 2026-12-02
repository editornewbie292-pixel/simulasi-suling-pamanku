"""Gabungkan potongan dari beberapa file bagian jadi satu sumber untuk `klip-windah render`.

Pakai:
  python -I gabung_bagian.py DAFTAR.json KELUAR.mp4
DAFTAR.json: [["hasil-klip/live14/m5a_hantu_awal.mp4", 44.8, 46.3], ["...", a, b], ...]
  (path relatif akar repo, detik di dalam file). Urutan = urutan di video.
Keluar: KELUAR.mp4 (1920x1080 60 fps, CRF 16, audio 48 kHz, fade 30 ms di tiap sambungan)
        + KELUAR.json: {"durasi": d, "sambungan": [detik tiap sambungan di timeline hasil]}
        -> pakai "sambungan" untuk "flash" di rencana (pilih yang berpindah adegan saja).
"""
import json, subprocess, sys
from pathlib import Path

AKAR = Path(__file__).resolve().parents[4]


def main():
    daftar = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    # satu input per potongan, dicari langsung (-ss sebelum -i) -> hanya bagian yang dipakai yang didekode
    args = []
    for p, a, b in daftar:
        args += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(AKAR / p)]
    f, c, t, samb = "", "", 0.0, []
    for k, (p, a, b) in enumerate(daftar):
        i = k
        d = b - a
        f += (f"[{i}:v]setpts=PTS-STARTPTS,fps=60,scale=1920:1080,setsar=1[v{k}];"
              f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,"
              f"aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st={d - 0.03:.3f}:d=0.03[a{k}];")
        c += f"[v{k}][a{k}]"
        if k:
            samb.append(round(t, 3))
        t += d
    f += f"{c}concat=n={len(daftar)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    info = {"durasi": round(t, 3), "sambungan": samb}
    out.with_suffix(".json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info))


if __name__ == "__main__":
    main()
