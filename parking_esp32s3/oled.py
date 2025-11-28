# oled_manager.py
from machine import I2C
import framebuf
from tca import TCA9548A
import time

# Dirección típica de cada OLED
SSD1306_I2C_ADDR = 0x3C

class SSD1306_Display:
    """Driver compacto derivado del oficial SSD1306 MicroPython"""

    def __init__(self, i2c, width=128, height=64, addr=SSD1306_I2C_ADDR):
        self.i2c = i2c
        self.addr = addr
        self.width = width
        self.height = height
        self.buffer = bytearray(self.height * self.width // 8)
        self.framebuf = framebuf.FrameBuffer(
            self.buffer, self.width, self.height, framebuf.MONO_VLSB
        )
        self.init_display()

    def init_display(self):
        for cmd in (
            b"\xAE\x20\x00\xB0\xC8\x00\x10\x40\x81\x7F\xA1\xA6\xA8\x3F\xA4\xD3\x00\xD5\x80"
            b"\xD9\xF1\xDA\x12\xDB\x40\x8D\x14\xAF"
        ):
            try:
                self.i2c.writeto(self.addr, bytes([0x00]) + bytes([cmd]))
            except Exception:
                pass

    def fill(self, color):
        self.framebuf.fill(color)

    def text(self, string, x, y, color=1):
        self.framebuf.text(string, x, y, color)

    def show(self):
        try:
            self.i2c.writeto(self.addr, b'\x40' + self.buffer)
        except OSError:
            print("[OLED] Error al refrescar pantalla")

class OledManager:
    def __init__(self, i2c, tca_addr=0x71):
        self.i2c = i2c
        self.tca = TCA9548A(i2c, tca_addr)
        # inicializamos la pantallas en sus respectivos canales
        self.channels = [2, 3]
        self.displays = []
        for ch in self.channels:
            self.tca.select_channel(ch)
            time.sleep_ms(50)
            self.displays.append(SSD1306_Display(i2c))
        self.tca.disable_all()

    def update_texts(self, textos):
        """
        textos: lista con 8 strings — 4 por pantalla
        ej. ["S1:LIBRE", "S2:OCUPADO", ...]
        """
        for i, disp in enumerate(self.displays):
            base_idx = i * 4
            self.tca.select_channel(self.channels[i])
            disp.fill(0)
            for j in range(4):
                if base_idx + j < len(textos):
                    disp.text(textos[base_idx + j], 0, j * 16, 1)
            disp.show()
        self.tca.disable_all()
