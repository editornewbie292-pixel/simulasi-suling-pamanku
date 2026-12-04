# Prinsip Memilih Momen FYP (klip-windah)

> Aturan memilih dan memotong momen. Tidak membahas gaya visual (format, judul putih, impact, mosaik):
> itu ada di SKILL.md. File ini dipakai oleh `cari-momen` (memilih kandidat) dan saat menyusun `buang`
> (memotong). Asal-usulnya: klip `3_Windah_TeknikBir_Utuh_GTA6` (27 Nov 2026) kalah jauh dari klip FYP
> momen yang sama milik kreator lain. Bedanya bukan di momen, tapi di cara memilih dan memotongnya.

---

## 0. Yang dinilai FYP

Algoritma hanya membaca perilaku penonton:

1. **Berhenti scroll**: ditentukan 1–3 detik pertama
2. **Retensi**: ditonton sampai habis (paling berat)
3. **Rewatch**: diputar ulang
4. **Komentar / share**

Momen yang bagus memaksa keempatnya terjadi. Lucu saja tidak cukup kalau penonton pergi di detik 5.

---

## 1. Aturan inti

1. **Pilih dari layar dan reaksi, bukan dari transkrip.** Transkrip hanya untuk mencari titik potong
   (`kata_waktu.py`). Penentu momennya adalah apa yang terjadi di gameplay dan di wajah Windah.
   Bagian tanpa dialog tetapi Windah tertawa lebar = kandidat kuat, jangan dibuang.
2. **Lingkaran terbuka.** Di detik awal harus muncul pertanyaan di kepala penonton
   ("berhasil nggak?", "kok bisa?", "habis ini ngapain?"). Jawaban penuhnya baru keluar di akhir.
   Kalau jawabannya keluar di tengah, akhiri klip di situ.
3. **Mulai dari persiapan, bukan dari sesumbar.** Tunjukkan rencana atau triknya disiapkan
   (contoh: beli bir di minimarket dulu). Penonton harus **melihat** triknya, jangan cuma **diberi tahu**.
4. **Simpan pembuktian.** Proses dan hasil yang membuktikan klaim (pecah etalase, jarahan masuk tas,
   tetap tanpa bintang) adalah payoff. Jangan dianggap "jalan-jalan" lalu dibuang.
5. **Durasi mengikuti bentuk momen, tidak dipatok.** Lihat §4.
6. **Potong hanya bagian mati:** menu, loading, menunggu, nyasar, mengulang kalimat, ngobrol di luar
   topik. Jangan memotong sampai sebab-akibatnya patah (penonton harus tetap paham kenapa A jadi B).

---

## 2. Jenis momen yang biasanya meledak

| Pola | Isi | Contoh |
|---|---|---|
| Sesumbar → gagal | ngaku jago, hasilnya memalukan | "orang pertama yang salto" → kependekan |
| Sesumbar → berhasil absurd | rencana bodoh tapi sukses | rampok pakai bir tanpa bintang ("iq+ketenangan") |
| Eskalasi kacau | masalah kecil membesar terus | ngejar orang → disambit sendal → kepental |
| Kaget / takut | reaksi spontan ekstrem | jumpscare, mati mendadak |
| Interaksi chat/donasi | chat/donasi mengubah jalan cerita | disuruh chat, dituruti |
| "Kok bisa?" | glitch, kebetulan, fisika aneh | NPC/mobil melayang |
| Kebodohan berulang | salah yang sama 3x, makin lucu | gagal parkir berkali-kali |
| Persona vs kenyataan | Windah sok jago/jenius/profesional, bukti sebaliknya terlihat penonton | "let's Google" lalu "ini teori gila gua" |
| Windah vs chat, berulang | aksi/kalimat yang sama ke chat >= 3x, ego/pilih kasih | "selamat kamu jadi moderator" ±7x |

Polanya sama: **harapan vs kenyataan**. Makin jauh jaraknya, makin kuat.
Untuk Windah, prioritaskan dua pola sesumbar karena paling cocok dengan karakternya.
Pola mana yang sedang **naik** di #windahGTAVI berubah tiap minggu: lihat `../riset/` (file terbaru, bagian
"Bobot tren"), dan tambahkan bobotnya ke skor §7.

---

## 3. Anatomi punchline

1. **Setup**: rencananya apa
2. **Harapan**: penonton membayangkan hasilnya
3. **Belokan**: yang terjadi beda dari bayangan
4. **Reaksi**: Windah tertawa, teriak, atau bengong ← **ini punchline-nya**
5. **Tag**: komentar susulan yang memancing tawa kedua ("cair cair cair",
   "kalian pikir gua jago di konten doang?")

Larangan:
- Jangan memotong **sebelum reaksi selesai**.
- Jangan membuang **tag**. Tawa kedua sering lebih besar dan memicu rewatch.
- `impact` ditaruh di **belokan atau awal reaksi**, bukan di kalimat setup.

---

## 4. Dua bentuk klip, jangan dicampur

| | Klip punchline | Klip misi |
|---|---|---|
| Durasi | 10–30 dtk | 1–3 menit |
| Isi | 1 lelucon: setup → belokan → reaksi → tag | rangkaian payoff kecil tiap 10–20 dtk |
| Hook | belokannya cepat datang | misi/tantangan jelas di detik awal |
| Akhir | tag | payoff terbesar + reaksi, atau bukti misinya tuntas |
| Contoh | salto kependekan | rampok tanpa bintang |

