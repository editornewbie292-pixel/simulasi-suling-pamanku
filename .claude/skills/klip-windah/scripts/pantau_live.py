#!/usr/bin/env python3
"""pantau-live: pantau live YouTube Windah SAAT SEDANG BERLANGSUNG, rekam audio + chat saja,
lalu tiap --interval menit cari kandidat momen baru (sinyal sama dengan cari_momen.py).

Pakai:
  pantau_live.py URL FOLDER [--interval 10] [--tunggu] [--tanpa-transkrip]
    URL     : link live (watch?v=... / live/...) atau channel (https://www.youtube.com/@windahbasudara/live)
    --tunggu: kalau belum live, cek tiap 5 menit sampai live mulai
Keluaran di FOLDER:
  info.json             judul, id, waktu mulai live
  audio/seg_*.ts        audio live per 5 menit (copy, tanpa encode ulang, ~30-60 MB/jam)
  chat/live.live_chat.json(.part)   chat live (yt-dlp, terus ditulis)
  kandidat_live.json    semua kandidat yang sudah dilaporkan (+ transkrip whisper konteksnya)
Stdout: satu baris "KANDIDAT BARU ..." per kandidat -> dipantau Claude (Monitor) untuk dinilai.

Waktu "jam X menit Y detik Z" = sejak live mulai, versi penonton live. Di VOD bisa meleset +-30 dtk
(latensi live); cocokkan ulang dengan subtitle VOD (kata_waktu.py) saat memotong.
"""
import argparse
import json
import subprocess
import sys
import threading
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cari_momen import (CHAT_LAG, JARAK_KANDIDAT, fitur_audio, halus, jam, kelas_pesan, menit,  # noqa: E402
                        persentil, sinyal_chat)

SEG = 300
SR_W = 16000
# python -I mengabaikan PYTHONUTF8; konsol Windows cp1252 tidak bisa mencetak emoji chat
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def log(*a):
    print(datetime.now().strftime("[%H:%M:%S]"), *a, flush=True)


# ---------------------------------------------------------------- live
def info_live(url):
    r = subprocess.run(["yt-dlp", "-J", "--no-warnings", url], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return json.loads(r.stdout)


def masih_live(vid):
    i = info_live(f"https://www.youtube.com/watch?v={vid}")
    return bool(i and i.get("live_status") == "is_live")


def rekam_audio(vid, folder: Path, stop: threading.Event):
    """ffmpeg langsung dari HLS live, dipotong per 5 menit. Mati -> ambil URL baru, ulang."""
    (folder / "audio").mkdir(parents=True, exist_ok=True)
    while not stop.is_set():
        g = subprocess.run(["yt-dlp", "-g", "--no-warnings", "-f", "bestaudio/worst",
                            f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True)
        src = g.stdout.strip().splitlines()[-1] if g.stdout.strip() else ""
        if not src:
            if not masih_live(vid):
                break
            time.sleep(20)
            continue
        log("rekam audio: tersambung")
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", src, "-vn", "-c:a", "copy",
                        "-f", "segment", "-segment_time", str(SEG), "-reset_timestamps", "1", "-strftime", "1",
                        str(folder / "audio" / "seg_%Y%m%d-%H%M%S.ts")])
        if stop.is_set() or not masih_live(vid):
            break
        log("rekam audio: terputus, sambung ulang")
        time.sleep(5)
    log("rekam audio: selesai")


# ---------------------------------------------------------------- baca
def daftar_segmen(folder: Path, mulai):
    seg = []
    for p in sorted((folder / "audio").glob("seg_*.ts")):
        t = time.mktime(datetime.strptime(p.stem[4:], "%Y%m%d-%H%M%S").timetuple())
        seg.append([p, int(t - mulai), None])
    now = int(time.time() - mulai)
    for i, s in enumerate(seg):
        s[2] = min(seg[i + 1][1] if i + 1 < len(seg) else now, s[1] + SEG + 5)
    return seg  # [path, mulai_detik, selesai_detik]


