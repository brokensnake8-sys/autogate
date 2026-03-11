# ============================================================
# CONFIG GATE IN — Edit file ini untuk ubah setting
# ============================================================
import os

_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Binary C (hasil compile capture.c) ─────────────────────
CAPTURE_BINARY = os.path.join(_DIR, "capture")

# ============================================================
# ★ API SERVER HALORAGA ★
# ============================================================
API_URL = "https://machine.haloraga.com/api/v1/attendance-via-finger"
API_HEADERS = {
    "Content-Type": "application/json",
    # "Authorization": "Bearer ISI_TOKEN_DISINI",
}
API_TIMEOUT = 30

# ============================================================
# ★ FLASK MINI SERVER (untuk Gate Out tanya status) ★
# ============================================================
FLASK_HOST = "0.0.0.0"   # dengarkan semua interface
FLASK_PORT = 5000         # port yang digunakan Gate Out untuk tanya

# ============================================================
# ★ GPIO RELAY ★
# GPIO 17 = Pin 11 pada board Raspberry Pi
# ============================================================
RELAY_GPIO_PIN    = 17     # ← ubah jika pakai pin lain
RELAY_ACTIVE_LOW  = True   # True = relay module active LOW (umum)
RELAY_OPEN_MS     = 3000   # berapa milidetik relay terbuka (3 detik)

# ============================================================
# ★ SCAN TIMING ★
# ============================================================
SCAN_TIMEOUT_SECONDS  = 60
AUTO_RESET_SUCCESS_MS = 7000
AUTO_RESET_ERROR_MS   = 5000

# ============================================================
# ★ GUI ★
# ============================================================
WINDOW_TITLE  = "GATE IN — Absensi Masuk"
WINDOW_WIDTH  = 800
WINDOW_HEIGHT = 480
FULLSCREEN    = True

# ── Warna tema (HIJAU untuk Gate In) ─────────────────────
COLOR_BG        = "#0d1f0d"
COLOR_HEADER_BG = "#122212"
COLOR_ACCENT    = "#4CAF50"   # hijau
COLOR_SUCCESS   = "#69F0AE"
COLOR_ERROR     = "#FF5252"
COLOR_SENDING   = "#00B4D8"
COLOR_SCANNING  = "#FFD700"
COLOR_TEXT      = "#FFFFFF"
COLOR_SUBTEXT   = "#90A890"
COLOR_LOG_BG    = "#0a170a"
COLOR_LOG_ERROR = "#FF6B6B"
COLOR_LOG_OK    = "#69F0AE"
COLOR_LOG_INFO  = "#80CBC4"

ANIM_INTERVAL_MS = 300
LOG_MAX_LINES    = 50
