# -*- coding: utf-8 -*-
"""Data cerita, prolog, katalog menu, event tetap (termasuk tagihan & kecelakaan), dan 12 kartu acak."""

import random
from config import format_rp
from models import DialogueLine, EventChoice, GameEvent, MenuItem

INTRO_LINES = [
    DialogueLine(
        "Narator",
        "Selamat! Kamu resmi menjadi mahasiswa Fakultas Ilmu Komputer Universitas Indonesia.",
    ),
    DialogueLine(
        "Narator",
        "Tempat tugas datang tanpa henti, deadline terasa lebih cepat daripada waktu tidur, dan kuis Kalkulus selalu punya cara untuk mengejutkanmu.",
    ),
    DialogueLine(
        "Narator",
        "Kamu akan menjalani 30 hari sebagai seekor Panda, mahasiswa Pacil yang baru saja menerima uang saku bulanan.",
    ),
    DialogueLine(
        "Panda",
        "Bulan ini gue pasti bisa hidup hemat, rajin belajar, tidur cukup, dan masih sempat nongkrong bareng Palem sama Pacul!",
    ),
    DialogueLine("Narator", "Terdengar mudah, bukan?"),
    DialogueLine(
        None,
        "Sayangnya... kamu belum tahu apa yang akan terjadi selama 30 hari ke depan.",
    ),
]

AMBIEN_LINES = [
    "Pagi berlalu dengan kuliah seperti biasa. Makan dan kebutuhan dasar sudah beres.",
    "Hari ini Panda sudah kuliah, sudah makan, dan sudah mengecek ponsel berkali-kali.",
    "Kelas selesai tanpa drama. Setidaknya, sampai sekarang.",
]

MAKANAN_LIST = [
    MenuItem("m01", "Ayam Tulang Lunak Kancil", 22_000, "makanan", "Kancil", 7, 6),
    MenuItem("m02", "Katsu Mas Jep", 18_000, "makanan", "Kancil", 6, 5),
    MenuItem("m03", "Sate Pacil", 16_000, "makanan", "Kancil", 5, 4),
    MenuItem("m04", "Ayam KPK", 20_000, "makanan", "Kampus", 6, 6),
    MenuItem("m05", "Ramen Dallas", 22_000, "makanan", "Dallas", 6, 8),
    MenuItem("m06", "Ketoprak", 15_000, "makanan", "Sekitar UI", 5, 3),
    MenuItem("m07", "Tongseng", 20_000, "makanan", "Sekitar UI", 6, 6),
    MenuItem("m08", "Nasi Goreng", 16_000, "makanan", "Sekitar UI", 4, 5),
    MenuItem("m09", "Nasi Bakar", 10_000, "makanan", "Kancil", 4, 2),
    MenuItem("m10", "Nasi Ayam Hainan", 20_000, "makanan", "Kancil", 7, 6),
    MenuItem("m11", "Nasi Alo Dallas", 16_000, "makanan", "Dallas", 5, 4),
    MenuItem("m12", "Gultik", 17_000, "makanan", "Sekitar UI", 5, 5),
    MenuItem("m13", "Preksu Kukel", 20_000, "makanan", "Kukel", 5, 7),
    MenuItem("m14", "Crisbar Kutek", 20_000, "makanan", "Kutek", 5, 7),
    MenuItem("m15", "Seblak Sisesa", 15_000, "makanan", "Sekitar UI", 2, 7),
    MenuItem("m16", "MyChick Kukel", 25_000, "makanan", "Kukel", 6, 9),
    MenuItem("m17", "Seafood Pacil", 18_000, "makanan", "Kancil", 6, 5),
]

JAJAN_LIST = [
    MenuItem("j01", "Dimsum Keju", 7_000, "jajan", "Kancil", 2, 4),
    MenuItem("j02", "Shooties", 20_000, "jajan", "Kampus", 2, 8),
    MenuItem("j03", "Karambol", 14_000, "jajan", "Kampus", 2, 6),
    MenuItem("j04", "Crepes Dallas", 12_000, "jajan", "Dallas", 2, 6),
    MenuItem("j05", "Es Krim Singapur", 7_000, "jajan", "Sekitar UI", 1, 5),
]

CAFE_LIST = [
    MenuItem("c01", "Fore", 30_000, "cafe", "Kafe", 1, 10),
    MenuItem("c02", "Kylau", 35_000, "cafe", "Kafe", 2, 12),
    MenuItem("c03", "Pndar", 35_000, "cafe", "Kafe", 2, 12),
    MenuItem("c04", "Kopken", 20_000, "cafe", "Kafe", 1, 7),
    MenuItem("c05", "Janjiw", 20_000, "cafe", "Kafe", 1, 7),
    MenuItem("c06", "Tomoro Pacil", 25_000, "cafe", "Pacil", 1, 9),
]


def sample_unique(items, count):
    """Mengambil maksimal count item unik secara acak dari daftar."""
    if not items:
        return []
    return random.sample(items, min(count, len(items)))


def sample_tiered_makanan(count=3):
    """Mengambil pilihan makanan berjenjang: hemat, sedang, dan lebih mahal."""
    hemat = [m for m in MAKANAN_LIST if m.harga <= 16_000]
    sedang = [m for m in MAKANAN_LIST if 16_000 < m.harga <= 20_000]
    mahal = [m for m in MAKANAN_LIST if m.harga > 20_000]

    picked = []
    if hemat:
        picked.append(random.choice(hemat))
    if sedang and count >= 2:
        picked.append(random.choice(sedang))
    if mahal and count >= 3:
        picked.append(random.choice(mahal))

    while len(picked) < count:
        sisa = [m for m in MAKANAN_LIST if all(p.id != m.id for p in picked)]
        if not sisa:
            break
        picked.append(random.choice(sisa))
    return picked[:count]


def menu_to_choice(
    item,
    idx,
    prefix="",
    extra_price=0,
    aka=0,
    kuis=None,
    kes_override=None,
    keb_override=None,
    hasil=None,
    respons=None,
):
    """Mengonversi MenuItem menjadi objek EventChoice siap pakai."""
    total_harga = item.harga + extra_price
    kes = item.kes if kes_override is None else kes_override
    keb = item.keb if keb_override is None else keb_override
    label_prefix = f"{prefix} " if prefix else ""

    if hasil is None:
        hasil = (
            f"Panda memilih {item.nama} ({format_rp(total_harga)}). "
            "Perut aman dan suasana hati ikut terjaga."
        )
    if respons is None:
        if total_harga <= 16_000:
            respons = (
                f"Lumayan banget, {item.nama} cuma {format_rp(total_harga)} tapi sudah bikin kenyang!"
            )
        else:
            respons = (
                f"{item.nama} emang enak banget sih, tapi abis ini dompet harus tetap dijaga ya!"
            )

    return EventChoice(
        choice_id=f"{item.id}_{idx}",
        label=f"{label_prefix}{item.nama}",
        sublabel=item.lokasi,
        hasil=hasil,
        panda_respons=respons,
        uang=total_harga,
        kes=kes,
        keb=keb,
        aka=aka,
        kuis=kuis,
        panda_mood_hasil="senang" if keb >= 8 else "normal",
    )


