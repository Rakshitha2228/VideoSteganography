import cv2
import numpy as np

# Quantization step — must be the same for embed and extract.
# Larger = more robust (survives more rounding), but slightly more visible.
QUANT_STEP = 25.0


def embed_dct(frame, bit_stream, bit_idx):
    frame_ycc = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
    y, cr, cb = cv2.split(frame_ycc)
    y = np.float32(y)

    h, w = y.shape

    for i in range(0, h - 8, 8):
        for j in range(0, w - 8, 8):
            if bit_idx >= len(bit_stream):
                break

            block = y[i:i+8, j:j+8].copy()
            dct_block = cv2.dct(block)

            # Quantise the mid-frequency coefficient, then force LSB to the bit
            coef = dct_block[4][4]
            quantised = round(coef / QUANT_STEP)
            # Make quantised value even/odd to carry the bit
            quantised = (int(quantised) & ~1) | bit_stream[bit_idx]
            dct_block[4][4] = quantised * QUANT_STEP
            bit_idx += 1

            y[i:i+8, j:j+8] = cv2.idct(dct_block)

        if bit_idx >= len(bit_stream):
            break

    # Clip back to valid uint8 range
    y = np.clip(y, 0, 255).astype(np.uint8)
    merged = cv2.merge([y, cr, cb])
    return cv2.cvtColor(merged, cv2.COLOR_YCrCb2BGR), bit_idx


def extract_dct(frame, bits):
    frame_ycc = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
    y, _, _ = cv2.split(frame_ycc)
    y = np.float32(y)

    h, w = y.shape

    for i in range(0, h - 8, 8):
        for j in range(0, w - 8, 8):
            block = y[i:i+8, j:j+8].copy()
            dct_block = cv2.dct(block)

            # Read the same coefficient and check its quantised parity
            coef = dct_block[4][4]
            quantised = int(round(coef / QUANT_STEP))
            bits.append(quantised & 1)

    return bits