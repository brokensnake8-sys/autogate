#!/bin/bash
# setup.sh — Setup lengkap Fingerprint Gym Machine
set -e
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "========================================"
echo "  Fingerprint Gym Machine - Setup"
echo "========================================"

# ── 1. Update apt ─────────────────────────────────────────
echo ""
echo "📦 [1/4] Update package list..."
sudo apt-get update -q

# ── 2. Install semua dependensi ───────────────────────────
echo ""
echo "📦 [2/4] Install dependensi..."
sudo apt-get install -y \
    libfprint-2-dev \
    libfprint-2-2 \
    libglib2.0-dev \
    python3-tk \
    python3-pip \
    python3-venv \
    gcc \
    pkg-config \
    fprintd

# ── 3. udev rules (akses USB tanpa sudo) ─────────────────
echo ""
echo "🔧 [3/4] Setup udev rules untuk URU4500..."
sudo tee /etc/udev/rules.d/60-uru4500.rules > /dev/null << 'UDEV'
SUBSYSTEM=="usb", ATTRS{idVendor}=="05ba", ATTRS{idProduct}=="000a", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTRS{idVendor}=="05ba", ATTRS{idProduct}=="0007", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="usb", ATTRS{idVendor}=="05ba", ATTRS{idProduct}=="0008", MODE="0666", GROUP="plugdev"
UDEV
sudo udevadm control --reload-rules
sudo udevadm trigger
sudo usermod -aG plugdev "$USER" 2>/dev/null || true
echo "✅ udev rules OK"

# ── 4. Compile C binary ───────────────────────────────────
echo ""
echo "🔨 [4/4] Compile capture.c..."
cd "$SCRIPT_DIR"
chmod +x build.sh
./build.sh

# ── Python venv ───────────────────────────────────────────
echo ""
echo "🐍 Setup Python virtualenv..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip -q
pip install requests -q
deactivate

echo ""
echo "========================================"
echo "  ✅ Setup SELESAI!"
echo "========================================"
echo ""
echo "⚠️  Jalankan: newgrp plugdev"
echo "   lalu:     ./run.sh"
echo ""