def build_scele_event(hari, topik):
    """Membangun event deadline tugas SCELE mingguan."""
    return GameEvent(
        kode=f"scele{hari}",
        judul=f"Tugas Besar SCELE - Minggu {hari // 7}",
        kategori="Akademik",
        waktu="20.00",
        latar="kos",
        default_partner="none",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "20.00. Panda membuka laptop di kamar kos; notifikasi pengumpulan tugas muncul.",
                panda_mood="normal",
            ),
            DialogueLine(
                "SCELE",
                f"Pengingat: tenggat {topik} besok pukul 23.59.",
                panda_mood="kaget",
                sfx="notifGame",
            ),
            DialogueLine(
                "Panda",
                "Baru juga kemarin gue ngerjain tugas. Kok SCELE sudah manggil lagi?",
                panda_mood="lelah",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="scele_now",
                label="Kerjakan sekarang sampai beres",
                hasil="Tugas selesai tepat waktu. Panda boleh bernapas sebentar.",
                panda_respons="Akhirnya submit juga! Tinggal rebahan sebentar sebelum besok kuliah lagi.",
                uang=0,
                kes=-8,
                keb=-4,
                aka=12,
                panda_mood_hasil="lelah",
            ),
            EventChoice(
                choice_id="scele_later",
                label="Tunda, malam ini istirahat dulu",
                hasil="Malam ini tenang. Besok mungkin notifikasinya tidak setenang ini.",
                panda_respons="Badan butuh istirahat. Besok pagi gue kebut sebelum kelas mulai!",
                uang=0,
                kes=6,
                keb=6,
                aka=-9,
                panda_mood_hasil="normal",
            ),
        ],
    )


# =====================================================================
# EVENT TETAP (HARI TERTENTU)
# =====================================================================
def _opsi_hari1(persiapan_kuis, uang):
    picks = sample_tiered_makanan(3)
    opsi = []
    for idx, item in enumerate(picks):
        hasil = (
            f"Panda memilih {item.nama} ({format_rp(item.harga)}). Perut kenyang, rekening tetap aman!"
            if item.harga <= 16_000
            else f"Panda merayakan hari gajian dengan {item.nama} ({format_rp(item.harga)}). Enak banget!"
        )
        opsi.append(menu_to_choice(item, idx, prefix="Pesan", hasil=hasil))
    return opsi


def _opsi_hari4(persiapan_kuis, uang):
    budget_cafes = [c for c in CAFE_LIST if c.harga <= 25_000]
    pricey_cafes = [c for c in CAFE_LIST if c.harga > 25_000]
    cafe_a = random.choice(budget_cafes)
    cafe_b = random.choice(pricey_cafes)
    return [
        menu_to_choice(
            cafe_a,
            0,
            prefix="Belajar bareng Palem di",
            aka=12,
            kuis=2,
            kes_override=0,
            keb_override=5,
            hasil=f"Belajar bareng Palem di {cafe_a.nama} bikin rumus Kalkulus akhirnya masuk akal!",
            respons=f"Worth it banget nongkrong di {cafe_a.nama} bareng Palem. Besok kuis gue siap tempur!",
        ),
        menu_to_choice(
            cafe_b,
            1,
            prefix="Belajar fokus + traktir diri di",
            aka=14,
            kuis=2,
            kes_override=1,
            keb_override=8,
            hasil=f"Suasana nyaman di {cafe_b.nama} bikin Panda dan Palem lancar bahas semua latihan soal!",
            respons=f"Agak pricey sih di {cafe_b.nama}, tapi materi Kalkulus langsung nempel di kepala.",
        ),
        EventChoice(
            choice_id="study_kos",
            label="Belajar mandiri di kos",
            hasil="Hening, fokus, dan nggak perlu keluar uang minuman kafe.",
            panda_respons="Sepi sih belajar sendirian, tapi dompet aman dan catatan beres.",
            uang=0,
            kes=0,
            keb=-2,
            aka=10,
            kuis=1,
            panda_mood_hasil="normal",
        ),
        EventChoice(
            choice_id="study_skip",
            label="Nanti aja, rebahan dulu",
            hasil="Gue percaya diri. Itu masalah buat Panda besok pagi.",
            panda_respons="Otak butuh istirahat dulu... semoga besok soalnya bersahabat.",
            uang=0,
            kes=2,
            keb=8,
            aka=-8,
            kuis=0,
            panda_mood_hasil="senang",
        ),
    ]


def _opsi_hari5(persiapan_kuis, uang):
    if persiapan_kuis == 2:
        return [
            EventChoice(
                choice_id="kuis_siap",
                label="Kerjakan soal kuis dengan percaya diri",
                hasil="“Wah, yang semalam dibahas bareng Palem keluar!” Belajar bareng ternyata ada hasilnya.",
                panda_respons="Mantap! Semua soal keisi rapi. Pacul sampai melongo ngelihat gue keluar duluan.",
                uang=0,
                kes=0,
                keb=4,
                aka=10,
                panda_mood_hasil="senang",
            )
        ]
    if persiapan_kuis == 1:
        return [
            EventChoice(
                choice_id="kuis_lumayan",
                label="Kerjakan soal kuis semaksimal mungkin",
                hasil="“Masih ada yang susah, tapi setidaknya gue bisa mulai ngerjain.”",
                panda_respons="Untung semalam sempat baca catatan di kos. Lumayan selamat lah!",
                uang=0,
                kes=0,
                keb=0,
                aka=7,
                panda_mood_hasil="normal",
            )
        ]
    return [
        EventChoice(
            choice_id="kuis_pasrah",
            label="Kerjakan soal kuis seadanya",
            hasil="“Ini integral atau surat perpisahan?” Panda dan Pacul pulang dengan wajah pucat.",
            panda_respons="Menyesal banget kemarin malah rebahan. Lain kali harus nyicil belajar!",
            uang=0,
            kes=0,
            keb=-6,
            aka=-10,
            panda_mood_hasil="sedih",
        )
    ]


def _opsi_hari30(persiapan_kuis, uang):
    feasts = sample_unique([m for m in MAKANAN_LIST if m.harga >= 18_000], 2)
    jajan_hemat = random.choice([j for j in JAJAN_LIST if j.harga <= 14_000])
    return [
        *[
            menu_to_choice(
                item,
                idx,
                prefix="Traktir diri di akhir bulan:",
                keb_override=item.keb + 6,
                hasil=(
                    f"Makan bareng Palem & Pacul pesan {item.nama} ({format_rp(item.harga)}) sukses! "
                    "Panda membuka m-banking dengan satu mata tertutup."
                ),
                respons="Worth it lah buat merayakan 30 hari bertahan hidup di Pacil!",
            )
            for idx, item in enumerate(feasts)
        ],
        menu_to_choice(
            jajan_hemat,
            2,
            prefix="Rayakan sederhana di kos dengan",
            kes_override=4,
            keb_override=6,
            hasil=(
                f"Nggak harus mahal—cukup {jajan_hemat.nama} ({format_rp(jajan_hemat.harga)}) "
                "untuk merayakan berhasil bertahan sampai Hari 30."
            ),
            respons="Saldo aman, perut senang, dan siap lihat rapor akhir bulan!",
        ),
    ]


