# gui_enhanced.py — StegoCrypt v6.0
# Aesthetic: Linear / Vercel / Cursor-inspired
#   — neutral dark greys, crisp white type, subtle borders,
#     single accent color, generous spacing, clean geometry

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from extract_frames import extract_frames
from encode_frames import encode_message
from decode_frames import decode_message
from reconstruct_video import reconstruct_video
import os, threading, time, shutil

# ══════════════════════════════════════════════
#  DESIGN TOKENS  — Linear/Vercel palette
# ══════════════════════════════════════════════
BG       = "#0a0a0a"   # near-black base
SURFACE  = "#111111"   # card/panel
SURFACE2 = "#161616"   # slightly lifted
BORDER   = "#222222"   # subtle border
BORDER2  = "#2a2a2a"   # hover border
MUTED    = "#333333"   # muted element
DIM      = "#555555"   # disabled / placeholder
MID      = "#888888"   # secondary text
BODY     = "#aaaaaa"   # body text
HI       = "#eeeeee"   # high contrast text
WHITE    = "#ffffff"   # pure white headings

ACCENT   = "#5865f2"   # single brand accent (indigo — like Linear)
ACCENT_L = "#7c85f5"   # lighter accent
ACCENT_D = "#3d48c7"   # darker accent
GREEN    = "#22c55e"   # success
RED      = "#ef4444"   # error
AMBER    = "#f59e0b"   # warning

# ── Typography ────────────────────────────────
TH1   = ("Segoe UI",    26, "bold")
TH2   = ("Segoe UI",    16, "bold")
TH3   = ("Segoe UI",    12, "bold")
TLBL  = ("Segoe UI",    10, "bold")
TBODY = ("Segoe UI",    10)
TSML  = ("Segoe UI",     9)
TMONO = ("Consolas",    10)
TMONOB= ("Consolas",    10, "bold")

# ══════════════════════════════════════════════
#  ROOT
# ══════════════════════════════════════════════
root = tk.Tk()
root.title("StegoCrypt")
root.geometry("1080x700")
root.minsize(960, 640)
root.configure(bg=BG)

# State
enc_video_path  = tk.StringVar()
enc_secret_path = tk.StringVar()
enc_out_path    = tk.StringVar()
enc_pattern     = tk.StringVar(value="fibonacci")
enc_method      = tk.StringVar(value="lsb")
dec_video_path  = tk.StringVar()
dec_pattern     = tk.StringVar(value="fibonacci")
dec_method      = tk.StringVar(value="lsb")

# ══════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════
def primary_btn(parent, text, cmd, state="normal"):
    return tk.Button(parent, text=text,
        font=TLBL, bg=ACCENT, fg=WHITE,
        activebackground=ACCENT_L, activeforeground=WHITE,
        relief="flat", bd=0, padx=16, pady=8,
        cursor="hand2", command=cmd, state=state)

def secondary_btn(parent, text, cmd):
    return tk.Button(parent, text=text,
        font=TLBL, bg=SURFACE2, fg=BODY,
        activebackground=MUTED, activeforeground=HI,
        relief="flat", bd=0, padx=16, pady=8,
        cursor="hand2", command=cmd,
        highlightbackground=BORDER, highlightthickness=1)

def ghost_btn(parent, text, cmd):
    return tk.Button(parent, text=text,
        font=("Segoe UI", 9), bg=BG, fg=DIM,
        activebackground=SURFACE, activeforeground=MID,
        relief="flat", bd=0, padx=10, pady=6,
        cursor="hand2", command=cmd)

def divider(parent, pady=(0,0), color=BORDER):
    tk.Frame(parent, bg=color, height=1).pack(fill="x", pady=pady)

def log(box, msg, tag="info"):
    cols = {"info": MID, "ok": GREEN, "err": RED, "warn": AMBER}
    pref = {"info": "—", "ok": "✓", "err": "✗", "warn": "!"}
    ts = time.strftime("%H:%M:%S")
    box.config(state="normal")
    box.insert(tk.END, f"{ts}  {pref.get(tag,'—')}  {msg}\n", tag)
    box.tag_config(tag, foreground=cols.get(tag, MID), font=TMONO)
    box.see(tk.END)
    box.config(state="disabled")

