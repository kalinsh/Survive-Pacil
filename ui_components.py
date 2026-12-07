# -*- coding: utf-8 -*-
"""Komponen UI Pygame OOP & pemuat aset untuk Survive, Pacil!."""

import math
import os
import pygame
from config import (
    BACKGROUND_FILES,
    CHARACTER_FILES,
    COLORS,
    FONT_FILES,
    UANG_BAR_MAX,
    format_rp,
)


class FontCache:
    """Memuat font Fredoka bawaan (Regular/Medium/SemiBold/Bold) dengan fallback sistem."""

    PREFERRED_FAMILIES = [
        "fredoka",
        "nunito",
        "quicksand",
        "arialroundedmtbold",
        "segoeui",
        "arial",
        "notosans",
        "dejavusans",
    ]

    def __init__(self):
        self._cache = {}
        self._bundled = {
            weight: path
            for weight, path in FONT_FILES.items()
            if os.path.exists(path)
        }
        self._fallback_path = None if self._bundled else self._find_best_font_path()

    def _find_best_font_path(self):
        for fam in self.PREFERRED_FAMILIES:
            matched = pygame.font.match_font(fam)
            if matched and os.path.exists(matched):
                return matched
        return None

    def get(
        self,
        size: int,
        bold: bool = False,
        italic: bool = False,
        weight: str | None = None,
    ) -> pygame.font.Font:
        """Mengembalikan objek pygame.font.Font dari cache (default memakai Fredoka)."""
        target_weight = weight or ("bold" if bold else "medium")
        key = (size, target_weight, italic)
        if key not in self._cache:
            ttf_path = self._bundled.get(target_weight) or self._bundled.get("regular")
            if ttf_path:
                font = pygame.font.Font(ttf_path, size)
                if italic:
                    font.set_italic(True)
            elif self._fallback_path:
                font = pygame.font.Font(self._fallback_path, size)
                font.set_bold(bold)
                font.set_italic(italic)
            else:
                font = pygame.font.SysFont("arial,sans-serif", size, bold=bold, italic=italic)
            self._cache[key] = font
        return self._cache[key]


class AssetLoader:
    """Memuat dan menyimpan cache gambar background dan sprite karakter PNG transparan."""

    def __init__(self):
        self._raw_chars = {}
        self._scaled_chars = {}
        self._raw_bgs = {}
        self._scaled_bgs = {}

    def get_character(self, key: str, target_height: int) -> pygame.Surface | None:
        """Mengembalikan sprite karakter dengan tinggi tertentu dan rasio aspek terjaga."""
        cache_key = (key, target_height)
        if cache_key in self._scaled_chars:
            return self._scaled_chars[cache_key]

        if key not in self._raw_chars:
            path = CHARACTER_FILES.get(key)
            if not path or not os.path.exists(path):
                return None
            surf = pygame.image.load(path).convert_alpha()
            self._raw_chars[key] = surf

        raw = self._raw_chars[key]
        w, h = raw.get_size()
        if h <= 0 or target_height <= 0:
            return raw
        new_w = max(1, int(round(w * (target_height / float(h)))))
        scaled = pygame.transform.smoothscale(raw, (new_w, target_height))
        self._scaled_chars[cache_key] = scaled
        return scaled

    def get_background(self, scene_key: str, width: int, height: int) -> pygame.Surface:
        """Mengembalikan gambar background yang di-scale penuh (cover) sesuai ukuran layar."""
        cache_key = (scene_key, width, height)
        if cache_key in self._scaled_bgs:
            return self._scaled_bgs[cache_key]

        if scene_key not in self._raw_bgs:
            path = BACKGROUND_FILES.get(scene_key)
            if path and os.path.exists(path):
                self._raw_bgs[scene_key] = pygame.image.load(path).convert()
            else:
                fallback = pygame.Surface((width, height))
                fallback.fill(COLORS["bg_dark"])
                self._raw_bgs[scene_key] = fallback

        raw = self._raw_bgs[scene_key]
        rw, rh = raw.get_size()
        scale = max(width / float(rw), height / float(rh))
        sw = max(width, int(math.ceil(rw * scale)))
        sh = max(height, int(math.ceil(rh * scale)))
        scaled = pygame.transform.smoothscale(raw, (sw, sh))

        out = pygame.Surface((width, height))
        offset_x = (width - sw) // 2
        offset_y = (height - sh) // 2
        out.blit(scaled, (offset_x, offset_y))

        # Overlay gradient gelap halus agar HUD dan dialog tetap kontras terbaca
        tint = pygame.Surface((width, height), pygame.SRCALPHA)
        top_h = int(height * 0.25)
        for y in range(top_h):
            alpha = int(130 * (1.0 - y / max(1, top_h)))
            pygame.draw.line(tint, (17, 23, 21, alpha), (0, y), (width, y))
        bot_start = int(height * 0.48)
        bot_span = max(1, height - bot_start)
        for y in range(bot_start, height):
            ratio = (y - bot_start) / float(bot_span)
            alpha = int(195 * ratio)
            pygame.draw.line(tint, (17, 23, 21, alpha), (0, y), (width, y))
        out.blit(tint, (0, 0))

        self._scaled_bgs[cache_key] = out
        return out


def wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list:
    """Memecah teks menjadi beberapa baris agar muat di dalam lebar maksimum."""
    if not text:
        return []
    paragraphs = text.split("\n")
    lines = []
    for para in paragraphs:
        words = para.split(" ")
        current = ""
        for word in words:
            trial = word if not current else f"{current} {word}"
            if font.size(trial)[0] <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def render_outlined_text(
    font: pygame.font.Font,
    text: str,
    fg_color: tuple,
    outline_color: tuple,
    stroke: int = 2,
) -> pygame.Surface:
    """Merender teks dengan garis tepi (stroke) solid yang rapi."""
    base = font.render(text, True, fg_color)
    out_surf = font.render(text, True, outline_color)
    w, h = base.get_size()
    canvas = pygame.Surface((w + stroke * 2, h + stroke * 2), pygame.SRCALPHA)
    for dx in range(-stroke, stroke + 1):
        for dy in range(-stroke, stroke + 1):
            if dx * dx + dy * dy <= stroke * stroke + 1:
                canvas.blit(out_surf, (stroke + dx, stroke + dy))
    canvas.blit(base, (stroke, stroke))
    return canvas


def draw_shadow_rect(
    surface: pygame.Surface,
    rect: pygame.Rect,
    radius: int = 16,
    offset_y: int = 4,
    alpha: int = 60,
):
    """Menggambar bayangan lembut di bawah kotak rounded."""
    shadow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(
        shadow,
        (12, 18, 16, alpha),
        shadow.get_rect(),
        border_radius=radius,
    )
    surface.blit(shadow, (rect.x, rect.y + offset_y))


def draw_notebook_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    border_color: tuple = None,
    border_width: int = 3,
    radius: int = 18,
    show_margin: bool = True,
):
    """Menggambar panel kertas catatan bergaris (notebook paper) khas Survive, Pacil!."""
    border_col = border_color or COLORS["teal"]
    draw_shadow_rect(surface, rect, radius=radius, offset_y=6, alpha=70)

    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, COLORS["bg_cream"], panel.get_rect(), border_radius=radius)

    # Clip garis buku ke dalam area panel
    y = 26
    while y < rect.height - 10:
        pygame.draw.line(panel, COLORS["paper_rule"], (8, y), (rect.width - 8, y), 1)
        y += 28

    if show_margin:
        margin_x = 48
        pygame.draw.line(
            panel,
            COLORS["paper_margin"],
            (margin_x, 8),
            (margin_x, rect.height - 8),
            2,
        )

    pygame.draw.rect(
        panel,
        border_col,
        panel.get_rect(),
        width=border_width,
        border_radius=radius,
    )
    surface.blit(panel, rect.topleft)


