# storage.py
import json
import uos
import time

class Storage:
    def __init__(self, filename="data.json"):
        self.filename = filename
        self.data = {"sensors": {}}
        self.load()

    def load(self):
        try:
            with open(self.filename, "r") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {"sensors": {}}
            self.save()

    def save(self):
        try:
            with open(self.filename, "w") as f:
                json.dump(self.data, f)
        except OSError as e:
            print("[STORAGE] Error guardando:", e)

    def update_sensor(self, idx, last_event_ts, estado):
        self.data["sensors"][str(idx)] = {
            "last_event_ts": int(last_event_ts),
            "estado": int(estado)
        }
        self.save()

    def read_sensor(self, idx):
        return self.data["sensors"].get(str(idx), {"last_event_ts": 0, "estado": 0})

    def auto_save(self, interval_min=5):
        """
        Guarda automáticamente cada X minutos.
        Debe ser llamado con tiempo actual (en minutos).
        """
        now_min = time.localtime()[4]
        if not hasattr(self, "_last_min"):
            self._last_min = 99
        if now_min % interval_min == 0 and now_min != self._last_min:
            self.save()
            self._last_min = now_min
