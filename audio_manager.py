# -*- coding: utf-8 -*-
"""Pengelola audio OOP menggunakan pygame.mixer (BGM loop, SFX klik, dan notifikasi)."""

import os
import pygame
from config import AUDIO_FILES


class SoundManager:
    """Mengelola musik latar (BGM) dan efek suara (SFX) dengan toggle mute aman."""

    def __init__(self):
        self.muted = False
        self.bgm_started = False
        self.available = False
        self._sfx = {}
        self._init_mixer()

    def _init_mixer(self):
        """Menginisialisasi pygame.mixer secara aman apabila perangkat audio tersedia."""
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.available = True
            for key in ("click", "notifGame", "notifMbanking"):
                path = AUDIO_FILES.get(key)
                if path and os.path.exists(path):
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(0.65)
                    self._sfx[key] = snd
        except pygame.error:
            self.available = False

    def start_bgm(self):
        """Memulai pemutaran BGM secara loop apabila belum berjalan."""
        if not self.available or self.bgm_started:
            return
        bgm_path = AUDIO_FILES.get("bgm")
        if not bgm_path or not os.path.exists(bgm_path):
            return
        try:
            pygame.mixer.music.load(bgm_path)
            pygame.mixer.music.set_volume(0.0 if self.muted else 0.35)
            pygame.mixer.music.play(-1)
            self.bgm_started = True
        except pygame.error:
            pass

    def play_sfx(self, key: str):
        """Memainkan efek suara singkat berdasarkan kunci ('click', 'notifGame', 'notifMbanking')."""
        if not self.available or self.muted:
            return
        snd = self._sfx.get(key)
        if snd is not None:
            try:
                snd.play()
            except pygame.error:
                pass

    def toggle_mute(self) -> bool:
        """Membalik status mute BGM & SFX dan mengembalikan status terbaru."""
        self.muted = not self.muted
        if self.available and self.bgm_started:
            try:
                pygame.mixer.music.set_volume(0.0 if self.muted else 0.35)
            except pygame.error:
                pass
        return self.muted