class CalendarWidget:
    """Widget kalender sudut kiri atas bertuliskan HARI ke-n."""

    def __init__(self, fonts: FontCache):
        self.fonts = fonts

    def draw(self, surface: pygame.Surface, x: int, y: int, hari: int):
        body = pygame.Rect(x, y + 6, 74, 72)
        draw_shadow_rect(surface, body, radius=14, offset_y=4, alpha=65)

        card = pygame.Surface((body.width, body.height), pygame.SRCALPHA)
        pygame.draw.rect(card, COLORS["bg_cream"], card.get_rect(), border_radius=14)
        # Header merah atas
        header_surf = pygame.Surface((body.width, 20), pygame.SRCALPHA)
        pygame.draw.rect(
            header_surf,
            COLORS["red_cal"],
            pygame.Rect(0, 0, body.width, 28),
            border_radius=14,
        )
        card.blit(header_surf, (0, 0))
        pygame.draw.rect(
            card,
            (228, 221, 205),
            card.get_rect(),
            width=1,
            border_radius=14,
        )
        surface.blit(card, body.topleft)

        # Dua penjepit cincin kalender
        for rx in (x + 17, x + body.width - 24):
            ring_outer = pygame.Rect(rx - 2, y - 1, 11, 18)
            ring_inner = pygame.Rect(rx, y + 1, 7, 14)
            pygame.draw.rect(surface, COLORS["white"], ring_outer, border_radius=5)
            pygame.draw.rect(surface, COLORS["ring_dark"], ring_inner, border_radius=4)

        lbl_hari = self.fonts.get(11, bold=True).render("HARI", True, COLORS["ink"])
        lbl_num = self.fonts.get(27, bold=True).render(str(hari), True, COLORS["ink"])
        surface.blit(lbl_hari, lbl_hari.get_rect(centerx=body.centerx, top=body.y + 24))
        surface.blit(lbl_num, lbl_num.get_rect(centerx=body.centerx, top=body.y + 36))


