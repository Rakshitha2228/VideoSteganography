import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from extract_frames import extract_frames
from encode_frames import encode_message
from decode_frames import decode_message
from reconstruct_video import reconstruct_video
import os
import threading

# ---------------- Globals ----------------
video_path = ""
secret_path = ""
pattern = "fibonacci"
method = "lsb"
is_processing = False
decoded_message = ""

# ---------------- Colors ----------------
BG_PRIMARY = "#0f172a"
BG_SECONDARY = "#1e293b"
BG_CARD = "#334155"
ACCENT_PRIMARY = "#8b5cf6"
ACCENT_HOVER = "#a78bfa"
TEXT_PRIMARY = "#f1f5f9"
TEXT_SECONDARY = "#94a3b8"
SUCCESS = "#10b981"
ERROR = "#ef4444"
INFO = "#3b82f6"

# ---------------- Functions ----------------
def browse_video():
    global video_path
    video_path = filedialog.askopenfilename(
        title="Select Video",
        filetypes=[("MP4 Files", "*.mp4"), ("AVI Files", "*.avi")]
    )
    if video_path:
        video_label.config(text=os.path.basename(video_path))
        log("Video selected successfully", "success")
        check_ready_state()


def browse_secret():
    global secret_path
    secret_path = filedialog.askopenfilename(
        title="Select Secret File",
        filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
    )
    if secret_path:
        secret_label.config(text=os.path.basename(secret_path))
        log("Secret file selected successfully", "success")
        check_ready_state()


def set_pattern(value):
    global pattern
    pattern = value
    log(f"Pattern set to {pattern.upper()}", "info")


def set_method(value):
    global method
    method = value
    log(f"Embedding method set to {method.upper()}", "info")


def check_ready_state():
    if video_path and secret_path:
        encode_btn.config(state="normal")


def log(message, level="info"):
    log_text.config(state="normal")
    log_text.insert(tk.END, f"> {message}\n")
    log_text.see(tk.END)
    log_text.config(state="disabled")


def update_progress(value, text=""):
    progress_bar['value'] = value
    progress_label.config(text=text)
    root.update_idletasks()


# ---------------- Encoding ----------------
def encode_thread():
    global is_processing
    try:
        is_processing = True
        toggle_buttons(False)

        os.makedirs("output/extracted_frames", exist_ok=True)
        os.makedirs("output/encoded_frames", exist_ok=True)

        update_progress(10, "Extracting frames...")
        frames, _ = extract_frames(video_path, "output/extracted_frames")

        update_progress(40, "Encoding message...")
        encode_message(
            frames,
            secret_path,
            "output/encoded_frames",
            pattern,
            method
        )

        update_progress(70, "Reconstructing video...")
        reconstruct_video("output/encoded_frames",
                          "output/encoded_output.avi",
                          25)

        update_progress(100, "Complete!")
        messagebox.showinfo("Success",
                            "Message encoded successfully!\nSaved in output folder.")

    except Exception as e:
        messagebox.showerror("Error", str(e))

    finally:
        is_processing = False
        toggle_buttons(True)
        update_progress(0, "Ready")


def encode():
    if not video_path or not secret_path:
        messagebox.showerror("Error", "Select both video and secret file!")
        return
    threading.Thread(target=encode_thread, daemon=True).start()


# ---------------- Decoding ----------------
def decode_thread():
    global decoded_message
    try:
        toggle_buttons(False)
        update_progress(30, "Decoding message...")

        output_file = "output/recovered_secret.txt"

        decode_message(
            "output/encoded_frames",
            pattern,
            output_file,
            method
        )

        with open(output_file, 'r', encoding='utf-8') as f:
            decoded_message = f.read()

        update_progress(100, "Complete!")
        show_decoded_message()

    except Exception as e:
        messagebox.showerror("Error", str(e))

    finally:
        toggle_buttons(True)
        update_progress(0, "Ready")


def decode():
    if not os.path.exists("output/encoded_frames"):
        messagebox.showerror("Error", "No encoded frames found!")
        return
    threading.Thread(target=decode_thread, daemon=True).start()


def toggle_buttons(state):
    s = "normal" if state else "disabled"
    encode_btn.config(state=s)
    decode_btn.config(state=s)


