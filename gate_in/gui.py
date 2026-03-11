"""
gui.py — GUI Gate In (tema HIJAU) — URU4500 with live fingerprint image preview
"""

import tkinter as tk
import subprocess
import threading
import base64
import io
from datetime import datetime
from config import *

try:
    from PIL import Image, ImageTk, ImageOps, ImageFilter
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


# ── WiFi info ────────────────────────────────────────────────
def _get_wifi_info():
    try:
        ssid = subprocess.check_output(
            ["iwgetid", "-r"], stderr=subprocess.DEVNULL, timeout=3
        ).decode().strip() or "--"
    except Exception:
        ssid = "--"
    try:
        ip_raw = subprocess.check_output(
            ["hostname", "-I"], stderr=subprocess.DEVNULL, timeout=3
        ).decode().strip()
        ip = ip_raw.split()[0] if ip_raw else "--"
    except Exception:
        ip = "--"
    return ssid, ip


# ── Canvas sidik jari (animasi idle, lalu tampil gambar scan) ─
class FingerprintCanvas(tk.Canvas):
    RING_RADII = [68, 54, 41, 29, 18, 8]
    SIZE = 170

    def __init__(self, parent, **kwargs):
        super().__init__(parent, width=self.SIZE, height=self.SIZE,
                         bg=COLOR_BG, highlightthickness=0, **kwargs)
        self._anim_running = False
        self._anim_step = 0
        self._photo = None   # keep reference to avoid GC
        self.show_rings(COLOR_ACCENT)

    # ── Gambar ring (mode idle/animasi) ──────────────────────
    def show_rings(self, color):
        self.delete("all")
        cx = cy = self.SIZE // 2
        for i, r in enumerate(self.RING_RADII):
            self.create_oval(cx-r, cy-r, cx+r, cy+r,
                             outline=color, width=3 if i < 4 else 2)
        self.create_oval(cx-5, cy-5, cx+5, cy+5, fill=color, outline="")

    # ── Tampilkan gambar sidik jari dari base64 raw grayscale ─
    def show_image(self, b64_data: str):
        """Decode base64 → raw grayscale bytes → tampilkan sebagai gambar."""
        if not PIL_AVAILABLE:
            self.show_rings(COLOR_SUCCESS)
            return
        try:
            raw = base64.b64decode(b64_data)
            # coba decode sebagai PNG/gambar standar dulu
            img = Image.open(io.BytesIO(raw)).convert("L")
        except Exception:
            try:
                # jika raw grayscale murni (bukan PNG), fallback ring
                self.show_rings(COLOR_SUCCESS)
                return
            except Exception:
                self.show_rings(COLOR_SUCCESS)
                return

        # Resize ke canvas size, enhance kontras
        img = img.resize((self.SIZE, self.SIZE), Image.LANCZOS)
        img = ImageOps.autocontrast(img)

        # Tint hijau: buat RGB dan warnai
        img_rgb = Image.merge("RGB", (
            Image.new("L", img.size, 0),   # R = 0
            img,                            # G = grayscale
            Image.new("L", img.size, 0),   # B = 0
        ))

        self._photo = ImageTk.PhotoImage(img_rgb)
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=self._photo)
        # border hijau
        self.create_rectangle(0, 0, self.SIZE-1, self.SIZE-1,
                               outline=COLOR_SUCCESS, width=2)

    def draw(self, color):
        self.show_rings(color)

    def start_animation(self):
        self._anim_running = True
        self._anim_step = 0
        self._photo = None
        self._animate()

    def stop_animation(self):
        self._anim_running = False

    def _animate(self):
        if not self._anim_running:
            return
        colors = [COLOR_ACCENT, "#A5D6A7", COLOR_SCANNING, "#A5D6A7", COLOR_ACCENT]
        self.show_rings(colors[self._anim_step % len(colors)])
        self._anim_step += 1
        self.after(ANIM_INTERVAL_MS, self._animate)


