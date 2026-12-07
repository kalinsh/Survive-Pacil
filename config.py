# -*- coding: utf-8 -*-
"""Konfigurasi global, palet warna RGB, path aset, dan utilitas untuk Survive, Pacil! (Pygame)."""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
CHAR_DIR = os.path.join(ASSETS_DIR, "characters")
BG_DIR = os.path.join(ASSETS_DIR, "backgrounds")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")

FONT_FILES = {
    "regular": os.path.join(FONTS_DIR, "Fredoka-Regular.ttf"),
    "medium": os.path.join(FONTS_DIR, "Fredoka-Medium.ttf"),
    "semibold": os.path.join(FONTS_DIR, "Fredoka-SemiBold.ttf"),
    "bold": os.path.join(FONTS_DIR, "Fredoka-Bold.ttf"),
}

# =====================================================================
# ATURAN & NILAI AWAL PERMAINAN
# =====================================================================
JUDUL_GAME = "Survive, Pacil!"
SUBJUDUL_GAME = "Simulasi Kehidupan & Literasi Keuangan Mahasiswa Fasilkom UI"

UANG_AWAL = 1_500_000
UANG_BAR_MAX = UANG_AWAL * 2  # Rp1.500.000 mulai tepat di 50% bar
KESEHATAN_AWAL = 50
KEBAHAGIAAN_AWAL = 50
AKADEMIK_AWAL = 50
BIAYA_MAKAN_DASAR = 20_000
TOTAL_HARI = 30

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60

FASE_LIST = (
    (1, 7, "Minggu Pertama"),
    (8, 14, "Minggu Kedua"),
    (15, 21, "Minggu Ketiga"),
    (22, 30, "Akhir Bulan"),
)

# =====================================================================
# PALET WARNA TEMA (RGB TUPLE UNTUK PYGAME)
# =====================================================================
COLORS = {
    "bg_cream": (251, 247, 238),
    "bg_yellow": (234, 232, 157),
    "bg_desk": (122, 90, 58),
    "bg_night": (13, 16, 15),
    "bg_dark": (25, 32, 29),
    "bg_report": (225, 221, 117),
    "white": (255, 255, 255),
    "ink": (31, 41, 37),
    "muted_ink": (90, 99, 94),
    "teal": (0, 131, 113),
    "teal_dark": (0, 107, 91),
    "yellow": (245, 210, 68),
    "yellow_border": (217, 155, 0),
    "yellow_track": (252, 230, 148),
    "pink": (207, 78, 117),
    "pink_track": (229, 169, 188),
    "green": (0, 131, 113),
    "green_track": (154, 211, 199),
    "blue": (46, 116, 184),
    "blue_track": (166, 203, 239),
    "red_cal": (222, 78, 64),
    "ring_dark": (60, 70, 73),
    "warn_red": (196, 95, 63),
    "positive": (0, 116, 99),
    "negative": (178, 71, 41),
    "lavender_soft": (228, 223, 244),
    "paper_rule": (232, 227, 208),
    "paper_margin": (229, 183, 163),
    "card_border": (214, 207, 194),
    "disabled_bg": (239, 234, 224),
    "laptop_bezel": (35, 39, 43),
    "laptop_key": (45, 51, 56),
    "laptop_deck": (219, 226, 234),
    "laptop_pad": (184, 194, 206),
}

# Pemetaan file sprite karakter PNG transparan
CHARACTER_FILES = {
    "normal": os.path.join(CHAR_DIR, "pacil_normal.png"),
    "senang": os.path.join(CHAR_DIR, "pacil_senang.png"),
    "senang_pose": os.path.join(CHAR_DIR, "pacil_senang_pose.png"),
    "panik": os.path.join(CHAR_DIR, "pacil_panik.png"),
    "kaget": os.path.join(CHAR_DIR, "pacil_kaget.png"),
    "lelah": os.path.join(CHAR_DIR, "pacil_lelah.png"),
    "sedih": os.path.join(CHAR_DIR, "pacil_sedih.png"),
    "tepar": os.path.join(CHAR_DIR, "pacil_tepar.png"),
    "palem": os.path.join(CHAR_DIR, "palem.png"),
    "pacul": os.path.join(CHAR_DIR, "pacul.png"),
}

