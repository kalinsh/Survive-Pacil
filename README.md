<<<<<<< HEAD
# Survive, Pacil!
=======
<<<<<<< HEAD
# Survive, Pacil! (Versi Python OOP + Pygame)

Proyek simulasi kehidupan dan literasi keuangan **30 hari** sebagai **Panda**, mahasiswa Fasilkom UI, bersama **Palem** dan **Pacul**.

## Fitur Utama & Pembaruan Terbaru
- Dibangun penuh menggunakan **Python OOP** (`class` terpisah untuk model data, engine simulasi, pengelola audio, komponen UI, dan aplikasi utama) + **Pygame**.
- **Aturan Awal Baru**: Seluruh bar kesehatan, kebahagiaan, akademik, dan uang dimulai dari **50%** dengan uang saku awal **Rp1.500.000**.
=======
# Survive, Pacil! (Python OOP + Pygame)
>>>>>>> d21ccd6056feb097e3fb21c7de5f47213841def5

Game simulasi kehidupan dan literasi keuangan selama 30 hari. Pemain menjadi Panda, mahasiswa Fasilkom UI, bersama Palem dan Pacul. Dibuat dengan Python OOP dan PyGame untuk proyek kelompok DDP 1 (Semester Gasal 2026-2027).

## Latar Belakang Masalah

Mahasiswa baru sering belum terbiasa mengatur uang bulanan, sehingga kesehatan, akademik, dan kebahagiaan ikut terganggu. [Tambahkan hasil survei kalian, kalau ada.]

## Fitur Utama
<<<<<<< HEAD

- Dibangun dengan Python OOP: class terpisah untuk model data, engine simulasi, pengelola audio, komponen UI, dan aplikasi utama.
- Aturan awal: bar kesehatan, kebahagiaan, dan akademik dimulai dari 50%, dengan uang saku awal Rp1.500.000.
- Pengeluaran realistis mahasiswa kos:
  - Token listrik bulanan (Rp100.000) dan paket data internet (Rp50.000).
  - Galon air minum kos setiap 2 minggu (Rp22.000).
  - Kebutuhan mingguan (sampo dan sabun, odol dan tisu, skincare, snack dan stok belajar).
  - Event darurat kecelakaan di jalan kampus (Hari 27).
- 5 ending dan rapor akhir berisi ringkasan pengeluaran dan tips.
- Aset: 10 sprite karakter PNG, 5 latar adegan, 4 audio MP3 (BGM, SFX klik, notifikasi), dan font Fredoka di `assets/fonts/`.

=======
- Dibangun penuh menggunakan **Python OOP** (`class` terpisah untuk model data, engine simulasi, pengelola audio, komponen UI, dan aplikasi utama) + **Pygame**.
- **Aturan Awal**: Seluruh bar kesehatan, kebahagiaan, akademik, dan uang dimulai dari **50%** dengan uang saku awal **Rp1.500.000**.
>>>>>>> 87a68a1927b0c2f0522bf944134f8f027f9f8064
- **Pengeluaran Realistis Mahasiswa Kos**:
  - Tagihan token listrik bulanan (`Rp100.000`) & paket data internet bulanan (`Rp50.000`).
  - Galon air minum kos setiap 2 minggu (`Rp22.000`).
  - Kebutuhan hidup mingguan (sampo & sabun, odol & tisu, skincare & face wash, snack & stok belajar).
  - Event darurat **kecelakaan di jalan kampus** menjelang akhir bulan (Hari 27).
- Menggunakan **10 sprite karakter PNG transparan**, **5 background scene**, **4 track audio MP3** (BGM + SFX klik & notifikasi), dan **font Fredoka** asli yang sudah dibundel di `assets/fonts/`.
>>>>>>> d21ccd6056feb097e3fb21c7de5f47213841def5

## Struktur File

- `main.py`: titik masuk aplikasi.
- `config.py`: konstanta aturan, warna, path aset, fungsi utilitas.
- `models.py`: class model (`MenuItem`, `DialogueLine`, `EventChoice`, `GameEvent`, `ExpenseEntry`, `PlayerStatus`, `RaporAkhir`).
- `data_cerita.py`: prolog, katalog makanan/jajan/kafe, event tetap, dan 12 kartu acak.
- `engine.py`: class `GameEngine` untuk giliran harian, validasi saldo, potongan makan dasar, dan evaluasi ending.
- `audio_manager.py`: class `SoundManager` berbasis `pygame.mixer`.
- `ui_components.py`: komponen UI (`CalendarWidget`, `StatBarCard`, `CircleIconButton`, `PillButton`, `AssetLoader`, `FontCache`).
- `game_app.py`: class `SurvivePacilPygameApp` (prolog, menu, layar permainan, modal, rapor).

## Cara Menjalankan

Butuh Python 3.10 atau lebih baru.

```
git clone https://github.com/kalinsh/Survive-Pacil.git
cd Survive-Pacil
pip install -r requirements.txt
python main.py
```

`requirements.txt` memasang `pygame-ce` (tetap di-import sebagai `pygame`).

## Anggota Kelompok

- Shinta Maharani Kalyna
- Tubagus Mohammad Fahri Arrazi
- Widia Talenta Silalahi

## Kredit

- Font: Fredoka (Google Fonts, lisensi terbuka).
- Sprite, latar, dan audio: [sumber atau pembuatnya].

## Video Demonstrasi

https://youtu.be/cY9og5fsZjs