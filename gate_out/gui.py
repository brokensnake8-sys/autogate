"""
gui.py — GUI Gate Out (tema BIRU)
"""

import tkinter as tk
from datetime import datetime
from config import *


class FingerprintCanvas(tk.Canvas):
    RING_RADII = [75, 60, 46, 33, 20, 8]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, width=160, height=160,
                         bg=COLOR_BG, highlightthickness=0, **kwargs)
        self._anim_running = False
        self._anim_step    = 0
        self.draw(COLOR_ACCENT)

    def draw(self, color):
        self.delete("all")
        cx, cy = 80, 80
        for i, r in enumerate(self.RING_RADII):
            self.create_oval(cx-r, cy-r, cx+r, cy+r,
                             outline=color, width=3 if i < 4 else 2)
        self.create_oval(cx-5, cy-5, cx+5, cy+5, fill=color, outline="")

    def start_animation(self):
        self._anim_running = True
        self._anim_step    = 0
        self._animate()

    def stop_animation(self):
        self._anim_running = False

    def _animate(self):
        if not self._anim_running:
            return
        colors = [COLOR_ACCENT, "#90CAF9", COLOR_SCANNING, "#90CAF9", COLOR_ACCENT]
        self.draw(colors[self._anim_step % len(colors)])
        self._anim_step += 1
        self.after(ANIM_INTERVAL_MS, self._animate)


class ResultCard(tk.Frame):
    FIELDS = [
        ("👤 Nama",       "name"),
        ("📦 Paket",      "packet"),
        ("📅 Exp Date",   "expDate"),
        ("🟢 Gate In",    "gate_in_time"),
        ("🔴 Gate Out",   "gate_out_time"),
    ]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLOR_HEADER_BG, padx=12, pady=10, **kwargs)
        self._vars = {}
        self._build()

    def _build(self):
        tk.Label(self, text="DETAIL ABSENSI",
                 font=("Arial", 8, "bold"),
                 fg=COLOR_SUBTEXT, bg=COLOR_HEADER_BG).pack(anchor="w")
        tk.Frame(self, height=1, bg="#1a2a3a").pack(fill="x", pady=(3, 5))
        for label, key in self.FIELDS:
            row = tk.Frame(self, bg=COLOR_HEADER_BG)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label, width=13, anchor="w",
                     font=("Arial", 10), fg=COLOR_SUBTEXT,
                     bg=COLOR_HEADER_BG).pack(side="left")
            var = tk.StringVar(value="-")
            self._vars[key] = var
            tk.Label(row, textvariable=var, anchor="w",
                     font=("Arial", 10, "bold"),
                     fg=COLOR_TEXT, bg=COLOR_HEADER_BG).pack(
                         side="left", fill="x", expand=True)

    def update_data(self, data: dict):
        for key, var in self._vars.items():
            var.set(data.get(key, "-") or "-")
        now = datetime.now().strftime("%H:%M:%S")
        self._vars["gate_out_time"].set(now)

    def clear(self):
        for var in self._vars.values():
            var.set("-")


class LogPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLOR_LOG_BG, **kwargs)
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=COLOR_LOG_BG)
        hdr.pack(fill="x", padx=8, pady=(4, 2))
        tk.Label(hdr, text="📋 LOG AKTIVITAS",
                 font=("Arial", 8, "bold"),
                 fg=COLOR_SUBTEXT, bg=COLOR_LOG_BG).pack(side="left")
        tk.Button(hdr, text="🗑 Clear",
                  font=("Arial", 7), fg=COLOR_SUBTEXT, bg=COLOR_LOG_BG,
                  relief="flat", cursor="hand2",
                  command=self.clear_log).pack(side="right")
        self._text = tk.Text(
            self, height=6, bg=COLOR_LOG_BG, fg=COLOR_LOG_INFO,
            font=("Courier", 9), relief="flat",
            state="disabled", wrap="word", padx=8, pady=4)
        self._text.pack(fill="both", expand=True)
        self._text.tag_config("ERROR",   foreground=COLOR_LOG_ERROR)
        self._text.tag_config("SUCCESS", foreground=COLOR_LOG_OK)
        self._text.tag_config("INFO",    foreground=COLOR_LOG_INFO)
        self._text.tag_config("WARN",    foreground="#FFCC00")
        self._text.tag_config("TIME",    foreground="#224466")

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

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self.root, bg=COLOR_HEADER_BG, pady=8)
        hdr.pack(fill="x")

        badge = tk.Frame(hdr, bg=COLOR_ACCENT, padx=12, pady=3)
        badge.pack(side="left", padx=12)
        tk.Label(badge, text="⬛ GATE OUT",
                 font=("Arial", 12, "bold"),
                 fg="white", bg=COLOR_ACCENT).pack()

        tk.Label(hdr, text="GYM MACHINE",
                 font=("Arial", 18, "bold"),
                 fg=COLOR_ACCENT, bg=COLOR_HEADER_BG).pack(side="left")

        self._clock_label = tk.Label(
            hdr, text="", font=("Arial", 10),
            fg=COLOR_SUBTEXT, bg=COLOR_HEADER_BG)
        self._clock_label.pack(side="right", padx=12)

        # Status koneksi ke Gate In
        conn_frame = tk.Frame(self.root, bg="#0a0f1a", pady=3)
        conn_frame.pack(fill="x")
        tk.Label(conn_frame, text="🔗 Gate In Server:",
                 font=("Arial", 9), fg=COLOR_SUBTEXT,
                 bg="#0a0f1a").pack(side="left", padx=12)
        self._conn_var = tk.StringVar(value="⏳ Mengecek...")
        self._conn_label = tk.Label(
            conn_frame, textvariable=self._conn_var,
            font=("Arial", 9, "bold"),
            fg=COLOR_SCANNING, bg="#0a0f1a")
        self._conn_label.pack(side="left")

        # Baris tengah
        mid = tk.Frame(self.root, bg=COLOR_BG)
        mid.pack(fill="x", padx=12, pady=6)

        left = tk.Frame(mid, bg=COLOR_BG)
        left.pack(side="left")
        self._fp_canvas = FingerprintCanvas(left)
        self._fp_canvas.pack()
        self._status_var = tk.StringVar(value="👆 Tempelkan Jari")
        self._status_label = tk.Label(
            left, textvariable=self._status_var,
            font=("Arial", 11, "bold"),
            fg=COLOR_SCANNING, bg=COLOR_BG, wraplength=170)
        self._status_label.pack(pady=(4, 0))
        self._substatus_var = tk.StringVar(value="Menginisialisasi...")
        tk.Label(left, textvariable=self._substatus_var,
                 font=("Arial", 9), fg=COLOR_SUBTEXT,
                 bg=COLOR_BG, wraplength=170).pack()

        self._result_card = ResultCard(mid)
        self._result_card.pack(side="left", fill="both",
                               expand=True, padx=(10, 0))

        # Relay status
        relay_frame = tk.Frame(self.root, bg=COLOR_BG)
        relay_frame.pack(fill="x", padx=12, pady=2)
        tk.Label(relay_frame, text="🔌 Relay:",
                 font=("Arial", 10), fg=COLOR_SUBTEXT,
                 bg=COLOR_BG).pack(side="left")
        self._relay_var = tk.StringVar(value="⬛ TUTUP")
        self._relay_label = tk.Label(
            relay_frame, textvariable=self._relay_var,
            font=("Arial", 10, "bold"),
            fg=COLOR_ERROR, bg=COLOR_BG)
        self._relay_label.pack(side="left", padx=6)

        # Tombol
        btn_frame = tk.Frame(self.root, bg=COLOR_BG)
        btn_frame.pack(pady=4)
        self._scan_btn = tk.Button(
            btn_frame, text="📷  SCAN",
            font=("Arial", 11, "bold"),
            fg="white", bg=COLOR_ACCENT,
            relief="flat", padx=18, pady=7, cursor="hand2")
        self._scan_btn.pack(side="left", padx=5)
        self._reset_btn = tk.Button(
            btn_frame, text="↺  Reset",
            font=("Arial", 10),
            fg="white", bg="#101e35",
            relief="flat", padx=12, pady=7, cursor="hand2")
        self._reset_btn.pack(side="left", padx=5)

        # Log
        tk.Frame(self.root, height=1, bg="#1a2a3a").pack(
            fill="x", padx=12, pady=(4, 0))
        self._log_panel = LogPanel(self.root)
        self._log_panel.pack(fill="both", expand=True)

    def _update_clock(self):
        now = datetime.now().strftime("%d/%m/%Y  %H:%M:%S")
        self._clock_label.config(text=now)
        self.root.after(1000, self._update_clock)

    # ── State ─────────────────────────────────────────────
    def set_gate_in_connected(self, ip, port):
        self._conn_var.set(f"🟢 Terhubung ke {ip}:{port}")
        self._conn_label.config(fg="#69F0AE")

    def set_gate_in_disconnected(self):
        self._conn_var.set("🔴 Gate In tidak terhubung!")
        self._conn_label.config(fg=COLOR_ERROR)

    def set_state_scanning(self):
        self._fp_canvas.start_animation()
        self._status_var.set("👆 Tempelkan Jari")
        self._substatus_var.set("Sensor aktif — menunggu...")
        self._status_label.config(fg=COLOR_SCANNING)
        self._scan_btn.config(state="disabled", text="⏳  Scanning...")
        self._result_card.clear()

    def set_state_sending(self):
        self._fp_canvas.stop_animation()
        self._fp_canvas.draw(COLOR_SENDING)
        self._status_var.set("Memverifikasi...")
        self._substatus_var.set("Cek server + Gate In...")
        self._status_label.config(fg=COLOR_SENDING)
        self._scan_btn.config(state="disabled", text="📡  Mengecek...")

    def set_state_success(self, message, data):
        self._fp_canvas.stop_animation()
        self._fp_canvas.draw(COLOR_SUCCESS)
        self._status_var.set("✅ GATE OUT Berhasil!")
        self._substatus_var.set(message)
        self._status_label.config(fg=COLOR_SUCCESS)
        self._scan_btn.config(state="disabled", text="✅  Berhasil!")
        self._result_card.update_data(data)

    def set_state_not_gated_in(self, name, gate_in_time):
        self._fp_canvas.stop_animation()
        self._fp_canvas.draw(COLOR_ERROR)
        self._status_var.set("🚫 DITOLAK!")
        self._substatus_var.set(f"{name}\nBelum melakukan Gate In!")
        self._status_label.config(fg=COLOR_ERROR)
        self._scan_btn.config(state="normal", text="📷  SCAN")

    def set_relay_open(self):
        self._relay_var.set("🟢 TERBUKA")
        self._relay_label.config(fg=COLOR_SUCCESS)

    def set_relay_closed(self):
        self._relay_var.set("⬛ TUTUP")
        self._relay_label.config(fg=COLOR_ERROR)

    def set_state_error(self, message):
        self._fp_canvas.stop_animation()
        self._fp_canvas.draw(COLOR_ERROR)
        self._status_var.set("❌ Error!")
        self._substatus_var.set(message)
        self._status_label.config(fg=COLOR_ERROR)
        self._scan_btn.config(state="normal", text="📷  SCAN")

    def set_state_idle(self):
        self._fp_canvas.stop_animation()
        self._fp_canvas.draw(COLOR_ACCENT)
        self._status_var.set("👆 Tempelkan Jari")
        self._substatus_var.set("Siap")
        self._status_label.config(fg=COLOR_SCANNING)
        self._scan_btn.config(state="normal", text="📷  SCAN")
        self._result_card.clear()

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
