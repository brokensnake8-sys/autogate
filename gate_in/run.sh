#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -f "./capture" ]; then
    echo "❌ Binary ./capture tidak ada. Jalankan: ./build.sh"
    exit 1
fi

source venv/bin/activate
python3 main.py
