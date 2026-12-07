# -*- coding: utf-8 -*-
"""Definisi class model OOP untuk menu, dialog, opsi keputusan, status pemain, dan rapor akhir."""

from config import (
    AKADEMIK_AWAL,
    KEBAHAGIAAN_AWAL,
    KESEHATAN_AWAL,
    UANG_AWAL,
    clamp,
    format_rp,
)


class MenuItem:
    """Merepresentasikan satu item makanan, jajanan, atau minuman kafe."""

    def __init__(self, item_id, nama, harga, kategori, lokasi, kes, keb):
        self.id = item_id
        self.nama = nama
        self.harga = harga
        self.kategori = kategori
        self.lokasi = lokasi
        self.kes = kes
        self.keb = keb

    def __repr__(self):
        return f"MenuItem({self.nama!r}, harga={self.harga})"


class DialogueLine:
    """Merepresentasikan satu baris narasi atau dialog karakter dalam adegan."""

    def __init__(
        self,
        speaker,
        text,
        panda_mood=None,
        partner=None,
        sfx=None,
        scene_override=None,
    ):
        self.speaker = speaker
        self.text = text
        self.panda_mood = panda_mood
        self.partner = partner
        self.sfx = sfx
        self.scene_override = scene_override


class EventChoice:
    """Merepresentasikan satu pilihan keputusan beserta dampak stat dan respons Panda."""

    def __init__(
        self,
        choice_id,
        label,
        hasil,
        panda_respons,
        uang=0,
        kes=0,
        keb=0,
        aka=0,
        sublabel=None,
        kuis=None,
        panda_mood_hasil="normal",
    ):
        self.id = choice_id
        self.label = label
        self.sublabel = sublabel
        self.hasil = hasil
        self.panda_respons = panda_respons
        self.uang = uang  # nilai positif = biaya yang mengurangi saldo
        self.kes = kes
        self.keb = keb
        self.aka = aka
        self.kuis = kuis
        self.panda_mood_hasil = panda_mood_hasil

    def delta_chips(self):
        """Mengembalikan daftar tuple (label, status_jenis) untuk pratinjau angka."""
        chips = []
        if self.uang > 0:
            chips.append((f"Uang -{format_rp(self.uang)}", "negative"))
        else:
            chips.append(("Gratis (Rp0)", "neutral"))

        for nama, val in (
            ("Kesehatan", self.kes),
            ("Kebahagiaan", self.keb),
            ("Akademik", self.aka),
        ):
            if val != 0:
                tanda = "+" if val > 0 else ""
                chips.append((f"{nama} {tanda}{val}", "positive" if val > 0 else "negative"))
        return chips


class GameEvent:
    """Merepresentasikan satu event harian beserta daftar dialog dan pembangun pilihan."""

    def __init__(
        self,
        kode,
        judul,
        kategori,
        waktu,
        latar,
        default_partner,
        ganti_makan,
        ambien_eligible,
        baris,
        build_choices_fn,
    ):
        self.kode = kode
        self.judul = judul
        self.kategori = kategori
        self.waktu = waktu
        self.latar = latar
        self.default_partner = default_partner
        self.ganti_makan = ganti_makan
        self.ambien_eligible = ambien_eligible
        self.baris = baris
        self._build_choices_fn = build_choices_fn

    def build_choices(self, persiapan_kuis, uang):
        """Menghasilkan daftar EventChoice sesuai kondisi pemain saat ini."""
        return self._build_choices_fn(persiapan_kuis=persiapan_kuis, uang=uang)


class ExpenseEntry:
    """Catatan satu transaksi pengeluaran pemain."""

    def __init__(self, hari, keterangan, jumlah):
        self.hari = hari
        self.keterangan = keterangan
        self.jumlah = jumlah


class PlayerStatus:
    """Menyimpan dan mengelola status Panda selama 30 hari permainan (enkapsulasi OOP)."""

    def __init__(self):
        self.hari = 1
        self.uang = UANG_AWAL
        self.kes = KESEHATAN_AWAL
        self.keb = KEBAHAGIAAN_AWAL
        self.aka = AKADEMIK_AWAL
        self.persiapan_kuis = 0  # 0 = pasrah, 1 = mandiri, 2 = bareng Palem
        self.total_pengeluaran = 0
        self.riwayat_pengeluaran = []
        self.kartu_kemarin = None
        self.kartu_dipakai = []
        self.tumbang = False
        self.selesai = False

    def catat_pengeluaran(self, keterangan, jumlah):
        """Mencatat transaksi pengeluaran bila nominal > 0."""
        if jumlah > 0:
            self.total_pengeluaran += jumlah
            self.riwayat_pengeluaran.append(ExpenseEntry(self.hari, keterangan, jumlah))

    def terapkan_delta(self, d_uang=0, d_kes=0, d_keb=0, d_aka=0):
        """Memperbarui seluruh stat dan menjaga agar tetap di rentang valid."""
        self.uang = max(0, self.uang + d_uang)
        self.kes = clamp(self.kes + d_kes, 0, 100)
        self.keb = clamp(self.keb + d_keb, 0, 100)
        self.aka = clamp(self.aka + d_aka, 0, 100)
        if self.kes <= 0:
            self.tumbang = True

    def ekspresi_default(self):
        """Menentukan mood bawaan Panda dari kondisi kesehatan dan kebahagiaan."""
        if self.kes <= 0:
            return "tepar"
        if self.kes < 40:
            return "lelah"
        if self.keb < 35:
            return "sedih"
        if self.keb >= 70:
            return "senang"
        return "normal"


class RaporAkhir:
    """Menampung ringkasan rapor akhir 30 hari simulasi."""

    def __init__(self, kode, ending, dialog, badge, status):
        self.kode = kode
        self.ending = ending
        self.dialog = dialog
        self.badge = badge
        self.hari = status.hari
        self.saldo = status.uang
        self.pengeluaran = status.total_pengeluaran
        self.kes = status.kes
        self.keb = status.keb
        self.aka = status.aka
        self.ip = min(4.0, status.aka / 25.0)
        self.riwayat_pengeluaran = list(status.riwayat_pengeluaran)
        self.tips = self._buat_tips(status)

    @staticmethod
    def _buat_tips(status):
        if status.uang < 100_000:
            return "Sisihkan dana untuk kebutuhan mendadak sebelum membelanjakan sisanya."
        if status.keb < 50:
            return "Self-reward tidak harus mahal: film atau camilan hemat di kos pun bisa mengisi ulang semangat."
        return "Catat pengeluaran kecil yang berulang; di situlah uang bulanan sering menghilang."
