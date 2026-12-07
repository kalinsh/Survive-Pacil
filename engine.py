# -*- coding: utf-8 -*-
"""Engine permainan OOP untuk simulasi 30 hari Survive, Pacil! (terpisah dari Pygame GUI)."""

import random
from config import BIAYA_MAKAN_DASAR, ENDING_INFO, TOTAL_HARI, format_rp
from data_cerita import AMBIEN_LINES, EVENT_TETAP, KARTU_RANDOM, PREFERENSI_HARI
from models import EventChoice, PlayerStatus, RaporAkhir


class GameEngine:
    """Mengelola alur giliran harian, validasi saldo, pemotongan makan dasar, dan rapor akhir."""

    def __init__(self):
        self.status = PlayerStatus()
        self.event_aktif = None
        self.ambien_aktif = None
        self.opsi_aktif = []
        self.sudah_pilih = False

    def mulai_hari(self):
        """Menyiapkan event dan opsi keputusan untuk hari berjalan."""
        h = self.status.hari
        self.sudah_pilih = False

        if h in EVENT_TETAP:
            self.event_aktif = EVENT_TETAP[h]
            self.status.kartu_kemarin = None
        else:
            pref = PREFERENSI_HARI.get(h, list(KARTU_RANDOM.keys()))
            kandidat = [k for k in pref if k != self.status.kartu_kemarin]
            if not kandidat:
                kandidat = [k for k in KARTU_RANDOM.keys() if k != self.status.kartu_kemarin]
            baru = [k for k in kandidat if k not in self.status.kartu_dipakai]
            pool = baru if baru else kandidat
            terpilih = random.choice(pool)
            self.status.kartu_kemarin = terpilih
            if terpilih not in self.status.kartu_dipakai:
                self.status.kartu_dipakai.append(terpilih)
            self.event_aktif = KARTU_RANDOM[terpilih]

        self.opsi_aktif = self.event_aktif.build_choices(
            persiapan_kuis=self.status.persiapan_kuis,
            uang=self.status.uang,
        )

        # Jaring pengaman agar pemain selalu memiliki minimal satu pilihan yang terjangkau
        if not any(o.uang <= self.status.uang for o in self.opsi_aktif):
            if self.event_aktif.ganti_makan:
                self.opsi_aktif.append(
                    EventChoice(
                        choice_id="fallback_makan_seadanya",
                        label="Makan seadanya (uang sisa habis)",
                        hasil="Panda makan seadanya. Perut belum benar-benar puas, saldo menyentuh nol.",
                        panda_respons="Yang penting hari ini masih keisi... besok harus lebih ekstra hati-hati.",
                        uang=self.status.uang,
                        kes=-10,
                        keb=-3,
                        aka=0,
                        panda_mood_hasil="sedih",
                    )
                )
            else:
                self.opsi_aktif.append(
                    EventChoice(
                        choice_id="fallback_lewati",
                        label="Lewati saja (saldo tidak cukup)",
                        hasil="Panda tidak punya cukup uang dan memilih melewatkan kesempatan ini.",
                        panda_respons="Sabar dulu ya dompet, fokus jaga sisa uang buat makan.",
                        uang=0,
                        kes=0,
                        keb=-5,
                        aka=0,
                        panda_mood_hasil="sedih",
                    )
                )

        self.ambien_aktif = (
            random.choice(AMBIEN_LINES) if self.event_aktif.ambien_eligible else None
        )
        return self.event_aktif

    def pilih_opsi(self, indeks: int) -> dict:
        """Memproses pilihan pemain berdasarkan indeks opsi aktif."""
        if self.sudah_pilih:
            raise ValueError("Pilihan hari ini sudah diproses.")
        if indeks < 0 or indeks >= len(self.opsi_aktif):
            raise IndexError("Indeks pilihan di luar jangkauan.")

        opsi = self.opsi_aktif[indeks]
        if opsi.uang > self.status.uang:
            raise ValueError("Saldo tidak mencukupi untuk pilihan ini.")

        sebelum = {
            "uang": self.status.uang,
            "kes": self.status.kes,
            "keb": self.status.keb,
            "aka": self.status.aka,
        }

        self.status.catat_pengeluaran(opsi.label, opsi.uang)
        self.status.terapkan_delta(
            d_uang=-opsi.uang,
            d_kes=opsi.kes,
            d_keb=opsi.keb,
            d_aka=opsi.aka,
        )

        if opsi.kuis is not None:
            self.status.persiapan_kuis = opsi.kuis

        catatan = []
        if not self.event_aktif.ganti_makan:
            if self.status.uang >= BIAYA_MAKAN_DASAR:
                self.status.catat_pengeluaran("Biaya makan dasar harian", BIAYA_MAKAN_DASAR)
                self.status.terapkan_delta(d_uang=-BIAYA_MAKAN_DASAR)
                catatan.append(
                    f"Biaya makan dasar hari ini dipotong: {format_rp(BIAYA_MAKAN_DASAR)}"
                )
            else:
                sisa = self.status.uang
                if sisa > 0:
                    self.status.catat_pengeluaran("Sisa saldo untuk makan dasar", sisa)
                self.status.terapkan_delta(d_uang=-sisa, d_kes=-10)
                catatan.append(
                    "Saldo tidak cukup untuk makan dasar: Uang menjadi Rp0, Kesehatan -10"
                )

        if self.status.tumbang or self.status.hari >= TOTAL_HARI:
            self.status.selesai = True

        self.sudah_pilih = True

        delta = {
            "uang": self.status.uang - sebelum["uang"],
            "kes": self.status.kes - sebelum["kes"],
            "keb": self.status.keb - sebelum["keb"],
            "aka": self.status.aka - sebelum["aka"],
        }

        return {
            "opsi": opsi,
            "delta": delta,
            "catatan": catatan,
        }

    def lanjut_hari(self) -> bool:
        """Berpindah ke hari berikutnya apabila permainan belum selesai."""
        if self.status.selesai:
            return False
        self.status.hari += 1
        return True

    def evaluasi_ending(self) -> str:
        """Menentukan kode ending akhir berdasarkan statistik Panda."""
        st = self.status
        if st.kes <= 0:
            return "tumbang"
        if st.uang == 0 and st.kes < 35:
            return "kiamat"
        if st.aka >= 85 and (st.kes < 45 or st.keb < 35):
            return "academic"
        if st.uang >= 100_000 and st.kes >= 50 and st.keb >= 50 and st.aka >= 70:
            return "seimbang"
        return "survivor"

    def buat_rapor(self) -> RaporAkhir:
        """Menghasilkan objek RaporAkhir setelah hari ke-30 atau saat Panda tumbang."""
        kode = self.evaluasi_ending()
        info = ENDING_INFO[kode]
        return RaporAkhir(
            kode=kode,
            ending=info["nama"],
            dialog=info["dialog"],
            badge=info["badge"],
            status=self.status,
        )
