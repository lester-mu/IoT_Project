from machine import I2C, Pin
import time

class I2CUtils:
    """Funciones auxiliares para manejo I2C seguro."""

    def __init__(self, sda=8, scl=9, freq=400000):
        self.i2c = I2C(0, scl=Pin(scl), sda=Pin(sda), freq=freq)

    def scan(self):
        devices = self.i2c.scan()
        if devices:
            print("I2C dispositivos encontrados:", [hex(d) for d in devices])
        else:
            print("⚠️  No se detectaron dispositivos I2C.")
        return devices

    def safe_read(self, addr, nbytes):
        try:
            return self.i2c.readfrom(addr, nbytes)
        except OSError:
            print(f"[I2C] Error leyendo de 0x{addr:02X}")
            return None

    def safe_write(self, addr, data):
        try:
            self.i2c.writeto(addr, data)
            return True
        except OSError:
            print(f"[I2C] Error escribiendo a 0x{addr:02X}")
            return False
