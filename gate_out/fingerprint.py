"""
fingerprint.py — Driver URU4500 untuk Gate Out (identik dengan Gate In)
"""

import os
import subprocess
import threading
import base64
from config import CAPTURE_BINARY, SCAN_TIMEOUT_SECONDS


class FingerprintError(Exception):
    pass


class FingerprintScanner:
    def __init__(self):
        self._scanning = False

    def scan(self, on_success, on_error):
        if self._scanning:
            on_error("Scan sedang berjalan")
            return

        def _worker():
            self._scanning = True
            try:
                if not os.path.isfile(CAPTURE_BINARY):
                    raise FingerprintError("Binary capture tidak ada!\nJalankan: ./build.sh")
                if not os.access(CAPTURE_BINARY, os.X_OK):
                    raise FingerprintError("Binary tidak executable.\nJalankan: chmod +x capture")

                result = subprocess.run(
                    [CAPTURE_BINARY],
                    capture_output=True, text=True,
                    timeout=SCAN_TIMEOUT_SECONDS
                )

                if result.stderr:
                    for line in result.stderr.strip().splitlines():
                        print(f"[capture] {line}")

                if result.returncode != 0:
                    error_lines = [
                        line.replace("ERROR: ", "").strip()
                        for line in result.stderr.splitlines()
                        if line.startswith("ERROR:")
                    ]
                    raise FingerprintError(
                        "\n".join(error_lines) if error_lines
                        else "Gagal capture sidik jari"
                    )

                template_b64 = result.stdout.strip()
                if not template_b64:
                    raise FingerprintError("Tidak ada data dari sensor")

                try:
                    base64.b64decode(template_b64)
                except Exception:
                    raise FingerprintError("Format data tidak valid")

                on_success(template_b64)

            except subprocess.TimeoutExpired:
                on_error(f"Tidak ada jari dalam {SCAN_TIMEOUT_SECONDS}s\nScan akan diulang...")
            except FingerprintError as e:
                on_error(str(e))
            except Exception as e:
                on_error(f"Error: {e}")
            finally:
                self._scanning = False

        threading.Thread(target=_worker, daemon=True).start()

    @property
    def is_scanning(self):
        return self._scanning