Klip misi tetap boleh dipotong di dalam, asal **setiap 10–20 detik ada kejadian baru**.
Kalau ada jeda lebih dari ~20 dtk tanpa kejadian/reaksi, potong bagian itu, tapi jangan sampai
langkah misinya hilang.

Kesalahan klip teknik bir: momen **misi** dipotong seperti momen **punchline** (57 dtk). Hasilnya
tanggung: terlalu panjang untuk satu lelucon, terlalu pendek untuk misi. Versi FYP-nya ±3 menit:
nyetir → beli bir → masuk toko → lempar → CCTV → brankas → pecah etalase → jarahan.

---

## 5. Titik mulai dan titik akhir

**Mulai** (pilih yang paling awal yang masih padat):
- titik ketika penonton **paham tujuannya**, atau
- titik ketika **persiapannya terlihat**.
- Kalau setup panjang dan datar: **cold open**, yaitu 1–2 detik puncak dulu lalu mundur ke awal.

**Akhir** (pilih salah satu):
- tepat setelah **reaksi + tag** dari payoff terbesar;
- di kalimat yang **memancing komentar** (klaim sombong, pertanyaan, bahan debat);
- di titik yang **nyambung ke awal** supaya klip ter-loop (rewatch).

Jangan berakhir di suasana datar, misalnya setelah tawanya habis atau saat Windah sudah ganti topik.

---

## 6. Pemicu komentar dan share

Minimal satu harus ada:
- **Kalimat yang bisa dikutip** ("absolute cinema", "smooth criminal", "iq+ketenangan")
- **Bahan debat** ("bug atau skill?", "harusnya lewat belakang")
- **Inside joke** komunitas Windah
- **Bisa dikirim ke teman** ("liat nih kelakuan bang windah")

Kalimat terbaik dari momen itu juga jadi bahan judul (lihat `gaya-judul-postingan`).

---

## 7. Skor kandidat (dipakai `cari-momen`)

Nilai setiap kandidat 0–2 per kolom:

| Kolom | 0 | 1 | 2 |
|---|---|---|---|
| **Hook** | detik 3 belum ada apa-apa | ada, tapi lambat | pertanyaan/tantangan jelas ≤3 dtk |
| **Jarak harapan–kenyataan** | sesuai dugaan | agak mengejutkan | jauh / absurd |
| **Payoff visual** | cuma omongan | sebagian terlihat | jelas terlihat tanpa suara |
| **Reaksi** | datar | senyum / komentar | tertawa lebar, teriak, bengong, ATAU persona kuat yang diulang (riset 3 Des) |
| **Tag / tawa kedua** | tidak ada | ada, lemah | ada dan kuat |
| **Berdiri sendiri** | butuh konteks live | butuh 1 kalimat judul | paham tanpa konteks |
| **Pemicu komentar/share** | tidak ada | 1 | 2 atau lebih |

- **≥10**: prioritas, dibuat duluan
- **7–9**: layak, kalau stok momen kurang
- **≤6**: buang, atau gabung ke momen lain kalau berurutan

Format baris kandidat (tambahan dari format yang sudah ada). Contoh nyata: adegan beli bir sampai jarahan
di live #11 (`5m-Xi8lgvWY`), rentang sumber klip `3_Windah_TeknikBir_Utuh_GTA6`:

```
⏱ jam 1 menit 13 detik 6 – jam 1 menit 16 detik 20 | MISI | skor 12/14
   Pola: sesumbar → berhasil absurd. Hook: "rampok tanpa bintang, modal bir".
   Mulai: beli bir di minimarket. Akhir: jarahan masuk tas, tetap tanpa bintang + tawa.
   Kutipan: "smooth criminal", "cair cair cair". ⚠️ (jika sensitif)
```

---

## 8. Lima tes sebelum render

1. **Tes satu kalimat**: bisa diceritakan ke teman dalam satu kalimat dan tetap lucu?
2. **Tes tanpa konteks**: orang yang tidak nonton live-nya paham?
3. **Tes tanpa suara**: kalau di-mute, gambarnya masih menarik?
4. **Tes detik 3**: sudah ada pertanyaan di kepala penonton?
5. **Tes ujung**: berakhir di reaksi atau tag, bukan di suasana datar?

Satu tes gagal = perbaiki titik mulai/akhir dulu. Dua tes atau lebih gagal = ganti momen.

---

## 9. Daftar kesalahan yang pernah terjadi (jangan diulang)

| Klip | Kesalahan | Seharusnya |
|---|---|---|
| 3_Windah_TeknikBir_Utuh_GTA6 | memilih dari transkrip | pilih dari layar + reaksi |
| 3_Windah_TeknikBir_Utuh_GTA6 | mulai dari sesumbar "pakai trik gua" | mulai dari beli bir |
| 3_Windah_TeknikBir_Utuh_GTA6 | membuang pecah etalase & jarahan (Windah tertawa paling lebar di situ) | simpan sebagai pembuktian |
| 3_Windah_TeknikBir_Utuh_GTA6 | momen misi dipadatkan jadi 57 dtk | klip misi 1–3 menit |
| 3_Windah_TeknikBir_Utuh_GTA6 | tidak ada tantangan sebagai hook | "rampok tanpa dapat bintang" |