class StatBarCard:
    """Komponen bar statistik bergaya pill warna-warni (Uang, Kesehatan, Kebahagiaan, Akademik)."""

    def __init__(self, fonts: FontCache, kind: str, title: str, color: tuple, track_color: tuple):
        self.fonts = fonts
        self.kind = kind
        self.title = title
        self.color = color
        self.track_color = track_color

    def _draw_badge_icon(self, surface: pygame.Surface, cx: int, cy: int):
        """Menggambar ikon lencana stat di sisi kiri bar."""
        r = 22
        pygame.draw.circle(surface, self.color, (cx, cy + 2), r)
        pygame.draw.circle(surface, self.track_color, (cx, cy), r)
        pygame.draw.circle(surface, self.color, (cx, cy), r, width=3)

        if self.kind == "uang":
            # Koin bertumpuk
            pygame.draw.ellipse(surface, self.color, (cx - 10, cy - 8, 20, 7))
            pygame.draw.ellipse(surface, self.track_color, (cx - 8, cy - 6, 16, 4))
            pygame.draw.rect(surface, self.color, (cx - 10, cy - 4, 20, 11), border_radius=3)
            pygame.draw.line(surface, self.track_color, (cx - 7, cy + 1), (cx + 7, cy + 1), 2)
            txt = self.fonts.get(11, bold=True).render("Rp", True, self.track_color)
            surface.blit(txt, txt.get_rect(center=(cx, cy + 2)))
        elif self.kind == "kesehatan":
            # Ikon hati
            pygame.draw.circle(surface, self.color, (cx - 5, cy - 3), 6)
            pygame.draw.circle(surface, self.color, (cx + 5, cy - 3), 6)
            pygame.draw.polygon(
                surface,
                self.color,
                [(cx - 11, cy - 1), (cx + 11, cy - 1), (cx, cy + 11)],
            )
            # Garis detak putih
            pygame.draw.lines(
                surface,
                COLORS["white"],
                False,
                [(cx - 7, cy + 1), (cx - 3, cy + 1), (cx - 1, cy - 4), (cx + 2, cy + 4), (cx + 4, cy + 1), (cx + 7, cy + 1)],
                2,
            )
        elif self.kind == "kebahagiaan":
            # Wajah tersenyum
            pygame.draw.circle(surface, self.color, (cx, cy), 12, width=2)
            pygame.draw.circle(surface, self.color, (cx - 4, cy - 3), 2)
            pygame.draw.circle(surface, self.color, (cx + 4, cy - 3), 2)
            pygame.draw.arc(surface, self.color, (cx - 6, cy - 2, 12, 8), math.pi, 2 * math.pi, 2)
        else:
            # Buku terbuka
            pygame.draw.polygon(
                surface,
                self.color,
                [(cx - 11, cy - 7), (cx, cy - 4), (cx, cy + 9), (cx - 11, cy + 6)],
            )
            pygame.draw.polygon(
                surface,
                self.color,
                [(cx + 11, cy - 7), (cx, cy - 4), (cx, cy + 9), (cx + 11, cy + 6)],
            )
            pygame.draw.line(surface, COLORS["white"], (cx, cy - 4), (cx, cy + 9), 2)

    def draw(self, surface: pygame.Surface, rect: pygame.Rect, value: int, max_value: int, display_text: str):
        # Kotak luar pill krem
        pill_rect = pygame.Rect(rect.x + 18, rect.y + 8, rect.width - 18, 42)
        draw_shadow_rect(surface, pill_rect, radius=21, offset_y=3, alpha=55)
        pygame.draw.rect(surface, COLORS["bg_cream"], pill_rect, border_radius=21)
        pygame.draw.rect(surface, self.color, pill_rect, width=3, border_radius=21)

        # Label judul ber-stroke di pojok kanan atas pill
        title_surf = render_outlined_text(
            self.fonts.get(16, weight="bold"),
            self.title,
            COLORS["bg_cream"],
            self.color,
            stroke=3,
        )
        surface.blit(title_surf, (pill_rect.right - title_surf.get_width() - 10, pill_rect.y - 14))

        # Track bar bagian dalam
        track = pygame.Rect(pill_rect.x + 26, pill_rect.y + 10, pill_rect.width - 36, 22)
        pygame.draw.rect(surface, self.track_color, track, border_radius=11)

        ratio = max(0.0, min(1.0, value / float(max(1, max_value))))
        if value > 0:
            fill_w = max(14, int(round((track.width - 4) * ratio)))
            fill_rect = pygame.Rect(track.x + 2, track.y + 2, fill_w, track.height - 4)
            pygame.draw.rect(surface, self.color, fill_rect, border_radius=9)

        pygame.draw.rect(surface, self.color, track, width=2, border_radius=11)

        # Teks nilai dengan stroke tipis gelap agar kontras di atas track maupun fill
        dark_edge = (
            max(0, self.color[0] - 95),
            max(0, self.color[1] - 95),
            max(0, self.color[2] - 95),
        )
        val_surf = render_outlined_text(
            self.fonts.get(13, weight="bold"),
            display_text,
            COLORS["white"],
            dark_edge,
            stroke=1,
        )
        surface.blit(val_surf, val_surf.get_rect(center=track.center))

        # Lencana ikon kiri menumpuk
        self._draw_badge_icon(surface, rect.x + 22, pill_rect.centery)


