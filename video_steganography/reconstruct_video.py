# reconstruct_video.py
import cv2
import os

def reconstruct_video(frames_dir, output_video, fps=25):
    frame_files = sorted([
        os.path.join(frames_dir, f)
        for f in os.listdir(frames_dir) if f.endswith(".png")
    ])

    if not frame_files:
        raise RuntimeError("No frames found to reconstruct!")

    first_frame = cv2.imread(frame_files[0])
    h, w, _ = first_frame.shape

    # Use FFV1 lossless codec — preserves every pixel exactly (no LSB corruption)
    # Falls back to raw uncompressed if FFV1 not available
    fourcc = cv2.VideoWriter_fourcc(*'FFV1')
    out = cv2.VideoWriter(output_video, fourcc, fps, (w, h))

    if not out.isOpened():
        # Fallback: uncompressed RGB
        print("⚠ FFV1 not available, falling back to uncompressed...")
        fourcc = cv2.VideoWriter_fourcc(*'RGBA')
        out = cv2.VideoWriter(output_video, fourcc, fps, (w, h))

    for f in frame_files:
        out.write(cv2.imread(f))

    out.release()
    print(f"🎬 Reconstructed (lossless) → {output_video}")