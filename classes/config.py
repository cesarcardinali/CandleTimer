# config.py
# Configurações globais e estado compartilhado do projeto

# ── Janelas ──────────────────────────────────────────────────────────────────
PALAVRAS_EXCLUIDAS: list[str] = ["profit", "binance"]  # janelas com esses termos nunca são minimizadas

# ── Áudio padrão ─────────────────────────────────────────────────────────────
AUDIO_PADRAO:      str   = "audio/1.mp3"
VOLUME_PADRAO:     float = 0.4
CANDLE_PADRAO:     int   = 5      # minutos
AVANCO_PADRAO:     int   = 40     # segundos antes do fechamento
REPETICOES_PADRAO: int   = 2      # vezes que o alerta é tocado

# ── Estado compartilhado (mutável em runtime) ─────────────────────────────────
class State:
    ligado:     bool  = True
    volume:     float = VOLUME_PADRAO
    candle:     int   = CANDLE_PADRAO
    minimizar:  bool  = True
    audio_path: str   = AUDIO_PADRAO
    repeticoes: int   = REPETICOES_PADRAO
    avanco:     int   = AVANCO_PADRAO