# ── Badge info sidik jari (ukuran + waktu scan) ──────────────
class FingerInfoBadge(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLOR_BG, **kwargs)
        self._size_var = tk.StringVar(value="")
        self._time_var = tk.StringVar(value="")
        tk.Label(self, textvariable=self._size_var,
                 font=("Courier", 8), fg="#4CAF50",
                 bg=COLOR_BG).pack()
        tk.Label(self, textvariable=self._time_var,
                 font=("Arial", 7), fg=COLOR_SUBTEXT,
                 bg=COLOR_BG).pack()

    def update(self, size_chars: int):
        kb = size_chars * 3 / 4 / 1024  # approx decoded size
        self._size_var.set(f"📄 {size_chars:,} chars  (~{kb:.1f} KB)")
        self._time_var.set(f"🕐 {datetime.now().strftime('%H:%M:%S')}")

    def clear(self):
        self._size_var.set("")
        self._time_var.set("")


# ── Kartu hasil absensi ──────────────────────────────────────
class ResultCard(tk.Frame):
    FIELDS = [
        ("👤 Nama",     "name"),
        ("📦 Paket",    "packet"),
        ("📅 Exp Date", "expDate"),
        ("📍 Lokasi",   "location"),
        ("🕐 Gate In",  "clockIn"),
    ]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLOR_HEADER_BG, padx=14, pady=12, **kwargs)
        self._vars = {}
        self._build()

    def _build(self):
        tk.Label(self, text="DETAIL ABSENSI",
                 font=("Arial", 9, "bold"),
                 fg=COLOR_SUBTEXT, bg=COLOR_HEADER_BG).pack(anchor="w")
        tk.Frame(self, height=1, bg="#2a4a2a").pack(fill="x", pady=(3, 8))
        for label, key in self.FIELDS:
            row = tk.Frame(self, bg=COLOR_HEADER_BG)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, width=13, anchor="w",
                     font=("Arial", 10), fg=COLOR_SUBTEXT,
                     bg=COLOR_HEADER_BG).pack(side="left")
            tk.Label(row, text="—", font=("Arial", 10),
                     fg="#2a4a2a", bg=COLOR_HEADER_BG).pack(side="left")
            var = tk.StringVar(value="  -")
            self._vars[key] = var
            tk.Label(row, textvariable=var, anchor="w",
                     font=("Arial", 11, "bold"),
                     fg=COLOR_TEXT, bg=COLOR_HEADER_BG).pack(
                         side="left", fill="x", expand=True, padx=(4, 0))

    def update_data(self, data: dict):
        for key, var in self._vars.items():
            val = data.get(key, "-") or "-"
            var.set(f"  {val}")
        now = datetime.now().strftime("%H:%M:%S")
        self._vars["clockIn"].set(f"  {data.get('clockIn', now) or now}")

    def clear(self):
        for var in self._vars.values():
            var.set("  -")


