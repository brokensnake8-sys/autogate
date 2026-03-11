# ============================================================
# CONFIG GATE OUT — Edit file ini untuk ubah setting
# ============================================================
import os

_DIR = os.path.dirname(os.path.abspath(__file__))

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
# ★ GATE IN SERVER ADDRESS ★
# PENTING: Ganti dengan IP Raspberry Pi Gate In kamu!
# Cara cek IP Gate In RPi: ketik "hostname -I" di terminal Gate In
# ============================================================
GATE_IN_SERVER_IP   = "192.168.1.101"   # ← GANTI INI dengan IP RPi Gate In
GATE_IN_SERVER_PORT = 5000
GATE_IN_TIMEOUT     = 5    # detik timeout cek ke Gate In

# ============================================================
# ★ GPIO RELAY ★
# ============================================================
RELAY_GPIO_PIN   = 17
RELAY_ACTIVE_LOW = True
RELAY_OPEN_MS    = 3000

# ============================================================
# ★ SCAN TIMING ★
# ============================================================
SCAN_TIMEOUT_SECONDS  = 60
AUTO_RESET_SUCCESS_MS = 7000
AUTO_RESET_ERROR_MS   = 5000

# ============================================================
# ★ GUI ★
# ============================================================
WINDOW_TITLE  = "GATE OUT — Absensi Keluar"
WINDOW_WIDTH  = 800
WINDOW_HEIGHT = 480
FULLSCREEN    = True

# ── Warna tema (BIRU untuk Gate Out) ─────────────────────
COLOR_BG        = "#0d1525"
COLOR_HEADER_BG = "#101e35"
COLOR_ACCENT    = "#2196F3"   # biru
COLOR_SUCCESS   = "#64B5F6"
COLOR_ERROR     = "#FF5252"
COLOR_SENDING   = "#00B4D8"
COLOR_SCANNING  = "#FFD700"
COLOR_TEXT      = "#FFFFFF"
COLOR_SUBTEXT   = "#8090A8"
COLOR_LOG_BG    = "#0a1020"
COLOR_LOG_ERROR = "#FF6B6B"
COLOR_LOG_OK    = "#64B5F6"
COLOR_LOG_INFO  = "#80CBC4"

ANIM_INTERVAL_MS = 300
LOG_MAX_LINES    = 50
