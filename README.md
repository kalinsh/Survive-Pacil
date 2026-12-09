<<<<<<< HEAD
# Survive, Pacil! (Versi Python OOP + Pygame)

Proyek simulasi kehidupan dan literasi keuangan **30 hari** sebagai **Panda**, mahasiswa Fasilkom UI, bersama **Palem** dan **Pacul**.

## Fitur Utama & Pembaruan Terbaru
- Dibangun penuh menggunakan **Python OOP** (`class` terpisah untuk model data, engine simulasi, pengelola audio, komponen UI, dan aplikasi utama) + **Pygame**.
- **Aturan Awal Baru**: Seluruh bar kesehatan, kebahagiaan, akademik, dan uang dimulai dari **50%** dengan uang saku awal **Rp1.500.000**.
=======
# Survive, Pacil! (Python OOP + Pygame)

Proyek simulasi kehidupan dan literasi keuangan **30 hari** sebagai **Panda**, mahasiswa Fasilkom UI, bersama **Palem** dan **Pacul**.

## Fitur Utama
- Dibangun penuh menggunakan **Python OOP** (`class` terpisah untuk model data, engine simulasi, pengelola audio, komponen UI, dan aplikasi utama) + **Pygame**.
- **Aturan Awal**: Seluruh bar kesehatan, kebahagiaan, akademik, dan uang dimulai dari **50%** dengan uang saku awal **Rp1.500.000**.
>>>>>>> 87a68a1927b0c2f0522bf944134f8f027f9f8064
- **Pengeluaran Realistis Mahasiswa Kos**:
  - Tagihan token listrik bulanan (`Rp100.000`) & paket data internet bulanan (`Rp50.000`).
  - Galon air minum kos setiap 2 minggu (`Rp22.000`).
  - Kebutuhan hidup mingguan (sampo & sabun, odol & tisu, skincare & face wash, snack & stok belajar).
  - Event darurat **kecelakaan di jalan kampus** menjelang akhir bulan (Hari 27).
- Menggunakan **10 sprite karakter PNG transparan**, **5 background scene**, **4 track audio MP3** (BGM + SFX klik & notifikasi), dan **font Fredoka** asli yang sudah dibundel di `assets/fonts/`.

## Struktur File
- `main.py` — Titik masuk utama untuk menjalankan aplikasi Pygame.
- `config.py` — Konstanta aturan permainan, palet warna RGB, path aset, dan fungsi utilitas.
- `models.py` — Class model OOP (`MenuItem`, `DialogueLine`, `EventChoice`, `GameEvent`, `ExpenseEntry`, `PlayerStatus`, `RaporAkhir`).
- `data_cerita.py` — Prolog, katalog makanan/jajan/kafe, seluruh event tetap 30 hari, serta 12 kartu acak.
- `engine.py` — Class `GameEngine` untuk giliran harian, validasi saldo, pemotongan makan dasar, dan evaluasi 5 ending.
- `audio_manager.py` — Class `SoundManager` berbasis `pygame.mixer` untuk BGM loop, SFX, dan mute.
- `ui_components.py` — Komponen UI Pygame OOP (`CalendarWidget`, `StatBarCard`, `CircleIconButton`, `PillButton`, `AssetLoader`, `FontCache`).
- `game_app.py` — Class `SurvivePacilPygameApp` (Prolog, Menu Laptop, Layar Permainan, Modal Cara Main & Riwayat Dialog, Rapor Akhir).

## Cara Menjalankan di VS Code / Terminal
1. Pastikan **Python 3.10+** (termasuk **Python 3.14**) sudah terpasang.
2. Instal library `pygame-ce` (tetap di-import sebagai `pygame`, tersedia wheel siap pakai tanpa perlu compile C++):
   ```bash
   pip install -r requirements.txt
   ```
   *(atau `pip install pygame-ce`)*
3. Jalankan permainan:
   ```bash
   python main.py
   ```
