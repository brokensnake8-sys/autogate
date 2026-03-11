"""
gate_in_client.py — Client untuk komunikasi dengan Flask Server di Gate In
Gate Out pakai ini untuk:
  1. Cek apakah member sudah gate in
  2. Kasih tau Gate In bahwa member sudah gate out
"""

import requests
import hashlib
from config import GATE_IN_SERVER_IP, GATE_IN_SERVER_PORT, GATE_IN_TIMEOUT


def _gate_in_url(path: str) -> str:
    return f"http://{GATE_IN_SERVER_IP}:{GATE_IN_SERVER_PORT}{path}"


def make_finger_hash(template_b64: str) -> str:
    """Buat hash yang sama seperti di Gate In."""
    return hashlib.sha256(template_b64.encode()).hexdigest()[:16]


def check_gate_in_status(finger_hash: str) -> dict:
    """
    Cek ke Gate In: apakah jari ini sudah gate in?

    Returns:
        {
          "success": True/False,
          "gated_in": True/False,
          "name": "...",
          "gate_in_time": "...",
          "error": "..." (jika gagal)
        }
    """
    try:
        resp = requests.get(
            _gate_in_url(f"/status/{finger_hash}"),
            timeout=GATE_IN_TIMEOUT
        )
        if resp.status_code == 200:
            data = resp.json()
            return {
                "success":      True,
                "gated_in":     data.get("gated_in", False),
                "name":         data.get("name", ""),
                "gate_in_time": data.get("gate_in_time", ""),
            }
        return {"success": False, "gated_in": False,
                "error": f"Gate In server error ({resp.status_code})"}

    except requests.exceptions.ConnectionError:
        return {"success": False, "gated_in": False,
                "error": f"Tidak bisa hubungi Gate In ({GATE_IN_SERVER_IP}:{GATE_IN_SERVER_PORT})\nCek koneksi WiFi!"}
    except requests.exceptions.Timeout:
        return {"success": False, "gated_in": False,
                "error": f"Gate In tidak merespons (timeout {GATE_IN_TIMEOUT}s)"}
    except Exception as e:
        return {"success": False, "gated_in": False,
                "error": f"Error: {e}"}


def notify_gate_out(finger_hash: str) -> dict:
    """
    Kasih tau Gate In bahwa member ini sudah gate out.
    Gate In akan hapus session-nya.

    Returns:
        { "success": True/False, "message": "..." }
    """
    try:
        resp = requests.post(
            _gate_in_url(f"/gate_out/{finger_hash}"),
            timeout=GATE_IN_TIMEOUT
        )
        data = resp.json()
        return {
            "success": resp.status_code == 200,
            "message": data.get("message", ""),
            "name":    data.get("name", ""),
        }
    except Exception as e:
        return {"success": False, "message": f"Gagal notif Gate In: {e}"}


def check_gate_in_alive() -> bool:
    """Cek apakah Flask server Gate In hidup."""
    try:
        resp = requests.get(
            _gate_in_url("/health"),
            timeout=3
        )
        return resp.status_code == 200
    except Exception:
        return False