# ── Log panel ─────────────────────────────────────────────────
class LogPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLOR_LOG_BG, **kwargs)
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=COLOR_LOG_BG)
        hdr.pack(fill="x", padx=8, pady=(5, 2))
        tk.Label(hdr, text="📋 LOG AKTIVITAS",
                 font=("Arial", 8, "bold"),
                 fg=COLOR_SUBTEXT, bg=COLOR_LOG_BG).pack(side="left")
        tk.Button(hdr, text="🗑 Clear",
                  font=("Arial", 7), fg=COLOR_SUBTEXT, bg=COLOR_LOG_BG,
                  relief="flat", cursor="hand2",
                  command=self.clear_log).pack(side="right")

        wrap = tk.Frame(self, bg=COLOR_LOG_BG)
        wrap.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        sb = tk.Scrollbar(wrap, bg=COLOR_LOG_BG, troughcolor=COLOR_LOG_BG,
                          highlightthickness=0, width=8)
        sb.pack(side="right", fill="y")

        self._text = tk.Text(
            wrap, height=5, bg=COLOR_LOG_BG, fg=COLOR_LOG_INFO,
            font=("Courier", 9), relief="flat",
            state="disabled", wrap="word", padx=8, pady=4,
            yscrollcommand=sb.set)
        self._text.pack(side="left", fill="both", expand=True)
        sb.config(command=self._text.yview)

        for tag, fg in [("ERROR", COLOR_LOG_ERROR), ("SUCCESS", COLOR_LOG_OK),
                        ("INFO", COLOR_LOG_INFO), ("WARN", "#FFCC00"),
                        ("TIME", "#446644")]:
            self._text.tag_config(tag, foreground=fg)

    def log(self, message: str, level: str = "INFO"):
        self._text.config(state="normal")
        now = datetime.now().strftime("%H:%M:%S")
        self._text.insert("end", f"[{now}] ", "TIME")
        prefix = {"INFO": "ℹ ", "SUCCESS": "✅ ",
                  "ERROR": "❌ ", "WARN": "⚠ "}.get(level, "")
        self._text.insert("end", f"{prefix}{message}\n", level)
        lines = int(self._text.index("end-1c").split(".")[0])
        if lines > LOG_MAX_LINES:
            self._text.delete("1.0", f"{lines - LOG_MAX_LINES}.0")
        self._text.see("end")
        self._text.config(state="disabled")

    def clear_log(self):
        self._text.config(state="normal")
        self._text.delete("1.0", "end")
        self._text.config(state="disabled")


