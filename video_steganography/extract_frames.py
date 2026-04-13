# extract_frames.py
import cv2
from pathlib import Path

def extract_frames(video_path, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")

    fps = int(cap.get(cv2.CAP_PROP_FPS)) or 25
    frame_paths = []
    count = 0
    print("🎞️ Extracting frames...")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        fname = out_dir / f"frame_{count:06d}.png"
        cv2.imwrite(str(fname), frame)
        frame_paths.append(str(fname))
        count += 1
        if count % 100 == 0:
            print(f"  Extracted {count} frames...")
    cap.release()
    print(f"✅ Total {count} frames saved in {out_dir}")
    return frame_paths, fps