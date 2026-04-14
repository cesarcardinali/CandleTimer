# keyboard_menu.py
# Menu interativo no terminal com as 8 opções de controle.

import os
import threading
from classes.config import State
from classes import settings_manager


AUDIO_DIR = "audio"
EXTENSOES_AUDIO = (".mp3", ".wav", ".ogg", ".flac")


def _listar_audios() -> list[str]:
    """Retorna lista de arquivos de áudio da pasta audio/, ordenados por nome."""
    try:
        arquivos = sorted(
            f for f in os.listdir(AUDIO_DIR)
            if f.lower().endswith(EXTENSOES_AUDIO)
        )
        return arquivos
    except FileNotFoundError:
        return []


class KeyboardMenu:

    def __init__(self, player=None):
        self.player = player
        self.running = False
        self.thread = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self.running = True
        self.thread.start()

    def stop(self):
        self.running = False

    # =========================
    # Exibição
    # =========================
    def _print_menu(self):
        ligado_label    = "Ligado"    if State.ligado    else "Desligado"
        minimizar_label = "Sim"       if State.minimizar else "Não"
        volume_label    = f"{State.volume:.2f}"
        candle_label    = f"{State.candle} min"
        avanco_label    = f"{State.avanco} seg"
        audio_label     = os.path.basename(State.audio_path)
        rep_label       = f"{State.repeticoes}x"

        print("\n" + "─" * 40)
        print("         TradingFocus — Menu")
        print("─" * 40)
        print(f"  1  Ligar/Desligar          [{ligado_label}]")
        print(f"  2  Período do candle        [{candle_label}]")
        print(f"  3  Avanço do alerta         [{avanco_label}]")
        print(f"  4  Volume do alerta         [{volume_label}]")
        print(f"  5  Minimizar demais telas   [{minimizar_label}]")
        print(f"  6  Toque do alerta          [{audio_label}]")
        print(f"  7  Repetições do alerta     [{rep_label}]")
        print("─" * 40)
        print(f"  8  Restaurar padrão")
        print("─" * 40)
        print("  Escolha uma opção: ", end="", flush=True)

    # =========================
    # Loop
    # =========================
    def _loop(self):
        while self.running:
            self._print_menu()

            try:
                choice = input().strip()
            except EOFError:
                break

            if choice == "1":
                self._toggle_ligado()
            elif choice == "2":
                self._set_candle()
            elif choice == "3":
                self._set_avanco()
            elif choice == "4":
                self._set_volume()
            elif choice == "5":
                self._toggle_minimizar()
            elif choice == "6":
                self._set_toque()
            elif choice == "7":
                self._set_repeticoes()
            elif choice == "8":
                self._restaurar_padrao()
            else:
                print("  ⚠  Opção inválida. Digite de 1 a 8.")

    # =========================
    # Ações
    # =========================
    def _toggle_ligado(self):
        State.ligado = not State.ligado
        status = "LIGADO ✔" if State.ligado else "DESLIGADO ✖"
        print(f"  → Alerta {status}")
        settings_manager.salvar()

    def _set_candle(self):
        print("  Novo período do candle (minutos, ex: 5): ", end="", flush=True)
        try:
            valor = int(input().strip())
            if valor <= 0:
                raise ValueError
            State.candle = valor
            # Se o avanço atual for incompatível, ajusta automaticamente
            limite = State.candle * 60 - 1
            if State.avanco >= State.candle * 60:
                State.avanco = max(1, limite)
                print(f"  ⚠  Avanço ajustado automaticamente para {State.avanco}s "
                      f"(deve ser menor que {State.candle} min)")
            if self.player:
                self.player.reload_candle()
            print(f"  → Período atualizado para {valor} min")
            settings_manager.salvar()
        except ValueError:
            print("  ⚠  Valor inválido. Digite um número inteiro positivo.")

    def _set_avanco(self):
        limite = State.candle * 60 - 1
        print(f"  Avanço em segundos (1 – {limite}s, candle = {State.candle} min): ",
              end="", flush=True)
        while True:
            try:
                valor = int(input().strip())
                if valor < 1:
                    raise ValueError("minimo")
                if valor >= State.candle * 60:
                    print(f"  ⚠  O avanço deve ser menor que o período do candle "
                          f"({State.candle} min = {State.candle * 60}s).")
                    print(f"  Digite um valor entre 1 e {limite}s: ",
                          end="", flush=True)
                    continue
                break
            except ValueError:
                print(f"  ⚠  Valor inválido. Digite um inteiro entre 1 e {limite}s: ",
                      end="", flush=True)

        State.avanco = valor
        if self.player:
            self.player.reload_candle()
        print(f"  → Avanço atualizado para {valor}s")
        settings_manager.salvar()

    def _set_volume(self):
        print("  Novo volume (0.0 = mudo  |  1.0 = máximo): ", end="", flush=True)
        try:
            valor = float(input().strip().replace(",", "."))
            if not 0.0 <= valor <= 1.0:
                raise ValueError
            if self.player:
                self.player.set_volume(valor)
            else:
                State.volume = valor
            print(f"  → Volume atualizado para {valor:.2f}")
            settings_manager.salvar()
        except ValueError:
            print("  ⚠  Valor inválido. Digite um número entre 0.0 e 1.0.")

    def _toggle_minimizar(self):
        State.minimizar = not State.minimizar
        status = "SIM ✔" if State.minimizar else "NÃO ✖"
        print(f"  → Minimizar demais telas: {status}")
        settings_manager.salvar()

    def _set_toque(self):
        audios = _listar_audios()

        if not audios:
            print(f"  ⚠  Nenhum arquivo de áudio encontrado em '{AUDIO_DIR}/'.")
            return

        atual = os.path.basename(State.audio_path)

        print("\n  Toques disponíveis:")
        for i, nome in enumerate(audios, start=1):
            marcador = " ◀ atual" if nome == atual else ""
            print(f"    {i}  {nome}{marcador}")

        print("  Escolha o número do toque (Enter para cancelar): ", end="", flush=True)

        try:
            entrada = input().strip()
            if not entrada:
                print("  → Cancelado.")
                return

            idx = int(entrada) - 1
            if not 0 <= idx < len(audios):
                raise ValueError

            nome_escolhido = audios[idx]
            path_escolhido = os.path.join(AUDIO_DIR, nome_escolhido)

            if self.player:
                self.player.reload_audio(path_escolhido, preview=True)
            else:
                State.audio_path = path_escolhido

            print(f"  → Toque alterado para '{nome_escolhido}' ♪ (preview tocando)")
            settings_manager.salvar()

        except ValueError:
            print("  ⚠  Número inválido.")

    def _set_repeticoes(self):
        print("  Número de repetições do alerta (mínimo 1): ", end="", flush=True)
        try:
            valor = int(input().strip())
            if valor < 1:
                raise ValueError
            State.repeticoes = valor
            print(f"  → Alerta será tocado {valor}x a cada fechamento de candle")
            settings_manager.salvar()
        except ValueError:
            print("  ⚠  Valor inválido. Digite um número inteiro maior que zero.")

    def _restaurar_padrao(self):
        print("  Tem certeza? Isso apagará suas configurações. (s/N): ", end="", flush=True)
        try:
            confirmacao = input().strip().lower()
            if confirmacao != "s":
                print("  → Cancelado.")
                return

            settings_manager.restaurar_padrao()

            if self.player:
                from classes.config import AUDIO_PADRAO, VOLUME_PADRAO, CANDLE_PADRAO
                self.player.reload_audio(AUDIO_PADRAO, preview=False)
                self.player.set_volume(VOLUME_PADRAO)
                self.player.reload_candle()

            print("  → Configurações restauradas para o padrão ✔")

        except EOFError:
            pass