def mk_log(parent):
    return scrolledtext.ScrolledText(parent,
        font=TMONO, bg=BG, fg=MID,
        insertbackground=ACCENT, relief="flat", bd=0,
        padx=16, pady=12, wrap="word", state="disabled",
        selectbackground=MUTED)

def set_prog(bar, lbl, v, t=""):
    bar["value"] = v
    lbl.config(text=t)
    root.update_idletasks()

# Progress bar style
sty = ttk.Style(); sty.theme_use("clam")
sty.configure("Clean.Horizontal.TProgressbar",
    troughcolor=SURFACE2, bordercolor=BORDER,
    background=ACCENT, thickness=3)

screens = {}
def show(name):
    for s in screens.values(): s.place_forget()
    screens[name].place(x=0, y=0, relwidth=1, relheight=1)

# ══════════════════════════════════════════════
#  FILE INPUT COMPONENT
# ══════════════════════════════════════════════
class FileInput:
    def __init__(self, parent, label, hint, btn_text, on_browse, var, btn_color=ACCENT):
        self.var = var
        self.frame = tk.Frame(parent, bg=SURFACE,
            highlightbackground=BORDER, highlightthickness=1)

        inner = tk.Frame(self.frame, bg=SURFACE)
        inner.pack(fill="x", padx=14, pady=10)

        # label row
        lrow = tk.Frame(inner, bg=SURFACE)
        lrow.pack(fill="x")
        tk.Label(lrow, text=label, font=TLBL,
                 bg=SURFACE, fg=HI).pack(side="left")
        tk.Label(lrow, text=hint, font=TSML,
                 bg=SURFACE, fg=DIM).pack(side="left", padx=(8,0))

        # value + button row
        vrow = tk.Frame(inner, bg=SURFACE)
        vrow.pack(fill="x", pady=(6,0))

        self.disp = tk.Label(vrow, textvariable=var, font=TMONO,
                             bg=SURFACE, fg=DIM, anchor="w")
        self.disp.pack(side="left", fill="x", expand=True)

        tk.Button(vrow, text=btn_text, font=TSML,
                  bg=SURFACE2, fg=BODY,
                  activebackground=MUTED, activeforeground=HI,
                  relief="flat", bd=0, padx=12, pady=4,
                  cursor="hand2",
                  highlightbackground=BORDER2, highlightthickness=1,
                  command=lambda: on_browse(self.var, self.disp)
                  ).pack(side="right")

    def pack(self, **kw): self.frame.pack(**kw)
    def place(self, **kw): self.frame.place(**kw)


# ══════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════
def make_sidebar(parent, active):
    sb = tk.Frame(parent, bg=SURFACE,
                  highlightbackground=BORDER, highlightthickness=1)
    sb.place(x=0, y=0, width=200, relheight=1)

    # Logo
    logo = tk.Frame(sb, bg=SURFACE)
    logo.place(x=0, y=0, width=200, height=64)
    divider_canvas = tk.Frame(logo, bg=ACCENT, width=3, height=24)
    divider_canvas.place(x=18, y=20)
    tk.Label(logo, text="StegoCrypt", font=("Segoe UI", 14, "bold"),
             bg=SURFACE, fg=WHITE).place(x=30, y=20)

    tk.Frame(sb, bg=BORDER, height=1).place(x=0, y=64, width=200)

    # Nav section label
    tk.Label(sb, text="TOOLS", font=("Segoe UI", 8, "bold"),
             bg=SURFACE, fg=DIM).place(x=18, y=82)

    def nav(label, icon, y_pos, target, is_active):
        bg = SURFACE2 if is_active else SURFACE
        fg = WHITE    if is_active else MID
        f = tk.Frame(sb, bg=bg, cursor="hand2")
        f.place(x=0, y=y_pos, width=200, height=40)
        if is_active:
            tk.Frame(f, bg=ACCENT, width=2).place(x=0, y=0, height=40)
        tk.Label(f, text=f"{icon}  {label}", font=TLBL,
                 bg=bg, fg=fg, anchor="w").place(x=16, y=10)
        if not is_active:
            for w in [f]+list(f.winfo_children()):
                w.bind("<Button-1>", lambda e, t=target: show(t))
                w.bind("<Enter>",    lambda e, ff=f: ff.config(bg=SURFACE2))
                w.bind("<Leave>",    lambda e, ff=f: ff.config(bg=SURFACE))

    nav("Home",   "⌂", 102, "home",   active=="home")
    nav("Encode", "↑", 142, "encode", active=="encode")
    nav("Decode", "↓", 182, "decode", active=="decode")

    tk.Frame(sb, bg=BORDER, height=1).place(x=0, y=222, width=200)

    # bottom status
    tk.Frame(sb, bg=BORDER, height=1).place(x=0, rely=1, y=-48, width=200)
    dot = tk.Canvas(sb, width=8, height=8, bg=SURFACE, highlightthickness=0)
    dot.place(x=18, rely=1, y=-32)
    dot.create_oval(1,1,7,7, fill=GREEN, outline="")
    tk.Label(sb, text="All systems ready", font=TSML,
             bg=SURFACE, fg=DIM).place(x=32, rely=1, y=-34)


