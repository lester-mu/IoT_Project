from machine import Pin, PWM
import time

class ServoControl:
    def __init__(self, pin_salida=47, pin_entrada=48, pin_buzzer=10):
        self.servo_salida = PWM(Pin(pin_salida))
        self.servo_entrada = PWM(Pin(pin_entrada))
        self.servo_salida.freq(50)
        self.servo_entrada.freq(50)

        self.buzzer = Pin(pin_buzzer, Pin.OUT)
        self.buzzer.off()

        # posiciones expresadas en microsegundos (1ms=1000µs)
        self.pulso_cerrado = 1000
        self.pulso_abierto = 2000

        self.estado_salida = "cerrado"
        self.estado_entrada = "cerrado"
        self.actualizar_servos()

    def _write_us(self, pwm, us):
        """Convierte microsegundos a duty_u16 para 50 Hz"""
        duty = int(us * 65535 * 50 / 1_000_000)
        pwm.duty_u16(duty)

    def actualizar_servos(self):
        if self.estado_salida == "cerrado":
            self._write_us(self.servo_salida, self.pulso_cerrado)
        else:
            self._write_us(self.servo_salida, self.pulso_abierto)

        if self.estado_entrada == "cerrado":
            self._write_us(self.servo_entrada, self.pulso_cerrado)
        else:
            self._write_us(self.servo_entrada, self.pulso_abierto)

    def toggle_salida(self):
        
        self.estado_salida = "abierto" if self.estado_salida == "cerrado" else "cerrado"
        self.actualizar_servos()
        self.beep()

    def toggle_entrada(self):
        
        self.estado_entrada = "abierto" if self.estado_entrada == "cerrado" else "cerrado"
        self.actualizar_servos()
        self.beep()

    def beep(self, duration_ms=100):
        self.buzzer.on()
        time.sleep_ms(duration_ms)
        self.buzzer.off()
