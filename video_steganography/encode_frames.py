# encode_frames.py
import cv2
from pathlib import Path
from utils import select_indices, bytes_to_bits, pack_header
from dct_stego import embed_dct


def encode_message(video_frames, secret_path, out_dir, pattern="fibonacci", method="lsb"):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Read secret file
    with open(secret_path, "rb") as f:
        secret_data = f.read()

    # Prepend 4-byte length header
    header = pack_header(len(secret_data))
    payload = header + secret_data

    # Convert to bit stream
    bits = list(bytes_to_bits(payload))

    frame_indices = set(select_indices(len(video_frames), pattern))
    bit_idx = 0

    print(f"📦 Encoding {len(secret_data)} bytes into "
          f"{len(frame_indices)} frames ({pattern}) using {method.upper()}...")

    for i, frame_path in enumerate(video_frames):
        frame = cv2.imread(frame_path)

        if i in frame_indices and bit_idx < len(bits):

            if method == "lsb":
                h, w, c = frame.shape
                flat = frame.flatten()

                for j in range(flat.size):
                    if bit_idx >= len(bits):
                        break
                    flat[j] = (flat[j] & 0xFE) | bits[bit_idx]
                    bit_idx += 1

                frame = flat.reshape((h, w, c))

            elif method == "dct":
                frame, bit_idx = embed_dct(frame, bits, bit_idx)

            else:
                raise ValueError("Invalid embedding method selected!")

        cv2.imwrite(str(out_dir / f"frame_{i:06d}.png"), frame)

    if bit_idx < len(bits):
        raise RuntimeError(
            f"⚠️ Not enough capacity! Only embedded {bit_idx}/{len(bits)} bits. "
            "Try a larger video or 'all' frame pattern."
        )

    print(f"✅ Encoding complete! {bit_idx} bits written across frames.")