# ══════════════════════════════════════════════
#  HOME SCREEN
# ══════════════════════════════════════════════
home = tk.Frame(root, bg=BG)
screens["home"] = home

# Centered hero card
hero = tk.Frame(home, bg=SURFACE,
                highlightbackground=BORDER, highlightthickness=1)
hero.place(relx=0.5, rely=0.5, anchor="center", width=720, height=400)

# Accent top strip
tk.Frame(hero, bg=ACCENT, height=1).place(x=0, y=0, width=720)

# Badge
badge = tk.Frame(hero, bg=SURFACE2,
                 highlightbackground=BORDER2, highlightthickness=1)
badge.place(x=40, y=28)
tk.Label(badge, text="  Steganography Tool  ", font=TSML,
         bg=SURFACE2, fg=MID).pack()

# Hero title
tk.Label(hero, text="StegoCrypt",
         font=("Segoe UI", 48, "bold"),
         bg=SURFACE, fg=WHITE).place(x=38, y=56)

# Subtitle
tk.Label(hero,
         text="Hide and retrieve secret messages inside video files.\nLSB pixel embedding · DCT frequency domain encoding.",
         font=("Segoe UI", 11), bg=SURFACE, fg=MID,
         justify="left").place(x=40, y=152)

# Thin separator
tk.Frame(hero, bg=BORDER, height=1).place(x=40, y=214, width=640)

# Action buttons
enc_h = primary_btn(hero, "↑  Encode  —  Hide a message",
                    lambda: show("encode"))
enc_h.place(x=40, y=236, width=300, height=44)

dec_h = secondary_btn(hero, "↓  Decode  —  Reveal a message",
                      lambda: show("decode"))
dec_h.place(x=356, y=236, width=300, height=44)

tk.Label(hero, text="Select an action to get started",
         font=TSML, bg=SURFACE, fg=DIM).place(x=40, y=298)

# Corner badge
tk.Label(hero, text="v6.0", font=("Segoe UI", 8),
         bg=SURFACE, fg=MUTED).place(x=680, y=376)


# ══════════════════════════════════════════════
#  ENCODE SCREEN
# ══════════════════════════════════════════════
enc_scr = tk.Frame(root, bg=BG)
screens["encode"] = enc_scr
make_sidebar(enc_scr, "encode")

enc_main = tk.Frame(enc_scr, bg=BG)
enc_main.place(x=200, y=0, relwidth=1, width=-200, relheight=1)

# Top bar
enc_topbar = tk.Frame(enc_main, bg=SURFACE,
                      highlightbackground=BORDER, highlightthickness=1)
enc_topbar.place(x=0, y=0, relwidth=1, height=56)
tk.Label(enc_topbar, text="Encode", font=("Segoe UI", 18, "bold"),
         bg=SURFACE, fg=WHITE).place(x=24, y=10)
tk.Label(enc_topbar, text="Hide a secret message inside a video file",
         font=TSML, bg=SURFACE, fg=DIM).place(x=136, y=20)

# Two-column layout
enc_left = tk.Frame(enc_main, bg=BG)
enc_left.place(x=0, y=56, relwidth=0.55, relheight=1, height=-56)

enc_right = tk.Frame(enc_main, bg=SURFACE,
                     highlightbackground=BORDER, highlightthickness=1)
enc_right.place(relx=0.55, y=56, relwidth=0.45, relheight=1, height=-56)

