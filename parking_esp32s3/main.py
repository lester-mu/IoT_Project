import network, urequests, time, json
from machine import Pin
from i2c import I2CUtils
from tca import TCA9548A
from vl import VL53L0X
from ds import DS3231
from oled import OledManager
from servo import ServoControl
from storage import Storage

SSID = "Hunter"
PASSWORD = "987654321"
API_BASE = "http://172.20.10.2:8000/api"
API_KEY = "ESP32S3_API_KEY"

NUM_SENSORES = 8
UMBRAL_OCUPADO_MM = 100
MUX_SENS = 0x70
MUX_OLED = 0x71
SYNC_INTERVAL = 5
BTN_OUT = 17
BTN_IN = 18

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(SSID, PASSWORD)
        for _ in range(60):
            if wlan.isconnected():
                break
            time.sleep(0.5)
    print("WiFi:", wlan.ifconfig())
    return wlan

def send_api(endpoint, payload):
    try:
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        }
        r = urequests.post(API_BASE + endpoint, data=json.dumps(payload), headers=headers)
        r.close()
        return True
    except Exception as e:
        print("API error:", e)
        return False

def get_sensors_status():
    try:
        headers = {"Authorization": f"Bearer {API_KEY}"}
        r = urequests.get(API_BASE + "/sensors", headers=headers)
        data = r.json()
        r.close()
        return data
    except Exception as e:
        print("Sync error:", e)
        return []

wifi = connect_wifi()
i2c_utils = I2CUtils(sda=8, scl=9)
i2c = i2c_utils.i2c
muxS = TCA9548A(i2c, MUX_SENS)
rtc = DS3231(i2c)
servo = ServoControl()
store = Storage()
oled = OledManager(i2c, MUX_OLED)

estado = ["LIBRE"] * NUM_SENSORES
inicializado = [False] * NUM_SENSORES
ts_ult = [0] * NUM_SENSORES
sensores = []

print("Inicializando sensores...")
for i in range(NUM_SENSORES):
    muxS.select_channel(i)
    time.sleep_ms(20)
    try:
        sensores.append(VL53L0X(i2c))
        inicializado[i] = True
        print(f"S{i+1}: OK")
    except Exception:
        sensores.append(None)
        inicializado[i] = False
        estado[i] = "ERROR"
        print(f"S{i+1}: ERROR")
muxS.disable_all()

def draw_oled():
    textos = [f"S{i+1}:{estado[i]}" for i in range(NUM_SENSORES)]
    oled.update_texts(textos)

def toggle_salida(pin):
    time.sleep_ms(50)
    if pin.value() == 0:
        servo.toggle_salida()

def toggle_entrada(pin):
    time.sleep_ms(50)
    if pin.value() == 0:
        servo.toggle_entrada()

btn_salida = Pin(BTN_OUT, Pin.IN, Pin.PULL_UP)
btn_entrada = Pin(BTN_IN, Pin.IN, Pin.PULL_UP)

btn_salida.irq(trigger=Pin.IRQ_FALLING, handler=toggle_salida)
btn_entrada.irq(trigger=Pin.IRQ_FALLING, handler=toggle_entrada)

last_check = time.ticks_ms()
last_sync = rtc.timestamp_seconds()

while True:
    now = rtc.timestamp_seconds()

    if time.ticks_diff(time.ticks_ms(), last_check) > 300:
        last_check = time.ticks_ms()
        muxS.disable_all()

        for i in range(NUM_SENSORES):
            muxS.select_channel(i)
            s = sensores[i]
            prev = estado[i]

            if not s:
                if prev != "ERROR":
                    estado[i] = "ERROR"
                    send_api("/events", {"sensor_id": i + 1, "estado": "ERROR"})
                continue

            try:
                d = s.read()
            except Exception:
                if prev != "ERROR":
                    estado[i] = "ERROR"
                    send_api("/events", {"sensor_id": i + 1, "estado": "ERROR"})
                continue

            ocupado = d <= UMBRAL_OCUPADO_MM

            if prev == "ERROR" and d > 0:
                estado[i] = "LIBRE"

            if prev in ("LIBRE", "RESERVADO") and ocupado:
                estado[i] = "OCUPADO"
                ts_ult[i] = now
                send_api("/events", {"sensor_id": i + 1, "estado": "OCUPADO"})

            elif prev == "OCUPADO" and not ocupado:
                duracion = max(0, now - ts_ult[i])
                estado[i] = "COBRO"
                send_api("/events", {"sensor_id": i + 1, "duration_sec": duracion})

        muxS.disable_all()
        draw_oled()

    if now - last_sync >= SYNC_INTERVAL:
        last_sync = now
        sensores_server = get_sensors_status()
        if sensores_server:
            for s in sensores_server:
                idx = s["id_sensor"] - 1
                if estado[idx] != s["estado"]:
                    estado[idx] = s["estado"]
            draw_oled()

    time.sleep(0.2)

