#!/bin/bash
# test_capture.sh — Test apakah ./capture bisa baca jari
# Jalankan: chmod +x test_capture.sh && ./test_capture.sh

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BINARY="$SCRIPT_DIR/capture"

echo "========================================"
echo "  Test Capture URU4500"
echo "========================================"
echo ""

# Cek binary ada
if [ ! -f "$BINARY" ]; then
    echo "❌ Binary ./capture tidak ada"
    echo "   Jalankan dulu: ./build.sh"
    exit 1
fi
echo "✅ Binary ada: $BINARY"

# Cek URU4500 terdeteksi
echo ""
echo "🔍 Cek USB device..."
if lsusb | grep -i "05ba" > /dev/null 2>&1; then
    lsusb | grep -i "05ba"
    echo "✅ URU4500 terdeteksi"
else
    echo "❌ URU4500 tidak terdeteksi di lsusb!"
    echo "   Coba cabut & pasang lagi USB"
    exit 1
fi

# Jalankan capture
echo ""
echo "🖐️  Tempelkan jari ke sensor sekarang..."
echo "   (tunggu sampai ada output atau error)"
echo ""

OUTPUT=$("$BINARY" 2>/tmp/capture_stderr)
EXIT_CODE=$?
STDERR=$(cat /tmp/capture_stderr)

echo "--- stderr output ---"
echo "$STDERR"
echo "--- end ---"
echo ""

if [ $EXIT_CODE -eq 0 ] && [ -n "$OUTPUT" ]; then
    CHARS=${#OUTPUT}
    echo "✅ SUKSES! Base64 data: $CHARS karakter"
    echo "   Preview: ${OUTPUT:0:60}..."
else
    echo "❌ GAGAL (exit code: $EXIT_CODE)"
    echo "   Coba: sudo $BINARY"
fi
