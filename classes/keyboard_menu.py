import threading
from queue import Queue


class KeyboardMenu:
    def __init__(self):
        self.queue = Queue()
        self.running = False
        self.thread = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self.running = True
        self.thread.start()

    def stop(self):
        self.running = False

    def get_last_input(self, block=False, timeout=None):
        try:
            return self.queue.get(block=block, timeout=timeout)
        except:
            return None

    def _print_menu(self):
        print("\n=== MENU ===")
        print("1 - Selecionar beep")
        print("2 - Configurar Volume")
        print("3 - Modo candle")
        print("4 - Modo intervalo")
        print("0 - Sair")
        print("Escolha:")

    def _loop(self):
        while self.running:
            self._print_menu()
            user_input = input()

            if user_input.isdigit():
                value = int(user_input)
                self.queue.put(value)

                if value == 0:
                    self.running = False
            else:
                print("Entrada inválida.")