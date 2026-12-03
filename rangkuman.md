# Rangkuman sesi cloud klip-windah (3 Des 2026) - untuk dilanjutkan di Claude desktop (sesi lokal)

## Langkah pertama di laptop
1. Merge PR [editornewbie292-pixel/simulasi-suling-pamanku#17](https://github.com/editornewbie292-pixel/simulasi-suling-pamanku/pull/17), lalu di folder repo:
   ```bash
   git checkout main
   ```
   ```bash
   git pull
   ```
2. Buka Claude desktop (Claude Code) di folder repo ini, lalu tulis:
   "baca rangkuman.md lalu lanjutkan live #17".

## Yang sudah dikerjakan di sesi cloud
- Membedah 6 klip referensi Windah > 50K dari pengguna + riset vidIQ #windahGTAVI (klip Windah > 50K, sudah dicek
  benar Windah). Hasil: `.claude/skills/klip-windah/riset/tren-windahGTAVI-2026-12-03.md`.
- **Temuan utama**: klip > 50K tidak bergantung pada satu teriakan. Mesinnya **persona Windah konsisten +
  pengulangan (>= 3x) + ironi yang disadari penonton**. Durasi pemenang 60 dtk - 3 menit. Caption menamai ironinya.
- Bobot pola (3 Des): persona vs kenyataan, Windah vs chat berulang, trik/aksi nekat, sus/Lucia = +2;
  misteri/easter egg, kaget, ikut tren, NPC kacau = +1; koleksi "Core" gagal sok gaya (lintas live) dihidupkan lagi.
