"""
main.py — Gate Out Entry Point
Flow: Scan → Verifikasi API → Cek Gate In → Jika sudah → Relay buka
                                           → Jika belum → TOLAK
"""

from gui import MainWindow
from fingerprint import FingerprintScanner
from api import GymAPIGateOut
from relay import RelayController
from gate_in_client import check_gate_in_alive
from config import AUTO_RESET_SUCCESS_MS, AUTO_RESET_ERROR_MS, GATE_IN_SERVER_IP, GATE_IN_SERVER_PORT


class GateOutApp:
    def __init__(self):
        self.window  = MainWindow()
        self.scanner = FingerprintScanner()
        self.api     = GymAPIGateOut()
        self.relay   = RelayController()

        self.window.bind_scan(self._start_scan)
        self.window.bind_reset(self._on_reset)

        self.window.log("Gate Out siap", "INFO")
        self.window.log(f"Gate In server: {GATE_IN_SERVER_IP}:{GATE_IN_SERVER_PORT}", "INFO")
        self.window.log("Sensor URU4500 siap", "INFO")

        # Cek koneksi ke Gate In saat startup
        self.window.after(2000, self._check_gate_in_connection)

        # Auto scan setelah 1 detik
        self.window.after(1000, self._start_scan)

    # ── Cek koneksi Gate In ──────────────────────────────────
    def _check_gate_in_connection(self):
        def _check():
            alive = check_gate_in_alive()
            if alive:
                self.window.safe_call(
                    self.window.set_gate_in_connected,
                    GATE_IN_SERVER_IP, GATE_IN_SERVER_PORT)
                self.window.safe_call(
                    self.window.log,
                    f"🟢 Gate In terhubung ({GATE_IN_SERVER_IP})", "SUCCESS")
            else:
                self.window.safe_call(self.window.set_gate_in_disconnected)
                self.window.safe_call(
                    self.window.log,
                    f"🔴 Gate In tidak terhubung! Cek WiFi / IP config.py", "ERROR")

        import threading
        threading.Thread(target=_check, daemon=True).start()
        # Cek ulang setiap 30 detik
        self.window.after(30000, self._check_gate_in_connection)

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
        self.window.safe_call(self.window.set_state_sending)
        self.window.safe_call(
            self.window.log, "Verifikasi server + cek Gate In...", "INFO")

        self.api.process_gate_out(
            finger_template   = template_b64,
            on_success        = self._on_gate_out_success,
            on_error          = self._on_api_error,
            on_not_gated_in   = self._on_not_gated_in,
        )

    def _on_scan_error(self, message: str):
        self.window.safe_call(self.window.log, f"Scan error: {message}", "ERROR")
        self.window.safe_call(self.window.set_state_error, message)
        self.window.after(AUTO_RESET_ERROR_MS, self._start_scan)

    # ── Callback API ─────────────────────────────────────────
    def _on_gate_out_success(self, data: dict, message: str):
        name         = data.get("name", "?")
        packet       = data.get("packet", "?")
        gate_in_time = data.get("gate_in_time", "-")

        self.window.safe_call(
            self.window.log, f"✅ GATE OUT — {name}", "SUCCESS")
        self.window.safe_call(
            self.window.log, f"Paket: {packet} | Gate In: {gate_in_time}", "SUCCESS")
        self.window.safe_call(self.window.set_state_success, message, data)

        # Trigger relay — buka gate keluar!
        self.relay.open_gate(
            on_opened=lambda: self.window.safe_call(self._on_relay_opened),
            on_closed=lambda: self.window.safe_call(self._on_relay_closed),
        )
        self.window.after(AUTO_RESET_SUCCESS_MS, self._start_scan)

    def _on_not_gated_in(self, name: str, gate_in_time: str):
        """Member belum gate in — TOLAK, relay tidak trigger."""
        self.window.safe_call(
            self.window.log,
            f"🚫 DITOLAK — {name} belum Gate In hari ini!", "ERROR")
        self.window.safe_call(
            self.window.set_state_not_gated_in, name, gate_in_time)
        # Relay TIDAK dibuka
        self.window.after(AUTO_RESET_ERROR_MS, self._start_scan)

    def _on_api_error(self, message: str):
        self.window.safe_call(
            self.window.log, f"Error: {message}", "ERROR")
        self.window.safe_call(self.window.set_state_error, message)
        self.window.after(AUTO_RESET_ERROR_MS, self._start_scan)

    # ── Relay Callbacks ──────────────────────────────────────
    def _on_relay_opened(self):
        self.window.log("🔓 Relay TERBUKA — silakan keluar", "SUCCESS")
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
    app = GateOutApp()
    app.run()
