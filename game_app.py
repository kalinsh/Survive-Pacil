# -*- coding: utf-8 -*-
"""Aplikasi GUI Pygame OOP lengkap untuk Survive, Pacil!."""

import pygame
from audio_manager import SoundManager
from config import (
    BACKGROUND_LABELS,
    COLORS,
    ENDING_INFO,
    JUDUL_GAME,
    TOTAL_HARI,
    UANG_BAR_MAX,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    FPS,
    format_rp,
)
from data_cerita import INTRO_LINES
from engine import GameEngine
from ui_components import (
    AssetLoader,
    CalendarWidget,
    CircleIconButton,
    FontCache,
    PillButton,
    StatBarCard,
    draw_notebook_panel,
    draw_shadow_rect,
    render_outlined_text,
    wrap_text,
)


class SurvivePacilPygameApp:
    """Kelas utama aplikasi Pygame yang mengelola state layar, render, dan input pengguna."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(JUDUL_GAME)
        self.width = WINDOW_WIDTH
        self.height = WINDOW_HEIGHT
        self.screen = pygame.display.set_mode(
            (self.width, self.height), pygame.RESIZABLE
        )
        self.clock = pygame.time.Clock()
        self.running = True

        self.fonts = FontCache()
        self.assets = AssetLoader()
        self.sound = SoundManager()

        # State navigasi & modal
        self.screen_mode = "prolog"  # prolog | menu | playing | report
        self.show_guide = False
        self.show_log = False

        # State prolog
        self.prolog_index = 0

        # State gameplay
        self.engine = GameEngine()
        self.line_index = 0
        self.phase = "dialogue"  # dialogue | choices | result
        self.last_resolution = None
        self.last_sfx_key = ""

        # State scroll daftar riwayat/pengeluaran
        self.log_scroll = 0
        self.report_scroll = 0

        # Area klik dinamis yang diperbarui setiap frame
        self.click_areas = {}
        self.choice_areas = []

        # Komponen HUD reusable
        self.calendar = CalendarWidget(self.fonts)
        self.stat_cards = [
            StatBarCard(self.fonts, "uang", "Uang", COLORS["yellow_border"], COLORS["yellow_track"]),
            StatBarCard(self.fonts, "kesehatan", "Kesehatan", COLORS["pink"], COLORS["pink_track"]),
            StatBarCard(self.fonts, "kebahagiaan", "Kebahagiaan", COLORS["green"], COLORS["green_track"]),
            StatBarCard(self.fonts, "akademik", "Akademik", COLORS["blue"], COLORS["blue_track"]),
        ]
        self.hud_buttons = {
            "history": CircleIconButton("history", "Riwayat Dialog", self.fonts),
            "guide": CircleIconButton("guide", "Cara Main", self.fonts),
            "audio": CircleIconButton("audio", "Suara", self.fonts),
            "home": CircleIconButton("home", "Kembali ke Menu", self.fonts),
        }

    # =====================================================================
    # TRANSISI & KONTROL ALUR
    # =====================================================================
    def mulai_game_baru(self):
        """Memulai simulasi baru dari Hari 1 dengan status awal 50% & Rp1.500.000."""
        self.sound.start_bgm()
        self.engine = GameEngine()
        self.engine.mulai_hari()
        self.line_index = 0
        self.phase = "dialogue"
        self.last_resolution = None
        self.last_sfx_key = ""
        self.show_log = False
        self.report_scroll = 0
        self.screen_mode = "playing"
        self._trigger_line_sfx()

    def _trigger_line_sfx(self):
        """Memainkan efek notifikasi bila baris dialog aktif memiliki sfx."""
        if self.screen_mode != "playing" or self.phase != "dialogue":
            return
        ev = self.engine.event_aktif
        if not ev or self.line_index >= len(ev.baris):
            return
        baris = ev.baris[self.line_index]
        if baris.sfx:
            key = f"{self.engine.status.hari}-{ev.kode}-{self.line_index}"
            if self.last_sfx_key != key:
                self.last_sfx_key = key
                self.sound.play_sfx(baris.sfx)

    def _advance_prolog(self):
        self.sound.play_sfx("click")
        if self.prolog_index + 1 < len(INTRO_LINES):
            self.prolog_index += 1
        else:
            self.sound.start_bgm()
            self.screen_mode = "menu"

    def _skip_prolog(self):
        self.sound.play_sfx("click")
        self.sound.start_bgm()
        self.screen_mode = "menu"

    def _advance_dialogue(self):
        if self.phase != "dialogue":
            return
        self.sound.play_sfx("click")
        ev = self.engine.event_aktif
        if self.line_index + 1 < len(ev.baris):
            self.line_index += 1
            self._trigger_line_sfx()
        else:
            self.phase = "choices"

    def _select_choice(self, idx: int):
        if self.phase != "choices":
            return
        opsi = self.engine.opsi_aktif[idx]
        if opsi.uang > self.engine.status.uang:
            return
        self.sound.play_sfx("notifMbanking" if opsi.uang > 0 else "click")
        self.last_resolution = self.engine.pilih_opsi(idx)
        self.phase = "result"

    def _next_day_or_report(self):
        if self.phase != "result":
            return
        self.sound.play_sfx("click")
        if self.engine.status.selesai:
            self.report_scroll = 0
            self.screen_mode = "report"
        else:
            self.engine.lanjut_hari()
            self.engine.mulai_hari()
            self.line_index = 0
            self.phase = "dialogue"
            self.last_resolution = None
            self.last_sfx_key = ""
            self._trigger_line_sfx()

    # =====================================================================
    # LOOP UTAMA & PENANGANAN INPUT
    # =====================================================================
    def run(self):
        """Menjalankan main event loop Pygame."""
        while self.running:
            self.clock.tick(FPS)
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.width = max(960, event.w)
                    self.height = max(600, event.h)
                    self.screen = pygame.display.set_mode(
                        (self.width, self.height), pygame.RESIZABLE
                    )
                elif event.type == pygame.MOUSEWHEEL:
                    self._handle_scroll(event.y)
                elif event.type == pygame.KEYDOWN:
                    self._handle_keydown(event)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_click(event.pos)

            self._render(mouse_pos)
            pygame.display.flip()

        pygame.quit()

    def _handle_scroll(self, delta_y: int):
        if self.show_log:
            self.log_scroll = max(0, self.log_scroll - delta_y * 28)
        elif self.screen_mode == "report":
            self.report_scroll = max(0, self.report_scroll - delta_y * 28)

    def _handle_keydown(self, event: pygame.event.Event):
        if self.show_guide:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.sound.play_sfx("click")
                self.show_guide = False
            return

        if self.show_log:
            if event.key == pygame.K_ESCAPE:
                self.sound.play_sfx("click")
                self.show_log = False
            return

        if self.screen_mode == "prolog":
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._advance_prolog()
            elif event.key == pygame.K_ESCAPE:
                self._skip_prolog()
            return

        if self.screen_mode == "menu":
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.sound.play_sfx("click")
                self.mulai_game_baru()
            return

        if self.screen_mode == "playing":
            if self.phase == "dialogue" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._advance_dialogue()
            elif self.phase == "choices":
                key_map = {
                    pygame.K_1: 0,
                    pygame.K_a: 0,
                    pygame.K_2: 1,
                    pygame.K_b: 1,
                    pygame.K_3: 2,
                    pygame.K_c: 2,
                    pygame.K_4: 3,
                    pygame.K_d: 3,
                }
                if event.key in key_map:
                    idx = key_map[event.key]
                    if idx < len(self.engine.opsi_aktif):
                        self._select_choice(idx)
            elif self.phase == "result" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._next_day_or_report()

    def _handle_click(self, pos: tuple):
        if self.show_guide:
            close_x = self.click_areas.get("guide_x")
            close_ok = self.click_areas.get("guide_ok")
            card_rect = self.click_areas.get("guide_card")
            if (
                (close_x and close_x.collidepoint(pos))
                or (close_ok and close_ok.collidepoint(pos))
                or (card_rect and not card_rect.collidepoint(pos))
            ):
                self.sound.play_sfx("click")
                self.show_guide = False
            return

        if self.show_log:
            close_rect = self.click_areas.get("log_close")
            card_rect = self.click_areas.get("log_card")
            if (close_rect and close_rect.collidepoint(pos)) or (
                card_rect and not card_rect.collidepoint(pos)
            ):
                self.sound.play_sfx("click")
                self.show_log = False
            return

        if self.screen_mode == "prolog":
            skip_btn = self.click_areas.get("prolog_skip")
            if skip_btn and skip_btn.collidepoint(pos):
                self._skip_prolog()
            else:
                self._advance_prolog()
            return

        if self.screen_mode == "menu":
            if self.click_areas.get("menu_play") and self.click_areas["menu_play"].collidepoint(pos):
                self.sound.play_sfx("click")
                self.mulai_game_baru()
            elif self.click_areas.get("menu_guide") and self.click_areas["menu_guide"].collidepoint(pos):
                self.sound.play_sfx("click")
                self.show_guide = True
            elif self.click_areas.get("menu_prolog") and self.click_areas["menu_prolog"].collidepoint(pos):
                self.sound.play_sfx("click")
                self.prolog_index = 0
                self.screen_mode = "prolog"
            elif self.click_areas.get("menu_mute") and self.click_areas["menu_mute"].collidepoint(pos):
                self.sound.toggle_mute()
                self.sound.play_sfx("click")
            return

        if self.screen_mode == "playing":
            if self.hud_buttons["history"].clicked(pos):
                self.sound.play_sfx("click")
                self.log_scroll = 0
                self.show_log = True
                return
            if self.hud_buttons["guide"].clicked(pos):
                self.sound.play_sfx("click")
                self.show_guide = True
                return
            if self.hud_buttons["audio"].clicked(pos):
                self.sound.toggle_mute()
                self.sound.play_sfx("click")
                return
            if self.hud_buttons["home"].clicked(pos):
                self.sound.play_sfx("click")
                self.screen_mode = "menu"
                return

            if self.phase == "dialogue":
                dlg_box = self.click_areas.get("dialogue_box")
                if dlg_box and dlg_box.collidepoint(pos):
                    self._advance_dialogue()
            elif self.phase == "choices":
                for idx, rect in self.choice_areas:
                    if rect.collidepoint(pos):
                        self._select_choice(idx)
                        break
            elif self.phase == "result":
                next_btn = self.click_areas.get("next_day_btn")
                if next_btn and next_btn.collidepoint(pos):
                    self._next_day_or_report()
            return

        if self.screen_mode == "report":
            if self.click_areas.get("report_replay") and self.click_areas["report_replay"].collidepoint(pos):
                self.sound.play_sfx("click")
                self.mulai_game_baru()
            elif self.click_areas.get("report_menu") and self.click_areas["report_menu"].collidepoint(pos):
                self.sound.play_sfx("click")
                self.screen_mode = "menu"

    # =====================================================================
    # RENDERING PER LAYAR
    # =====================================================================
    def _render(self, mouse_pos: tuple):
        self.click_areas = {}
        self.choice_areas = []

        if self.screen_mode == "prolog":
            self._render_prolog(mouse_pos)
        elif self.screen_mode == "menu":
            self._render_menu(mouse_pos)
        elif self.screen_mode == "playing":
            self._render_playing(mouse_pos)
        elif self.screen_mode == "report":
            self._render_report(mouse_pos)

        if self.show_log:
            self._render_log_modal()
        if self.show_guide:
            self._render_guide_modal(mouse_pos)

    def _render_prolog(self, mouse_pos: tuple):
        self.screen.fill(COLORS["bg_night"])
        line = INTRO_LINES[self.prolog_index]

        if line.speaker:
            sp_col = COLORS["yellow"] if line.speaker == "Panda" else COLORS["blue_track"]
            sp_surf = self.fonts.get(18, bold=True).render(line.speaker, True, sp_col)
            self.screen.blit(sp_surf, sp_surf.get_rect(centerx=self.width // 2, centery=self.height // 2 - 90))

        txt_col = COLORS["yellow"] if line.speaker == "Panda" else COLORS["bg_cream"]
        quote = f"“{line.text}”" if line.speaker else line.text
        font = self.fonts.get(28, bold=True)
        wrapped = wrap_text(quote, font, min(840, self.width - 140))
        y = self.height // 2 - (len(wrapped) * 40) // 2
        for wline in wrapped:
            surf = font.render(wline, True, txt_col)
            self.screen.blit(surf, surf.get_rect(centerx=self.width // 2, top=y))
            y += 42

        # Indikator langkah prolog
        total = len(INTRO_LINES)
        dot_y = self.height // 2 + 115
        dots_w = total * 18 + 20
        dx = self.width // 2 - dots_w // 2
        for idx in range(total):
            if idx == self.prolog_index:
                rect = pygame.Rect(dx, dot_y, 28, 8)
                pygame.draw.rect(self.screen, COLORS["yellow"], rect, border_radius=4)
                dx += 36
            else:
                col = COLORS["teal"] if idx < self.prolog_index else (90, 96, 94)
                rect = pygame.Rect(dx, dot_y, 10, 8)
                pygame.draw.rect(self.screen, col, rect, border_radius=4)
                dx += 18

        hint = self.fonts.get(15).render(
            f"Klik layar atau tekan Enter untuk lanjut ({self.prolog_index + 1}/{total})",
            True,
            (175, 180, 176),
        )
        self.screen.blit(hint, (36, self.height - 46))

        skip_rect = pygame.Rect(self.width - 210, self.height - 56, 174, 38)
        hover = skip_rect.collidepoint(mouse_pos)
        pygame.draw.rect(
            self.screen,
            (55, 62, 59) if hover else (35, 41, 39),
            skip_rect,
            border_radius=12,
        )
        pygame.draw.rect(self.screen, (110, 120, 115), skip_rect, width=1, border_radius=12)
        skip_txt = self.fonts.get(14, bold=True).render("Lewati Prolog (Esc)", True, COLORS["white"])
        self.screen.blit(skip_txt, skip_txt.get_rect(center=skip_rect.center))
        self.click_areas["prolog_skip"] = skip_rect

    def _render_menu(self, mouse_pos: tuple):
        # Latar kuning pastel atas + meja coklat bawah sesuai Landing_Page mockup
        sky_h = int(self.height * 0.60)
        pygame.draw.rect(self.screen, COLORS["bg_yellow"], (0, 0, self.width, sky_h))
        pygame.draw.rect(self.screen, COLORS["bg_desk"], (0, sky_h, self.width, self.height - sky_h))

        # Tombol utilitas kanan atas
        prolog_rect = pygame.Rect(self.width - 310, 18, 138, 38)
        mute_rect = pygame.Rect(self.width - 160, 18, 138, 38)
        for key, rect, text in (
            ("menu_prolog", prolog_rect, "Putar Prolog"),
            ("menu_mute", mute_rect, "Suara Mati" if self.sound.muted else "Suara Aktif"),
        ):
            hov = rect.collidepoint(mouse_pos)
            pygame.draw.rect(self.screen, COLORS["bg_cream"], rect, border_radius=12)
            pygame.draw.rect(
                self.screen,
                COLORS["teal"] if hov else (130, 165, 155),
                rect,
                width=2,
                border_radius=12,
            )
            lbl = self.fonts.get(14, bold=True).render(text, True, COLORS["ink"])
            self.screen.blit(lbl, lbl.get_rect(center=rect.center))
            self.click_areas[key] = rect

        # Dimensi laptop utama
        bezel_w = min(780, int(self.width * 0.62))
        bezel_h = min(465, int(self.height * 0.65))
        bezel_x = int(self.width * 0.61 - bezel_w // 2)
        bezel_y = max(62, sky_h - int(bezel_h * 0.72))
        bezel_rect = pygame.Rect(bezel_x, bezel_y, bezel_w, bezel_h)

        # Karakter Panda pose miring mengintip dari balik kiri laptop!
        panda_h = int(bezel_h * 0.92)
        panda_surf = self.assets.get_character("senang_pose", panda_h)
        if panda_surf:
            px = bezel_rect.x - int(panda_surf.get_width() * 0.68)
            py = bezel_rect.y + 32
            self.screen.blit(panda_surf, (px, py))

        # Frame laptop gelap
        draw_shadow_rect(self.screen, bezel_rect, radius=24, offset_y=8, alpha=75)
        pygame.draw.rect(self.screen, COLORS["laptop_bezel"], bezel_rect, border_radius=24)
        # Kamera kecil di atas bezel
        pygame.draw.circle(self.screen, (72, 82, 88), (bezel_rect.centerx, bezel_rect.y + 11), 3)

        # Layar notebook di dalam laptop
        scr_rect = pygame.Rect(
            bezel_rect.x + 18, bezel_rect.y + 22, bezel_rect.width - 36, bezel_rect.height - 40
        )
        draw_notebook_panel(
            self.screen,
            scr_rect,
            border_color=(215, 210, 195),
            border_width=1,
            radius=10,
            show_margin=True,
        )

        # Bar atas window macOS di layar laptop
        top_bar = pygame.Rect(scr_rect.x, scr_rect.y, scr_rect.width, 28)
        pygame.draw.rect(
            self.screen,
            (242, 236, 222),
            top_bar,
            border_top_left_radius=10,
            border_top_right_radius=10,
        )
        for idx, col in enumerate(((222, 78, 64), (244, 210, 66), (48, 176, 98))):
            pygame.draw.circle(self.screen, col, (scr_rect.x + 18 + idx * 16, scr_rect.y + 14), 5)
        url_bar = pygame.Rect(scr_rect.x + 74, scr_rect.y + 6, int(scr_rect.width * 0.34), 16)
        pygame.draw.rect(self.screen, COLORS["white"], url_bar, border_radius=8)

        # Judul besar "SURVIVE, PACIL!" dengan outline teal
        t1 = render_outlined_text(
            self.fonts.get(64, bold=True),
            "SURVIVE,",
            COLORS["yellow"],
            COLORS["teal"],
            stroke=4,
        )
        t2 = render_outlined_text(
            self.fonts.get(64, bold=True),
            "PACIL!",
            COLORS["yellow"],
            COLORS["teal"],
            stroke=4,
        )
        self.screen.blit(t1, t1.get_rect(centerx=scr_rect.centerx, top=scr_rect.y + 52))
        self.screen.blit(t2, t2.get_rect(centerx=scr_rect.centerx, top=scr_rect.y + 124))

        sub_lbl = self.fonts.get(15, bold=True).render(
            "Simulasi 30 Hari Mahasiswa Fasilkom UI",
            True,
            COLORS["muted_ink"],
        )
        self.screen.blit(sub_lbl, sub_lbl.get_rect(centerx=scr_rect.centerx, top=scr_rect.y + 206))

        # Tombol PLAY pill + tombol ? bulat
        play_rect = pygame.Rect(scr_rect.centerx - 140, scr_rect.y + 250, 198, 72)
        guide_rect = pygame.Rect(play_rect.right + 18, scr_rect.y + 250, 72, 72)

        play_hov = play_rect.collidepoint(mouse_pos)
        draw_play = play_rect.move(0, -3 if play_hov else 0)
        pygame.draw.rect(self.screen, COLORS["teal"], draw_play.move(0, 4), border_radius=36)
        pygame.draw.rect(self.screen, COLORS["yellow"], draw_play, border_radius=36)
        pygame.draw.rect(self.screen, COLORS["teal"], draw_play, width=5, border_radius=36)
        # Segitiga play
        tri_x = draw_play.x + 34
        tri_y = draw_play.centery
        pygame.draw.polygon(
            self.screen,
            COLORS["white"],
            [(tri_x, tri_y - 13), (tri_x, tri_y + 13), (tri_x + 22, tri_y)],
        )
        pygame.draw.polygon(
            self.screen,
            COLORS["teal"],
            [(tri_x, tri_y - 13), (tri_x, tri_y + 13), (tri_x + 22, tri_y)],
            width=2,
        )
        play_txt = render_outlined_text(
            self.fonts.get(28, bold=True), "PLAY", COLORS["white"], COLORS["teal"], stroke=2
        )
        self.screen.blit(play_txt, play_txt.get_rect(left=tri_x + 30, centery=draw_play.centery))
        self.click_areas["menu_play"] = play_rect

        guide_hov = guide_rect.collidepoint(mouse_pos)
        draw_guide = guide_rect.move(0, -3 if guide_hov else 0)
        pygame.draw.circle(self.screen, COLORS["teal"], (draw_guide.centerx, draw_guide.centery + 4), 36)
        pygame.draw.circle(self.screen, COLORS["yellow"], draw_guide.center, 36)
        pygame.draw.circle(self.screen, COLORS["teal"], draw_guide.center, 36, width=5)
        q_txt = render_outlined_text(
            self.fonts.get(32, bold=True), "?", COLORS["white"], COLORS["teal"], stroke=2
        )
        self.screen.blit(q_txt, q_txt.get_rect(center=draw_guide.center))
        self.click_areas["menu_guide"] = guide_rect

        # Dek laptop bagian bawah (keyboard + trackpad)
        deck_top_y = bezel_rect.bottom
        deck_h = self.height - deck_top_y
        if deck_h > 25:
            deck_poly = [
                (bezel_rect.x - 10, deck_top_y),
                (bezel_rect.right + 10, deck_top_y),
                (bezel_rect.right + 56, self.height),
                (bezel_rect.x - 56, self.height),
            ]
            pygame.draw.polygon(self.screen, COLORS["laptop_deck"], deck_poly)
            well_rect = pygame.Rect(
                bezel_rect.x + 28, deck_top_y + 12, bezel_rect.width - 56, min(110, deck_h - 32)
            )
            if well_rect.height > 20:
                pygame.draw.rect(self.screen, (190, 198, 208), well_rect, border_radius=8)
                rows = 4
                cols = 14
                kw = (well_rect.width - (cols + 1) * 5) // cols
                kh = (well_rect.height - (rows + 1) * 4) // rows
                if kh > 4 and kw > 6:
                    for r in range(rows):
                        for c in range(cols):
                            kr = pygame.Rect(
                                well_rect.x + 5 + c * (kw + 5),
                                well_rect.y + 4 + r * (kh + 4),
                                kw,
                                kh,
                            )
                            pygame.draw.rect(self.screen, COLORS["laptop_key"], kr, border_radius=3)

    def _render_playing(self, mouse_pos: tuple):
        st = self.engine.status
        ev = self.engine.event_aktif
        lines = ev.baris
        cur_line = lines[min(self.line_index, len(lines) - 1)]

        # 1. Tentukan scene aktif
        active_scene = ev.latar
        limit = self.line_index + 1 if self.phase == "dialogue" else len(lines)
        for l in lines[:limit]:
            if l.scene_override:
                active_scene = l.scene_override

        bg = self.assets.get_background(active_scene, self.width, self.height)
        self.screen.blit(bg, (0, 0))

        # 2. Top HUD: Kalender + 4 Bar Statistik + 4 Tombol Bulat Vertikal
        self.calendar.draw(self.screen, 18, 12, st.hari)

        bar_start_x = 108
        bar_right_limit = self.width - 80
        gap = 12
        bar_w = (bar_right_limit - bar_start_x - gap * 3) // 4
        stat_data = [
            (st.uang, UANG_BAR_MAX, format_rp(st.uang)),
            (st.kes, 100, str(st.kes)),
            (st.keb, 100, str(st.keb)),
            (st.aka, 100, str(st.aka)),
        ]
        for idx, card in enumerate(self.stat_cards):
            bx = bar_start_x + idx * (bar_w + gap)
            val, mx, txt = stat_data[idx]
            card.draw(self.screen, pygame.Rect(bx, 18, bar_w, 54), val, mx, txt)

        btn_x = self.width - 62
        for idx, key in enumerate(("history", "guide", "audio", "home")):
            btn = self.hud_buttons[key]
            btn.set_pos(btn_x, 14 + idx * 54)
            btn.handle_hover(mouse_pos)
            btn.draw(self.screen, muted=self.sound.muted)

        # Tag lokasi & kategori di bawah kalender
        loc_text = f"{BACKGROUND_LABELS.get(active_scene, active_scene)}  ·  {ev.judul}"
        loc_surf = self.fonts.get(13, bold=True).render(loc_text, True, COLORS["bg_cream"])
        loc_pill = pygame.Rect(18, 98, loc_surf.get_width() + 24, 26)
        pill_surf = pygame.Surface((loc_pill.width, loc_pill.height), pygame.SRCALPHA)
        pygame.draw.rect(pill_surf, (15, 22, 20, 155), pill_surf.get_rect(), border_radius=13)
        self.screen.blit(pill_surf, loc_pill.topleft)
        self.screen.blit(loc_surf, (loc_pill.x + 12, loc_pill.y + 4))

        # 3. Area Panggung Karakter (Panda + Partner Palem/Pacul)
        box_h = 248 if self.phase != "choices" else min(340, 130 + len(self.engine.opsi_aktif) * 58)
        box_y = self.height - box_h - 22
        sprite_h = max(165, min(255, box_y - 115))

        active_partner = (
            cur_line.partner or ev.default_partner
            if self.phase == "dialogue"
            else ev.default_partner
        )
        if self.phase == "result":
            mood = "tepar" if st.tumbang else self.last_resolution["opsi"].panda_mood_hasil
        else:
            mood = cur_line.panda_mood or st.ekspresi_default()

        panda_speaking = self.phase == "result" or (
            self.phase == "dialogue" and cur_line.speaker == "Panda"
        )
        partner_speaking = (
            self.phase == "dialogue"
            and cur_line.speaker is not None
            and ("Palem" in cur_line.speaker or "Pacul" in cur_line.speaker)
        )

        panda_surf = self.assets.get_character(mood, sprite_h)
        partner_surf = (
            self.assets.get_character(active_partner, int(sprite_h * 0.96))
            if active_partner in ("palem", "pacul")
            else None
        )

        stage_bottom = box_y - 4
        if panda_surf and partner_surf:
            gap_char = 70
            total_w = panda_surf.get_width() + gap_char + partner_surf.get_width()
            px = self.width // 2 - total_w // 2
            py = stage_bottom - panda_surf.get_height() - (8 if panda_speaking else 0)
            self.screen.blit(panda_surf, (px, py))

            rx = px + panda_surf.get_width() + gap_char
            ry = stage_bottom - partner_surf.get_height() - (8 if partner_speaking else 0)
            self.screen.blit(partner_surf, (rx, ry))
        elif panda_surf:
            px = self.width // 2 - panda_surf.get_width() // 2
            py = stage_bottom - panda_surf.get_height() - (8 if panda_speaking else 0)
            self.screen.blit(panda_surf, (px, py))

        # 4. Kotak Visual Novel Bawah (Dialogue / Choices / Result)
        box_w = min(980, self.width - 72)
        box_x = (self.width - box_w) // 2
        box_rect = pygame.Rect(box_x, box_y, box_w, box_h)

        if self.phase == "dialogue":
            self._render_dialogue_box(box_rect, cur_line, len(lines))
        elif self.phase == "choices":
            self._render_choices_box(box_rect, lines[-1], mouse_pos)
        else:
            self._render_result_box(box_rect, mouse_pos)

    def _render_dialogue_box(self, box_rect: pygame.Rect, cur_line, total_lines: int):
        draw_notebook_panel(self.screen, box_rect)
        self.click_areas["dialogue_box"] = box_rect

        content_x = box_rect.x + 68
        content_w = box_rect.width - 96
        y = box_rect.y + 18

        if self.engine.ambien_aktif and self.line_index == 0:
            amb_font = self.fonts.get(13, italic=True)
            for aline in wrap_text(self.engine.ambien_aktif, amb_font, content_w):
                asurf = amb_font.render(aline, True, COLORS["muted_ink"])
                self.screen.blit(asurf, (content_x, y))
                y += 18
            y += 6

        sp = cur_line.speaker
        if sp == "Panda":
            sp_col = COLORS["teal"]
        elif sp and "Palem" in sp:
            sp_col = (106, 112, 46)
        elif sp and "Pacul" in sp:
            sp_col = COLORS["blue"]
        elif sp:
            sp_col = COLORS["warn_red"]
        else:
            sp_col = COLORS["muted_ink"]

        sp_lbl = self.fonts.get(17, bold=True).render(sp or "Narasi", True, sp_col)
        cnt_lbl = self.fonts.get(14, bold=True).render(
            f"{self.line_index + 1} / {total_lines}", True, COLORS["muted_ink"]
        )
        self.screen.blit(sp_lbl, (content_x, y))
        self.screen.blit(cnt_lbl, (box_rect.right - cnt_lbl.get_width() - 28, y + 2))
        y += 30

        body_txt = f"“{cur_line.text}”" if sp else cur_line.text
        body_font = self.fonts.get(21, bold=False)
        for bline in wrap_text(body_txt, body_font, content_w):
            bsurf = body_font.render(bline, True, COLORS["ink"])
            self.screen.blit(bsurf, (content_x, y))
            y += 30

        hint = self.fonts.get(14, bold=True).render(
            "Klik kotak dialog atau tekan Spasi / Enter untuk lanjut  >",
            True,
            COLORS["teal"],
        )
        self.screen.blit(
            hint, (box_rect.right - hint.get_width() - 26, box_rect.bottom - 30)
        )

    def _render_choices_box(self, box_rect: pygame.Rect, last_line, mouse_pos: tuple):
        draw_shadow_rect(self.screen, box_rect, radius=18, offset_y=6, alpha=75)
        pygame.draw.rect(self.screen, COLORS["bg_cream"], box_rect, border_radius=18)
        pygame.draw.rect(self.screen, COLORS["teal"], box_rect, width=3, border_radius=18)

        st = self.engine.status
        pad_x = box_rect.x + 26
        inner_w = box_rect.width - 52
        y = box_rect.y + 16

        hdr = self.fonts.get(13, bold=True).render(
            f"KEPUTUSAN HARI {st.hari}", True, COLORS["teal"]
        )
        saldo_lbl = self.fonts.get(13, bold=True).render(
            f"Saldo tersedia: {format_rp(st.uang)}", True, COLORS["ink"]
        )
        self.screen.blit(hdr, (pad_x, y))
        self.screen.blit(saldo_lbl, (box_rect.right - saldo_lbl.get_width() - 26, y))
        y += 20

        prompt_txt = (
            f"{last_line.speaker}: “{last_line.text}”"
            if last_line.speaker
            else last_line.text
        )
        pfont = self.fonts.get(17, bold=True)
        plines = wrap_text(prompt_txt, pfont, inner_w)[:2]
        for pl in plines:
            ps = pfont.render(pl, True, COLORS["ink"])
            self.screen.blit(ps, (pad_x, y))
            y += 23
        pygame.draw.line(self.screen, (215, 224, 220), (pad_x, y + 4), (box_rect.right - 26, y + 4), 1)
        y += 12

        opsi_list = self.engine.opsi_aktif
        avail_h = box_rect.bottom - y - 14
        card_gap = 8
        card_h = max(46, min(58, (avail_h - card_gap * max(0, len(opsi_list) - 1)) // max(1, len(opsi_list))))

        for idx, ch in enumerate(opsi_list):
            crect = pygame.Rect(pad_x, y + idx * (card_h + card_gap), inner_w, card_h)
            affordable = ch.uang <= st.uang
            hov = affordable and crect.collidepoint(mouse_pos)

            bg_col = (
                COLORS["disabled_bg"]
                if not affordable
                else (252, 241, 198) if hov else COLORS["white"]
            )
            bd_col = (
                (198, 175, 165)
                if not affordable
                else COLORS["teal"] if hov else (165, 200, 194)
            )
            pygame.draw.rect(self.screen, bg_col, crect, border_radius=12)
            pygame.draw.rect(self.screen, bd_col, crect, width=2, border_radius=12)

            # Lencana huruf A, B, C...
            badge_rect = pygame.Rect(crect.x + 10, crect.centery - 15, 30, 30)
            badge_bg = (
                (214, 207, 194)
                if not affordable
                else COLORS["teal"] if hov else COLORS["yellow"]
            )
            badge_fg = COLORS["white"] if hov else COLORS["ink"]
            pygame.draw.rect(self.screen, badge_bg, badge_rect, border_radius=8)
            bl = self.fonts.get(15, bold=True).render(chr(65 + idx), True, badge_fg)
            self.screen.blit(bl, bl.get_rect(center=badge_rect.center))

            # Delta chips di sisi kanan (hitung posisi dulu agar label tidak bertabrakan)
            chips = ch.delta_chips()
            cx_right = crect.right - 14
            rendered_chips = []
            for label, kind in reversed(chips):
                col = (
                    COLORS["muted_ink"]
                    if kind == "neutral"
                    else COLORS["positive"] if kind == "positive" else COLORS["negative"]
                )
                csurf = self.fonts.get(12, bold=True).render(label, True, col)
                cx_right -= csurf.get_width()
                rendered_chips.append((csurf, cx_right))
                cx_right -= 12

            for csurf, chip_x in rendered_chips:
                self.screen.blit(csurf, (chip_x, crect.centery - csurf.get_height() // 2))

            # Teks label & sublabel di kiri dibatasi lebar sebelum area chips
            title_x = badge_rect.right + 12
            max_title_w = max(200, cx_right - title_x - 6)
            title_txt = ch.label + (f" · {ch.sublabel}" if ch.sublabel else "")
            tcol = COLORS["muted_ink"] if not affordable else COLORS["ink"]
            tfont = self.fonts.get(15, bold=True)
            tlines = wrap_text(title_txt, tfont, max_title_w)
            if len(tlines) == 1 and affordable:
                tsurf = tfont.render(tlines[0], True, tcol)
                self.screen.blit(tsurf, (title_x, crect.centery - tsurf.get_height() // 2))
            else:
                ty = crect.y + 6
                for tl in tlines[:2]:
                    tsurf = tfont.render(tl, True, tcol)
                    self.screen.blit(tsurf, (title_x, ty))
                    ty += 19
                if not affordable:
                    warn = self.fonts.get(11, bold=True).render(
                        f"Saldo tidak cukup ({format_rp(ch.uang)} dibutuhkan)",
                        True,
                        COLORS["warn_red"],
                    )
                    self.screen.blit(warn, (title_x, crect.bottom - 16))

            if affordable:
                self.choice_areas.append((idx, crect))

    def _render_result_box(self, box_rect: pygame.Rect, mouse_pos: tuple):
        draw_notebook_panel(self.screen, box_rect)
        res = self.last_resolution
        ch = res["opsi"]
        delta = res["delta"]
        st = self.engine.status

        content_x = box_rect.x + 68
        content_w = box_rect.width - 96
        y = box_rect.y + 14

        hdr = self.fonts.get(13, bold=True).render("HASIL KEPUTUSAN", True, COLORS["warn_red"])
        self.screen.blit(hdr, (content_x, y))
        y += 20

        hfont = self.fonts.get(17, bold=True)
        for line in wrap_text(ch.hasil, hfont, content_w)[:2]:
            hs = hfont.render(line, True, COLORS["ink"])
            self.screen.blit(hs, (content_x, y))
            y += 22
        y += 4

        # Kotak dialog respons Panda
        resp_txt = f"Panda: “{ch.panda_respons}”"
        rfont = self.fonts.get(15, bold=False)
        rlines = wrap_text(resp_txt, rfont, content_w - 24)[:2]
        resp_h = max(34, len(rlines) * 20 + 12)
        resp_rect = pygame.Rect(content_x, y, content_w, resp_h)
        pygame.draw.rect(self.screen, COLORS["lavender_soft"], resp_rect, border_radius=10)
        ry = resp_rect.y + 7
        for rl in rlines:
            rs = rfont.render(rl, True, COLORS["ink"])
            self.screen.blit(rs, (resp_rect.x + 12, ry))
            ry += 20
        y += resp_h + 8

        # Ringkasan perubahan angka
        dx = content_x
        delta_items = []
        if delta["uang"] != 0:
            sign = "+" if delta["uang"] > 0 else "-"
            delta_items.append((f"Uang {sign}{format_rp(abs(delta['uang']))}", delta["uang"] > 0))
        for label, key in (("Kesehatan", "kes"), ("Kebahagiaan", "keb"), ("Akademik", "aka")):
            if delta[key] != 0:
                sign = "+" if delta[key] > 0 else ""
                delta_items.append((f"{label} {sign}{delta[key]}", delta[key] > 0))
        for dtxt, pos in delta_items:
            col = COLORS["positive"] if pos else COLORS["negative"]
            ds = self.fonts.get(14, bold=True).render(dtxt, True, col)
            self.screen.blit(ds, (dx, y))
            dx += ds.get_width() + 18
        y += 22

        for note in res["catatan"][:1]:
            ns = self.fonts.get(13).render(f"· {note}", True, COLORS["muted_ink"])
            self.screen.blit(ns, (content_x, y))
            y += 18

        if st.tumbang:
            t_warn = self.fonts.get(14, bold=True).render(
                "Kesehatan Panda mencapai 0! Panda tumbang dan tidak bisa melanjutkan hari.",
                True,
                COLORS["warn_red"],
            )
            self.screen.blit(t_warn, (content_x, y))

        btn_label = (
            "Lihat Rapor Akhir  >"
            if st.selesai
            else f"Lanjut ke Hari {st.hari + 1}  >"
        )
        btn_w = 238
        btn_rect = pygame.Rect(
            box_rect.right - btn_w - 24, box_rect.bottom - 52, btn_w, 40
        )
        btn = PillButton(btn_rect, btn_label, self.fonts, font_size=15)
        btn.handle_hover(mouse_pos)
        btn.draw(self.screen)
        self.click_areas["next_day_btn"] = btn_rect

    # =====================================================================
    # MODAL CARA MAIN & RIWAYAT DIALOG
    # =====================================================================
    def _render_guide_modal(self, mouse_pos: tuple):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 155))
        self.screen.blit(dim, (0, 0))

        card_w = min(760, self.width - 80)
        card_h = min(560, self.height - 60)
        card = pygame.Rect((self.width - card_w) // 2, (self.height - card_h) // 2, card_w, card_h)
        self.click_areas["guide_card"] = card

        draw_shadow_rect(self.screen, card, radius=20, offset_y=8, alpha=95)
        pygame.draw.rect(self.screen, COLORS["bg_cream"], card, border_radius=20)
        pygame.draw.rect(self.screen, COLORS["teal"], card, width=3, border_radius=20)

        x = card.x + 28
        y = card.y + 22
        title = self.fonts.get(24, bold=True).render("Cara Main Survive, Pacil!", True, COLORS["teal"])
        sub = self.fonts.get(14).render(
            "Bertahan 30 hari di Fasilkom UI dengan uang saku awal Rp1.500.000.",
            True,
            COLORS["muted_ink"],
        )
        self.screen.blit(title, (x, y))
        self.screen.blit(sub, (x, y + 32))

        close_rect = pygame.Rect(card.right - 58, card.y + 20, 36, 36)
        pygame.draw.rect(self.screen, COLORS["white"], close_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS["card_border"], close_rect, width=1, border_radius=10)
        x_txt = self.fonts.get(18, bold=True).render("X", True, COLORS["ink"])
        self.screen.blit(x_txt, x_txt.get_rect(center=close_rect.center))
        self.click_areas["guide_x"] = close_rect

        # 4 kartu penjelasan indikator (2x2)
        cards_info = [
            (
                "Uang (Rp1.500.000)",
                COLORS["teal"],
                "Berkurang untuk makan, token listrik, kuota, galon, dan kebutuhan kos. Opsi di atas saldo dinonaktifkan.",
            ),
            (
                "Kesehatan (0–100)",
                COLORS["warn_red"],
                "Mulai di angka 50. Turun saat lelah atau sakit; jika menyentuh 0, Panda tumbang seketika.",
            ),
            (
                "Kebahagiaan (0–100)",
                (154, 123, 6),
                "Mulai di angka 50. Naik saat nongkrong bersama Palem & Pacul atau self-reward hemat.",
            ),
            (
                "Akademik (0–100)",
                COLORS["blue"],
                "Mulai di angka 50. Naik bila belajar & mengerjakan tugas SCELE. Menentukan IP simulasi akhir.",
            ),
        ]
        gy = y + 66
        cw = (card_w - 72) // 2
        ch = 112
        for idx, (ctitle, ccol, cdesc) in enumerate(cards_info):
            col_i = idx % 2
            row_i = idx // 2
            box = pygame.Rect(x + col_i * (cw + 16), gy + row_i * (ch + 12), cw, ch)
            pygame.draw.rect(self.screen, COLORS["white"], box, border_radius=14)
            pygame.draw.rect(self.screen, (215, 222, 218), box, width=1, border_radius=14)
            ct = self.fonts.get(15, bold=True).render(ctitle, True, ccol)
            self.screen.blit(ct, (box.x + 14, box.y + 12))
            dfont = self.fonts.get(13)
            dy = box.y + 38
            for dl in wrap_text(cdesc, dfont, cw - 28)[:3]:
                ds = dfont.render(dl, True, COLORS["ink"])
                self.screen.blit(ds, (box.x + 14, dy))
                dy += 20

        # Box aturan harian
        rules_y = gy + ch * 2 + 28
        rules_box = pygame.Rect(x, rules_y, card_w - 56, 126)
        pygame.draw.rect(self.screen, COLORS["lavender_soft"], rules_box, border_radius=14)
        rh = self.fonts.get(14, bold=True).render("Aturan Penting Harian:", True, COLORS["ink"])
        self.screen.blit(rh, (rules_box.x + 16, rules_box.y + 12))
        bullets = [
            "• Klik kotak dialog (atau Spasi/Enter) untuk membaca percakapan hingga muncul pilihan.",
            "• Setiap pilihan menampilkan estimasi perubahan angka ke 4 indikator sebelum diklik.",
            "• Pada hari non-makan, biaya makan dasar Rp20.000 otomatis dipotong di akhir hari.",
            "• Keputusan belajarmu di Hari 4 memengaruhi hasil Kuis Kalkulus pada Hari 5.",
        ]
        by = rules_box.y + 36
        for b in bullets:
            bs = self.fonts.get(13).render(b, True, COLORS["ink"])
            self.screen.blit(bs, (rules_box.x + 16, by))
            by += 21

        ok_rect = pygame.Rect(card.right - 224, card.bottom - 56, 196, 40)
        ok_btn = PillButton(ok_rect, "Mengerti, Siap Main!", self.fonts, font_size=15)
        ok_btn.handle_hover(mouse_pos)
        ok_btn.draw(self.screen)
        self.click_areas["guide_ok"] = ok_rect

    def _render_log_modal(self):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 155))
        self.screen.blit(dim, (0, 0))

        card_w = min(620, self.width - 80)
        card_h = min(480, self.height - 90)
        card = pygame.Rect((self.width - card_w) // 2, (self.height - card_h) // 2, card_w, card_h)
        self.click_areas["log_card"] = card

        draw_shadow_rect(self.screen, card, radius=18, offset_y=8, alpha=95)
        pygame.draw.rect(self.screen, COLORS["bg_cream"], card, border_radius=18)
        pygame.draw.rect(self.screen, COLORS["teal"], card, width=3, border_radius=18)

        st = self.engine.status
        ev = self.engine.event_aktif
        title = self.fonts.get(19, bold=True).render(
            f"Riwayat Dialog — Hari {st.hari}", True, COLORS["teal"]
        )
        self.screen.blit(title, (card.x + 24, card.y + 18))

        close_rect = pygame.Rect(card.right - 52, card.y + 14, 34, 34)
        pygame.draw.rect(self.screen, COLORS["white"], close_rect, border_radius=10)
        x_txt = self.fonts.get(16, bold=True).render("X", True, COLORS["ink"])
        self.screen.blit(x_txt, x_txt.get_rect(center=close_rect.center))
        self.click_areas["log_close"] = close_rect

        pygame.draw.line(
            self.screen, (215, 224, 220), (card.x + 20, card.y + 56), (card.right - 20, card.y + 56), 1
        )

        # Clip area scrollable
        view_rect = pygame.Rect(card.x + 20, card.y + 66, card.width - 40, card.height - 84)
        items = []
        if self.engine.ambien_aktif:
            items.append(("Suasana", self.engine.ambien_aktif))
        shown = len(ev.baris) if self.phase != "dialogue" else self.line_index + 1
        for line in ev.baris[:shown]:
            items.append((line.speaker or "Narasi", line.text))
        if self.last_resolution:
            items.append(
                (
                    f"Pilihan: {self.last_resolution['opsi'].label}",
                    self.last_resolution["opsi"].hasil,
                )
            )

        tfont = self.fonts.get(14)
        layout_items = []
        total_content_h = 0
        for sp, txt in items:
            wlines = wrap_text(txt, tfont, view_rect.width - 28)
            bh = 34 + len(wlines) * 20
            layout_items.append((sp, wlines, bh))
            total_content_h += bh + 10

        content_surf = pygame.Surface((view_rect.width, max(view_rect.height, total_content_h)), pygame.SRCALPHA)
        cy = 0
        for sp, wlines, bh in layout_items:
            brect = pygame.Rect(0, cy, view_rect.width, bh)
            pygame.draw.rect(content_surf, COLORS["white"], brect, border_radius=12)
            sp_s = self.fonts.get(12, bold=True).render(sp, True, COLORS["teal"])
            content_surf.blit(sp_s, (14, cy + 8))
            ly = cy + 26
            for wl in wlines:
                ws = tfont.render(wl, True, COLORS["ink"])
                content_surf.blit(ws, (14, ly))
                ly += 20
            cy += bh + 10

        max_scroll = max(0, cy - view_rect.height)
        self.log_scroll = min(self.log_scroll, max_scroll)
        self.screen.blit(
            content_surf,
            view_rect.topleft,
            area=pygame.Rect(0, self.log_scroll, view_rect.width, view_rect.height),
        )

    # =====================================================================
    # LAYAR RAPOR AKHIR
    # =====================================================================
    def _render_report(self, mouse_pos: tuple):
        self.screen.fill(COLORS["bg_report"])
        rapor = self.engine.buat_rapor()
        theme = ENDING_INFO[rapor.kode]
        show_friends = rapor.kode != "tumbang"

        card_w = min(1040, self.width - 72)
        card_h = min(650, self.height - 44)
        card = pygame.Rect((self.width - card_w) // 2, (self.height - card_h) // 2, card_w, card_h)
        draw_shadow_rect(self.screen, card, radius=24, offset_y=8, alpha=80)
        pygame.draw.rect(self.screen, COLORS["bg_cream"], card, border_radius=24)
        pygame.draw.rect(self.screen, COLORS["teal"], card, width=3, border_radius=24)

        # Header Ending
        badge_s = self.fonts.get(13, bold=True).render(
            f"RAPOR AKHIR  ·  {rapor.badge.upper()}", True, COLORS["muted_ink"]
        )
        end_s = self.fonts.get(38, bold=True).render(rapor.ending, True, theme["accent"])
        dlg_s = self.fonts.get(17, italic=True).render(f"“{rapor.dialog}”", True, COLORS["ink"])
        self.screen.blit(badge_s, badge_s.get_rect(centerx=card.centerx, top=card.y + 18))
        self.screen.blit(end_s, end_s.get_rect(centerx=card.centerx, top=card.y + 38))
        self.screen.blit(dlg_s, dlg_s.get_rect(centerx=card.centerx, top=card.y + 86))

        pygame.draw.line(
            self.screen, (215, 224, 220), (card.x + 28, card.y + 118), (card.right - 28, card.y + 118), 1
        )

        # Kolom kiri: ilustrasi reaksi Panda (+ Palem & Pacul jika tidak tumbang)
        left_box = pygame.Rect(card.x + 28, card.y + 132, 260, 276)
        pygame.draw.rect(self.screen, theme["tint"], left_box, border_radius=18)
        panda_sprite = self.assets.get_character(theme["mood"], 185)
        if panda_sprite:
            if show_friends:
                px = left_box.x + 22
            else:
                px = left_box.centerx - panda_sprite.get_width() // 2
            self.screen.blit(panda_sprite, (px, left_box.y + 36))
        if show_friends:
            palem_s = self.assets.get_character("palem", 88)
            pacul_s = self.assets.get_character("pacul", 88)
            if palem_s:
                self.screen.blit(palem_s, (left_box.right - palem_s.get_width() - 20, left_box.y + 34))
            if pacul_s:
                self.screen.blit(pacul_s, (left_box.right - pacul_s.get_width() - 20, left_box.y + 132))

        days_s = self.fonts.get(14, bold=True).render(
            f"Hari dijalani: {rapor.hari}/{TOTAL_HARI} hari", True, COLORS["ink"]
        )
        self.screen.blit(days_s, days_s.get_rect(centerx=left_box.centerx, bottom=left_box.bottom - 14))

        # Kolom kanan: 3 KPI + 3 progress bar + tips
        rx = left_box.right + 20
        rw = card.right - 28 - rx
        kw = (rw - 24) // 3
        kpis = [
            ("SALDO AKHIR", format_rp(rapor.saldo), COLORS["teal"], None),
            ("TOTAL PENGELUARAN", format_rp(rapor.pengeluaran), COLORS["warn_red"], None),
            ("IP SIMULASI", f"{rapor.ip:.2f} / 4.00", COLORS["blue"], "Bukan IP resmi"),
        ]
        for idx, (ktitle, kval, kcol, ksub) in enumerate(kpis):
            kbox = pygame.Rect(rx + idx * (kw + 12), left_box.y, kw, 84)
            pygame.draw.rect(self.screen, COLORS["white"], kbox, border_radius=14)
            pygame.draw.rect(self.screen, (215, 224, 220), kbox, width=1, border_radius=14)
            self.screen.blit(self.fonts.get(11, bold=True).render(ktitle, True, kcol), (kbox.x + 12, kbox.y + 10))
            self.screen.blit(self.fonts.get(20, bold=True).render(kval, True, COLORS["ink"]), (kbox.x + 12, kbox.y + 32))
            if ksub:
                self.screen.blit(self.fonts.get(11).render(ksub, True, COLORS["muted_ink"]), (kbox.x + 12, kbox.y + 60))

        # 3 bar statistik akhir
        bars_box = pygame.Rect(rx, left_box.y + 96, rw, 84)
        pygame.draw.rect(self.screen, COLORS["white"], bars_box, border_radius=14)
        pygame.draw.rect(self.screen, (215, 224, 220), bars_box, width=1, border_radius=14)
        bw = (rw - 48) // 3
        for idx, (bname, bval, bcol) in enumerate(
            (
                ("Kesehatan", rapor.kes, COLORS["warn_red"]),
                ("Kebahagiaan", rapor.keb, (184, 140, 12)),
                ("Akademik", rapor.aka, COLORS["blue"]),
            )
        ):
            bx = bars_box.x + 16 + idx * (bw + 8)
            self.screen.blit(
                self.fonts.get(13, bold=True).render(f"{bname}: {bval}/100", True, bcol),
                (bx, bars_box.y + 16),
            )
            track = pygame.Rect(bx, bars_box.y + 44, bw, 14)
            pygame.draw.rect(self.screen, COLORS["disabled_bg"], track, border_radius=7)
            if bval > 0:
                fw = max(8, int(round(bw * (bval / 100.0))))
                pygame.draw.rect(self.screen, bcol, (track.x, track.y, fw, 14), border_radius=7)

        # Box tips literasi keuangan
        tips_box = pygame.Rect(rx, bars_box.bottom + 12, rw, 84)
        pygame.draw.rect(self.screen, (226, 241, 236), tips_box, border_radius=14)
        pygame.draw.rect(self.screen, COLORS["teal"], tips_box, width=1, border_radius=14)
        self.screen.blit(
            self.fonts.get(13, bold=True).render("Tips Literasi Keuangan:", True, COLORS["teal"]),
            (tips_box.x + 16, tips_box.y + 10),
        )
        ty = tips_box.y + 32
        for tl in wrap_text(rapor.tips, self.fonts.get(14), rw - 32)[:2]:
            self.screen.blit(self.fonts.get(14).render(tl, True, COLORS["ink"]), (tips_box.x + 16, ty))
            ty += 20

        # Daftar catatan pengeluaran (scrollable)
        log_box = pygame.Rect(card.x + 28, left_box.bottom + 14, card_w - 56, card.bottom - left_box.bottom - 86)
        pygame.draw.rect(self.screen, COLORS["white"], log_box, border_radius=16)
        pygame.draw.rect(self.screen, (215, 224, 220), log_box, width=1, border_radius=16)
        lh = self.fonts.get(14, bold=True).render(
            f"Catatan Pengeluaran Bulan Ini ({len(rapor.riwayat_pengeluaran)} transaksi · scroll mouse untuk lihat)",
            True,
            COLORS["teal"],
        )
        self.screen.blit(lh, (log_box.x + 16, log_box.y + 10))

        view = pygame.Rect(log_box.x + 16, log_box.y + 36, log_box.width - 32, log_box.height - 44)
        row_h = 26
        total_h = max(view.height, len(rapor.riwayat_pengeluaran) * row_h)
        list_surf = pygame.Surface((view.width, total_h), pygame.SRCALPHA)
        for idx, entry in enumerate(rapor.riwayat_pengeluaran):
            ry = idx * row_h
            if idx % 2 == 1:
                pygame.draw.rect(list_surf, (249, 246, 239), (0, ry, view.width, row_h), border_radius=6)
            d_s = self.fonts.get(12, bold=True).render(f"Hari {entry.hari}", True, COLORS["muted_ink"])
            k_s = self.fonts.get(13).render(entry.keterangan, True, COLORS["ink"])
            n_s = self.fonts.get(13, bold=True).render(f"-{format_rp(entry.jumlah)}", True, COLORS["warn_red"])
            list_surf.blit(d_s, (8, ry + 5))
            list_surf.blit(k_s, (72, ry + 4))
            list_surf.blit(n_s, (view.width - n_s.get_width() - 8, ry + 4))

        max_scroll = max(0, len(rapor.riwayat_pengeluaran) * row_h - view.height)
        self.report_scroll = min(self.report_scroll, max_scroll)
        self.screen.blit(
            list_surf,
            view.topleft,
            area=pygame.Rect(0, self.report_scroll, view.width, view.height),
        )

        # Tombol Main Lagi & Kembali ke Menu
        replay_rect = pygame.Rect(card.centerx - 200, card.bottom - 56, 180, 42)
        menu_rect = pygame.Rect(card.centerx + 16, card.bottom - 56, 190, 42)
        b1 = PillButton(replay_rect, "Main Lagi", self.fonts, font_size=16)
        b2 = PillButton(
            menu_rect,
            "Kembali ke Menu",
            self.fonts,
            bg_color=COLORS["white"],
            fg_color=COLORS["ink"],
            border_color=COLORS["teal"],
            font_size=16,
        )
        b1.handle_hover(mouse_pos)
        b2.handle_hover(mouse_pos)
        b1.draw(self.screen)
        b2.draw(self.screen)
        self.click_areas["report_replay"] = replay_rect
        self.click_areas["report_menu"] = menu_rect