# Right: log
tk.Label(enc_right, text="Activity", font=TLBL,
         bg=SURFACE, fg=HI).place(x=18, y=16)
tk.Frame(enc_right, bg=BORDER, height=1).place(x=0, y=40, relwidth=1)
enc_log_box = mk_log(enc_right)
enc_log_box.place(x=0, y=41, relwidth=1, relheight=1, height=-41)

# Left: form
LPAD = 20

def section_lbl(parent, text, y):
    tk.Label(parent, text=text, font=("Segoe UI", 9, "bold"),
             bg=BG, fg=DIM).place(x=LPAD, y=y)

_ev = tk.StringVar(value="No file selected")
_es = tk.StringVar(value="No file selected")
_eo = tk.StringVar(value="output/encoded_output.avi")

def browse_ev(var, disp):
    p = filedialog.askopenfilename(title="Select Video",
        filetypes=[("Video","*.mp4 *.avi *.mov"),("All","*.*")])
    if p:
        var.set(os.path.basename(p)); disp.config(fg=HI)
        enc_video_path.set(p)
        log(enc_log_box, f"Video: {os.path.basename(p)}", "ok")
        _check_enc()

def browse_es(var, disp):
    p = filedialog.askopenfilename(title="Select Secret File",
        filetypes=[("Text","*.txt"),("All","*.*")])
    if p:
        sz = os.path.getsize(p)
        var.set(f"{os.path.basename(p)} ({sz} bytes)"); disp.config(fg=HI)
        enc_secret_path.set(p)
        log(enc_log_box, f"Secret: {os.path.basename(p)} ({sz}B)", "ok")
        _check_enc()

def browse_eo(var, disp):
    p = filedialog.asksaveasfilename(title="Save Encoded Video As",
        defaultextension=".avi",
        filetypes=[("AVI","*.avi"),("All","*.*")])
    if p:
        var.set(os.path.basename(p)); disp.config(fg=HI)
        enc_out_path.set(p)
        log(enc_log_box, f"Output path: {p}", "info")

# File inputs
section_lbl(enc_left, "FILES", 16)

fi_v = FileInput(enc_left, "Video file",
                 "The original video to embed into",
                 "Browse", browse_ev, _ev)
fi_v.place(x=LPAD, y=34, relwidth=1, width=-LPAD*2)

fi_s = FileInput(enc_left, "Secret file",
                 "Text file containing your message",
                 "Browse", browse_es, _es)
fi_s.place(x=LPAD, y=110, relwidth=1, width=-LPAD*2)

fi_o = FileInput(enc_left, "Output video",
                 "Where to save the encoded result",
                 "Save as", browse_eo, _eo)
fi_o.place(x=LPAD, y=186, relwidth=1, width=-LPAD*2)

# Settings
section_lbl(enc_left, "SETTINGS", 272)

settings_card = tk.Frame(enc_left, bg=SURFACE,
                          highlightbackground=BORDER, highlightthickness=1)
settings_card.place(x=LPAD, y=290, relwidth=1, width=-LPAD*2, height=118)

# Pattern
tk.Label(settings_card, text="Frame pattern", font=TLBL,
         bg=SURFACE, fg=HI).place(x=14, y=12)
pf = tk.Frame(settings_card, bg=SURFACE)
pf.place(x=14, y=34)
for i,(lb,vl) in enumerate([("All","all"),("Odd","odd"),
                              ("Even","even"),("Fibonacci","fibonacci")]):
    rb = tk.Radiobutton(pf, text=lb, variable=enc_pattern, value=vl,
                        font=TBODY, bg=SURFACE, fg=BODY,
                        selectcolor=BG,
                        activebackground=SURFACE, activeforeground=WHITE,
                        indicatoron=1, relief="flat",
                        padx=8, cursor="hand2")
    rb.pack(side="left")

# Method
tk.Label(settings_card, text="Method", font=TLBL,
         bg=SURFACE, fg=HI).place(x=14, y=68)
mf = tk.Frame(settings_card, bg=SURFACE)
mf.place(x=14, y=90)
for lb,vl in [("LSB — fast, high capacity","lsb"),
               ("DCT — robust to compression","dct")]:
    tk.Radiobutton(mf, text=lb, variable=enc_method, value=vl,
                   font=TBODY, bg=SURFACE, fg=BODY,
                   selectcolor=BG,
                   activebackground=SURFACE, activeforeground=WHITE,
                   indicatoron=1, relief="flat",
                   padx=8, cursor="hand2").pack(side="left")