EVENT_TETAP = {
    1: GameEvent(
        kode="hari1",
        judul="Transfer dari Ibu & Makan Siang Pertama",
        kategori="Keuangan / Makanan",
        waktu="07.00 / 12.00",
        latar="kos",
        default_partner="none",
        ganti_makan=True,
        ambien_eligible=False,
        baris=[
            DialogueLine(
                None,
                "07.00. Kamar kos Panda. Notifikasi ponsel menyala dua kali.",
                panda_mood="normal",
            ),
            DialogueLine(
                "M-banking",
                "Transfer masuk sebesar Rp1.500.000.",
                panda_mood="senang",
                sfx="notifMbanking",
            ),
            DialogueLine(
                "Ibu",
                "Ibu sudah kirim uang bulanan, ya, Nak. Dipakai baik-baik. Jangan lupa makan yang benar.",
                panda_mood="senang",
                sfx="notifGame",
            ),
            DialogueLine(
                "Panda",
                "Siap, Bu! Bulan ini aku bakal jadi mahasiswa paling hemat se-Pacil.",
                panda_mood="senang",
            ),
            DialogueLine(
                None,
                "12.00. Jam istirahat kuliah di Kantin. Palem dan Pacul sudah menunggu untuk makan siang.",
                panda_mood="normal",
                partner="palem",
                scene_override="kantin",
            ),
        ],
        build_choices_fn=_opsi_hari1,
    ),
    2: GameEvent(
        kode="hari2",
        judul="Token Listrik Kos Bunyi!",
        kategori="Tagihan Kos",
        waktu="19.00",
        latar="kos",
        default_partner="none",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "19.00. Meteran listrik kamar kos berbunyi “tit... tit... tit...” tanda kWh hampir habis.",
                panda_mood="kaget",
                sfx="notifGame",
            ),
            DialogueLine(
                "Panda",
                "Baru hari kedua udah nyanyi aja nih meteran. Harus isi token sebulan biar aman buat laptop sama lampu belajar.",
                panda_mood="lelah",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="token_full",
                label="Isi token listrik sebulan penuh",
                sublabel="Kos nyaman",
                hasil="Token masuk! Lampu, kulkas mini, dan charger laptop aman sepanjang bulan.",
                panda_respons="Sip, sebulan ke depan nggak bakal gelap-gelapan pas ngerjain tugas!",
                uang=100_000,
                kes=4,
                keb=4,
                aka=4,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="token_hemat",
                label="Tunda isi penuh, irit listrik & nebeng colokan kampus",
                hasil="Listrik kos sering mati di malam hari; Panda jadi kurang nyaman istirahat dan belajar.",
                panda_respons="Agak ribet sih bolak-balik cari colokan di Fasilkom demi ngehemat...",
                uang=0,
                kes=-5,
                keb=-6,
                aka=-4,
                panda_mood_hasil="sedih",
            ),
        ],
    ),
    3: GameEvent(
        kode="hari3",
        judul="Kuota Paket Data Sekarat",
        kategori="Tagihan Bulanan",
        waktu="08.30",
        latar="kampus",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "08.30. Ponsel Panda menerima SMS peringatan kuota internet tinggal 50 MB.",
                panda_mood="kaget",
                partner="pacul",
                sfx="notifGame",
            ),
            DialogueLine(
                "Pacul",
                "Eh, file slide dosen barusan di-share di grup. Udah lo download belum?",
                panda_mood="panik",
                partner="pacul",
            ),
            DialogueLine(
                "Panda",
                "Bentaaar, kuota gue sekarat! Nggak beli paket data sebulan bisa kudet materi sama SCELE.",
                panda_mood="panik",
                partner="pacul",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="data_sebulan",
                label="Beli paket data internet sebulan",
                sublabel="Kuota bulanan",
                hasil="Paket data aktif untuk sebulan penuh! Akses SCELE, grup kelas, dan ojol lancar tanpa drama.",
                panda_respons="Aman! Tinggal fokus kuliah tanpa takut sinyal putus di jalan.",
                uang=50_000,
                kes=0,
                keb=4,
                aka=6,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="data_wifi",
                label="Tidak beli, andalkan Wi-Fi kampus & kos saja",
                hasil="Uang utuh, tapi Panda sering tertinggal info mendadak saat sedang di perjalanan.",
                panda_respons="Hemat Rp50.000 sih, cuma agak deg-degan kalau Wi-Fi kos lagi lemot.",
                uang=0,
                kes=0,
                keb=-5,
                aka=-6,
                panda_mood_hasil="lelah",
            ),
        ],
    ),
    4: GameEvent(
        kode="hari4",
        judul="Ajakan Belajar Bareng Sebelum Kuis",
        kategori="Akademik / Kafe",
        waktu="15.00",
        latar="cafe",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "15.00. Ponsel Panda bergetar; pesan dari Palem masuk selepas kuliah.",
                panda_mood="normal",
                partner="palem",
                sfx="notifGame",
            ),
            DialogueLine(
                "Palem",
                "Besok kuis Kalkulus! Mau belajar bareng sambil ngopi di kafe, belajar sendiri di kos, atau... pasrah?",
                panda_mood="kaget",
                partner="palem",
            ),
            DialogueLine(
                "Panda",
                "Kalau integral bisa masuk ke otak lewat Wi-Fi, gue udah beli paket data unlimited.",
                panda_mood="panik",
                partner="palem",
            ),
        ],
        build_choices_fn=_opsi_hari4,
    ),
    5: GameEvent(
        kode="hari5",
        judul="Kuis Kalkulus",
        kategori="Akademik",
        waktu="08.00",
        latar="kelas",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=False,
        baris=[
            DialogueLine(
                None,
                "08.00. Ruang kelas Fasilkom. Dosen membagikan soal kuis di samping meja Panda dan Pacul.",
                panda_mood="panik",
                partner="pacul",
            ),
            DialogueLine(
                "Dosen",
                "Silakan mulai. Waktu pengerjaan 45 menit.",
                panda_mood="panik",
                partner="pacul",
            ),
            DialogueLine(
                "Pacul",
                "Bro, ini soal nomor dua maksudnya apa dah...",
                panda_mood="panik",
                partner="pacul",
            ),
            DialogueLine(
                "Panda",
                "Tuhan, semoga yang keluar bukan soal dari dimensi lain.",
                panda_mood="panik",
                partner="pacul",
            ),
        ],
        build_choices_fn=_opsi_hari5,
    ),
    6: GameEvent(
        kode="hari6",
        judul="Kebutuhan Hidup Minggu 1: Sampo & Sabun Habis",
        kategori="Kebutuhan Kos",
        waktu="17.00",
        latar="kos",
        default_partner="none",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "17.00. Waktu mandi sore, botol sampo dan sabun mandi di kamar mandi kos ternyata sudah kosong.",
                panda_mood="kaget",
            ),
            DialogueLine(
                "Panda",
                "Pantesan pas dipencet bunyinya angin doang... Tiap minggu pasti ada aja kebutuhan kos yang habis.",
                panda_mood="lelah",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="minggu1_hemat",
                label="Beli sampo & sabun ukuran hemat di minimarket",
                hasil="Sampo dan sabun terisi lagi; Panda tetap bersih dan segar untuk kuliah besok.",
                panda_respons="Pilih kemasan hemat aja biar uang bulanan tetap terkendali.",
                uang=28_000,
                kes=5,
                keb=3,
                aka=0,
                panda_mood_hasil="normal",
            ),
            EventChoice(
                choice_id="minggu1_lengkap",
                label="Beli sampo, sabun, plus sekalian snack kamar kos",
                hasil="Perlengkapan mandi aman dan stok camilan malam di kos ikut terisi!",
                panda_respons="Sekalian jalan biar nggak bolak-balik minimarket minggu ini.",
                uang=45_000,
                kes=6,
                keb=7,
                aka=0,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="minggu1_tunda",
                label="Tunda belanja, pakai sisa air & sabun seadanya",
                hasil="Dompet tidak berkurang, tetapi kebersihan dan kenyamanan Panda menurun.",
                panda_respons="Besok-besok nggak boleh ditunda lagi nih urusan mandi...",
                uang=0,
                kes=-6,
                keb=-5,
                aka=0,
                panda_mood_hasil="sedih",
            ),
        ],
    ),
    7: build_scele_event(7, "latihan Matdis"),
    9: GameEvent(
        kode="hari9",
        judul="Galon Kos Habis!",
        kategori="Kebutuhan Kos",
        waktu="16.30",
        latar="kos",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "16.30. Panda pulang kuliah dengan tenggorokan kering, lalu menyadari galon air minum di kos sudah kosong.",
                panda_mood="lelah",
            ),
            DialogueLine(
                "Palem",
                "Pesan isi ulang galon aja sekalian buat stok dua minggu ke depan.",
                panda_mood="normal",
                partner="palem",
                sfx="notifGame",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="galon1_beli",
                label="Beli galon air minum kos",
                sublabel="Stok 2 minggu",
                hasil="Galon baru terpasang! Air minum di kamar kos aman untuk dua minggu ke depan.",
                panda_respons="Segernya minum air dingin di kos. Dehidrasi langsung minggat!",
                uang=22_000,
                kes=6,
                keb=3,
                aka=0,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="galon1_tunda",
                label="Tahan dulu, isi botol di dispenser kampus saja",
                hasil="Malam hari di kos jadi sering kehausan karena tidak ada stok air minum.",
                panda_respons="Repot juga ya kalau malam-malam haus nggak ada galon...",
                uang=0,
                kes=-6,
                keb=-4,
                aka=0,
                panda_mood_hasil="lelah",
            ),
        ],
    ),
    13: GameEvent(
        kode="hari13",
        judul="Kebutuhan Hidup Minggu 2: Odol & Tisu Habis",
        kategori="Kebutuhan Kos",
        waktu="18.30",
        latar="kos",
        default_partner="none",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "18.30. Tube pasta gigi (odol) sudah dipencet sampai gepeng, tisu meja belajar pun ikut habis.",
                panda_mood="lelah",
            ),
            DialogueLine(
                "Panda",
                "Beneran tiap minggu ada aja yang habis di kos. Sekarang giliran odol sama tisu.",
                panda_mood="normal",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="minggu2_hemat",
                label="Beli odol & tisu secukupnya",
                hasil="Stok pasta gigi dan tisu kembali aman tanpa keluar biaya berlebih.",
                panda_respons="Bersih lagi deh kamar sama gigi gue!",
                uang=25_000,
                kes=4,
                keb=3,
                aka=0,
                panda_mood_hasil="normal",
            ),
            EventChoice(
                choice_id="minggu2_paket",
                label="Beli odol, tisu, plus deterjen & snack kecil",
                hasil="Kebutuhan minggu kedua beres semua sekaligus!",
                panda_respons="Baju bersih, meja belajar rapi, camilan juga aman.",
                uang=42_000,
                kes=5,
                keb=6,
                aka=0,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="minggu2_skip",
                label="Irit ekstrem, pakai sisa odol tipis-tipis",
                hasil="Saldo tidak tersentuh, tapi Panda merasa kurang terawat minggu ini.",
                panda_respons="Aduh, besok harus tetap nyisihin budget buat keperluan dasar.",
                uang=0,
                kes=-5,
                keb=-4,
                aka=0,
                panda_mood_hasil="sedih",
            ),
        ],
    ),
    14: build_scele_event(14, "debug DDP"),
    15: GameEvent(
        kode="hari15",
        judul="Krisis Pertengahan Bulan",
        kategori="Akademik / Organisasi",
        waktu="20.00",
        latar="kos",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "20.00. Panda hendak tidur. Dua notifikasi grup datang bersamaan.",
                panda_mood="normal",
            ),
            DialogueLine(
                "Palem (Grup DDP1)",
                "Guys, reminder tugas kelompok dikumpulkan besok jam 23.59! Bagian Panda masih ditunggu ya.",
                panda_mood="kaget",
                partner="palem",
                sfx="notifGame",
            ),
            DialogueLine(
                "Pacul (Grup Panitia)",
                "Besok rapat persiapan acara, ya. Ditunggu semua, jangan sampai bolos!",
                panda_mood="panik",
                partner="pacul",
                sfx="notifGame",
            ),
            DialogueLine(
                "Panda",
                "Tugas butuh gue. Panitia butuh gue. Panda yang asli cuma satu.",
                panda_mood="lelah",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="crisis_tugas",
                label="Prioritaskan tugas kelompok bareng Palem",
                hasil="Tugas kelompok aman, walau Panda harus mengorbankan waktu santai.",
                panda_respons="Untung Palem ngerti dan mau bantu ngecek. Kelompok aman!",
                uang=0,
                kes=-5,
                keb=-4,
                aka=12,
                panda_mood_hasil="lelah",
            ),
            EventChoice(
                choice_id="crisis_rapat",
                label="Datang rapat bareng Pacul, kerjakan tugas setelahnya",
                hasil="Ketemu teman-teman seru, tapi deadline menatap Panda dari kejauhan.",
                panda_respons="Rapatnya rame banget sama Pacul, tapi mata gue udah minta kompromi nih.",
                uang=0,
                kes=-7,
                keb=10,
                aka=-8,
                panda_mood_hasil="lelah",
            ),
        ],
    ),
    20: GameEvent(
        kode="hari20",
        judul="Kebutuhan Hidup Minggu 3: Skincare & Face Wash Habis",
        kategori="Kebutuhan Kos",
        waktu="20.30",
        latar="kos",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "20.30. Setelah seharian kena debu jalanan UI, sabun cuci muka dan skincare Panda tinggal tetes terakhir.",
                panda_mood="lelah",
            ),
            DialogueLine(
                "Palem",
                "Jangan lupa skincare-an bro, muka kusam ntar pas presentasi tugas!",
                panda_mood="normal",
                partner="palem",
                sfx="notifGame",
            ),
            DialogueLine(
                "Panda",
                "Iya nih, face wash sama moisturizer kompak habis di minggu ketiga.",
                panda_mood="panik",
                partner="palem",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="minggu3_basic",
                label="Beli face wash basic dulu",
                hasil="Wajah tetap bersih dan segar meski skincare lain ditahan sementara.",
                panda_respons="Yang penting muka bersih dulu dari debu kampus!",
                uang=30_000,
                kes=4,
                keb=4,
                aka=0,
                panda_mood_hasil="normal",
            ),
            EventChoice(
                choice_id="minggu3_lengkap",
                label="Restock face wash + moisturizer + snack",
                hasil="Kulit terawat dan suasana hati Panda naik drastis!",
                panda_respons="Self-care dikit biar makin semangat ngerjain minggu ketiga!",
                uang=55_000,
                kes=5,
                keb=8,
                aka=0,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="minggu3_air",
                label="Cuci muka pakai air biasa saja",
                hasil="Gratis, namun kulit kering dan Panda merasa kurang percaya diri.",
                panda_respons="Agak kusam dikit gapapa lah demi menjaga saldo akhir bulan...",
                uang=0,
                kes=-3,
                keb=-6,
                aka=0,
                panda_mood_hasil="sedih",
            ),
        ],
    ),
    21: build_scele_event(21, "laporan PSD"),
    23: GameEvent(
        kode="hari23",
        judul="Galon Kos Habis Lagi (2 Minggu Berlalu)",
        kategori="Kebutuhan Kos",
        waktu="17.30",
        latar="kos",
        default_partner="none",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "17.30. Tepat dua minggu berlalu, galon air minum di kamar kos Panda kembali kosong melompong.",
                panda_mood="lelah",
            ),
            DialogueLine(
                "Panda",
                "Dua minggu cepat banget lewatnya, galon udah habis lagi aja.",
                panda_mood="normal",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="galon2_beli",
                label="Beli isi ulang galon Rp22.000",
                sublabel="Stok 2 minggu",
                hasil="Air minum di kos kembali penuh sampai akhir bulan nanti!",
                panda_respons="Minum air yang cukup biar fokus tetap terjaga di minggu terakhir.",
                uang=22_000,
                kes=6,
                keb=3,
                aka=0,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="galon2_skip",
                label="Nebeng isi botol dari kampus saja",
                hasil="Menghemat Rp22.000, tapi Panda sering kekurangan minum saat malam hari.",
                panda_respons="Semoga kuat sampai tanggal gajian berikutnya...",
                uang=0,
                kes=-6,
                keb=-4,
                aka=0,
                panda_mood_hasil="lelah",
            ),
        ],
    ),
    26: GameEvent(
        kode="hari26",
        judul="Kebutuhan Hidup Minggu 4: Snack & Stok Belajar Habis",
        kategori="Kebutuhan Kos",
        waktu="20.00",
        latar="kos",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "20.00. Laci camilan dan stok perlengkapan belajar Panda kosong menjelang minggu terakhir.",
                panda_mood="lelah",
            ),
            DialogueLine(
                "Pacul",
                "Lembur minggu terakhir nggak lengkap kalau nggak ada snack buat nemenin ngoding, Bro!",
                panda_mood="normal",
                partner="pacul",
                sfx="notifGame",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="minggu4_hemat",
                label="Beli snack hemat & air mineral kecil",
                hasil="Ada teman ngemil saat belajar malam tanpa menguras dompet akhir bulan.",
                panda_respons="Cukup lah buat ganjal semangat malam ini!",
                uang=20_000,
                kes=2,
                keb=5,
                aka=3,
                panda_mood_hasil="normal",
            ),
            EventChoice(
                choice_id="minggu4_lengkap",
                label="Beli paket snack + kopi sachet + tisu",
                hasil="Stok minggu keempat lengkap, belajar malam bareng Pacul jadi makin betah.",
                panda_respons="Siap hadapin tugas minggu terakhir dengan perut tenang!",
                uang=35_000,
                kes=1,
                keb=8,
                aka=5,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="minggu4_tahan",
                label="Tahan jajan, fokus hemat menuju akhir bulan",
                hasil="Saldo utuh, meski Panda agak lesu mengerjakan tugas malam sendirian.",
                panda_respons="Dikit lagi akhir bulan, harus kuat nahan godaan snack!",
                uang=0,
                kes=0,
                keb=-5,
                aka=0,
                panda_mood_hasil="lelah",
            ),
        ],
    ),
    27: GameEvent(
        kode="hari27",
        judul="Kecelakaan di Jalan Kampus!",
        kategori="Darurat / Kesehatan",
        waktu="08.15",
        latar="kampus",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=False,
        baris=[
            DialogueLine(
                None,
                "08.15. Jalanan kampus licin setelah hujan. Panda terburu-buru mengejar kelas pagi hingga terjatuh dan terserempet di tikungan!",
                panda_mood="kaget",
                partner="pacul",
                sfx="notifGame",
            ),
            DialogueLine(
                "Pacul",
                "Waduh, Panda! Lutut sama siku lo lecet parah tuh! Ayo buruan ke klinik sebelum makin bengkak!",
                panda_mood="panik",
                partner="pacul",
            ),
            DialogueLine(
                "Panda",
                "Aduh, perih banget... Mana udah hampir akhir bulan, semoga tabungan darurat gue cukup buat berobat.",
                panda_mood="sedih",
                partner="pacul",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="accident_klinik",
                label="Berobat ke klinik lengkap & tebus obat",
                sublabel="Dana darurat",
                hasil="Luka Panda langsung dibersihkan dan diobati dokter. Kondisi cepat stabil meski biaya cukup terasa di akhir bulan.",
                panda_respons="Untung masih nyisihin uang darurat! Kesehatan tetap nomor satu.",
                uang=150_000,
                kes=-6,
                keb=-6,
                aka=-2,
                panda_mood_hasil="lelah",
            ),
            EventChoice(
                choice_id="accident_puskesmas",
                label="Periksa ringan & beli perban serta obat standar",
                sublabel="Opsi hemat",
                hasil="Luka diatasi dengan perawatan dasar. Masih terasa nyeri, tetapi saldo tidak terkuras terlalu dalam.",
                panda_respons="Makasih Pacul udah nganterin... lumayan aman walau masih nyut-nyutan.",
                uang=75_000,
                kes=-12,
                keb=-9,
                aka=-4,
                panda_mood_hasil="sedih",
            ),
            EventChoice(
                choice_id="accident_kos",
                label="Pulang ke kos & obati sendiri seadanya",
                hasil="Tidak keluar biaya berobat, tetapi luka membuat Panda kesakitan dan kesehatan turun drastis.",
                panda_respons="Aduh... sakit banget ternyata nggak langsung diperiksa...",
                uang=0,
                kes=-24,
                keb=-14,
                aka=-6,
                panda_mood_hasil="sedih",
            ),
        ],
    ),
    28: build_scele_event(28, "tugas kelompok"),
    30: GameEvent(
        kode="hari30",
        judul="Hari Penghakiman",
        kategori="Makanan / Sosial",
        waktu="07.00 / 12.00",
        latar="kantin",
        default_partner="palem",
        ganti_makan=True,
        ambien_eligible=False,
        baris=[
            DialogueLine(
                None,
                "07.00. Kalender berganti menjadi HARI 30/30. Ponsel bergetar.",
                panda_mood="senang",
                sfx="notifGame",
            ),
            DialogueLine(
                "Narator",
                "Akhirnya hari ke-30. Panda telah melewati kelas, kuis, tugas, ajakan nongkrong, dan godaan diskon.",
                panda_mood="normal",
            ),
            DialogueLine(
                "Palem",
                "Hari terakhir bulan ini nih! Gas makan bareng buat ngerayain bareng Pacul!",
                panda_mood="senang",
                partner="palem",
            ),
            DialogueLine(
                "Panda",
                "Boleh. Tapi gue perlu tanya saldo rekening dulu, masih kuat apa nggak.",
                panda_mood="normal",
                partner="palem",
            ),
        ],
        build_choices_fn=_opsi_hari30,
    ),
}


