# gui_pastel.py
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from extract_frames import extract_frames
from encode_frames import encode_message
from decode_frames import decode_message
from reconstruct_video import reconstruct_video
import os

# Globals
video_path = ""
secret_path = ""
pattern = "fibonacci"

# Functions
def browse_video():
    global video_path
    video_path = filedialog.askopenfilename(title="Select Video",
                                            filetypes=[("MP4 Files", "*.mp4"), ("All Files", "*.*")])
    if video_path:
        video_label.config(text=os.path.basename(video_path))
        log("Video selected!")

def browse_secret():
    global secret_path
    secret_path = filedialog.askopenfilename(title="Select Secret File",
                                             filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
    if secret_path:
        secret_label.config(text=os.path.basename(secret_path))
        log("Secret file selected!")

def set_pattern(value):
    global pattern
    pattern = value
    log(f"Pattern set to {pattern.capitalize()}")

def log(message):
    log_text.config(state="normal")
    log_text.insert(tk.END, f"> {message}\n")
    log_text.see(tk.END)
    log_text.config(state="disabled")

def encode():
    if not video_path or not secret_path:
        messagebox.showerror("Error", "Select both video and secret file!")
        return
    os.makedirs("output/extracted_frames", exist_ok=True)
    os.makedirs("output/encoded_frames", exist_ok=True)
    log("Extracting frames...")
    root.update()
    frames, _ = extract_frames(video_path, "output/extracted_frames")
    log("Encoding message...")
    root.update()
    encode_message(frames, secret_path, "output/encoded_frames", pattern)
    log("Reconstructing video...")
    root.update()
    reconstruct_video("output/encoded_frames", "output/encoded_output.avi", 25)
    log("✅ Encoding complete! Video saved at output/encoded_output.avi")
    messagebox.showinfo("Success", "Message encoded and video reconstructed!")

def decode():
    os.makedirs("output", exist_ok=True)
    log("Decoding message...")
    root.update()
    decode_message("output/encoded_frames", pattern, "output/recovered_secret.txt")
    log("✅ Message decoded! Saved at output/recovered_secret.txt")
    messagebox.showinfo("Success", "Message decoded!")

# GUI
root = tk.Tk()
root.title("🌸 Pastel Video Stego Tool")
root.geometry("700x500")
root.configure(bg="#ffe6f0")  # Light pink background
root.resizable(False, False)

# Title
title = tk.Label(root, text="🌸 Video Steganography Tool", font=("Helvetica", 18, "bold"),
                 bg="#ffe6f0", fg="#ff4da6")
title.pack(pady=15)

# Video Selection Frame
video_frame = tk.LabelFrame(root, text="Step 1: Select Video", font=("Helvetica", 12, "bold"),
                            bg="#ffd9ec", fg="#ff4da6", padx=10, pady=10, bd=2, relief="ridge")
video_frame.pack(pady=5, fill="x", padx=20)
tk.Button(video_frame, text="Browse Video", command=browse_video, bg="#ff99cc", fg="white",
          font=("Helvetica", 11, "bold")).pack(side="left")
video_label = tk.Label(video_frame, text="No video selected", bg="#ffd9ec", fg="#b30059", font=("Helvetica", 11))
video_label.pack(side="left", padx=10)

# Secret File Frame
secret_frame = tk.LabelFrame(root, text="Step 2: Select Secret File", font=("Helvetica", 12, "bold"),
                             bg="#ffd9ec", fg="#ff4da6", padx=10, pady=10, bd=2, relief="ridge")
secret_frame.pack(pady=5, fill="x", padx=20)
tk.Button(secret_frame, text="Browse Secret", command=browse_secret, bg="#ff99cc", fg="white",
          font=("Helvetica", 11, "bold")).pack(side="left")
secret_label = tk.Label(secret_frame, text="No secret file selected", bg="#ffd9ec", fg="#b30059",
                        font=("Helvetica", 11))
secret_label.pack(side="left", padx=10)

# Pattern Frame
pattern_frame = tk.LabelFrame(root, text="Step 3: Choose Embedding Pattern", font=("Helvetica", 12, "bold"),
                              bg="#ffd9ec", fg="#ff4da6", padx=10, pady=10, bd=2, relief="ridge")
pattern_frame.pack(pady=10, fill="x", padx=20)
pattern_var = tk.StringVar(value="fibonacci")
patterns = ["all", "odd", "even", "fibonacci"]
for p in patterns:
    tk.Radiobutton(pattern_frame, text=p.capitalize(), variable=pattern_var, value=p,
                   command=lambda: set_pattern(pattern_var.get()), bg="#ffd9ec", fg="#b30059",
                   selectcolor="#ffb3d9", font=("Helvetica", 11, "bold")).pack(side="left", padx=15)

# Action Buttons
action_frame = tk.Frame(root, bg="#ffe6f0")
action_frame.pack(pady=15)
tk.Button(action_frame, text="Encode & Reconstruct", bg="#ff4da6", fg="white",
          font=("Helvetica", 12, "bold"), command=encode, width=20).pack(side="left", padx=10)
tk.Button(action_frame, text="Decode Message", bg="#ff4da6", fg="white",
          font=("Helvetica", 12, "bold"), command=decode, width=20).pack(side="left", padx=10)

# Status / Log Window
log_text = scrolledtext.ScrolledText(root, width=80, height=10, bg="#ffe6f0", fg="#b30059",
                                     font=("Helvetica", 10), state="disabled", bd=2, relief="sunken")
log_text.pack(pady=10, padx=10)

log("🌸 Pastel Video Stego Tool Ready. Select video and secret file to begin...")

root.mainloop()
