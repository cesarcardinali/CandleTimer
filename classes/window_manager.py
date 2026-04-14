# window_manager.py
# Responsável por listar, filtrar e minimizar janelas.

import logging
import win32gui
import win32con

from classes.config import PALAVRAS_EXCLUIDAS, State

log = logging.getLogger(__name__)


def listar_janelas_visiveis() -> list[tuple[int, str]]:
    """Retorna lista de (hwnd, titulo) de todas as janelas visíveis com título."""
    janelas: list[tuple[int, str]] = []

    def _callback(hwnd: int, _: None) -> bool:
        if win32gui.IsWindowVisible(hwnd):
            titulo = win32gui.GetWindowText(hwnd).strip()
            if titulo:
                janelas.append((hwnd, titulo))
        return True

    win32gui.EnumWindows(_callback, None)
    return janelas


def deve_pular(titulo: str) -> bool:
    """Retorna True se a janela NÃO deve ser minimizada."""
    titulo_lower = titulo.lower()
    return any(p in titulo_lower for p in PALAVRAS_EXCLUIDAS)


def minimizar_todas() -> None:
    """Minimiza todas as janelas visíveis, exceto as protegidas.
    Só executa se State.minimizar estiver ativo."""
    if not State.minimizar:
        log.info("  [MIN OFF] Minimização desativada pelo menu.")
        return

    janelas = listar_janelas_visiveis()
    minimizadas = 0
    puladas = 0

    for hwnd, titulo in janelas:
        if deve_pular(titulo):
            log.info("  [SKIP]  '%s'", titulo)
            puladas += 1
            continue

        try:
            win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            log.info("  [MIN]   '%s'", titulo)
            minimizadas += 1
        except Exception as exc:
            log.warning("  [ERRO]  '%s' → %s", titulo, exc)

    log.info(
        "Ciclo concluído → minimizadas: %d | puladas (Profit): %d | total: %d",
        minimizadas, puladas, len(janelas),
    )