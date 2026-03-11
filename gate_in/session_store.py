"""
session_store.py — Penyimpanan status Gate In (in-memory + file backup)
Menyimpan siapa saja yang sudah Gate In hari ini.
Gate Out akan tanya ke Flask server yang baca store ini.
"""

import json
import os
import threading
from datetime import datetime

_LOCK       = threading.Lock()
_SESSIONS   = {}   # { finger_hash: { "name": ..., "gate_in_time": ... } }
_BACKUP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sessions.json")


def _load_from_file():
    """Load sessions dari file backup saat startup."""
    global _SESSIONS
    if os.path.exists(_BACKUP_FILE):
        try:
            with open(_BACKUP_FILE, "r") as f:
                data = json.load(f)
            today = datetime.now().strftime("%Y-%m-%d")
            # Hanya load session hari ini
            _SESSIONS = {k: v for k, v in data.items()
                         if v.get("date") == today}
        except Exception:
            _SESSIONS = {}


def _save_to_file():
    """Simpan sessions ke file backup."""
    try:
        with open(_BACKUP_FILE, "w") as f:
            json.dump(_SESSIONS, f, indent=2)
    except Exception:
        pass


# Load saat modul diimport
_load_from_file()


def record_gate_in(finger_hash: str, member_data: dict):
    """Catat bahwa member sudah Gate In."""
    with _LOCK:
        _SESSIONS[finger_hash] = {
            "name":        member_data.get("name", "?"),
            "packet":      member_data.get("packet", "?"),
            "expDate":     member_data.get("expDate", "?"),
            "location":    member_data.get("location", "-"),
            "gate_in_time": datetime.now().strftime("%H:%M:%S"),
            "date":        datetime.now().strftime("%Y-%m-%d"),
        }
        _save_to_file()


def record_gate_out(finger_hash: str):
    """Hapus session setelah Gate Out."""
    with _LOCK:
        _SESSIONS.pop(finger_hash, None)
        _save_to_file()


def is_gated_in(finger_hash: str) -> bool:
    """Cek apakah member sudah Gate In hari ini."""
    with _LOCK:
        today = datetime.now().strftime("%Y-%m-%d")
        session = _SESSIONS.get(finger_hash)
        if session and session.get("date") == today:
            return True
        return False


def get_session(finger_hash: str) -> dict:
    """Ambil data session member."""
    with _LOCK:
        return _SESSIONS.get(finger_hash, {})


def get_all_sessions() -> dict:
    """Ambil semua session aktif (untuk debug)."""
    with _LOCK:
        return dict(_SESSIONS)


def clear_old_sessions():
    """Bersihkan session dari hari sebelumnya."""
    with _LOCK:
        today = datetime.now().strftime("%Y-%m-%d")
        old_keys = [k for k, v in _SESSIONS.items()
                    if v.get("date") != today]
        for k in old_keys:
            del _SESSIONS[k]
        _save_to_file()