def baca_chat_live(folder: Path, mulai):
    pesan = []
    for f in folder.glob("chat*/*.live_chat.json*"):  # chat, chat2, ... (tiap skrip dijalankan ulang)
        if "-Frag" in f.name:  # potongan mentah yt-dlp, isinya ikut ditulis ke .part
            continue
        for baris in f.open(encoding="utf-8", errors="ignore"):
            try:
                d = json.loads(baris)
                acts = d["replayChatItemAction"]["actions"]
            except (ValueError, TypeError, KeyError):
                continue
            for act in acts:
                try:
                    m = act["addChatItemAction"]["item"]
                    m = m.get("liveChatTextMessageRenderer") or m.get("liveChatPaidMessageRenderer")
                except (KeyError, TypeError, AttributeError):
                    continue
                if not isinstance(m, dict) or "timestampUsec" not in m:
                    continue
                teks = ""
                for run in m.get("message", {}).get("runs", []):
                    if "text" in run:
                        teks += run["text"]
                    elif "emoji" in run:
                        e = run["emoji"]
                        teks += e.get("emojiId", "") if len(e.get("emojiId", "")) <= 2 else \
                            " " + (e.get("shortcuts") or [""])[0] + " "
                pesan.append((int(m["timestampUsec"]) / 1e6 - mulai, m.get("authorExternalChannelId", ""),
                              teks.strip()))
    return pesan


def audio_rentang(seg, a, b):
    """float32 16 kHz untuk detik live [a, b) dari segmen-segmen."""
    out = np.zeros(int((b - a) * SR_W), dtype=np.float32)
    for p, s0, s1 in seg:
        if s1 <= a or s0 >= b:
            continue
        ss = max(0, a - s0)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", str(p), "-t", str(b - max(a, s0)),
                              "-ac", "1", "-ar", str(SR_W), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.float32)
        i = int((max(a, s0) - a) * SR_W)
        n = min(len(x), len(out) - i)
        out[i:i + n] = x[:n]
    return out


# ---------------------------------------------------------------- analisis
class Analis:
    def __init__(self, folder: Path, mulai, transkrip=True):
        self.folder, self.mulai = folder, mulai
        self.cache = {}  # segmen selesai -> (lonjak, ledak, db)
        self.kp = folder / "kandidat_live.json"
        self.lapor = json.loads(self.kp.read_text(encoding="utf-8")) if self.kp.exists() else []
        self.model = None
        self.transkrip = transkrip

    def tulis(self, teks_audio):
        if not self.transkrip:
            return ""
        if self.model is None:
            from faster_whisper import WhisperModel
            self.model = WhisperModel("small", device="cpu", compute_type="int8")
        segs, _ = self.model.transcribe(teks_audio, language="id", vad_filter=True)
        return " ".join(s.text.strip() for s in segs)

    def cek(self, akhir=False):
        seg = daftar_segmen(self.folder, self.mulai)
        if not seg:
            return []
        durasi = int(seg[-1][2])
        lonjak = np.zeros(durasi, np.float32)
        ledak = np.zeros(durasi, np.float32)
        db = np.zeros(durasi, np.float32)
        for i, (p, s0, s1) in enumerate(seg):
            selesai = i + 1 < len(seg) or akhir
            n = max(0, s1 - s0)
            f = self.cache.get(p) if selesai else None
            if f is None:
                f = fitur_audio(p, n)
                if selesai:
                    self.cache[p] = f
            lonjak[s0:s1], ledak[s0:s1], db[s0:s1] = (x[:n] for x in f)
        pesan = baca_chat_live(self.folder, self.mulai)
        cnt, rasio = sinyal_chat(pesan, durasi)

        s_audio = halus(np.maximum(persentil(lonjak), persentil(ledak)), 3)
        s_chat = halus(persentil(rasio), 5)
        w_chat = 0.45 if pesan else 0.0
        gab = halus((0.55 * s_audio + w_chat * s_chat) / (0.55 + w_chat), 5)
        kelas = [Counter() for _ in range(durasi)]
        for t, _, teks in pesan:
            i = int(t) - CHAT_LAG
            if 0 <= i < durasi:
                for k in kelas_pesan(teks):
                    kelas[i][k] += 1

        ambang = np.percentile(gab, 90)
        batas = durasi if akhir else durasi - 45  # beri waktu chat menyusul
        sudah = [c["puncak_detik"] for c in self.lapor]
        baru = []
        for i in np.argsort(-gab):
            if gab[i] < ambang or len(baru) >= 5:
                break
            i = int(i)
            if i < 30 or i > batas:
                continue
            if all(abs(i - d) >= JARAK_KANDIDAT for d in sudah + baru):
                baru.append(i)

        hasil = []
        for p in sorted(baru):
            k = Counter()
            for j in range(max(0, p - 10), min(durasi, p + 20)):
                k.update(kelas[j])
            contoh = Counter(x.lower() for t, _, x in pesan if p - 10 <= t - CHAT_LAG < p + 20 and 0 < len(x) <= 40)
            a0, a1 = max(0, p - 90), min(durasi, p + 30)
            c = {"puncak": jam(p), "puncak_menit": menit(p), "puncak_detik": p,
                 "skor_sinyal": round(float(gab[p]) * 100),
                 "audio": round(float(s_audio[max(0, p - 5):p + 5].max()) * 100),
                 "chat": round(float(s_chat[max(0, p - 5):p + 5].max()) * 100),
                 "suara_db_di_atas_median": round(float(db[max(0, p - 5):p + 5].max() - np.median(db[:durasi])), 1),
                 "chat_penulis_unik_30dtk": int(cnt[max(0, p - 10):p + 20].sum()),
                 "chat_kelas": dict(k.most_common()),
                 "chat_contoh": [m for m, _ in contoh.most_common(8)],
                 "konteks_mulai": jam(a0), "konteks_selesai": jam(a1),
                 "transkrip": self.tulis(audio_rentang(seg, a0, a1)),
                 "dilaporkan": datetime.now().strftime("%H:%M")}
            hasil.append(c)
        self.lapor += hasil
        self.kp.write_text(json.dumps(self.lapor, ensure_ascii=False, indent=1), encoding="utf-8")
        return hasil