def show_decoded_message():
    popup = tk.Toplevel(root)
    popup.title("Decoded Message")
    popup.geometry("600x400")
    popup.configure(bg=BG_PRIMARY)

    text = scrolledtext.ScrolledText(
        popup,
        bg=BG_SECONDARY,
        fg=TEXT_PRIMARY,
        font=("Segoe UI", 11)
    )
    text.pack(fill="both", expand=True, padx=10, pady=10)
    text.insert(tk.END, decoded_message)
    text.config(state="disabled")


# ---------------- GUI ----------------
root = tk.Tk()
root.title("Hybrid Video Steganography Tool")
root.geometry("900x750")
root.configure(bg=BG_PRIMARY)

# Title
title = tk.Label(root,
                 text="🔐 Hybrid Video Steganography",
                 font=("Segoe UI", 24, "bold"),
                 bg=BG_PRIMARY,
                 fg=TEXT_PRIMARY)
title.pack(pady=20)

main_container = tk.Frame(root, bg=BG_PRIMARY)
main_container.pack(padx=30, fill="both", expand=True)

# Video
video_btn = tk.Button(main_container,
                      text="Select Video",
                      command=browse_video,
                      bg=ACCENT_PRIMARY,
                      fg="white")
video_btn.pack(pady=5)

video_label = tk.Label(main_container,
                       text="No video selected",
                       bg=BG_PRIMARY,
                       fg=TEXT_SECONDARY)
video_label.pack()

# Secret
secret_btn = tk.Button(main_container,
                       text="Select Secret File",
                       command=browse_secret,
                       bg=ACCENT_PRIMARY,
                       fg="white")
secret_btn.pack(pady=5)

secret_label = tk.Label(main_container,
                        text="No secret selected",
                        bg=BG_PRIMARY,
                        fg=TEXT_SECONDARY)
secret_label.pack()

# Pattern Selection
pattern_frame = tk.LabelFrame(main_container,
                              text="Frame Pattern",
                              bg=BG_CARD,
                              fg=TEXT_PRIMARY)
pattern_frame.pack(pady=15, fill="x")

pattern_var = tk.StringVar(value="fibonacci")
for p in ["all", "odd", "even", "fibonacci"]:
    tk.Radiobutton(pattern_frame,
                   text=p.capitalize(),
                   variable=pattern_var,
                   value=p,
                   command=lambda: set_pattern(pattern_var.get()),
                   bg=BG_CARD,
                   fg=TEXT_PRIMARY,
                   selectcolor=ACCENT_PRIMARY).pack(side="left", padx=15)

# Method Selection
method_frame = tk.LabelFrame(main_container,
                             text="Embedding Method",
                             bg=BG_CARD,
                             fg=TEXT_PRIMARY)
method_frame.pack(pady=15, fill="x")

method_var = tk.StringVar(value="lsb")
for m in ["lsb", "dct"]:
    tk.Radiobutton(method_frame,
                   text=m.upper(),
                   variable=method_var,
                   value=m,
                   command=lambda: set_method(method_var.get()),
                   bg=BG_CARD,
                   fg=TEXT_PRIMARY,
                   selectcolor=ACCENT_PRIMARY).pack(side="left", padx=25)

# Progress
progress_label = tk.Label(main_container,
                          text="Ready",
                          bg=BG_PRIMARY,
                          fg=TEXT_SECONDARY)
progress_label.pack()

progress_bar = ttk.Progressbar(main_container,
                               length=600,
                               mode='determinate')
progress_bar.pack(pady=10)

# Buttons
encode_btn = tk.Button(main_container,
                       text="Encode",
                       command=encode,
                       bg="#10b981",
                       fg="white",
                       state="disabled")
encode_btn.pack(pady=5)

decode_btn = tk.Button(main_container,
                       text="Decode",
                       command=decode,
                       bg="#3b82f6",
                       fg="white")
decode_btn.pack(pady=5)

# Log
log_text = scrolledtext.ScrolledText(main_container,
                                     height=8,
                                     bg=BG_SECONDARY,
                                     fg=TEXT_PRIMARY)
log_text.pack(fill="both", expand=True, pady=10)
log_text.config(state="disabled")

log("Application Ready")

root.mainloop()
