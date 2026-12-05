---
name: watermark-removal
description: Hapus watermark/logo/teks/timestamp yang TERLIHAT dari gambar atau video milik pengguna sendiri (mis. watermark aplikasi editor, logo di klip render sendiri, timestamp kamera) dengan ffmpeg delogo, crop, blur, atau inpainting OpenCV; juga menambah watermark sendiri. Pakai saat pengguna bilang "hapus watermark ini", "buang logo di pojok", "hilangkan timestamp", "tambah watermark". BUKAN untuk menghapus watermark AI tersembunyi (SynthID, C2PA/Content Credentials) atau menyembunyikan bahwa konten dibuat AI.
---

# Hapus Watermark Terlihat

Untuk konten milik pengguna sendiri, berlisensi, atau dengan izin. Jika file jelas milik kreator lain (mis. klip TikTok/YouTube orang lain dengan watermark akun mereka) untuk diunggah ulang, jelaskan risiko hak cipta dan jangan diproses.

**Di luar cakupan:** menghapus watermark AI tak kasatmata (SynthID dsb.) atau metadata provenance AI (C2PA) supaya konten tidak terdeteksi sebagai AI. Tolak dengan singkat dan jelaskan bahwa platform mewajibkan label konten AI.

## Alur kerja

1. Periksa file: `ffprobe -v error -show_entries stream=width,height,r_frame_rate,duration -of default=nw=1 in.mp4`
2. Temukan posisi watermark: ambil satu frame dan lihat.
   `ffmpeg -ss 2 -i in.mp4 -frames:v 1 /tmp/frame.png`
   Lalu baca gambarnya (Read tool), tentukan kotak `x,y,w,h` dalam piksel. Kalau ragu, gambar kotak dugaan untuk dicek:
   `convert /tmp/frame.png -fill none -stroke red -strokewidth 3 -draw "rectangle X,Y X2,Y2" /tmp/cek.png`
3. Pilih metode (tabel di bawah), proses, lalu ambil frame hasil dan cek ulang sebelum mengirim.

## Pilih metode

| Situasi | Metode |
|---|---|
| Logo kecil di pojok, latar sederhana | `delogo` ffmpeg (paling cepat) |
| Latar bertekstur / hasil delogo kelihatan blur | `scripts/inpaint.py` (OpenCV inpainting) |
| Watermark di tepi, boleh kehilangan sedikit frame | crop lalu scale balik |
| Asal tidak terbaca saja (mis. plat nomor) | blur area |
| Watermark berpindah posisi | beberapa `--box`/`delogo` dengan rentang waktu (`enable='between(t,a,b)'`) |

## Perintah

```bash
# delogo (video) — area harus sedikit di dalam batas frame
ffmpeg -i in.mp4 -vf "delogo=x=20:y=20:w=180:h=60" -c:v libx264 -crf 18 -c:a copy out.mp4

# delogo hanya di detik 0–5
ffmpeg -i in.mp4 -vf "delogo=x=20:y=20:w=180:h=60:enable='between(t,0,5)'" -c:a copy out.mp4

# Inpainting (gambar atau video; audio asli ikut)
python3 .claude/skills/watermark-removal/scripts/inpaint.py in.mp4 out.mp4 --box 20,20,180,60
python3 .claude/skills/watermark-removal/scripts/inpaint.py in.png out.png --box 20,20,180,60 --box 900,1000,150,40
#   --mask mask.png (putih = hapus), --start/--end detik, --radius, --method ns

# Crop tepi bawah 60px lalu kembalikan ukuran
ffmpeg -i in.mp4 -vf "crop=iw:ih-60:0:0,scale=1920:1080,setsar=1" -c:a copy out.mp4

# Blur area
ffmpeg -i in.mp4 -filter_complex "[0:v]crop=180:60:20:20,boxblur=10[b];[0:v][b]overlay=20:20" -c:a copy out.mp4

# Gambar (ImageMagick 6: `convert`)
convert in.png -crop 1080x1800+0+0 +repage out.png
```

## Tambah watermark sendiri

```bash
ffmpeg -i in.mp4 -vf "drawtext=text='@akunku':x=w-tw-20:y=h-th-20:fontsize=36:fontcolor=white@0.6" -c:a copy out.mp4
ffmpeg -i in.mp4 -i logo.png -filter_complex "overlay=W-w-20:20" -c:a copy out.mp4
```

## Catatan kualitas

- Butuh `opencv-python-headless` untuk inpaint.py: `pip install opencv-python-headless`.
- Inpainting/delogo paling bagus untuk area kecil di latar sederhana; watermark besar di tengah wajah/objek detail hasilnya akan terlihat "bekas".
- Selalu `-crf 18` atau lebih rendah dan `-c:a copy` agar kualitas dan audio terjaga.
