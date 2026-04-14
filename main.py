# main.py

import time
import ctypes
import logging

from classes.config import State
from classes import settings_manager
from classes.audio_player import AudioPlayer
from classes.keyboard_menu import KeyboardMenu

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%H:%M:%S",
)

# ── Prioridade do processo ────────────────────────────────────────────────────
try:
    ctypes.windll.kernel32.SetPriorityClass(
        ctypes.windll.kernel32.GetCurrentProcess(),
        0x00008000,  # ABOVE_NORMAL_PRIORITY_CLASS
    )
except Exception:
    pass

# ── Carrega configurações salvas (popula o State antes de tudo) ───────────────
settings_manager.carregar()

# ── Inicializa o player com os valores do State ───────────────────────────────
player = AudioPlayer()
player.set_audio(State.audio_path)
player.set_volume(State.volume)
player.config_to_candles(State.candle, State.avanco)
player.play()

# ── Inicializa o menu (passa o player para aplicar mudanças em runtime) ───────
menu = KeyboardMenu(player=player)
menu.start()

# ── Loop principal ────────────────────────────────────────────────────────────
while True:
    time.sleep(1)