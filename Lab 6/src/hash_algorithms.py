"""MD5 and RFC 1320 MD4 hash functions with decimal conversion helpers."""

import hashlib
import struct
from typing import Tuple


def _left_rotate(value: int, shift: int) -> int:
    """Rotate a 32-bit unsigned integer left by shift bits."""
    value &= 0xFFFFFFFF
    return ((value << shift) | (value >> (32 - shift))) & 0xFFFFFFFF


def md4_bytes(data: bytes) -> bytes:
    """Compute the 128-bit MD4 digest of raw bytes according to RFC 1320."""
    orig_len_bits = (8 * len(data)) & 0xFFFFFFFFFFFFFFFF
    padded = bytearray(data)
    padded.append(0x80)
    while len(padded) % 64 != 56:
        padded.append(0x00)
    padded.extend(struct.pack("<Q", orig_len_bits))

    a, b, c, d = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476

    for offset in range(0, len(padded), 64):
        x = struct.unpack_from("<16I", padded, offset)
        aa, bb, cc, dd = a, b, c, d

        # Round 1
        r1_shifts = (3, 7, 11, 19)
        for i in range(16):
            s = r1_shifts[i % 4]
            if i % 4 == 0:
                a = _left_rotate(a + ((b & c) | (~b & d)) + x[i], s)
            elif i % 4 == 1:
                d = _left_rotate(d + ((a & b) | (~a & c)) + x[i], s)
            elif i % 4 == 2:
                c = _left_rotate(c + ((d & a) | (~d & b)) + x[i], s)
            else:
                b = _left_rotate(b + ((c & d) | (~c & a)) + x[i], s)

        # Round 2
        r2_order = (0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15)
        r2_shifts = (3, 5, 9, 13)
        for i, k in enumerate(r2_order):
            s = r2_shifts[i % 4]
            if i % 4 == 0:
                a = _left_rotate(a + ((b & c) | (b & d) | (c & d)) + x[k] + 0x5A827999, s)
            elif i % 4 == 1:
                d = _left_rotate(d + ((a & b) | (a & c) | (b & c)) + x[k] + 0x5A827999, s)
            elif i % 4 == 2:
                c = _left_rotate(c + ((d & a) | (d & b) | (a & b)) + x[k] + 0x5A827999, s)
            else:
                b = _left_rotate(b + ((c & d) | (c & a) | (d & a)) + x[k] + 0x5A827999, s)

        # Round 3
        r3_order = (0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15)
        r3_shifts = (3, 9, 11, 15)
        for i, k in enumerate(r3_order):
            s = r3_shifts[i % 4]
            if i % 4 == 0:
                a = _left_rotate(a + (b ^ c ^ d) + x[k] + 0x6ED9EBA1, s)
            elif i % 4 == 1:
                d = _left_rotate(d + (a ^ b ^ c) + x[k] + 0x6ED9EBA1, s)
            elif i % 4 == 2:
                c = _left_rotate(c + (d ^ a ^ b) + x[k] + 0x6ED9EBA1, s)
            else:
                b = _left_rotate(b + (c ^ d ^ a) + x[k] + 0x6ED9EBA1, s)

        a = (a + aa) & 0xFFFFFFFF
        b = (b + bb) & 0xFFFFFFFF
        c = (c + cc) & 0xFFFFFFFF
        d = (d + dd) & 0xFFFFFFFF

    return struct.pack("<4I", a, b, c, d)


def compute_md5(message: str) -> Tuple[str, int]:
    """Return lowercase hexadecimal MD5 digest and its big-endian decimal integer."""
    digest_hex = hashlib.md5(message.encode("utf-8")).hexdigest()
    return digest_hex, int(digest_hex, 16)


def compute_md4(message: str) -> Tuple[str, int]:
    """Return lowercase hexadecimal MD4 digest and its big-endian decimal integer."""
    digest_hex = md4_bytes(message.encode("utf-8")).hex()
    return digest_hex, int(digest_hex, 16)


def select_hash_index(student_number: int = 25) -> int:
    """Resolve algorithm index i = (k mod 24) + 1 from student catalog number k."""
    return (student_number % 24) + 1