# =====================================================================
# 12 KARTU ACAK
# =====================================================================
def _opsi_k01(persiapan_kuis, uang):
    dallas_atau_hemat = sample_unique(
        [m for m in MAKANAN_LIST if m.lokasi == "Dallas" or m.harga <= 20_000], 2
    )
    jajan = random.choice(JAJAN_LIST)
    return [
        *[
            menu_to_choice(
                item,
                idx,
                prefix=f"Geser ke {item.lokasi} beli",
                hasil=f"Perjalanan sebentar ke {item.lokasi}, dapat {item.nama} ({format_rp(item.harga)}). Perut selamat!",
            )
            for idx, item in enumerate(dallas_atau_hemat)
        ],
        menu_to_choice(
            jajan,
            2,
            prefix="Ganjal perut pakai jajan",
            kes_override=3,
            keb_override=5,
            hasil=f"Sederhana dengan {jajan.nama} ({format_rp(jajan.harga)}), tapi cukup untuk lanjut kelas siang.",
        ),
    ]


def _opsi_k02(persiapan_kuis, uang):
    mahal = sample_unique([m for m in MAKANAN_LIST if m.harga >= 18_000], 2)
    hemat = random.choice([m for m in MAKANAN_LIST if m.harga <= 15_000])
    return [
        *[
            menu_to_choice(
                item,
                idx,
                prefix="Pesan promo delivery:",
                extra_price=12_000,
                keb_override=item.keb + 4,
                hasil=f"{item.nama} plus ongkir ({format_rp(item.harga + 12_000)}) sampai dengan selamat. Saldo Panda tidak ikut bahagia.",
                respons="Katanya diskon, tapi saldonya tetap berkurang lumayan yah...",
            )
            for idx, item in enumerate(mahal)
        ],
        menu_to_choice(
            hemat,
            2,
            prefix="Jalan kaki beli",
            hasil=f"Kadang diskon terbesar adalah ongkir yang berhasil dihindari. {hemat.nama} cuma {format_rp(hemat.harga)}!",
            respons="Untung nggak tergoda promo. Dompet masih aman!",
        ),
    ]


