import threading
import time
import sys

# Importa seus módulos
from mediator import Mediator
from hand_controller.serial_handler import SerialHandler
import simulation


def system_bootstrap():
    print("--- INICIANDO SISTEMA INTEGRADO ---")

    mediator = Mediator()
    serial_handler = SerialHandler(mediator, port="/dev/ttyUSB0", baudrate=115200)
    serial_handler.start()
    
    print("--- SISTEMA PRONTO. INICIANDO GUI ---")
    try:
        simulation.main(mediator_instance=mediator)
    except KeyboardInterrupt:
        print("Interrupção via Teclado.")
    finally:
        print("Encerrando conexões...")
        serial_handler.stop()
        print("Sistema encerrado.")

if __name__ == "__main__":
    system_bootstrap()