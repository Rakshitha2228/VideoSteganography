# gui.py
import tkinter as tk
from tkinter import filedialog, messagebox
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
        status_label.config(text="Video selected!")

def browse_secret():
    global secret_path
    secret_path = filedialog.askopenfilename(title="Select Secret File",
                                             filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
    if secret_path:
        secret_label.config(text=os.path.basename(secret_path))
        status_label.config(text="Secret file selected!")

def set_pattern(value):
    global pattern
    pattern = value
    status_label.config(text=f"Pattern set to {pattern.capitalize()}")

def encode():
    if not video_path or not secret_path:
        messagebox.showerror("Error", "Select both video and secret file!")
        return
    os.makedirs("output/extracted_frames", exist_ok=True)
    os.makedirs("output/encoded_frames", exist_ok=True)
    status_label.config(text="Extracting frames...")
    root.update()
    frames, _ = extract_frames(video_path, "output/extracted_frames")
    status_label.config(text="Encoding message...")
    root.update()
    encode_message(frames, secret_path, "output/encoded_frames", pattern)
    status_label.config(text="Reconstructing video...")
    root.update()
    reconstruct_video("output/encoded_frames", "output/encoded_output.avi", 25)
    status_label.config(text="✅ Encoding complete! Video saved at output/encoded_output.avi")
    messagebox.showinfo("Success", "Message encoded and video reconstructed!")

def decode():
    os.makedirs("output", exist_ok=True)
    status_label.config(text="Decoding message...")
    root.update()
    decode_message("output/encoded_frames", pattern, "output/recovered_secret.txt")
    status_label.config(text="✅ Message decoded! Saved at output/recovered_secret.txt")
    messagebox.showinfo("Success", "Message decoded!")

# GUI
root = tk.Tk()
root.title("Video Steganography Tool")
root.geometry("600x450")
root.resizable(False, False)
root.configure(bg="#1f1f2e")

# Title
title = tk.Label(root, text="🎬 Video Steganography Tool", font=("Helvetica", 18, "bold"), bg="#1f1f2e", fg="#00ffcc")
title.pack(pady=15)

# Video Frame
video_frame = tk.LabelFrame(root, text="Step 1: Select Video", font=("Helvetica", 12, "bold"),
                            bg="#2b2b3c", fg="#ffffff", padx=10, pady=10)
video_frame.pack(pady=5, fill="x", padx=20)
tk.Button(video_frame, text="Browse Video", command=browse_video, bg="#00bfff", fg="white").pack(side="left")
video_label = tk.Label(video_frame, text="No video selected", bg="#2b2b3c", fg="#ffffff")
video_label.pack(side="left", padx=10)

# Secret Frame
secret_frame = tk.LabelFrame(root, text="Step 2: Select Secret File", font=("Helvetica", 12, "bold"),
                             bg="#2b2b3c", fg="#ffffff", padx=10, pady=10)
secret_frame.pack(pady=5, fill="x", padx=20)
tk.Button(secret_frame, text="Browse Secret", command=browse_secret, bg="#ff8c00", fg="white").pack(side="left")
secret_label = tk.Label(secret_frame, text="No secret file selected", bg="#2b2b3c", fg="#ffffff")
secret_label.pack(side="left", padx=10)

# Pattern Frame
pattern_frame = tk.LabelFrame(root, text="Step 3: Choose Embedding Pattern", font=("Helvetica", 12, "bold"),
                              bg="#2b2b3c", fg="#ffffff", padx=10, pady=10)
pattern_frame.pack(pady=10, fill="x", padx=20)
pattern_var = tk.StringVar(value="fibonacci")
patterns = ["all", "odd", "even", "fibonacci"]
for p in patterns:
    tk.Radiobutton(pattern_frame, text=p.capitalize(), variable=pattern_var, value=p,
                   command=lambda: set_pattern(pattern_var.get()), bg="#2b2b3c", fg="white",
                   selectcolor="#44475a").pack(side="left", padx=15)

# Action Buttons Frame
action_frame = tk.Frame(root, bg="#1f1f2e")
action_frame.pack(pady=20)
tk.Button(action_frame, text="Encode & Reconstruct Video", bg="#28a745", fg="white",
          font=("Helvetica", 12, "bold"), command=encode).pack(side="left", padx=10)
tk.Button(action_frame, text="Decode Message", bg="#007bff", fg="white",
          font=("Helvetica", 12, "bold"), command=decode).pack(side="left", padx=10)

# Status Label
status_label = tk.Label(root, text="Select video and secret file to start...", bg="#1f1f2e", fg="#ffcc00",
                        font=("Helvetica", 11, "italic"))
status_label.pack(pady=10)

root.mainloop()
