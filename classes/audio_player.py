import threading
import time
import datetime
import pygame
import ntplib


class AudioPlayer:

    def __init__(self):
        pygame.mixer.init()
        self.audio_path = None
        self.interval = None
        self.candle_time = None
        self.advance_secs = None
        self.running = False
        self.mode = None
        self.thread = None
        self.ntp_offset = 0
        self.last_check = None

    # =========================
    # Configuração
    # =========================
    def set_audio(self, path_to_audio):
        self.audio_path = path_to_audio
        pygame.mixer.music.load(self.audio_path)

    def set_interval(self, seconds):
        self.interval = seconds
        self.mode = "interval"

    def config_to_candles(self, candle_time, advance_secs):
        self.candle_time = candle_time
        self.advance_secs = advance_secs
        self.mode = "candle"

    def set_volume(self, volume):
        """
        volume: float entre 0.0 e 1.0
        """
        if not 0.0 <= volume <= 1.0:
            raise ValueError("Volume deve estar entre 0.0 e 1.0")

        pygame.mixer.music.set_volume(volume)

    def sync_ntp(self, server="pool.ntp.org"):
        try:
            client = ntplib.NTPClient()
            response = client.request(server, version=3)
            self.ntp_offset = response.offset
            #print(f"[NTP] Offset sincronizado: {self.ntp_offset:.4f}s")
        except Exception as e:
            print("[NTP] Falha na sincronização:", e)


    # =========================
    # Controle
    # =========================
    def play(self):
        if not self.audio_path:
            raise ValueError("Audio não configurado.")
        if not self.mode:
            raise ValueError("Modo não configurado.")

        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        pygame.mixer.music.stop()

    # =========================
    # Loop principal
    # =========================

    def _loop(self):
        while self.running:
            if self.mode == "interval":
                self._interval_mode()
            elif self.mode == "candle":
                self._candle_mode()

    # =========================
    # Modos
    # =========================
    def _play_audio(self):
        pygame.mixer.music.play()

        # Espera terminar
        while pygame.mixer.music.get_busy() and self.running:
            time.sleep(0.1)

    def _interval_mode(self):
        self._play_audio()
        time.sleep(self.interval)

    def _now(self):
        return datetime.datetime.now() + datetime.timedelta(seconds=self.ntp_offset)

    def _candle_mode(self):
        # Sincroniza ao iniciar
        self.sync_ntp()

        now = self._now()

        minute = now.minute
        next_minute = (minute // self.candle_time + 1) * self.candle_time
        next_hour = now.hour

        if next_minute >= 60:
            next_minute = 0
            next_hour = (now.hour + 1) % 24

        next_candle = now.replace(
            hour=next_hour,
            minute=next_minute,
            second=0,
            microsecond=0
        )

        trigger_time = next_candle - datetime.timedelta(seconds=self.advance_secs)

        while self.running:

            now = self._now()
            sleep_seconds = (trigger_time - now).total_seconds()

            # Detecta se PC dormiu ou relógio mudou
            if sleep_seconds < -5:
                # Recalcula tudo
                now = self._now()
                minute = now.minute
                next_minute = (minute // self.candle_time + 1) * self.candle_time
                next_hour = now.hour

                if next_minute >= 60:
                    next_minute = 0
                    next_hour = (now.hour + 1) % 24

                next_candle = now.replace(
                    hour=next_hour,
                    minute=next_minute,
                    second=0,
                    microsecond=0
                )

                trigger_time = next_candle - datetime.timedelta(seconds=self.advance_secs)
                continue

            if sleep_seconds > 0:
                time.sleep(min(sleep_seconds, 1))

            now = self._now()

            if now >= trigger_time:
                self._play_audio()
                self._play_audio()
                next_candle += datetime.timedelta(minutes=self.candle_time)
                trigger_time = next_candle - datetime.timedelta(seconds=self.advance_secs)