def _opsi_k03(persiapan_kuis, uang):
    drinks = sample_unique(CAFE_LIST, 2)
    return [
        *[
            menu_to_choice(
                drink,
                idx,
                prefix="Ikut nongkrong & pesan",
                kes_override=-3,
                keb_override=drink.keb + 5,
                hasil=f"Memori seru bareng Palem terbentuk di {drink.nama} ({format_rp(drink.harga)}); mutasi rekening ikut bertambah.",
            )
            for idx, drink in enumerate(drinks)
        ],
        EventChoice(
            choice_id="nongkrong_skip",
            label="Pulang ke kos dan bereskan catatan",
            hasil="Dompet aman. Panda cuma harus tahan melihat story teman-temannya.",
            panda_respons="Nggak apa-apa FOMO dikit, yang penting materi hari ini beres.",
            uang=0,
            kes=0,
            keb=-4,
            aka=7,
            panda_mood_hasil="normal",
        ),
    ]


def _opsi_k12(persiapan_kuis, uang):
    cafe_treat = random.choice(CAFE_LIST)
    jajan_hemat = random.choice([j for j in JAJAN_LIST if j.harga <= 14_000])
    return [
        menu_to_choice(
            cafe_treat,
            0,
            prefix="Jajan & santai di",
            kes_override=5,
            keb_override=cafe_treat.keb + 7,
            hasil=f"Hari menyenangkan di {cafe_treat.nama} ({format_rp(cafe_treat.harga)})! Mutasi saldo menyusul setelahnya.",
        ),
        menu_to_choice(
            jajan_hemat,
            1,
            prefix="Beli camilan hemat:",
            kes_override=7,
            keb_override=jajan_hemat.keb + 4,
            hasil=f"Cukup bahagia dengan {jajan_hemat.nama} ({format_rp(jajan_hemat.harga)}), tanpa harus menguras uang bulanan.",
        ),
        EventChoice(
            choice_id="self_reward_free",
            label="Film gratis di kos tanpa jajan tambahan",
            hasil="Istirahat nyaman di kos, dompet aman sepenuhnya.",
            panda_respons="Self-reward nggak harus mahal, yang penting pikiran fresh lagi!",
            uang=0,
            kes=9,
            keb=7,
            aka=0,
            panda_mood_hasil="senang",
        ),
    ]


