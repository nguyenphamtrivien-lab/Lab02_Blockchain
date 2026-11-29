"""
OpenSSL 3.x & Cross-Platform Compatibility Patch for python-bitcoinlib.

Why this is needed:
`python-bitcoinlib` uses `ctypes.util.find_library('ssl')` or `'libeay32'` to load
OpenSSL's secp256k1 EC_KEY functions, and calls `hashlib.new('ripemd160')`.
On modern Windows Python (3.11-3.14, MSYS2 UCRT64, or Official Python), the bundled
OpenSSL 3.x DLL is named `libcrypto-3-x64.dll` or `libcrypto-3.dll` inside `DLLs/` or `bin/`,
so `find_library('ssl')` returns `None` and raises a TypeError on import.

Importing this module before `import bitcoin` transparently locates the bundled
`libcrypto` shared library and guarantees `ripemd160` support in `hashlib`.
"""
import ctypes
import ctypes.util
import glob
import hashlib
import os
import sys


def apply_openssl_patch() -> str | None:
    """Locate libcrypto DLL on Windows/POSIX and patch ctypes.util.find_library if needed."""
    original_find_library = ctypes.util.find_library

    # Candidate paths for libcrypto on Windows (Official Python & MSYS2/Conda)
    candidate_patterns = [
        os.path.join(sys.base_prefix, "DLLs", "libcrypto*.dll"),
        os.path.join(sys.base_prefix, "bin", "libcrypto*.dll"),
        os.path.join(sys.base_prefix, "Library", "bin", "libcrypto*.dll"),
        os.path.join(sys.prefix, "DLLs", "libcrypto*.dll"),
        os.path.join(sys.prefix, "bin", "libcrypto*.dll"),
    ]

    discovered_dll = None
    for pattern in candidate_patterns:
        matches = glob.glob(pattern)
        if matches:
            discovered_dll = matches[0]
            break

    if discovered_dll is None:
        # Try PATH search for libcrypto*.dll on Windows
        if os.name == "nt":
            for path_dir in os.environ.get("PATH", "").split(os.pathsep):
                if not path_dir:
                    continue
                matches = glob.glob(os.path.join(path_dir, "libcrypto*.dll"))
                if matches:
                    discovered_dll = matches[0]
                    break

    def patched_find_library(name: str):
        res = original_find_library(name)
        if res:
            return res
        if name in ("ssl.35", "ssl", "libeay32", "crypto", "libcrypto") and discovered_dll:
            return discovered_dll
        return None

    ctypes.util.find_library = patched_find_library

    # Verify ripemd160 availability in hashlib; fallback to OpenSSL EVP via libcrypto if disabled
    try:
        hashlib.new("ripemd160", b"test")
    except ValueError:
        _patch_hashlib_ripemd160(discovered_dll)

    return discovered_dll


def _patch_hashlib_ripemd160(dll_path: str | None) -> None:
    """Provide a pure-Python/ctypes fallback for hashlib.new('ripemd160') if OpenSSL legacy provider is off."""
    orig_new = hashlib.new

    class _PureRipemd160:
        """Pure-Python RIPEMD-160 implementation (RFC 2286 / ISO/IEC 10118-3) as zero-dependency fallback."""
        def __init__(self, data: bytes = b""):
            self._buf = bytearray(data)

        def update(self, data: bytes) -> None:
            self._buf.extend(data)

        def digest(self) -> bytes:
            return _ripemd160_bytes(bytes(self._buf))

        def hexdigest(self) -> str:
            return self.digest().hex()

    def patched_new(name: str, data: bytes = b"", **kwargs):
        if name.lower() == "ripemd160":
            try:
                return orig_new(name, data, **kwargs)
            except ValueError:
                return _PureRipemd160(data)
        return orig_new(name, data, **kwargs)

    hashlib.new = patched_new