- Skill diperbarui (PR #17): aturan kurasi di `SKILL.md`, alur "JSON Gemini -> cek subtitle -> unduh mulai-30 s.d.
  akhir+30 dtk -> cek gambar", prompt Gemini di `.claude/skills/klip-windah/prompt/prompt-gemini-pencari-momen.md`,
  `cari_momen.py` punya kelas chat baru (minta/jilat, bongkar, tren) dan tanda `[ULANG]` di `timeline.txt`.

## Live #17 (mQ7Hd8780zU) - daftar dari Gemini, sudah dicek ke subtitle YouTube
Urutan prioritas setelah dicek. Kolom "Unduh" sudah termasuk buffer ±30 dtk.

| # | Momen | Pola | Waktu momen | Unduh |
|---|---|---|---|---|
| 1 | "Bintang tiga ibarat minum air putih" -> bajak mobil acak -> ternyata mobil incaran Randy -> "master plan, one step ahead, game sense" | persona vs kenyataan | 0:48:04-0:51:26 | 0:47:34-0:51:56 |
| 2 | "Gua punya ide" x8 + "trust me" -> pura-pura nasabah -> "emang barbar bro" | persona vs kenyataan | 0:36:27-0:38:15 | 0:35:57-0:38:45 |
| 3 | "Ganti mobil udah aman, santai Pak" -> polisi tetap lihat -> ngamuk "bocil-bocil idiot" | persona + vs chat | 0:44:37-0:47:07 | 0:44:07-0:47:37 |
| 4 | "Orang pertama di Indo" dapat cutscene tato couple, diulang ±5x | persona (berulang) | 0:27:09-0:30:05 | 0:26:39-0:30:35 |
| 5 | "Cewek-cewek only" voting make-up Lucia -> "gak usah voting lagi, just trust me" (part 2 dari klip 127K) | vs chat berulang | 1:11:56-1:14:33 | 1:11:26-1:15:03 |
| 6 | "Orang profesional gak usah pakai masker" -> nyasar "ruang rapat setan" -> tag "kalau siang gua rajanya" nabrak tiang, "emang sengaja gua mau belok" | persona vs kenyataan | 1:23:24-1:26:58 | 1:22:54-1:27:28 |
| 7 | Restart sambil nyalahin Vini -> "cuma gua yang berhasil one try" (JANGAN buang bagian restart 2:39:41) | persona vs kenyataan | 2:39:26-2:43:28 | 2:38:56-2:43:58 |
| 8 | Baju couple "bungkam bocil bad ending" -> dihapus cutscene, "capek-capek gua ganti baju" | persona vs kenyataan | 1:31:35-1:34:25 | 1:31:05-1:34:55 |
| 9 | ATM: ngatain chat "sotoy" lalu "kan udah gua bilang" (ironinya ambigu, cek gambar) | persona | 0:18:01-0:19:58 | 0:17:31-0:20:28 |
| Core | "Mobil gua didesain buat offroad, kalem" -> nabrak | koleksi Core | 0:40:56-0:41:20 | 0:40:26-0:41:50 |

Dibuang: Niko Bellic 2:51 (cutscene, reaksi Windah minim, spoiler besar). Calon tambahan dari tanda `[ULANG]` yang
terlewat Gemini, perlu dicek: "moderator" x3 (0:33-0:35), "one try" x4 (2:46-2:48).
Ide: momen 2, 6, 7 = "Windah sok perampok profesional" di live yang sama -> bisa satu klip gaya Core.

## Perintah unduh (langsung ke folder repo `hasil-klip/live17/`)
Jalankan dari folder repo, satu per satu. H.264 supaya ringan diputar. Atau minta sesi lokal menjalankan
`bash .claude/skills/klip-windah/scripts/ambil-link URL hasil-klip/live17 MULAI-SELESAI` untuk tiap baris tabel.

```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*0:47:34-0:51:56" -P hasil-klip/live17 -o "01-masterplan.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*0:35:57-0:38:45" -P hasil-klip/live17 -o "02-punyaide.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*0:44:07-0:47:37" -P hasil-klip/live17 -o "03-gantimobil.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*0:26:39-0:30:35" -P hasil-klip/live17 -o "04-pertamaindo.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*1:11:26-1:15:03" -P hasil-klip/live17 -o "05-cewekonly.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*1:22:54-1:27:28" -P hasil-klip/live17 -o "06-profesional.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*2:38:56-2:43:58" -P hasil-klip/live17 -o "07-onetry.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*1:31:05-1:34:55" -P hasil-klip/live17 -o "08-bajucouple.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*0:17:31-0:20:28" -P hasil-klip/live17 -o "09-atm.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
```bash
yt-dlp -f "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]" --download-sections "*0:40:26-0:41:50" -P hasil-klip/live17 -o "core-offroad.%(ext)s" "https://www.youtube.com/live/mQ7Hd8780zU"
```
Catatan: peringatan ffmpeg "Late SEI is not implemented" aman diabaikan. Hasil 1080p60 yang patah-patah di HP
tidak masalah untuk edit (di-render ulang).

## Tugas untuk sesi lokal (Claude)
1. Pastikan `hasil-klip/live17/` berisi potongan di atas (unduh yang belum ada).
2. **Cek gambar** setiap potongan (`klip-windah analisis ... --transkrip`): kejadian + kutipan harus ada; titik potong
   pakai `kata_waktu.py`/transkrip. Tidak ada = bilang, jangan ditebak.
3. Kirim tabel hasil cek (waktu "jam .. menit .. detik ..", pola, alasan, yang dibuang), lalu **BERHENTI menunggu
   pengguna memilih nomor**. Setelah dipilih: pertanyaan edit bernomor (format 9:16/kotak, caption yang menamai
   ironi), lalu "Alur klip dari live panjang" di SKILL.md.
4. Usul caption (menamai ironi): #1 "MASTER PLAN KATANYA 🥶", #2 "GUA PUNYA IDE (x8) 🗿", #5 "VIEWERS COWO GA DIANGGEP
   PART 2 🗿", #7 "ONE TRY KATANYA (PADAHAL BARU RESTART) 🤓" - konfirmasi ke pengguna dulu.

## Belum diputuskan pengguna
- Nama sound tren di referensi 4/5, dan apakah sound ditempel sendiri di TikTok.
- Pakai vidIQ (kredit) untuk cek trending sound saat cari-momen? Sisa kredit vidIQ: 80 dari 150 (reset 28 Des).
