#!/bin/bash
# autostart.sh — Setup agar app otomatis jalan saat RPi hidup
# Jalankan: chmod +x autostart.sh && ./autostart.sh

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_PATH="$SCRIPT_DIR/run.sh"
SERVICE_NAME="fingerprint-gym"

echo "========================================"
echo "  Setup Autostart Fingerprint Gym"
echo "========================================"

# ── Metode 1: systemd service (direkomendasikan) ──────────
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
USER_NAME=$(whoami)

echo ""
echo "📋 Membuat systemd service..."

sudo tee "$SERVICE_FILE" > /dev/null << SVCEOF
[Unit]
Description=Fingerprint Gym Machine
After=graphical.target
Wants=graphical.target

[Service]
Type=simple
User=${USER_NAME}
WorkingDirectory=${SCRIPT_DIR}
Environment=DISPLAY=:0
Environment=XAUTHORITY=/home/${USER_NAME}/.Xauthority
ExecStartPre=/bin/sleep 5
ExecStart=${SCRIPT_DIR}/run.sh
Restart=always
RestartSec=5

[Install]
WantedBy=graphical.target
SVCEOF

sudo systemctl daemon-reload
sudo systemctl enable ${SERVICE_NAME}
sudo systemctl start ${SERVICE_NAME}

echo ""
echo "========================================"
echo "  ✅ Autostart terpasang!"
echo "========================================"
echo ""
echo "📋 Perintah berguna:"
echo "   Status:  sudo systemctl status ${SERVICE_NAME}"
echo "   Stop:    sudo systemctl stop ${SERVICE_NAME}"
echo "   Restart: sudo systemctl restart ${SERVICE_NAME}"
echo "   Log:     sudo journalctl -u ${SERVICE_NAME} -f"
echo "   Hapus:   sudo systemctl disable ${SERVICE_NAME}"
echo ""