def _ripemd160_bytes(msg: bytes) -> bytes:
    """Compact specification-compliant RIPEMD-160 digest function."""
    import struct

    RL = [
        0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
        7, 4, 13, 1, 10, 6, 15, 3, 12, 0, 9, 5, 2, 14, 11, 8,
        3, 10, 14, 4, 9, 15, 8, 1, 2, 7, 0, 6, 13, 11, 5, 12,
        1, 9, 11, 10, 0, 8, 12, 4, 13, 3, 7, 15, 14, 5, 6, 2,
        4, 0, 5, 9, 7, 12, 2, 10, 14, 1, 3, 8, 11, 6, 15, 13,
    ]
    RR = [
        5, 14, 7, 0, 9, 2, 11, 4, 13, 6, 15, 8, 1, 10, 3, 12,
        6, 11, 3, 7, 0, 13, 5, 10, 14, 15, 8, 12, 4, 9, 1, 2,
        15, 5, 1, 3, 7, 14, 6, 9, 11, 8, 12, 2, 10, 0, 4, 13,
        8, 6, 4, 1, 3, 11, 15, 0, 5, 12, 2, 13, 9, 7, 10, 14,
        12, 15, 10, 4, 1, 5, 8, 7, 6, 2, 13, 14, 0, 3, 9, 11,
    ]
    SL = [
        11, 14, 15, 12, 5, 8, 7, 9, 11, 13, 14, 15, 6, 7, 9, 8,
        7, 6, 8, 13, 11, 9, 7, 15, 7, 12, 15, 9, 11, 7, 13, 12,
        11, 13, 6, 7, 14, 9, 13, 15, 14, 8, 13, 6, 5, 12, 7, 5,
        11, 12, 14, 15, 14, 15, 9, 8, 9, 14, 5, 6, 8, 6, 5, 12,
        9, 15, 5, 11, 6, 8, 13, 12, 5, 12, 13, 14, 11, 8, 5, 6,
    ]
    SR = [
        8, 9, 9, 11, 13, 15, 15, 5, 7, 7, 8, 11, 14, 14, 12, 6,
        9, 13, 15, 7, 12, 8, 9, 11, 7, 7, 12, 7, 6, 15, 13, 11,
        9, 7, 15, 11, 8, 6, 6, 14, 12, 13, 5, 14, 13, 13, 7, 5,
        15, 5, 8, 11, 14, 14, 6, 14, 6, 9, 12, 9, 12, 5, 15, 8,
        8, 5, 12, 9, 12, 5, 14, 6, 8, 13, 6, 5, 15, 13, 11, 11,
    ]
    KL = [0x00000000, 0x5A827999, 0x6ED9EBA1, 0x8F1BBCDC, 0xA953FD4E]
    KR = [0x50A28BE6, 0x5C4DD124, 0x6D703EF3, 0x7A6D76E9, 0x00000000]

    def f(j, x, y, z):
        if j < 16:
            return x ^ y ^ z
        if j < 32:
            return (x & y) | (~x & z)
        if j < 48:
            return (x | (~y & 0xFFFFFFFF)) ^ z
        if j < 64:
            return (x & z) | (y & ~z)
        return x ^ (y | (~z & 0xFFFFFFFF))

    def rol(x, n):
        x &= 0xFFFFFFFF
        return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF

    ml = len(msg)
    msg += b"\x80"
    msg += b"\x00" * ((56 - len(msg) % 64) % 64)
    msg += struct.pack("<Q", ml * 8)

    h0, h1, h2, h3, h4 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0
    for offset in range(0, len(msg), 64):
        X = struct.unpack("<16I", msg[offset:offset + 64])
        al, bl, cl, dl, el = h0, h1, h2, h3, h4
        ar, br, cr, dr, er = h0, h1, h2, h3, h4
        for j in range(80):
            rnd = j // 16
            tl = (al + f(j, bl, cl, dl) + X[RL[j]] + KL[rnd]) & 0xFFFFFFFF
            tl = (rol(tl, SL[j]) + el) & 0xFFFFFFFF
            al, el, dl, cl, bl = el, dl, rol(cl, 10), bl, tl

            tr = (ar + f(79 - j, br, cr, dr) + X[RR[j]] + KR[rnd]) & 0xFFFFFFFF
            tr = (rol(tr, SR[j]) + er) & 0xFFFFFFFF
            ar, er, dr, cr, br = er, dr, rol(cr, 10), br, tr

        t = (h1 + cl + dr) & 0xFFFFFFFF
        h1 = (h2 + dl + er) & 0xFFFFFFFF
        h2 = (h3 + el + ar) & 0xFFFFFFFF
        h3 = (h4 + al + br) & 0xFFFFFFFF
        h4 = (h0 + bl + cr) & 0xFFFFFFFF
        h0 = t

    return struct.pack("<5I", h0, h1, h2, h3, h4)


# Automatically apply on import
apply_openssl_patch()
