# decode_frames.py
import cv2
import os
from utils import select_indices, bits_to_bytes, unpack_header
from dct_stego import extract_dct


def decode_message(frames_dir,
                   pattern="all",
                   out_file="output/recovered_secret.txt",
                   method="lsb"):

    # Collect frame files
    frame_files = sorted([
        os.path.join(frames_dir, f)
        for f in os.listdir(frames_dir)
        if f.endswith(".png")
    ])

    if not frame_files:
        raise RuntimeError("No frames found for decoding!")

    frame_indices = select_indices(len(frame_files), pattern)

    bits = []

    print(f"🔍 Decoding from {len(frame_indices)} frames "
          f"({pattern}) using {method.upper()} method...")

    # Read selected frames and extract bits
    for i in frame_indices:
        frame = cv2.imread(frame_files[i])

        if method == "lsb":
            bits.extend(frame.flatten() & 1)

        elif method == "dct":
            bits = extract_dct(frame, bits)

        else:
            raise ValueError("Invalid decoding method selected!")

    # Convert bits → bytes
    data = bits_to_bytes(bits)

    if len(data) < 4:
        raise RuntimeError("Decoded data too small. Wrong method or pattern?")

    # First 4 bytes = message length
    msg_len = unpack_header(data[:4])

    if msg_len > len(data) - 4:
        raise RuntimeError(
            f"Header says {msg_len} bytes but only {len(data) - 4} available. "
            "Check that pattern and method match encoding settings."
        )

    # Extract actual message
    msg_bytes = data[4: 4 + msg_len]

    os.makedirs(os.path.dirname(out_file) if os.path.dirname(out_file) else ".", exist_ok=True)

    with open(out_file, "wb") as f:
        f.write(msg_bytes)

    print(f"✅ Decoded {msg_len} bytes → {out_file}")
    return msg_bytes