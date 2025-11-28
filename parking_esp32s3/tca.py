from machine import I2C

class TCA9548A:

    def __init__(self, i2c: I2C, address: int = 0x70):
        self.i2c = i2c
        self.address = address

    def select_channel(self, channel: int):
        """
        Selecciona un canal (0–7). Solo un canal puede estar activo a la vez.
        """
        if channel < 0 or channel > 7:
            raise ValueError("Canal inválido (0–7)")
        try:
            self.i2c.writeto(self.address, bytes([1 << channel]))
        except OSError:
            print(f"[TCA9548A] Error al seleccionar canal {channel} en 0x{self.address:02X}")

    def disable_all(self):
        """Apaga todas las salidas del multiplexor."""
        try:
            self.i2c.writeto(self.address, b'\x00')
        except OSError:
            print(f"[TCA9548A] Error al desactivar canales en 0x{self.address:02X}")
