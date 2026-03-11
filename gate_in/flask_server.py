"""
flask_server.py — Mini HTTP Server di Gate In
Gate Out akan query server ini untuk cek status gate in member.

Endpoint:
  GET  /status/<finger_hash>  → cek apakah sudah gate in
  POST /gate_out/<finger_hash> → hapus session setelah gate out
  GET  /sessions              → lihat semua session aktif (debug)
  GET  /health                → cek server hidup
"""

from flask import Flask, jsonify
from session_store import is_gated_in, get_session, record_gate_out, get_all_sessions
from config import FLASK_HOST, FLASK_PORT
import threading
import logging

# Matikan log Flask yang berisik
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "gate_in_server"}), 200


@app.route("/status/<finger_hash>", methods=["GET"])
def check_status(finger_hash):
    """Gate Out tanya: 'Apakah jari ini sudah gate in?'"""
    gated = is_gated_in(finger_hash)
    session = get_session(finger_hash) if gated else {}
    return jsonify({
        "gated_in":     gated,
        "name":         session.get("name", ""),
        "gate_in_time": session.get("gate_in_time", ""),
        "date":         session.get("date", ""),
    }), 200


@app.route("/gate_out/<finger_hash>", methods=["POST"])
def do_gate_out(finger_hash):
    """Gate Out kasih tau Gate In bahwa member sudah keluar."""
    if not is_gated_in(finger_hash):
        return jsonify({
            "success": False,
            "message": "Member belum gate in hari ini"
        }), 404

    session = get_session(finger_hash)
    record_gate_out(finger_hash)
    return jsonify({
        "success":      True,
        "message":      "Gate out berhasil dicatat",
        "name":         session.get("name", ""),
        "gate_in_time": session.get("gate_in_time", ""),
    }), 200


@app.route("/sessions", methods=["GET"])
def all_sessions():
    """Debug: lihat semua session aktif."""
    return jsonify(get_all_sessions()), 200


def start_flask_server():
    """Jalankan Flask di thread terpisah agar tidak block GUI."""
    t = threading.Thread(
        target=lambda: app.run(
            host=FLASK_HOST,
            port=FLASK_PORT,
            debug=False,
            use_reloader=False
        ),
        daemon=True
    )
    t.start()
    print(f"[FlaskServer] Running on {FLASK_HOST}:{FLASK_PORT}")
    return t
