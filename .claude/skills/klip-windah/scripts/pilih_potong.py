"""Pilih titik potong tiap kenangan kilas balik di JEDA KATA (pengguna 3 Des 2026: "ada cut memotong suara pada kata";
durasi 2-4 dtk, boleh lebih bila kalimat belum selesai). Whisper small (waktu per kata) di jendela [inti-2, inti+8].

Pakai (dari akar repo, lewat env skill):
  uv run --project .claude/skills/klip-windah python -I .claude/skills/klip-windah/scripts/pilih_potong.py \
      INTI.json POTONG.json
INTI.json  = [[file, detik_inti_momen, "GTA 6 #N"], ...]  (urut kronologis; detik di dalam file sumber)
POTONG.json = [[file, mulai, selesai, "GTA 6 #N"], ...]   -> dipakai kilas_balik.py ("kenangan")
Baris "TERPOTONG" = bicara/teriak terus tanpa jeda: geser manual ke titik paling senyap (cek energi suara) dan
CEK GAMBAR momennya tetap utuh (mis. babi menyeruduk + reaksi Windah), lalu edit POTONG.json.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
from faster_whisper import WhisperModel

AKAR = Path(__file__).resolve().parents[4]
DMIN, DMAX = 2.0, 4.0


def main():
    inti = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    keluar = Path(sys.argv[2])
    lama = {}
    if keluar.exists():  # pertahankan koreksi manual untuk momen yang sama
        lama = {(r[0], r[3]): r for r in json.loads(keluar.read_text(encoding="utf-8"))}
    m = WhisperModel("small", device="cpu", compute_type="int8")
    hasil, laporan = [], []
    for f, s, lab in inti:
        w0 = max(0.0, s - 2.0)
        with tempfile.TemporaryDirectory() as t:
            wav = Path(t) / "a.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(w0), "-t", "10", "-i", str(AKAR / f),
                            "-ac", "1", "-ar", "16000", str(wav)], check=True)
            segs, _ = m.transcribe(str(wav), language="id", word_timestamps=True, vad_filter=False)
            kata = [(w0 + w.start, w0 + w.end, w.word.strip()) for sg in segs for w in (sg.words or [])]
        kata = [k for k in kata if k[1] > k[0]]

        def di_kata(t):
            return any(a - 0.06 < t < b + 0.06 for a, b, _ in kata)

        aman = [t for t in (round(w0 + i * 0.05, 2) for i in range(200)) if not di_kata(t)]
        a = min((t for t in aman if s - 1.5 <= t <= s + 0.6), key=lambda t: abs(t - s), default=s)
        calon = [t for t in aman if a + DMIN <= t <= a + DMAX]
        if not calon:
            c2 = [t for t in aman if a + 1.5 <= t <= a + 5.0]
            calon = [min(c2, key=lambda t: abs(t - (a + DMAX)))] if c2 else []
        b = max(calon) if calon else a + DMAX
        terpotong = [w for x, y, w in kata if x < b < y or x < a < y]
        if terpotong and (f, lab) in lama:  # sudah dikoreksi manual sebelumnya
            a, b = lama[(f, lab)][1], lama[(f, lab)][2]
            terpotong = ["(pakai koreksi manual)"]
        hasil.append([f, round(a, 2), round(b, 2), lab])
        ucap = " ".join(w for x, y, w in kata if x >= a and y <= b)
        laporan.append(f"{lab:10s} {Path(f).name[:28]:28s} {a:7.2f}-{b:7.2f} ({b - a:.2f} dtk) "
                       f"{'TERPOTONG ' + str(terpotong) if terpotong else 'ok'} | {ucap}")
    keluar.write_text(json.dumps(hasil, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(laporan))


if __name__ == "__main__":
    main()
