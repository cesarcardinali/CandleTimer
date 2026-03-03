import time
from classes.keyboard_menu import KeyboardMenu
from classes.audio_player import AudioPlayer



'''
# Inicializa o modulo de teclado
menu = KeyboardMenu()
menu.start()
'''

# Inicializa o modulo de audio
player = AudioPlayer()
player.set_audio("audio/1.mp3")
player.config_to_candles(5, 40)
player.play()
player.set_volume(0.2)


# Loop principal
while True:
    '''
    value = menu.get_last_input(block=False)

    if value is not None:
        print(f"Recebi na thread principal: {value}")

        if value == 0:
            print("Encerrando...")
            break
    '''
    # Aqui fica sua lógica principal
    time.sleep(1)


def trocar_beep(opcao):
    player.set_audio(f"audio/{str(opcao)}.mp3")


def configura_volume(nivel):
    player.set_volume(nivel/100.0)


def configura_modo_candle(tempo_vela, avanco):
    player.config_to_candles(tempo_vela, avanco)
