"""
main.py — Gate In Entry Point
Flow: Scan → Verifikasi API → Catat Session → Trigger Relay
"""

from gui import MainWindow
from fingerprint import FingerprintScanner
from api import GymAPI
from relay import RelayController
from flask_server import start_flask_server
from session_store import clear_old_sessions
from config import AUTO_RESET_SUCCESS_MS, AUTO_RESET_ERROR_MS


class GateInApp:
    def __init__(self):
        self.window  = MainWindow()
        self.scanner = FingerprintScanner()
        self.api     = GymAPI()
        self.relay   = RelayController()

        self.window.bind_scan(self._start_scan)
        self.window.bind_reset(self._on_reset)

        # Bersihkan session lama
        clear_old_sessions()

        # Jalankan Flask server di background
        start_flask_server()

        self.window.log("Gate In siap", "INFO")
        self.window.log("Flask server aktif untuk Gate Out", "INFO")
        self.window.log("Sensor URU4500 siap", "INFO")

        # Auto scan setelah 1 detik
        self.window.after(1000, self._start_scan)

    # ── Scan ────────────────────────────────────────────────
    def _start_scan(self):
        if self.scanner.is_scanning:
            return
        self.window.set_state_scanning()
        self.window.log("Menunggu sidik jari...", "INFO")
        self.scanner.scan(
            on_success=self._on_scan_success,
            on_error=self._on_scan_error,
        )

    def _on_reset(self):
        self.window.log("Reset manual", "WARN")
        self.relay.force_close()
        self.window.set_relay_closed()
        self.window.set_state_idle()
        self.window.after(500, self._start_scan)

    # ── Callback Scan ────────────────────────────────────────
    def _on_scan_success(self, template_b64: str):
        self.window.safe_call(
            self.window.log,
            f"Sidik jari tertangkap ({len(template_b64)} char)", "INFO"
        )
        self.window.safe_call(self.window.set_state_sending, template_b64)
        self.window.safe_call(self.window.log, "Verifikasi ke server...", "INFO")
        self.api.attend_gate_in(
            finger_template=template_b64,
            on_success=self._on_api_success,
            on_error=self._on_api_error,
        )

    def _on_scan_error(self, message: str):
        self.window.safe_call(self.window.log, f"Scan error: {message}", "ERROR")
        self.window.safe_call(self.window.set_state_error, message)
        self.window.after(AUTO_RESET_ERROR_MS, self._start_scan)

    # ── Callback API ─────────────────────────────────────────
    def _on_api_success(self, data: dict, message: str, finger_hash: str):
        name   = data.get("name", "?")
        packet = data.get("packet", "?")
        exp    = data.get("expDate", "?")

        self.window.safe_call(
            self.window.log, f"✅ GATE IN — {name}", "SUCCESS")
        self.window.safe_call(
            self.window.log, f"Paket: {packet} | Exp: {exp}", "SUCCESS")
        self.window.safe_call(
            self.window.log, f"Session ID: {finger_hash}", "INFO")
        self.window.safe_call(self.window.set_state_success, message, data)

        # Trigger relay — buka gate!
        self.relay.open_gate(
            on_opened=lambda: self.window.safe_call(
                self._on_relay_opened),
            on_closed=lambda: self.window.safe_call(
                self._on_relay_closed),
        )
        self.window.after(AUTO_RESET_SUCCESS_MS, self._start_scan)

    def _on_api_error(self, message: str):
        self.window.safe_call(
            self.window.log, f"Ditolak: {message}", "ERROR")
        self.window.safe_call(self.window.set_state_error, message)
        self.window.after(AUTO_RESET_ERROR_MS, self._start_scan)

    # ── Relay Callbacks ──────────────────────────────────────
    def _on_relay_opened(self):
        self.window.log("🔓 Relay TERBUKA — silakan masuk", "SUCCESS")
        self.window.set_relay_open()

    def _on_relay_closed(self):
        self.window.log("🔒 Relay TERTUTUP", "INFO")
        self.window.set_relay_closed()

    def run(self):
        try:
            self.window.run()
        finally:
            self.relay.cleanup()


if __name__ == "__main__":
    app = GateInApp()
    app.run()
