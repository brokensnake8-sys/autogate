"""
api.py — Gate Out API
Flow: Verifikasi sidik jari ke server haloraga (untuk pastikan member valid)
      LALU cek ke Gate In apakah sudah gate in
"""

import requests
import threading
from config import API_URL, API_HEADERS, API_TIMEOUT
from gate_in_client import make_finger_hash, check_gate_in_status, notify_gate_out


class GymAPIGateOut:
    def process_gate_out(self, finger_template, on_success, on_error, on_not_gated_in):
        """
        Full flow Gate Out:
        1. Verifikasi ke server haloraga (member valid + tidak expired)
        2. Cek ke Gate In apakah sudah gate in
        3. Jika sudah → trigger relay + notif Gate In
        4. Jika belum → tolak, tampil error

        Callbacks:
          on_success(data, message)     → relay buka
          on_error(message)             → error server/sidik jari
          on_not_gated_in(name, info)   → belum gate in → TOLAK
        """
        def _worker():
            # ── LANGKAH 1: Verifikasi ke server haloraga ──
            try:
                payload  = {"finger": finger_template}
                response = requests.post(
                    API_URL, headers=API_HEADERS,
                    json=payload, timeout=API_TIMEOUT
                )

                print(f"[API GateOut] Status: {response.status_code}")

                try:
                    result = response.json()
                except ValueError:
                    on_error(f"Respons server tidak valid ({response.status_code})")
                    return

                if response.status_code == 200:
                    data    = result.get("data", {})
                    message = result.get("message", "Verifikasi OK")
                    name    = data.get("name", "?")

                    # ── LANGKAH 2: Cek ke Gate In ──
                    finger_hash = make_finger_hash(finger_template)
                    print(f"[API GateOut] Cek Gate In status: {finger_hash}")

                    status = check_gate_in_status(finger_hash)

                    if not status["success"]:
                        # Tidak bisa hubungi Gate In
                        on_error(f"❌ Gate In tidak bisa dihubungi\n{status.get('error','')}")
                        return

                    if not status["gated_in"]:
                        # ── TOLAK: belum gate in ──
                        gate_in_time = status.get("gate_in_time", "")
                        on_not_gated_in(name, gate_in_time)
                        return

                    # ── LANGKAH 3: Sudah gate in → notif Gate In ──
                    notify_result = notify_gate_out(finger_hash)
                    gate_in_time  = status.get("gate_in_time", "-")

                    data["gate_in_time"] = gate_in_time
                    data["gate_out_time"] = ""  # akan diisi GUI
                    on_success(data, message)

                elif response.status_code == 404:
                    on_error("Sidik jari tidak terdaftar")
                elif response.status_code == 401:
                    on_error("Tidak terotorisasi — cek token")
                elif response.status_code == 422:
                    msg = result.get("message", "Data tidak valid")
                    on_error(msg)
                else:
                    msg = result.get("message", f"Server error ({response.status_code})")
                    on_error(msg)

            except requests.exceptions.ConnectionError:
                on_error("Tidak bisa hubungi server\nCek koneksi internet!")
            except requests.exceptions.Timeout:
                on_error(f"Timeout ({API_TIMEOUT}s) — server tidak merespons")
            except Exception as e:
                on_error(f"Error: {e}")

        threading.Thread(target=_worker, daemon=True).start()
