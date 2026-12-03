#!/usr/bin/env python3
"""Unduh chat replay + transkrip (subtitle otomatis) sebuah live YouTube, gabung jadi satu file .md.

Pakai (di laptop / IP rumah; di server cloud YouTube memblokir dengan cek bot):
    python livechat_md.py URL [FOLDER] [--bahasa id] [--menit 1]

Hasil: FOLDER/<id>.md - per blok N menit: ucapan (transkrip) lalu chat berurutan waktu.
Unduhan (vtt, live_chat.json) disimpan di FOLDER dan dipakai ulang bila sudah ada.
Butuh: yt-dlp (pip install -U yt-dlp).
"""
import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def yt_dlp_cmd():
    exe = shutil.which("yt-dlp")
    return [exe] if exe else [sys.executable, "-m", "yt_dlp"]


def jam(detik):
    detik = max(0, int(detik))
    return f"{detik // 3600:02d}:{detik % 3600 // 60:02d}:{detik % 60:02d}"


def ke_detik(t):
    h, m, s = t.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def baca_vtt(path):
    """Subtitle otomatis YouTube: tiap cue mengulang baris sebelumnya. Ambil baris baru saja."""
    hasil, terakhir = [], None
    blok = Path(path).read_text(encoding="utf-8").split("\n\n")
    for b in blok:
        baris = b.strip().splitlines()
        idx = next((i for i, x in enumerate(baris) if "-->" in x), None)
        if idx is None:
            continue
        mulai = ke_detik(baris[idx].split("-->")[0].strip())
        for teks in baris[idx + 1:]:
            teks = html.unescape(re.sub(r"<[^>]+>", "", teks)).strip()
            if teks and teks != terakhir:
                hasil.append((mulai, teks))
                terakhir = teks
    return hasil


def teks_runs(msg):
    out = []
    for r in (msg or {}).get("runs", []):
        if "text" in r:
            out.append(r["text"])
        elif "emoji" in r:
            e = r["emoji"]
            out.append(e.get("emojiId") if not e.get("isCustomEmoji") else
                       (e.get("shortcuts") or [":emoji:"])[0])
    return "".join(out)


def baca_chat(path):
    hasil = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        rep = d.get("replayChatItemAction", {})
        off = int(rep.get("videoOffsetTimeMsec", 0)) / 1000
        for a in rep.get("actions", []):
            item = a.get("addChatItemAction", {}).get("item", {})
            for jenis, r in item.items():
                if jenis not in ("liveChatTextMessageRenderer", "liveChatPaidMessageRenderer",
                                 "liveChatMembershipItemRenderer", "liveChatPaidStickerRenderer"):
                    continue
                nama = r.get("authorName", {}).get("simpleText", "?")
                pesan = teks_runs(r.get("message") or r.get("headerSubtext"))
                if jenis == "liveChatPaidMessageRenderer":
                    pesan = f"💰 {r.get('purchaseAmountText', {}).get('simpleText', '')} {pesan}"
                elif jenis == "liveChatPaidStickerRenderer":
                    pesan = f"💰 stiker {r.get('purchaseAmountText', {}).get('simpleText', '')}"
                elif jenis == "liveChatMembershipItemRenderer":
                    pesan = f"⭐ member {pesan}"
                if pesan.strip():
                    hasil.append((off, nama, pesan.strip()))
    hasil.sort(key=lambda x: x[0])
    return hasil


def unduh(url, folder, bahasa):
    folder.mkdir(parents=True, exist_ok=True)
    info = json.loads(subprocess.run(yt_dlp_cmd() + ["-J", "--no-warnings", url],
                                     check=True, capture_output=True, text=True).stdout)
    vid = info["id"]
    tmpl = str(folder / "%(id)s.%(ext)s")
    vtt = next(iter(folder.glob(f"{vid}.{bahasa}*.vtt")), None)
    if not vtt:
        subprocess.run(yt_dlp_cmd() + ["--skip-download", "--write-auto-subs", "--write-subs",
                                       "--sub-langs", bahasa, "--sub-format", "vtt", "-o", tmpl, url])
        vtt = next(iter(folder.glob(f"{vid}.{bahasa}*.vtt")), None)
    chat = folder / f"{vid}.live_chat.json"
    if not chat.exists():
        print("Mengunduh chat replay (live panjang bisa 10-30 menit)...", file=sys.stderr)
        subprocess.run(yt_dlp_cmd() + ["--skip-download", "--write-subs", "--sub-langs", "live_chat",
                                       "-o", tmpl, url])
    return info, vtt, chat if chat.exists() else None


def tulis_md(info, transkrip, chat, out, menit):
    lebar = menit * 60
    akhir = max([t for t, _ in transkrip] + [c[0] for c in chat] + [info.get("duration") or 0])
    url = info.get("webpage_url") or f"https://www.youtube.com/watch?v={info['id']}"
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# {info.get('title', info['id'])}\n\n")
        f.write(f"- Channel: {info.get('channel', '')}\n- Link: {url}\n")
        if info.get("duration"):
            f.write(f"- Durasi: {jam(info['duration'])}\n")
        f.write(f"- Baris transkrip: {len(transkrip)} | Pesan chat: {len(chat)}\n")
        f.write("- Transkrip = subtitle otomatis YouTube (bisa salah dengar). "
                "Waktu chat = posisi di video replay.\n\n")
        it, ic = 0, 0
        for awal in range(0, int(akhir) + 1, lebar):
            batas = awal + lebar
            uc = []
            while it < len(transkrip) and transkrip[it][0] < batas:
                uc.append(transkrip[it][1]); it += 1
            ch = []
            while ic < len(chat) and chat[ic][0] < batas:
                ch.append(chat[ic]); ic += 1
            if not uc and not ch:
                continue
            f.write(f"## [{jam(awal)}]({url}&t={awal}s)\n\n")
            if uc:
                f.write("**Ucapan:** " + " ".join(uc) + "\n\n")
            if ch:
                f.write(f"**Chat ({len(ch)}):**\n\n")
                for t, nama, pesan in ch:
                    pesan = pesan.replace("\n", " ")
                    f.write(f"- `{jam(t)}` **{nama}**: {pesan}\n")
                f.write("\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("folder", nargs="?", default=None)
    ap.add_argument("--bahasa", default="id")
    ap.add_argument("--menit", type=int, default=1, help="lebar blok dalam menit")
    a = ap.parse_args()
    m = re.search(r"(?:v=|youtu\.be/|/live/|/shorts/)([\w-]{11})", a.url)
    folder = Path(a.folder or f"livechat-{m.group(1) if m else 'video'}")
    info, vtt, chat = unduh(a.url, folder, a.bahasa)
    transkrip = baca_vtt(vtt) if vtt else []
    pesan = baca_chat(chat) if chat else []
    if not vtt:
        print("⚠️ Subtitle otomatis belum tersedia (biasanya muncul beberapa jam setelah live selesai).",
              file=sys.stderr)
    if not chat:
        print("⚠️ Chat replay tidak tersedia.", file=sys.stderr)
    out = folder / f"{info['id']}.md"
    tulis_md(info, transkrip, pesan, out, a.menit)
    print(out)


if __name__ == "__main__":
    main()
