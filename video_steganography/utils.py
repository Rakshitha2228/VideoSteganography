# utils.py
import struct

HEADER_FMT = ">I"  # 4-byte big-endian length prefix


def fibonacci_indices(limit):
    fib = []
    a, b = 0, 1
    while a < limit:
        fib.append(a)
        a, b = b, a + b
    return set(fib)


def select_indices(total, pattern):
    if pattern == "all":
        return list(range(total))
    if pattern == "odd":
        return [i for i in range(total) if i % 2 == 1]
    if pattern == "even":
        return [i for i in range(total) if i % 2 == 0]
    if pattern == "fibonacci":
        return sorted(list(fibonacci_indices(total)))
    raise ValueError("Unknown pattern: " + pattern)


def bytes_to_bits(data: bytes):
    for b in data:
        for i in range(7, -1, -1):
            yield (b >> i) & 1


def bits_to_bytes(bits):
    b = bytearray()
    cur = 0
    cnt = 0
    for bit in bits:
        cur = (cur << 1) | (bit & 1)
        cnt += 1
        if cnt == 8:
            b.append(cur)
            cur = 0
            cnt = 0
    return bytes(b)


def pack_header(length: int) -> bytes:
    return struct.pack(HEADER_FMT, length)


def unpack_header(b: bytes) -> int:
    return struct.unpack(HEADER_FMT, b)[0]