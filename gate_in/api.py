"""
api.py — Komunikasi dengan Haloraga API (Gate In)
Setelah sukses, juga catat ke session_store.
"""

import requests
import threading
import hashlib
import os
from datetime import datetime
from config import API_URL, API_HEADERS, API_TIMEOUT
from session_store import record_gate_in

# ── File debug template (nonaktifkan dengan set DEBUG_TEMPLATE = False) ──
DEBUG_TEMPLATE     = True
DEBUG_DIR          = os.path.dirname(os.path.abspath(__file__))
DEBUG_LAST_FILE    = os.path.join(DEBUG_DIR, "debug_last_template.txt")
DEBUG_COMPARE_FILE = os.path.join(DEBUG_DIR, "debug_compare.txt")

# ── Folder penyimpanan PNG hasil capture ──────────────────────────────────
CAPTURES_DIR = os.path.join(DEBUG_DIR, "captures")
os.makedirs(CAPTURES_DIR, exist_ok=True)


def _make_finger_hash(template_b64: str) -> str:
    return hashlib.sha256(template_b64.encode()).hexdigest()[:16]


def _save_debug(template_b64: str, status_code: int, response_body: str):
    """Simpan template + info response ke file untuk debugging."""
    if not DEBUG_TEMPLATE:
        return
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # ── File 1: template mentah (bisa langsung dibuka & bandingkan) ──
        with open(DEBUG_LAST_FILE, "w", encoding="utf-8") as f:
            f.write(template_b64)
        print(f"[DEBUG] Template disimpan → {DEBUG_LAST_FILE}")

        # ── File 2: laporan lengkap dengan info tambahan ──
        with open(DEBUG_COMPARE_FILE, "w", encoding="utf-8") as f:
            f.write(f"=== DEBUG CAPTURE — {now} ===\n\n")
            f.write(f"Panjang    : {len(template_b64)} chars\n")
            f.write(f"MD5 hash   : {hashlib.md5(template_b64.encode()).hexdigest()}\n")
            f.write(f"SHA256     : {hashlib.sha256(template_b64.encode()).hexdigest()}\n")
            f.write(f"8 char pertama : {template_b64[:8]}\n")
            f.write(f"8 char terakhir: {template_b64[-8:]}\n")
            f.write(f"\nHTTP Status: {status_code}\n")
            f.write(f"Response   : {response_body[:500]}\n")
            f.write(f"\n{'='*60}\n\n")
            f.write("TEMPLATE LENGKAP:\n")
            f.write(template_b64)
        print(f"[DEBUG] Laporan lengkap → {DEBUG_COMPARE_FILE}")

        # ── File 3: simpan PNG ke folder captures/ ──────────────────────────
        try:
            import base64 as _b64
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            status_tag = "OK" if status_code == 200 else f"ERR{status_code}"
            png_filename = f"capture_{timestamp}_{status_tag}.png"
            png_path = os.path.join(CAPTURES_DIR, png_filename)

            raw_bytes = _b64.b64decode(template_b64)
            with open(png_path, "wb") as f:
                f.write(raw_bytes)
            print(f"[DEBUG] PNG disimpan → {png_path}")

            # Simpan juga Base64 string-nya (.txt) — murni tanpa header
            b64_path = png_path.replace(".png", "_base64.txt")
            with open(b64_path, "w", encoding="utf-8") as f:
                f.write(template_b64)
            print(f"[DEBUG] Base64 disimpan → {b64_path}")
        except Exception as e:
            print(f"[DEBUG] Gagal simpan PNG: {e}")

    except Exception as e:
        print(f"[DEBUG] Gagal simpan debug file: {e}")


class GymAPI:
    def attend_gate_in(self, finger_template, on_success, on_error):
        def _worker():
            try:
                payload  = {"finger": finger_template}
                response = requests.post(
                    API_URL, headers=API_HEADERS,
                    json=payload, timeout=API_TIMEOUT
                )

                print(f"[API] Status: {response.status_code}")
                print(f"[API] Body  : {response.text[:300]}")

                # Selalu simpan debug info
                _save_debug(finger_template, response.status_code, response.text)

                try:
                    result = response.json()
                except ValueError:
                    on_error(f"Respons server tidak valid ({response.status_code})")
                    return

                if response.status_code == 200:
                    data        = result.get("data", {})
                    message     = result.get("message", "Gate In berhasil")
                    finger_hash = _make_finger_hash(finger_template)
                    record_gate_in(finger_hash, data)
                    on_success(data, message, finger_hash)

                elif response.status_code == 404:
                    on_error("Sidik jari tidak terdaftar")
                elif response.status_code == 401:
                    on_error("Tidak terotorisasi - cek token")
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
