#!/usr/bin/env python3
"""
fetch_server_template.py — Ambil template sidik jari yang tersimpan di server
dan bandingkan dengan hasil capture GUI.

Cara pakai:
  # Tempel jari dulu ke sensor, simpan hasilnya:
  python3 fetch_server_template.py --capture

  # Atau bandingkan langsung dengan file user_finger.txt dari server:
  python3 fetch_server_template.py --file /path/to/user_finger.txt

  # Paste isi user_finger.txt langsung lewat stdin:
  python3 fetch_server_template.py --stdin
"""

import sys
import os
import hashlib
import base64
import struct

DIR = os.path.dirname(os.path.abspath(__file__))
GUI_TEMPLATE_FILE = os.path.join(DIR, "debug_last_template.txt")


def load_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def analyze(label: str, data: str):
    print(f"\n{'─'*55}")
    print(f"  {label}")
    print(f"{'─'*55}")
    print(f"  Panjang      : {len(data):,} chars")
    print(f"  8 pertama    : {data[:8]}")
    print(f"  8 terakhir   : {data[-8:]}")
    print(f"  MD5          : {hashlib.md5(data.encode()).hexdigest()}")

    try:
        raw = base64.b64decode(data)
        print(f"  Decoded size : {len(raw):,} bytes")
        if raw[:4] == b'\x89PNG':
            w, h = struct.unpack(">II", raw[16:24])
            print(f"  Format       : ✅ PNG  —  {w} × {h} px")
        else:
            print(f"  Format       : ❌ Bukan PNG  (bytes: {raw[:8].hex()})")
    except Exception as e:
        print(f"  Base64       : ❌ Invalid — {e}")


def compare(a: str, b: str, la: str, lb: str):
    print(f"\n{'='*55}")
    print(f"  HASIL PERBANDINGAN")
    print(f"{'='*55}")

    if a == b:
        print(f"  ✅ IDENTIK — template GUI sama persis dengan server!")
        return

    # Cek jika hanya berbeda whitespace/newline
    a2 = a.replace("\n","").replace("\r","").replace(" ","")
    b2 = b.replace("\n","").replace("\r","").replace(" ","")
    if a2 == b2:
        print(f"  ⚠️  ISI SAMA — tapi ada perbedaan whitespace/newline!")
        print(f"  → Ini bisa menyebabkan matching gagal di server.")
        print(f"  → Pastikan tidak ada \\n di tengah template sebelum dikirim.")
        return

    print(f"  ❌ BERBEDA — template tidak sama")
    print(f"  Panjang {la:6}: {len(a):,} chars")
    print(f"  Panjang {lb:6}: {len(b):,} chars")

    # Cari posisi pertama berbeda
    mn = min(len(a), len(b))
    pos = next((i for i in range(mn) if a[i] != b[i]), mn)
    print(f"\n  Pertama beda di posisi: {pos:,}")
    s = max(0, pos-10)
    print(f"  {la:6}: ...{repr(a[s:pos+15])}...")
    print(f"  {lb:6}: ...{repr(b[s:pos+15])}...")

    print(f"""
  KEMUNGKINAN PENYEBAB:
  1. Sidik jari belum di-enroll ke server dengan format PNG
     → Server menyimpan format lama (raw bytes), GUI kirim PNG baru
  2. Capture menghasilkan gambar berbeda tiap scan (normal)
     → Server pakai algoritma matching (bukan compare string)
     → Jika server 404, berarti belum di-enroll sama sekali
  3. Ada newline/padding berbeda
     → Cek: python3 -c "print(repr(open('debug_last_template.txt').read()[-20:]))"
""")


def main():
    args = sys.argv[1:]

    if not os.path.exists(GUI_TEMPLATE_FILE):
        print("❌ Belum ada debug_last_template.txt")
        print("   Jalankan main.py dulu dan tempelkan jari ke sensor.")
        sys.exit(1)

    gui_data = load_file(GUI_TEMPLATE_FILE)
    analyze("GUI  (hasil capture.c → PNG base64)", gui_data)

    if "--stdin" in args or (not args):
        # Cek apakah ada user_finger.txt di folder
        candidates = [
            os.path.join(DIR, "user_finger.txt"),
            os.path.join(DIR, "server_template.txt"),
            os.path.expanduser("~/user_finger.txt"),
        ]
        found = next((p for p in candidates if os.path.exists(p)), None)

        if found:
            srv_data = load_file(found)
            analyze(f"SERVER ({os.path.basename(found)})", srv_data)
            compare(gui_data, srv_data, "GUI", "SRV")
        else:
            print("\n" + "="*55)
            print("  CARA DAPAT TEMPLATE SERVER")
            print("="*55)
            print("""
  Opsi A — Paste langsung ke terminal:
    python3 fetch_server_template.py --paste

  Opsi B — Salin file dari server/komputer lain:
    scp user@server:/path/user_finger.txt ~/pastibisa/yareeeuun/gate_in/
    python3 fetch_server_template.py

  Opsi C — Jika template ada di database, minta admin export
    ke file .txt lalu letakkan di folder gate_in/

  ATAU — cukup lihat 8 karakter pertama & panjang di atas.
  Jika GUI output: iVBORw0K dan panjang ~95k chars
  → Format sudah benar PNG base64
  → Jika server masih 404, berarti sidik jari BELUM di-enroll
    ke server dengan format PNG (perlu enroll ulang)
""")

    elif "--paste" in args:
        print("\nPaste isi template server di bawah ini,")
        print("tekan ENTER lalu Ctrl+D (Linux) atau Ctrl+Z Enter (Windows):\n")
        try:
            srv_data = sys.stdin.read().strip()
        except KeyboardInterrupt:
            print("\nDibatalkan.")
            return
        # Simpan
        srv_file = os.path.join(DIR, "user_finger.txt")
        with open(srv_file, "w") as f:
            f.write(srv_data)
        print(f"Tersimpan → {srv_file}")
        analyze("SERVER (paste)", srv_data)
        compare(gui_data, srv_data, "GUI", "SRV")

    elif "--file" in args:
        idx = args.index("--file")
        if idx + 1 >= len(args):
            print("❌ Tambahkan path file setelah --file")
            return
        path = args[idx + 1]
        srv_data = load_file(path)
        analyze(f"SERVER ({os.path.basename(path)})", srv_data)
        compare(gui_data, srv_data, "GUI", "SRV")

    else:
        # Argumen pertama dianggap path file
        path = args[0]
        if not os.path.exists(path):
            print(f"❌ File tidak ditemukan: {path}")
            return
        srv_data = load_file(path)
        analyze(f"SERVER ({os.path.basename(path)})", srv_data)
        compare(gui_data, srv_data, "GUI", "SRV")


if __name__ == "__main__":
    main()