def cetak(c):
    log(f"KANDIDAT BARU {c['puncak']} = {c['puncak_menit']} | sinyal {c['skor_sinyal']} audio {c['audio']} "
        f"chat {c['chat']} | {c['chat_kelas']} | chat: {' / '.join(c['chat_contoh'][:5])} | {c['transkrip'][-250:]}")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("folder")
    ap.add_argument("--interval", type=float, default=10, help="menit antar analisis")
    ap.add_argument("--tunggu", action="store_true")
    ap.add_argument("--tanpa-transkrip", action="store_true")
    a = ap.parse_args()
    folder = Path(a.folder)
    folder.mkdir(parents=True, exist_ok=True)

    while True:
        info = info_live(a.url)
        if info and info.get("live_status") == "is_live":
            break
        if not a.tunggu:
            sys.exit(f"Belum/tidak live ({info.get('live_status') if info else 'tidak ditemukan'}). Pakai --tunggu.")
        log("belum live, cek lagi 5 menit")
        time.sleep(300)

    vid = info["id"]
    mulai = info.get("release_timestamp") or info.get("timestamp") or time.time()
    meta = {"id": vid, "judul": info.get("title"), "channel": info.get("channel"),
            "url": f"https://www.youtube.com/watch?v={vid}", "mulai_live": mulai,
            "mulai_live_jam": datetime.fromtimestamp(mulai).strftime("%Y-%m-%d %H:%M:%S")}
    (folder / "info.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    if "windah" not in (str(info.get("channel")) + str(info.get("uploader"))).lower():
        log(f"PERINGATAN: channel '{info.get('channel')}' bukan Windah Basudara")
    log(f"LIVE: {meta['judul']} | mulai {meta['mulai_live_jam']} | {meta['url']}")

    n = 1
    while (folder / f"chat{n if n > 1 else ''}").exists():
        n += 1
    cdir = folder / f"chat{n if n > 1 else ''}"  # dijalankan ulang = folder chat baru, yang lama tetap dibaca
    cdir.mkdir()
    chat = subprocess.Popen(["yt-dlp", "--no-warnings", "--skip-download", "--write-subs", "--sub-langs", "live_chat",
                             "-o", str(cdir / "live.%(ext)s"), meta["url"]],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stop = threading.Event()
    ta = threading.Thread(target=rekam_audio, args=(vid, folder, stop), daemon=True)
    ta.start()

    an = Analis(folder, mulai, transkrip=not a.tanpa_transkrip)
    try:
        while ta.is_alive():
            ta.join(timeout=a.interval * 60)
            akhir = not ta.is_alive()
            try:
                baru = an.cek(akhir=akhir)
                for c in baru:
                    cetak(c)
                log(f"cek selesai: {len(baru)} kandidat baru, total {len(an.lapor)}")
            except Exception as e:  # analisis gagal jangan hentikan rekaman
                log(f"cek gagal: {e!r}")
    except KeyboardInterrupt:
        stop.set()
    chat.terminate()
    log(f"LIVE SELESAI. Semua kandidat: {an.kp}")


if __name__ == "__main__":
    main()
