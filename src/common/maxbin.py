# -*- coding: utf-8 -*-
"""Unpack / pack MAX VN .bin resource bundles (XOR 0x05)."""
import struct

def unpack_bin(b):
    hs = struct.unpack(">h", b[:2])[0]
    entries = []
    pos = 2
    total = 0
    while total < hs:
        l = struct.unpack(">H", b[pos:pos + 2])[0]; pos += 2
        name = b[pos:pos + l].decode("utf-8", "replace"); pos += l
        size = struct.unpack(">h", b[pos:pos + 2])[0]; pos += 2
        entries.append((name, size))
        total += l + 4
    assert pos == 2 + hs, (pos, hs)
    out = {}
    for name, size in entries:
        raw = b[pos:pos + size]; pos += size
        out[name] = bytes(x ^ 5 for x in raw)
    assert pos == len(b), (pos, len(b))
    return entries, out

def pack_bin(entries_data):
    """entries_data: list of (name, decrypted_bytes)"""
    tbl = bytearray()
    data = bytearray()
    for name, raw in entries_data:
        nb = name.encode("utf-8")
        assert len(nb) < 65536
        tbl += struct.pack(">H", len(nb)) + nb + struct.pack(">h", len(raw))
        data += bytes(x ^ 5 for x in raw)
    out = struct.pack(">h", len(tbl)) + bytes(tbl) + bytes(data)
    return out
