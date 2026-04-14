# audio_player.py

import threading
import time
import datetime
import pygame
import ntplib

from classes.config import AUDIO_PADRAO, State
from classes.window_manager import minimizar_todas


class AudioPlayer:

    def __init__(self):
        pygame.mixer.init()
        self.audio_path = None
        self.candle_time = None
        self.running = False
        self.thread = None
        self.ntp_offset = 0

    # =========================
    # Configuração
    # =========================
    def set_audio(self, path_to_audio: str):
        self.audio_path = path_to_audio
        pygame.mixer.music.load(self.audio_path)

    def config_to_candles(self, candle_time: int, advance_secs: int):
        self.candle_time = candle_time
        State.avanco = advance_secs

    def set_volume(self, volume: float):
        """volume: float entre 0.0 e 1.0"""
        if not 0.0 <= volume <= 1.0:
            raise ValueError("Volume deve estar entre 0.0 e 1.0")
        State.volume = volume
        pygame.mixer.music.set_volume(volume)

    def sync_ntp(self, server: str = "pool.ntp.org"):
        try:
            client = ntplib.NTPClient()
            response = client.request(server, version=3)
            self.ntp_offset = response.offset
        except Exception as e:
            print("[NTP] Falha na sincronização:", e)

    # =========================
    # Controle
    # =========================
    def play(self):
        if not self.audio_path:
            raise ValueError("Áudio não configurado.")
        if not self.candle_time:
            raise ValueError("Modo candle não configurado.")
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        pygame.mixer.music.stop()

    def reload_candle(self):
        """Chamado pelo menu ao alterar o período do candle em runtime."""
        self.config_to_candles(State.candle, State.avanco)

    def reload_audio(self, path: str, preview: bool = True):
        """Troca o audio em runtime e toca um preview se solicitado."""
        self.audio_path = path
        State.audio_path = path
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(State.volume)
        if preview:
            pygame.mixer.music.play()

    # =========================
    # Loop principal
    # =========================
    def _loop(self):
        while self.running:
            self._candle_mode()

    # =========================
    # Helpers
    # =========================
    def _now(self) -> datetime.datetime:
        return datetime.datetime.now() + datetime.timedelta(seconds=self.ntp_offset)

    def _play_audio(self):
        """Toca UMA vez e aguarda terminar. Respeita State.ligado e State.volume."""
        if not State.ligado:
            return

        pygame.mixer.music.set_volume(State.volume)
        pygame.mixer.music.play()
        minimizar_todas()

        while pygame.mixer.music.get_busy() and self.running:
            time.sleep(0.1)

    def _play_audio_repetido(self):
        """Toca o alerta State.repeticoes vezes seguidas."""
        for _ in range(State.repeticoes):
            if not self.running or not State.ligado:
                break
            self._play_audio()

    # =========================
    # Modo candle
    # =========================
    def _candle_mode(self):
        self.sync_ntp()

        now = self._now()
        candle = self.candle_time          # lê em runtime (pode mudar pelo menu)

        minute = now.minute
        next_minute = (minute // candle + 1) * candle
        next_hour = now.hour

        if next_minute >= 60:
            next_minute = 0
            next_hour = (now.hour + 1) % 24

        next_candle = now.replace(hour=next_hour, minute=next_minute,
                                  second=0, microsecond=0)
        trigger_time = next_candle - datetime.timedelta(seconds=State.avanco)

        while self.running:
            # Recalcula se o período mudou pelo menu
            if self.candle_time != candle:
                return  # reinicia _candle_mode com novo período

            now = self._now()
            sleep_seconds = (trigger_time - now).total_seconds()

            # PC voltou do sleep ou relógio mudou
            if sleep_seconds < -5:
                return  # reinicia

            if sleep_seconds > 0:
                time.sleep(min(sleep_seconds, 1))
                continue

            now = self._now()
            if now >= trigger_time:
                self._play_audio_repetido()
                next_candle += datetime.timedelta(minutes=candle)
                trigger_time = next_candle - datetime.timedelta(seconds=State.avanco)