KARTU_RANDOM = {
    1: GameEvent(
        kode="k01",
        judul="Kancil Penuh!",
        kategori="Makanan / Sekitar UI",
        waktu="12.00",
        latar="kantin",
        default_partner="palem",
        ganti_makan=True,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "12.00 - Kancil. Semua kursi penuh. Panda dan Palem melihat antrean panjang, lalu melihat perut sendiri.",
                panda_mood="kaget",
                partner="palem",
            ),
            DialogueLine(
                "Palem",
                "Rame banget hari ini! Pindah tempat atau beli jajan aja nih?",
                panda_mood="panik",
                partner="palem",
            ),
            DialogueLine(
                "Panda",
                "Kancil penuh? Perut gue nggak bisa booking kursi, nih?",
                panda_mood="panik",
                partner="palem",
            ),
        ],
        build_choices_fn=_opsi_k01,
    ),
    2: GameEvent(
        kode="k02",
        judul="Diskon 50%, Ongkir 100% Terasa",
        kategori="Makanan / Keuangan",
        waktu="12.00",
        latar="kos",
        default_partner="none",
        ganti_makan=True,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "12.00 - Notifikasi promo aplikasi pesan makanan muncul saat Panda merasa lapar.",
                panda_mood="kaget",
                sfx="notifGame",
            ),
            DialogueLine(
                "Panda",
                "Promo 50 persen, tapi setelah biaya layanan dan ongkir kok total bayarnya masih bikin nyesek?",
                panda_mood="panik",
            ),
        ],
        build_choices_fn=_opsi_k02,
    ),
    3: GameEvent(
        kode="k03",
        judul="Ajakan Nongkrong: “Cuma Minum Kok”",
        kategori="Sosial / Keuangan",
        waktu="15.00",
        latar="cafe",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "15.00 - Selepas kelas, Palem dan Pacul mengajak geser nongkrong.",
                panda_mood="normal",
                partner="palem",
            ),
            DialogueLine(
                "Palem",
                "Ayo nongkrong bentar! Cuma beli minum doang, serius.",
                panda_mood="senang",
                partner="palem",
            ),
        ],
        build_choices_fn=_opsi_k03,
    ),
    4: GameEvent(
        kode="k04",
        judul="Laptop Memilih Pensiun Dini",
        kategori="Akademik / Keuangan",
        waktu="20.00",
        latar="kos",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "20.00 - Laptop Panda tiba-tiba freeze saat tugas belum tersimpan.",
                panda_mood="panik",
            ),
            DialogueLine(
                "Panda",
                "Tolong jangan mati sekarang. Gue belum nge-save!",
                panda_mood="kaget",
            ),
            DialogueLine(
                "Palem",
                "Kalau masih error, lo bisa bawa ke servis atau pinjam laptop cadangan gue dulu buat malam ini.",
                panda_mood="normal",
                partner="palem",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="laptop_servis",
                label="Bawa ke tempat servis besok pagi",
                hasil="Laptop hidup lagi. Saldo Panda sekarang butuh pertolongan.",
                panda_respons="Alhamdulillah file selamat, tapi tabungan langsung teriak.",
                uang=150_000,
                kes=0,
                keb=-5,
                aka=10,
                panda_mood_hasil="sedih",
            ),
            EventChoice(
                choice_id="laptop_pinjam",
                label="Pinjam laptop Palem dulu",
                hasil="Masih bisa mengerjakan tugas, meskipun harus menyesuaikan diri.",
                panda_respons="Makasih banget Palem udah minjemin laptop di saat genting!",
                uang=0,
                kes=0,
                keb=-6,
                aka=5,
                panda_mood_hasil="normal",
            ),
        ],
    ),
    5: GameEvent(
        kode="k05",
        judul="Kuis Dadakan: Plot Twist Semester",
        kategori="Akademik",
        waktu="08.00",
        latar="kelas",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "08.00 - Dosen mengumumkan kuis singkat sebelum materi dimulai.",
                panda_mood="kaget",
                partner="pacul",
                sfx="notifGame",
            ),
            DialogueLine(
                "Pacul",
                "Lah?! Bukannya minggu ini nggak ada jadwal kuis?!",
                panda_mood="panik",
                partner="pacul",
            ),
            DialogueLine(
                "Panda",
                "Singkat buat dosen, panjang buat perjuangan batin gue.",
                panda_mood="lelah",
                partner="pacul",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="kuis_dadakan_serius",
                label="Kerjakan dengan serius",
                hasil="Panda mengerahkan semua rumus yang masih tersisa di kepala.",
                panda_respons="Kepala berasap tapi puas udah usaha maksimal!",
                uang=0,
                kes=-5,
                keb=-5,
                aka=12,
                panda_mood_hasil="lelah",
            ),
            EventChoice(
                choice_id="kuis_dadakan_santai",
                label="Kerjakan sebisanya",
                hasil="Nggak semuanya terjawab, tapi Panda nggak panik berlebihan.",
                panda_respons="Yang penting sudah diisi semua. Jangan sampai stres duluan.",
                uang=0,
                kes=0,
                keb=3,
                aka=-5,
                panda_mood_hasil="normal",
            ),
        ],
    ),
    6: GameEvent(
        kode="k06",
        judul="Rapat Lagi, Rapat Lagi",
        kategori="Organisasi / Sosial",
        waktu="15.00",
        latar="kampus",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "15.00 - Grup kepanitiaan kembali ramai.",
                panda_mood="normal",
                partner="palem",
                sfx="notifGame",
            ),
            DialogueLine(
                "Panda",
                "Katanya nambah relasi. Yang nambah kok kalender rapat gue?",
                panda_mood="lelah",
                partner="palem",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="rapat_datang",
                label="Datang rapat bareng Palem",
                hasil="Panda ketemu teman-teman dan dapat progres divisi, walau tugas masih menunggu.",
                panda_respons="Seru sih ketemu anak-anak, tapi abis ini harus ngebut nugas.",
                uang=0,
                kes=-8,
                keb=10,
                aka=-5,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="rapat_izin",
                label="Izin dan fokus belajar",
                hasil="Tugas maju selangkah. FOMO datang setengah langkah.",
                panda_respons="Palem bilang nggak apa-apa izin sekali-sekali demi akademik.",
                uang=0,
                kes=0,
                keb=-4,
                aka=10,
                panda_mood_hasil="normal",
            ),
        ],
    ),
    7: GameEvent(
        kode="k07",
        judul="Volunteer OH Fasilkom",
        kategori="Kegiatan Kampus",
        waktu="15.00",
        latar="kampus",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "15.00 - Di jalanan kampus, Pacul meminta bantuan untuk kepanitiaan Open House Fasilkom.",
                panda_mood="normal",
                partner="pacul",
            ),
            DialogueLine(
                "Pacul",
                "Bantu sebentar dong jadi panitia OH Fasilkom. Seru kok acaranya!",
                panda_mood="senang",
                partner="pacul",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="oh_ikut",
                label="Ikut bantu jadi volunteer bersama Pacul",
                hasil="Dapat teman dan pengalaman baru, tapi tugas di kos belum berkurang.",
                panda_respons="Rame banget acaranya! Lumayan nambah pengalaman organisasi.",
                uang=0,
                kes=-8,
                keb=14,
                aka=-8,
                panda_mood_hasil="senang",
            ),
            EventChoice(
                choice_id="oh_skip",
                label="Tidak ikut, kerjakan tugas di kos",
                hasil="Panda memilih menuntaskan prioritas kuliah hari itu.",
                panda_respons="Maaf ya Cul, tugas minggu ini lagi numpuk banget.",
                uang=0,
                kes=0,
                keb=-4,
                aka=12,
                panda_mood_hasil="normal",
            ),
        ],
    ),
    8: GameEvent(
        kode="k08",
        judul="Satu Match Lagi, Janji",
        kategori="Self-reward",
        waktu="20.00",
        latar="kos",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "20.00 - Panda selesai kuliah dan Pacul langsung chat ngajak mabar sebelum tidur.",
                panda_mood="normal",
                partner="pacul",
                sfx="notifGame",
            ),
            DialogueLine(
                "Pacul",
                "Gas login! Satu match terakhir sebelum tidur, janji!",
                panda_mood="senang",
                partner="pacul",
            ),
            DialogueLine(
                "Panda",
                "Satu match terakhir. Kalimat yang selalu berbahaya.",
                panda_mood="panik",
                partner="pacul",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="mabar_puas",
                label="Mabar sampai puas bareng Pacul",
                hasil="Rank naik. Jam tidur Panda menurun drastis.",
                panda_respons="Winstreak sih, tapi besok pagi mata pasti sepet banget.",
                uang=0,
                kes=-10,
                keb=15,
                aka=-7,
                panda_mood_hasil="lelah",
            ),
            EventChoice(
                choice_id="mabar_sebentar",
                label="Main satu match saja, lalu tidur",
                hasil="Ternyata satu match memang bisa berarti satu match.",
                panda_respons="Disiplin banget gue malam ini. Pacul gue tinggal tidur duluan!",
                uang=0,
                kes=6,
                keb=7,
                aka=0,
                panda_mood_hasil="senang",
            ),
        ],
    ),
    9: GameEvent(
        kode="k09",
        judul="Tubuh Mengajukan Cuti",
        kategori="Kesehatan",
        waktu="07.00",
        latar="kos",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=False,
        baris=[
            DialogueLine(
                None,
                "07.00 - Panda bangun dengan tubuh pegal setelah beberapa hari sibuk.",
                panda_mood="lelah",
            ),
            DialogueLine(
                "Panda",
                "Kayaknya baterai Panda tinggal tiga persen.",
                panda_mood="lelah",
            ),
            DialogueLine(
                "Palem",
                "Kalau nggak kuat jangan dipaksa masuk kelas, istirahat dulu biar nggak tumbang!",
                panda_mood="lelah",
                partner="palem",
                sfx="notifGame",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="cuti_paksa",
                label="Tetap ikut aktivitas seharian",
                hasil="Kelas terlewati, tapi Panda makin kelelahan.",
                panda_respons="Materi kepegang, tapi badan rasanya pengen rebahan seharian.",
                uang=0,
                kes=-12,
                keb=-5,
                aka=8,
                panda_mood_hasil="lelah",
            ),
            EventChoice(
                choice_id="cuti_istirahat",
                label="Izin dan beristirahat di kos",
                hasil="Panda memilih pulih agar bisa aktif lagi besok.",
                panda_respons="Makasih Palem udah ngingetin. Tidur cukup itu investasi juga!",
                uang=0,
                kes=15,
                keb=4,
                aka=-5,
                panda_mood_hasil="normal",
            ),
        ],
    ),
    10: GameEvent(
        kode="k10",
        judul="Bus Kuning, Jangan PHP!",
        kategori="Transportasi",
        waktu="07.00",
        latar="kampus",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=False,
        baris=[
            DialogueLine(
                None,
                "07.00 - Panda dan Pacul kesiangan di pinggir jalan kampus; kelas mulai sebentar lagi.",
                panda_mood="panik",
                partner="pacul",
            ),
            DialogueLine(
                "Panda",
                "Kalau bus kuning datang sekarang, kita masih bisa selamat.",
                panda_mood="panik",
                partner="pacul",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="bikun_ojol",
                label="Pesan ojek online",
                hasil="Panda sampai tepat waktu. Rekening sedikit terpotong.",
                panda_respons="Selamat dari absen telat! Ongkos dikit nggak apa-apa lah.",
                uang=18_000,
                kes=0,
                keb=3,
                aka=8,
                panda_mood_hasil="normal",
            ),
            EventChoice(
                choice_id="bikun_tunggu",
                label="Tunggu transportasi kampus bareng Pacul",
                hasil="Ongkos hemat, tetapi Panda harus lari mengejar waktu masuk kelas.",
                panda_respons="Lumayan hemat Rp18.000, walaupun napas ngos-ngosan sampai kelas.",
                uang=0,
                kes=-3,
                keb=0,
                aka=-5,
                panda_mood_hasil="lelah",
            ),
        ],
    ),
    11: GameEvent(
        kode="k11",
        judul="Deadline 23.59",
        kategori="Akademik",
        waktu="20.00",
        latar="kos",
        default_partner="pacul",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "20.00 - Notifikasi SCELE: pengumpulan tugas tinggal beberapa jam.",
                panda_mood="panik",
                sfx="notifGame",
            ),
            DialogueLine(
                "Pacul",
                "Bro, kode gue masih error di test case terakhir! Lo udah beres belum?",
                panda_mood="panik",
                partner="pacul",
            ),
            DialogueLine(
                "Panda",
                "Kenapa error paling setia muncul pas deadline?",
                panda_mood="panik",
                partner="pacul",
            ),
        ],
        build_choices_fn=lambda persiapan_kuis, uang: [
            EventChoice(
                choice_id="deadline_debug",
                label="Fokus debug sampai selesai",
                hasil="23.58. Submitted! Laptop selamat, mata Panda belum tentu.",
                panda_respons="Akhirnya hijau semua test case-nya! Saatnya merem.",
                uang=0,
                kes=-12,
                keb=-6,
                aka=15,
                panda_mood_hasil="lelah",
            ),
            EventChoice(
                choice_id="deadline_tidur",
                label="Kerjakan semampunya, lalu tidur",
                hasil="Panda bisa bangun lebih segar, meski tugas tidak maksimal.",
                panda_respons="Setidaknya sudah ngumpulin progres dan kesehatan tetap terjaga.",
                uang=0,
                kes=8,
                keb=3,
                aka=-8,
                panda_mood_hasil="normal",
            ),
        ],
    ),
    12: GameEvent(
        kode="k12",
        judul="Self-Reward Setelah Pekan Berat",
        kategori="Self-reward / Keuangan",
        waktu="20.00",
        latar="cafe",
        default_partner="palem",
        ganti_makan=False,
        ambien_eligible=True,
        baris=[
            DialogueLine(
                None,
                "20.00 - Panda ingin merayakan seminggu penuh tugas dan kelas bersama teman.",
                panda_mood="senang",
                partner="palem",
            ),
            DialogueLine(
                "Panda",
                "Gue pantas self-reward. Tapi dompet gue punya opini lain.",
                panda_mood="normal",
                partner="palem",
            ),
        ],
        build_choices_fn=_opsi_k12,
    ),
}

PREFERENSI_HARI = {
    8: [1, 2],
    10: [3, 10],
    11: [5, 11, 4],
    12: [6, 7, 8],
    16: [4, 12, 2],
    17: [5, 11],
    18: [7, 6],
    19: [9, 12],
    22: [1, 2],
    24: [10, 5, 11],
    25: [3, 8, 12],
    29: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
}