# Pemetaan file background adegan
BACKGROUND_FILES = {
    "kos": os.path.join(BG_DIR, "bg_kos.png"),
    "kelas": os.path.join(BG_DIR, "bg_kelas.png"),
    "kampus": os.path.join(BG_DIR, "bg_kampus.png"),
    "kantin": os.path.join(BG_DIR, "bg_kantin.png"),
    "cafe": os.path.join(BG_DIR, "bg_cafe.png"),
}

BACKGROUND_LABELS = {
    "kos": "Kamar Kos Panda",
    "kelas": "Ruang Kelas Fasilkom",
    "kampus": "Jalanan Kampus UI",
    "kantin": "Kantin Fasilkom (Kancil)",
    "cafe": "Kafe Nongkrong",
}

AUDIO_FILES = {
    "bgm": os.path.join(AUDIO_DIR, "bgm_loop.mp3"),
    "click": os.path.join(AUDIO_DIR, "click_button.mp3"),
    "notifGame": os.path.join(AUDIO_DIR, "notif_game.mp3"),
    "notifMbanking": os.path.join(AUDIO_DIR, "notif_mbanking.mp3"),
}

ENDING_INFO = {
    "tumbang": {
        "nama": "PANDA TUMBANG",
        "dialog": "Tugas bisa dikejar, tubuh perlu dijaga.",
        "badge": "Akhir Darurat",
        "accent": (196, 95, 63),
        "tint": (255, 222, 222),
        "mood": "tepar",
    },
    "kiamat": {
        "nama": "KIAMAT PACIL",
        "dialog": "Saldo nol. Kalender masih jalan.",
        "badge": "Krisis Finansial",
        "accent": (196, 95, 63),
        "tint": (255, 222, 222),
        "mood": "panik",
    },
    "academic": {
        "nama": "ACADEMIC WEAPON",
        "dialog": "Nilai tinggi, waktu tidur dicari.",
        "badge": "Pejuang Akademik",
        "accent": (46, 116, 184),
        "tint": (214, 232, 250),
        "mood": "lelah",
    },
    "seimbang": {
        "nama": "PANDA SEIMBANG",
        "dialog": "Berhasil bertahan tanpa melupakan diri.",
        "badge": "Ending Terbaik",
        "accent": (0, 131, 113),
        "tint": (222, 240, 224),
        "mood": "senang",
    },
    "survivor": {
        "nama": "SURVIVOR PACIL",
        "dialog": "Nggak sempurna, tapi berhasil sampai akhir bulan.",
        "badge": "Bertahan Hidup",
        "accent": (137, 142, 70),
        "tint": (248, 240, 198),
        "mood": "normal",
    },
}


def format_rp(nominal: int) -> str:
    """Memformat angka bulat menjadi string Rupiah seperti Rp1.500.000."""
    angka = int(round(nominal))
    tanda = "-" if angka < 0 else ""
    return f"{tanda}Rp{abs(angka):,}".replace(",", ".")


def get_fase_info(hari: int) -> tuple:
    """Mengembalikan tuple (nomor_fase, nama_fase) sesuai hari berjalan."""
    for idx, (mulai, selesai, nama) in enumerate(FASE_LIST, start=1):
        if mulai <= hari <= selesai:
            return idx, nama
    return len(FASE_LIST), FASE_LIST[-1][2]


def clamp(nilai: int, minimum: int = 0, maksimum: int = 100) -> int:
    """Membatasi nilai agar berada pada interval [minimum, maksimum]."""
    return max(minimum, min(maksimum, nilai))
