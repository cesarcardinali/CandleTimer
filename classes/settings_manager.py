# settings_manager.py
# Responsável por persistir e carregar as configurações do State em data/settings.json

import json
import os
import logging

from classes.config import (
    State,
    AUDIO_PADRAO, VOLUME_PADRAO, CANDLE_PADRAO,
    AVANCO_PADRAO, REPETICOES_PADRAO,
)

log = logging.getLogger(__name__)

SETTINGS_PATH = os.path.join("data", "settings.json")


def salvar() -> None:
    """Serializa o State atual em data/settings.json."""
    os.makedirs("data", exist_ok=True)
    dados = {
        "ligado":     State.ligado,
        "volume":     State.volume,
        "candle":     State.candle,
        "minimizar":  State.minimizar,
        "audio_path": State.audio_path,
        "repeticoes": State.repeticoes,
        "avanco":     State.avanco,
    }
    try:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log.warning("[Settings] Falha ao salvar: %s", e)


def carregar() -> None:
    """Lê data/settings.json e aplica os valores no State.
    Se o arquivo não existir ou estiver corrompido, mantém os padrões."""
    if not os.path.exists(SETTINGS_PATH):
        log.info("[Settings] Nenhum arquivo encontrado — usando padrões.")
        return

    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            dados = json.load(f)

        State.ligado     = bool(dados.get("ligado",     State.ligado))
        State.volume     = float(dados.get("volume",    State.volume))
        State.candle     = int(dados.get("candle",      State.candle))
        State.minimizar  = bool(dados.get("minimizar",  State.minimizar))
        State.audio_path = str(dados.get("audio_path",  State.audio_path))
        State.repeticoes = int(dados.get("repeticoes",  State.repeticoes))
        State.avanco     = int(dados.get("avanco",      State.avanco))

        log.info("[Settings] Configurações carregadas de '%s'.", SETTINGS_PATH)

    except Exception as e:
        log.warning("[Settings] Falha ao carregar — usando padrões. Erro: %s", e)


def restaurar_padrao() -> None:
    """Reseta o State para os valores padrão e salva imediatamente."""
    State.ligado     = True
    State.volume     = VOLUME_PADRAO
    State.candle     = CANDLE_PADRAO
    State.minimizar  = True
    State.audio_path = AUDIO_PADRAO
    State.repeticoes = REPETICOES_PADRAO
    State.avanco     = AVANCO_PADRAO
    salvar()
    log.info("[Settings] Configurações restauradas para o padrão.")