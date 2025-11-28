from machine import Pin

class Semaforos:

    def __init__(self, leds):
        """
        leds = {
            'salida_rojo': int,
            'salida_verde': int,
            'entrada_rojo': int,
            'entrada_verde': int
        }
        """
        self.leds = {k: Pin(v, Pin.OUT) for k, v in leds.items()}
        #inicio cerrado
        self.actualizar_estado("cerrado", "cerrado")

    def actualizar_estado(self, estado_salida, estado_entrada):
        # Semáforo salida
        if estado_salida == "abierto":
            self.leds["salida_verde"].on()
            self.leds["salida_rojo"].off()
        else:
            self.leds["salida_rojo"].on()
            self.leds["salida_verde"].off()

        # Semáforo entrada
        if estado_entrada == "abierto":
            self.leds["entrada_verde"].on()
            self.leds["entrada_rojo"].off()
        else:
            self.leds["entrada_rojo"].on()
            self.leds["entrada_verde"].off()