# Progress
section_lbl(enc_left, "PROGRESS", 422)
enc_pbar = ttk.Progressbar(enc_left, style="Clean.Horizontal.TProgressbar",
                            mode="determinate")
enc_pbar.place(x=LPAD, y=440, relwidth=1, width=-LPAD*2, height=4)
enc_plbl = tk.Label(enc_left, text="Ready", font=TSML, bg=BG, fg=DIM)
enc_plbl.place(x=LPAD, y=450)

# Encode button
enc_go = tk.Button(enc_left,
    text="↑   Run Encoding",
    font=("Segoe UI", 12, "bold"),
    bg=ACCENT, fg=WHITE,
    activebackground=ACCENT_L, activeforeground=WHITE,
    relief="flat", bd=0, cursor="hand2",
    state="disabled",
    command=lambda: _start_encode())
enc_go.place(x=LPAD, y=480, relwidth=1, width=-LPAD*2, height=46)

ghost_btn(enc_left, "← Home", lambda: show("home")).place(x=LPAD, y=540)

def _check_enc():
    if enc_video_path.get() and enc_secret_path.get():
        enc_go.config(state="normal")

def _start_encode():
    enc_go.config(state="disabled")
    threading.Thread(target=_enc_worker, daemon=True).start()

def _enc_worker():
    try:
        os.makedirs("output/extracted_frames", exist_ok=True)
        os.makedirs("output/encoded_frames",   exist_ok=True)
        set_prog(enc_pbar, enc_plbl, 5,  "Extracting frames...")
        log(enc_log_box, "Extracting frames from video...", "info")
        frames, fps = extract_frames(enc_video_path.get(), "output/extracted_frames")
        log(enc_log_box, f"Extracted {len(frames)} frames  (fps={fps})", "ok")
        set_prog(enc_pbar, enc_plbl, 40, "Embedding secret...")
        log(enc_log_box, f"Method: {enc_method.get().upper()}  Pattern: {enc_pattern.get()}", "info")
        encode_message(frames, enc_secret_path.get(),
                       "output/encoded_frames",
                       enc_pattern.get(), enc_method.get())
        log(enc_log_box, "Secret embedded into frames.", "ok")
        set_prog(enc_pbar, enc_plbl, 75, "Reconstructing video...")
        tmp = "output/encoded_output.avi"
        reconstruct_video("output/encoded_frames", tmp, fps or 25)
        final = enc_out_path.get() if enc_out_path.get() else tmp
        if enc_out_path.get() and enc_out_path.get() != tmp:
            shutil.copy2(tmp, final)
        set_prog(enc_pbar, enc_plbl, 100, "Complete")
        log(enc_log_box, f"Saved → {final}", "ok")
        _enc_popup(final)
    except Exception as e:
        log(enc_log_box, str(e), "err")
        messagebox.showerror("Error", str(e))
    finally:
        set_prog(enc_pbar, enc_plbl, 0, "Ready")
        enc_go.config(state="normal")

def _enc_popup(path):
    w = tk.Toplevel(root); w.title("Done"); w.geometry("480x240")
    w.configure(bg=SURFACE); w.grab_set()
    tk.Frame(w, bg=ACCENT, height=1).pack(fill="x")
    tk.Label(w, text="Encoding complete", font=("Segoe UI",18,"bold"),
             bg=SURFACE, fg=WHITE).pack(pady=(28,4))
    tk.Label(w, text="Your secret message is now hidden in the video.",
             font=TSML, bg=SURFACE, fg=MID).pack()
    pf = tk.Frame(w, bg=BG, highlightbackground=BORDER, highlightthickness=1)
    pf.pack(fill="x", padx=28, pady=16)
    tk.Label(pf, text=path, font=TMONO, bg=BG, fg=BODY,
             wraplength=400, justify="left").pack(padx=12, pady=10)
    br = tk.Frame(w, bg=SURFACE); br.pack()
    primary_btn(br, "Open folder",
        lambda: os.startfile(os.path.dirname(os.path.abspath(path)))
    ).pack(side="left", padx=6)
    secondary_btn(br, "Close", w.destroy).pack(side="left", padx=6)


