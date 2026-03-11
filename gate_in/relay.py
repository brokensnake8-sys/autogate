"""
relay.py — Kontrol Relay via GPIO
GPIO 17 (Pin 11) untuk relay gate
Active LOW: HIGH = relay OFF, LOW = relay ON (buka gate)
"""

import threading
import time

try:
    import RPi.GPIO as GPIO
    _GPIO_AVAILABLE = True
except ImportError:
    _GPIO_AVAILABLE = False
    print("[Relay] RPi.GPIO tidak tersedia — mode simulasi aktif")

from config import RELAY_GPIO_PIN, RELAY_ACTIVE_LOW, RELAY_OPEN_MS


class RelayController:
    def __init__(self):
        self._pin    = RELAY_GPIO_PIN
        self._active_low = RELAY_ACTIVE_LOW
        self._open_ms    = RELAY_OPEN_MS
        self._lock   = threading.Lock()
        self._is_open = False

        if _GPIO_AVAILABLE:
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            GPIO.setup(self._pin, GPIO.OUT)
            self._set_relay(False)   # pastikan relay OFF saat startup
            print(f"[Relay] GPIO {self._pin} siap (active_low={self._active_low})")
        else:
            print(f"[Relay] SIMULASI — GPIO {self._pin} (active_low={self._active_low})")

    def _set_relay(self, active: bool):
        """Set relay state. active=True = relay ON = gate terbuka."""
        if _GPIO_AVAILABLE:
            if self._active_low:
                GPIO.output(self._pin, GPIO.LOW if active else GPIO.HIGH)
            else:
                GPIO.output(self._pin, GPIO.HIGH if active else GPIO.LOW)
        state = "ON (BUKA)" if active else "OFF (TUTUP)"
        print(f"[Relay] GPIO {self._pin} → {state}")

    def open_gate(self, on_opened=None, on_closed=None):
        """
        Buka gate selama RELAY_OPEN_MS milidetik lalu tutup otomatis.
        on_opened: callback saat relay terbuka
        on_closed: callback saat relay tertutup kembali
        """
        def _worker():
            with self._lock:
                self._is_open = True
                self._set_relay(True)
                if on_opened:
                    on_opened()
                time.sleep(self._open_ms / 1000.0)
                self._set_relay(False)
                self._is_open = False
                if on_closed:
                    on_closed()

        t = threading.Thread(target=_worker, daemon=True)
        t.start()

    def force_close(self):
        """Paksa tutup relay (emergency)."""
        self._set_relay(False)
        self._is_open = False

    @property
    def is_open(self):
        return self._is_open

    def cleanup(self):
        """Cleanup GPIO saat program exit."""
        self.force_close()
        if _GPIO_AVAILABLE:
            GPIO.cleanup()
            print("[Relay] GPIO cleanup selesai")
