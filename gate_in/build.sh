#!/bin/bash
# build.sh — Compile capture.c menggunakan libfprint-2
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$SCRIPT_DIR/capture.c"
OUT="$SCRIPT_DIR/capture"

echo "🔍 Memeriksa dependensi..."

# ── Auto-install jika belum ada ──────────────────────────────
install_if_missing() {
    if ! dpkg -s "$1" &>/dev/null; then
        echo "   ⬇️  Install $1..."
        sudo apt-get install -y "$1" -q
    else
        echo "   ✅ $1 sudah terinstall"
    fi
}

install_if_missing libfprint-2-dev
install_if_missing libglib2.0-dev
install_if_missing libpng-dev
install_if_missing pkg-config
install_if_missing gcc

# ── Verifikasi header ada ────────────────────────────────────
HEADER=""
for path in \
    /usr/include/libfprint-2/fprint.h \
    /usr/local/include/libfprint-2/fprint.h; do
    if [ -f "$path" ]; then
        HEADER="$path"
        break
    fi
done

if [ -z "$HEADER" ]; then
    echo "❌ Header libfprint-2/fprint.h tidak ditemukan!"
    echo "   Coba manual: sudo apt install libfprint-2-dev"
    find /usr/include /usr/local/include -name "fprint.h" 2>/dev/null | head -5
    exit 1
fi
echo "   ✅ Header: $HEADER"

# ── Verifikasi pkg-config ────────────────────────────────────
if ! pkg-config --exists libfprint-2; then
    echo "❌ pkg-config tidak menemukan libfprint-2"
    echo "   Coba: sudo apt install libfprint-2-dev"
    exit 1
fi
echo "   ✅ pkg-config: $(pkg-config --modversion libfprint-2)"
echo "   ✅ libpng    : $(pkg-config --modversion libpng 2>/dev/null || echo 'ok')"

# ── Compile ──────────────────────────────────────────────────
echo ""
echo "🔨 Compiling $SRC → $OUT ..."
gcc "$SRC" -o "$OUT" \
    $(pkg-config --cflags --libs libfprint-2 glib-2.0) \
    -lpng -lm -Wall -O2

chmod +x "$OUT"
echo ""
echo "✅ Build berhasil: $OUT"
echo ""
echo "📋 Test jalankan (tempelkan jari ke sensor):"
echo "   $OUT"