# ══════════════════════════════════════════════
#  DECODE SCREEN
# ══════════════════════════════════════════════
dec_scr = tk.Frame(root, bg=BG)
screens["decode"] = dec_scr
make_sidebar(dec_scr, "decode")

dec_main = tk.Frame(dec_scr, bg=BG)
dec_main.place(x=200, y=0, relwidth=1, width=-200, relheight=1)

dec_topbar = tk.Frame(dec_main, bg=SURFACE,
                      highlightbackground=BORDER, highlightthickness=1)
dec_topbar.place(x=0, y=0, relwidth=1, height=56)
tk.Label(dec_topbar, text="Decode", font=("Segoe UI",18,"bold"),
         bg=SURFACE, fg=WHITE).place(x=24, y=10)
tk.Label(dec_topbar, text="Extract a hidden message from an encoded video",
         font=TSML, bg=SURFACE, fg=DIM).place(x=136, y=20)

dec_left = tk.Frame(dec_main, bg=BG)
dec_left.place(x=0, y=56, relwidth=0.55, relheight=1, height=-56)

dec_right = tk.Frame(dec_main, bg=SURFACE,
                     highlightbackground=BORDER, highlightthickness=1)
dec_right.place(relx=0.55, y=56, relwidth=0.45, relheight=1, height=-56)
tk.Label(dec_right, text="Activity", font=TLBL,
         bg=SURFACE, fg=HI).place(x=18, y=16)
tk.Frame(dec_right, bg=BORDER, height=1).place(x=0, y=40, relwidth=1)
dec_log_box = mk_log(dec_right)
dec_log_box.place(x=0, y=41, relwidth=1, relheight=1, height=-41)

_dv = tk.StringVar(value="No file selected")

def browse_dv(var, disp):
    p = filedialog.askopenfilename(title="Select Encoded Video",
        filetypes=[("Video","*.mp4 *.avi *.mov"),("All","*.*")])
    if p:
        var.set(os.path.basename(p)); disp.config(fg=HI)
        dec_video_path.set(p)
        log(dec_log_box, f"Encoded video: {os.path.basename(p)}", "ok")
        dec_go.config(state="normal")

def dlbl(text, y):
    tk.Label(dec_left, text=text, font=("Segoe UI",9,"bold"),
             bg=BG, fg=DIM).place(x=LPAD, y=y)

dlbl("FILE", 16)
fi_dv = FileInput(dec_left, "Encoded video",
                  "The video containing the hidden message",
                  "Browse", browse_dv, _dv)
fi_dv.place(x=LPAD, y=34, relwidth=1, width=-LPAD*2)

dlbl("SETTINGS", 122)
dec_settings = tk.Frame(dec_left, bg=SURFACE,
                         highlightbackground=BORDER, highlightthickness=1)
dec_settings.place(x=LPAD, y=140, relwidth=1, width=-LPAD*2, height=118)

tk.Label(dec_settings, text="Frame pattern", font=TLBL,
         bg=SURFACE, fg=HI).place(x=14, y=12)
dpf = tk.Frame(dec_settings, bg=SURFACE)
dpf.place(x=14, y=34)
for i,(lb,vl) in enumerate([("All","all"),("Odd","odd"),
                              ("Even","even"),("Fibonacci","fibonacci")]):
    tk.Radiobutton(dpf, text=lb, variable=dec_pattern, value=vl,
                   font=TBODY, bg=SURFACE, fg=BODY, selectcolor=BG,
                   activebackground=SURFACE, activeforeground=WHITE,
                   indicatoron=1, relief="flat",
                   padx=8, cursor="hand2").pack(side="left")

tk.Label(dec_settings, text="Method", font=TLBL,
         bg=SURFACE, fg=HI).place(x=14, y=68)
dmf = tk.Frame(dec_settings, bg=SURFACE)
dmf.place(x=14, y=90)
for lb,vl in [("LSB — fast, high capacity","lsb"),
               ("DCT — robust to compression","dct")]:
    tk.Radiobutton(dmf, text=lb, variable=dec_method, value=vl,
                   font=TBODY, bg=SURFACE, fg=BODY, selectcolor=BG,
                   activebackground=SURFACE, activeforeground=WHITE,
                   indicatoron=1, relief="flat",
                   padx=8, cursor="hand2").pack(side="left")