class CircleIconButton:
    """Tombol utilitas bulat kuning-teal di sisi kanan atas layar."""

    def __init__(self, icon_kind: str, tooltip: str, fonts: FontCache | None = None):
        self.icon_kind = icon_kind
        self.tooltip = tooltip
        self.fonts = fonts
        self.rect = pygame.Rect(0, 0, 44, 44)
        self.hovered = False

    def set_pos(self, x: int, y: int):
        self.rect.topleft = (x, y)

    def handle_hover(self, mouse_pos: tuple):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def clicked(self, pos: tuple) -> bool:
        return self.rect.collidepoint(pos)

    def draw(self, surface: pygame.Surface, muted: bool = False):
        cy = self.rect.centery - (2 if self.hovered else 0)
        cx = self.rect.centerx
        r = self.rect.width // 2

        pygame.draw.circle(surface, (15, 22, 20), (cx, cy + 3), r)
        pygame.draw.circle(surface, COLORS["yellow"], (cx, cy), r)
        pygame.draw.circle(surface, COLORS["teal"], (cx, cy), r, width=3)

        fg = COLORS["warn_red"] if (self.icon_kind == "audio" and muted) else COLORS["teal"]

        if self.icon_kind == "history":
            pygame.draw.arc(surface, fg, (cx - 9, cy - 9, 18, 18), 0.5, 5.4, 2)
            pygame.draw.line(surface, fg, (cx, cy - 5), (cx, cy + 1), 2)
            pygame.draw.line(surface, fg, (cx, cy + 1), (cx + 5, cy + 4), 2)
        elif self.icon_kind == "guide":
            qfont = (
                self.fonts.get(23, weight="bold")
                if self.fonts
                else pygame.font.SysFont("arial,sans-serif", 21, bold=True)
            )
            q = qfont.render("?", True, fg)
            surface.blit(q, q.get_rect(center=(cx, cy + 1)))
        elif self.icon_kind == "audio":
            # Speaker
            pygame.draw.polygon(
                surface,
                fg,
                [(cx - 9, cy - 3), (cx - 4, cy - 3), (cx + 1, cy - 8), (cx + 1, cy + 8), (cx - 4, cy + 3), (cx - 9, cy + 3)],
            )
            if muted:
                pygame.draw.line(surface, fg, (cx + 4, cy - 5), (cx + 10, cy + 5), 2)
                pygame.draw.line(surface, fg, (cx + 10, cy - 5), (cx + 4, cy + 5), 2)
            else:
                pygame.draw.arc(surface, fg, (cx + 1, cy - 5, 7, 10), -1.0, 1.0, 2)
                pygame.draw.arc(surface, fg, (cx + 3, cy - 8, 9, 16), -1.0, 1.0, 2)
        elif self.icon_kind == "home":
            pygame.draw.polygon(
                surface,
                fg,
                [(cx, cy - 9), (cx - 10, cy), (cx + 10, cy)],
            )
            pygame.draw.rect(surface, fg, (cx - 7, cy, 14, 9), border_radius=2)
            pygame.draw.rect(surface, COLORS["yellow"], (cx - 2, cy + 3, 4, 6))


class PillButton:
    """Tombol aksi rounded bergaya playful kuning/putih dengan border teal."""

    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        fonts: FontCache,
        bg_color: tuple = None,
        fg_color: tuple = None,
        border_color: tuple = None,
        font_size: int = 18,
    ):
        self.rect = rect
        self.label = label
        self.fonts = fonts
        self.bg_color = bg_color or COLORS["yellow"]
        self.fg_color = fg_color or COLORS["ink"]
        self.border_color = border_color or COLORS["teal"]
        self.font_size = font_size
        self.hovered = False

    def handle_hover(self, pos: tuple):
        self.hovered = self.rect.collidepoint(pos)

    def clicked(self, pos: tuple) -> bool:
        return self.rect.collidepoint(pos)

    def draw(self, surface: pygame.Surface):
        draw_rect = self.rect.move(0, -2 if self.hovered else 0)
        shadow_rect = self.rect.move(0, 3)
        pygame.draw.rect(surface, self.border_color, shadow_rect, border_radius=14)
        pygame.draw.rect(surface, self.bg_color, draw_rect, border_radius=14)
        pygame.draw.rect(surface, self.border_color, draw_rect, width=3, border_radius=14)
        txt = self.fonts.get(self.font_size, bold=True).render(self.label, True, self.fg_color)
        surface.blit(txt, txt.get_rect(center=draw_rect.center))