# ── Main Window ───────────────────────────────────────────────
class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self.root.configure(bg=COLOR_BG)
        if FULLSCREEN:
            self.root.attributes("-fullscreen", True)
        else:
            self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self._build_ui()
        self._update_clock()
        threading.Thread(target=self._load_wifi, daemon=True).start()

    # ── WiFi ──────────────────────────────────────────────────
    def _load_wifi(self):
        ssid, ip = _get_wifi_info()
        self.root.after(0, lambda: self._wifi_var.set(f"📶 {ssid}   🌐 {ip}"))

    def refresh_wifi(self):
        self._wifi_var.set("📶 memuat...")
        threading.Thread(target=self._load_wifi, daemon=True).start()

    # ── Build UI ──────────────────────────────────────────────
    def _build_ui(self):
        # ── Header ──────────────────────────────────────────
        hdr = tk.Frame(self.root, bg=COLOR_HEADER_BG, pady=7)
        hdr.pack(fill="x")

        # Tombol CLOSE
        tk.Button(
            hdr, text="✕  CLOSE",
            font=("Arial", 9, "bold"),
            fg="white", bg="#8B0000",
            activebackground="#B22222", activeforeground="white",
            relief="flat", padx=10, pady=4,
            cursor="hand2",
            command=self._on_close
        ).pack(side="left", padx=(8, 6))

        # Badge GATE IN
        badge = tk.Frame(hdr, bg=COLOR_ACCENT, padx=10, pady=4)
        badge.pack(side="left", padx=2)
        tk.Label(badge, text="▶  GATE IN",
                 font=("Arial", 11, "bold"),
                 fg="white", bg=COLOR_ACCENT).pack()

        tk.Label(hdr, text="GYM MACHINE",
                 font=("Arial", 17, "bold"),
                 fg=COLOR_ACCENT, bg=COLOR_HEADER_BG).pack(side="left", padx=10)

        # Kanan: jam + wifi
        right_hdr = tk.Frame(hdr, bg=COLOR_HEADER_BG)
        right_hdr.pack(side="right", padx=10)

        self._clock_label = tk.Label(
            right_hdr, text="", font=("Arial", 11, "bold"),
            fg=COLOR_TEXT, bg=COLOR_HEADER_BG)
        self._clock_label.pack(anchor="e")

        wifi_row = tk.Frame(right_hdr, bg=COLOR_HEADER_BG)
        wifi_row.pack(anchor="e", pady=(2, 0))
        self._wifi_var = tk.StringVar(value="📶 memuat...")
        tk.Label(wifi_row, textvariable=self._wifi_var,
                 font=("Arial", 8), fg="#69F0AE",
                 bg=COLOR_HEADER_BG).pack(side="left")
        tk.Button(wifi_row, text=" ↻ ",
                  font=("Arial", 8), fg=COLOR_SUBTEXT,
                  bg=COLOR_HEADER_BG, relief="flat", cursor="hand2",
                  command=self.refresh_wifi).pack(side="left", padx=(6, 0))

        # ── Divider ──────────────────────────────────────────
        tk.Frame(self.root, height=1, bg="#1e3e1e").pack(fill="x")

        # ── Baris tengah ────────────────────────────────────
        mid = tk.Frame(self.root, bg=COLOR_BG)
        mid.pack(fill="x", padx=10, pady=8)

        # --- Kolom kiri: gambar sidik jari + status ---
        left = tk.Frame(mid, bg=COLOR_BG)
        left.pack(side="left", anchor="n", padx=(0, 6))

        # Frame canvas dengan border
        canvas_border = tk.Frame(left, bg=COLOR_ACCENT, padx=2, pady=2)
        canvas_border.pack()
        self._fp_canvas = FingerprintCanvas(canvas_border)
        self._fp_canvas.pack()

        # Info badge (size + waktu)
        self._finger_badge = FingerInfoBadge(left)
        self._finger_badge.pack(pady=(4, 0))

        # Status text
        self._status_var = tk.StringVar(value="👆 Tempelkan Jari")
        self._status_label = tk.Label(
            left, textvariable=self._status_var,
            font=("Arial", 11, "bold"),
            fg=COLOR_SCANNING, bg=COLOR_BG, wraplength=180)
        self._status_label.pack(pady=(6, 0))

        self._substatus_var = tk.StringVar(value="Menginisialisasi...")
        tk.Label(left, textvariable=self._substatus_var,
                 font=("Arial", 9), fg=COLOR_SUBTEXT,
                 bg=COLOR_BG, wraplength=180).pack(pady=(1, 0))

        # --- Kolom kanan: detail absensi ---
        self._result_card = ResultCard(mid)
        self._result_card.pack(side="left", fill="both",
                               expand=True, anchor="n")

        # ── Relay + tombol ───────────────────────────────────
        ctrl = tk.Frame(self.root, bg=COLOR_BG)
        ctrl.pack(fill="x", padx=10, pady=4)

        relay_frame = tk.Frame(ctrl, bg=COLOR_BG)
        relay_frame.pack(side="left")
        tk.Label(relay_frame, text="🔌 Relay:",
                 font=("Arial", 10), fg=COLOR_SUBTEXT, bg=COLOR_BG).pack(side="left")
        self._relay_var = tk.StringVar(value="⬛  TUTUP")
        self._relay_label = tk.Label(
            relay_frame, textvariable=self._relay_var,
            font=("Arial", 10, "bold"), fg=COLOR_ERROR, bg=COLOR_BG)
        self._relay_label.pack(side="left", padx=6)

        btn_frame = tk.Frame(ctrl, bg=COLOR_BG)
        btn_frame.pack(side="right")
        self._scan_btn = tk.Button(
            btn_frame, text="📷  SCAN",
            font=("Arial", 11, "bold"),
            fg="white", bg=COLOR_ACCENT,
            activebackground="#388E3C", activeforeground="white",
            relief="flat", padx=20, pady=6, cursor="hand2")
        self._scan_btn.pack(side="left", padx=5)
        self._reset_btn = tk.Button(
            btn_frame, text="↺  Reset",
            font=("Arial", 10), fg="#90A890", bg="#1a3a1a",
            activebackground="#1e4a1e", relief="flat",
            padx=12, pady=6, cursor="hand2")
        self._reset_btn.pack(side="left", padx=5)

        # ── Log ──────────────────────────────────────────────
        tk.Frame(self.root, height=1, bg="#1e3e1e").pack(fill="x", padx=0)
        self._log_panel = LogPanel(self.root)
        self._log_panel.pack(fill="both", expand=True)

    # ── Close ─────────────────────────────────────────────────
    def _on_close(self):
        import tkinter.messagebox as mb
        if mb.askyesno("Konfirmasi", "Tutup aplikasi Gate In?",
                       icon="warning", parent=self.root):
            self.root.destroy()

    # ── Clock ─────────────────────────────────────────────────
    def _update_clock(self):
        self._clock_label.config(
            text=datetime.now().strftime("%d/%m/%Y   %H:%M:%S"))
        self.root.after(1000, self._update_clock)

    # ── State controls ────────────────────────────────────────
    def set_state_scanning(self):
        self._fp_canvas.start_animation()
        self._finger_badge.clear()
        self._status_var.set("👆 Tempelkan Jari")
        self._substatus_var.set("Sensor aktif — menunggu...")
        self._status_label.config(fg=COLOR_SCANNING)
        self._scan_btn.config(state="disabled", text="⏳  Scanning...")
        self._result_card.clear()

    def set_state_sending(self, finger_data: str = ""):
        self._fp_canvas.stop_animation()
        if finger_data:
            # Tampilkan gambar sidik jari di canvas
            self._fp_canvas.show_image(finger_data)
            self._finger_badge.update(len(finger_data))
        else:
            self._fp_canvas.draw(COLOR_SENDING)
        self._status_var.set("🔄 Memverifikasi...")
        self._substatus_var.set("Menghubungi server...")
        self._status_label.config(fg=COLOR_SENDING)
        self._scan_btn.config(state="disabled", text="📡  Mengirim...")

    def set_state_success(self, message, data):
        self._fp_canvas.stop_animation()
        self._status_var.set("✅ GATE IN Berhasil!")
        self._substatus_var.set(message)
        self._status_label.config(fg=COLOR_SUCCESS)
        self._scan_btn.config(state="disabled", text="✅  Berhasil!")
        self._result_card.update_data(data)

    def set_state_error(self, message):
        self._fp_canvas.stop_animation()
        self._fp_canvas.draw(COLOR_ERROR)
        self._status_var.set("❌ Ditolak!")
        self._substatus_var.set(message)
        self._status_label.config(fg=COLOR_ERROR)
        self._scan_btn.config(state="normal", text="📷  SCAN")

    def set_state_idle(self):
        self._fp_canvas.stop_animation()
        self._fp_canvas.draw(COLOR_ACCENT)
        self._finger_badge.clear()
        self._status_var.set("👆 Tempelkan Jari")
        self._substatus_var.set("Siap")
        self._status_label.config(fg=COLOR_SCANNING)
        self._scan_btn.config(state="normal", text="📷  SCAN")
        self._result_card.clear()

    def set_relay_open(self):
        self._relay_var.set("🟢  TERBUKA")
        self._relay_label.config(fg=COLOR_SUCCESS)

    def set_relay_closed(self):
        self._relay_var.set("⬛  TUTUP")
        self._relay_label.config(fg=COLOR_ERROR)

    def log(self, msg, level="INFO"):
        self._log_panel.log(msg, level)

    def bind_scan(self, cb):  self._scan_btn.config(command=cb)
    def bind_reset(self, cb): self._reset_btn.config(command=cb)

    def safe_call(self, fn, *args, **kwargs):
        self.root.after(0, lambda: fn(*args, **kwargs))

    def after(self, ms, fn):
        self.root.after(ms, fn)

    def run(self):
        self.root.mainloop()
