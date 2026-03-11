#!/usr/bin/env python3
"""
compare_template.py — Bandingkan template dari GUI vs template dari server

Cara pakai:
  python3 compare_template.py                          # bandingkan otomatis
  python3 compare_template.py user_finger.txt          # bandingkan dengan file server
  python3 compare_template.py server.txt gui.txt       # bandingkan 2 file manual
"""

import sys
import os
import hashlib
import base64

DIR = os.path.dirname(os.path.abspath(__file__))


def load(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def analyze(label: str, data: str):
    print(f"\n{'─'*50}")
    print(f"  {label}")
    print(f"{'─'*50}")
    print(f"  Panjang    : {len(data):,} chars")
    print(f"  8 pertama  : {data[:8]}")
    print(f"  8 terakhir : {data[-8:]}")
    print(f"  MD5        : {hashlib.md5(data.encode()).hexdigest()}")
    print(f"  SHA256     : {hashlib.sha256(data.encode()).hexdigest()[:32]}...")

    # Validasi base64 & decode PNG
    try:
        raw = base64.b64decode(data)
        print(f"  Base64 OK  : {len(raw):,} bytes decoded")
        if raw[:4] == b'\x89PNG':
            print(f"  Format     : ✅ PNG valid")
            # Cek dimensi dari PNG header
            import struct
            if len(raw) > 24:
                w, h = struct.unpack(">II", raw[16:24])
                print(f"  Dimensi    : {w} × {h} px")
        elif raw[:2] in (b'\xff\xd8', b'BM'):
            print(f"  Format     : ⚠️  JPEG/BMP (server mungkin expect PNG)")
        else:
            print(f"  Format     : ❌ Bukan PNG — bytes: {raw[:8].hex()}")
    except Exception as e:
        print(f"  Base64     : ❌ Invalid — {e}")


def compare(a: str, b: str, label_a: str, label_b: str):
    print(f"\n{'='*50}")
    print(f"  PERBANDINGAN")
    print(f"{'='*50}")

    if a == b:
        print(f"  ✅ IDENTIK — template sama persis!")
        return

    print(f"  ❌ BERBEDA")
    print(f"  Panjang {label_a}: {len(a):,}")
    print(f"  Panjang {label_b}: {len(b):,}")

    # Cari posisi pertama yang berbeda
    min_len = min(len(a), len(b))
    diff_pos = next((i for i in range(min_len) if a[i] != b[i]), min_len)
    print(f"  Beda pertama di posisi: {diff_pos}")
    if diff_pos < len(a) and diff_pos < len(b):
        start = max(0, diff_pos - 5)
        print(f"  Konteks ({label_a}): ...{a[start:diff_pos+10]}...")
        print(f"  Konteks ({label_b}): ...{b[start:diff_pos+10]}...")

    # Apakah salah satu ada newline/spasi ekstra?
    a_stripped = a.replace("\n", "").replace("\r", "").replace(" ", "")
    b_stripped = b.replace("\n", "").replace("\r", "").replace(" ", "")
    if a_stripped == b_stripped:
        print(f"\n  ⚠️  Isi SAMA tapi ada whitespace/newline berbeda!")
        print(f"  → Solusi: pastikan tidak ada \\n di tengah template")
    else:
        print(f"\n  → Template memang berbeda (scan jari berbeda / format berbeda)")


def main():
    args = sys.argv[1:]

    if len(args) == 0:
        # Mode otomatis: baca dari file debug
        gui_file    = os.path.join(DIR, "debug_last_template.txt")
        server_file = None

        # Cari file server (user_finger.txt atau sejenisnya)
        candidates = ["user_finger.txt", "server_template.txt", "finger_server.txt"]
        for c in candidates:
            p = os.path.join(DIR, c)
            if os.path.exists(p):
                server_file = p
                break

        if not os.path.exists(gui_file):
            print("❌ Belum ada debug_last_template.txt")
            print("   Jalankan main.py dulu dan tempelkan jari, lalu coba lagi.")
            return

        print(f"📂 Template GUI  : {gui_file}")
        gui_data = load(gui_file)
        analyze("GUI (capture.c output)", gui_data)

        if server_file:
            print(f"📂 Template Server: {server_file}")
            srv_data = load(server_file)
            analyze("SERVER (user_finger.txt)", srv_data)
            compare(gui_data, srv_data, "GUI", "Server")
        else:
            print("\n⚠️  File template server tidak ditemukan.")
            print("   Letakkan user_finger.txt di folder yang sama, lalu jalankan lagi:")
            print(f"   cp /path/to/user_finger.txt {DIR}/")

    elif len(args) == 1:
        gui_file    = os.path.join(DIR, "debug_last_template.txt")
        server_file = args[0]
        if not os.path.exists(gui_file):
            print("❌ Belum ada debug_last_template.txt — jalankan main.py dulu")
            return
        gui_data = load(gui_file)
        srv_data = load(server_file)
        analyze("GUI (capture.c output)", gui_data)
        analyze(f"SERVER ({os.path.basename(server_file)})", srv_data)
        compare(gui_data, srv_data, "GUI", "Server")

    elif len(args) == 2:
        a_data = load(args[0])
        b_data = load(args[1])
        analyze(args[0], a_data)
        analyze(args[1], b_data)
        compare(a_data, b_data, args[0], args[1])

    else:
        print("Usage:")
        print("  python3 compare_template.py")
        print("  python3 compare_template.py user_finger.txt")
        print("  python3 compare_template.py server.txt gui.txt")


if __name__ == "__main__":
    main()
