class DS3231:
    ADDRESS = 0x68

    def __init__(self, i2c):
        self.i2c = i2c

    def _bcd_to_dec(self, val):
        return (val >> 4) * 10 + (val & 0x0F)

    def read_time(self):
        # Devuelve (hora, minuto, segundo)
        try:
            data = self.i2c.readfrom_mem(self.ADDRESS, 0x00, 3)
            sec = self._bcd_to_dec(data[0] & 0x7F)
            minute = self._bcd_to_dec(data[1])
            hour = self._bcd_to_dec(data[2] & 0x3F)
            return (hour, minute, sec)
        except OSError:
            #print("[DS3231] Error de lectura")
            return (0, 0, 0)

    def timestamp_seconds(self):
        h, m, s = self.read_time()
        return h * 3600 + m * 60 + s