# Warning
warn = tk.Frame(dec_left, bg=SURFACE,
                highlightbackground=BORDER, highlightthickness=1)
warn.place(x=LPAD, y=272, relwidth=1, width=-LPAD*2, height=36)
tk.Label(warn, text="⚠  Pattern & method must match what was used during encoding",
         font=("Segoe UI", 9), bg=SURFACE, fg=AMBER).place(x=12, y=8)

dlbl("PROGRESS", 322)
dec_pbar = ttk.Progressbar(dec_left, style="Clean.Horizontal.TProgressbar",
                            mode="determinate")
dec_pbar.place(x=LPAD, y=340, relwidth=1, width=-LPAD*2, height=4)
dec_plbl = tk.Label(dec_left, text="Ready", font=TSML, bg=BG, fg=DIM)
dec_plbl.place(x=LPAD, y=350)

dec_go = tk.Button(dec_left,
    text="↓   Run Decoding",
    font=("Segoe UI", 12, "bold"),
    bg=ACCENT, fg=WHITE,
    activebackground=ACCENT_L, activeforeground=WHITE,
    relief="flat", bd=0, cursor="hand2",
    state="disabled",
    command=lambda: _start_decode())
dec_go.place(x=LPAD, y=380, relwidth=1, width=-LPAD*2, height=46)

ghost_btn(dec_left, "← Home", lambda: show("home")).place(x=LPAD, y=440)

def _start_decode():
    dec_go.config(state="disabled")
    threading.Thread(target=_dec_worker, daemon=True).start()

def _dec_worker():
    try:
        frames_dir = "output/decode_frames"
        out_file   = "output/recovered_secret.txt"
        os.makedirs(frames_dir, exist_ok=True)
        set_prog(dec_pbar, dec_plbl, 15, "Extracting frames...")
        log(dec_log_box, "Extracting frames from encoded video...", "info")
        frames, fps = extract_frames(dec_video_path.get(), frames_dir)
        log(dec_log_box, f"Extracted {len(frames)} frames", "ok")
        set_prog(dec_pbar, dec_plbl, 55, "Decoding...")
        log(dec_log_box, f"Method: {dec_method.get().upper()}  Pattern: {dec_pattern.get()}", "info")
        decode_message(frames_dir, dec_pattern.get(), out_file, dec_method.get())
        with open(out_file, "r", encoding="utf-8", errors="replace") as f:
            recovered = f.read()
        set_prog(dec_pbar, dec_plbl, 100, "Complete")
        log(dec_log_box, f"Recovered {len(recovered)} chars → {out_file}", "ok")
        _dec_popup(recovered, out_file)
    except Exception as e:
        log(dec_log_box, str(e), "err")
        messagebox.showerror("Error", str(e))
    finally:
        set_prog(dec_pbar, dec_plbl, 0, "Ready")
        dec_go.config(state="normal")

def _dec_popup(text, out_file):
    w = tk.Toplevel(root); w.title("Message Recovered"); w.geometry("620x440")
    w.configure(bg=SURFACE); w.grab_set()
    tk.Frame(w, bg=ACCENT, height=1).pack(fill="x")
    tk.Label(w, text="Message recovered", font=("Segoe UI",18,"bold"),
             bg=SURFACE, fg=WHITE).pack(pady=(24,2))
    tk.Label(w, text=f"Saved to {out_file}",
             font=TSML, bg=SURFACE, fg=DIM).pack(pady=(0,10))
    box = scrolledtext.ScrolledText(w, font=("Consolas",11),
        bg=BG, fg=HI, relief="flat", bd=0,
        padx=16, pady=12, wrap="word")
    box.pack(fill="both", expand=True, padx=20)
    box.insert(tk.END, text); box.config(state="disabled")
    def copy():
        w.clipboard_clear(); w.clipboard_append(text)
        cb.config(text="Copied ✓", bg=GREEN, fg=BG)
    br = tk.Frame(w, bg=SURFACE); br.pack(pady=14)
    cb = primary_btn(br, "Copy to clipboard", copy)
    cb.pack(side="left", padx=8)
    secondary_btn(br, "Close", w.destroy).pack(side="left", padx=8)

# ══════════════════════════════════════════════
#  LAUNCH
# ══════════════════════════════════════════════
show("home")
root.mainloop()