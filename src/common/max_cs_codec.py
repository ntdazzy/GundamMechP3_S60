# -*- coding: utf-8 -*-
"""Decode/encode MAX VN (and ZERO) .cs script files (4-byte len + XOR payload)."""
import struct


def decode_script(b):
    n = struct.unpack(">i", b[:4])[0]
    key = str(n).encode()
    data = bytearray(b[4:4 + n])
    for i in range(len(data)):
        data[i] ^= key[i % len(key)]
    pos = 0

    def rs():
        nonlocal pos
        v = struct.unpack(">h", data[pos:pos + 2])[0]; pos += 2; return v

    def ru():
        nonlocal pos
        v = struct.unpack(">H", data[pos:pos + 2])[0]; pos += 2; return v

    def rutf():
        nonlocal pos
        l = ru()
        s = bytes(data[pos:pos + l]).decode("utf-8", "replace"); pos += l; return s

    fnames = [rutf() for _ in range(rs())]
    strings = [rutf() for _ in range(rs())]
    sidx_arr = []
    sarr = []
    for _ in range(rs()):
        cnt = rs()
        idxs = [rs() for _ in range(cnt)]
        sidx_arr.append(idxs)
        sarr.append([strings[k] for k in idxs])
    iarr = []
    for _ in range(rs()):
        cnt = rs()
        iarr.append([struct.unpack(">i", data[pos + 4 * k:pos + 4 * k + 4])[0] for k in range(cnt)])
        pos += 4 * cnt
    tarr = []
    for _ in range(rs()):
        cnt = rs()
        tarr.append([rs() for _ in range(cnt)])
    assert pos == n, (pos, n)
    return {"functions": fnames, "strings": strings, "str_arrays": sarr,
            "str_idx_arrays": sidx_arr, "int_arrays": iarr, "short_arrays": tarr}


def encode_script(r):
    out = bytearray()

    def ws(v):
        out.extend(struct.pack(">h", v))

    def wu(v):
        out.extend(struct.pack(">H", v))

    def wutf(s):
        sb = s.encode("utf-8")
        wu(len(sb))
        out.extend(sb)

    strings = r["strings"]
    sidx = {}
    for i, s in enumerate(strings):
        sidx.setdefault(s, i)

    funcs = r["functions"]
    ws(len(funcs))
    for f in funcs:
        wutf(f)
    ws(len(strings))
    for s in strings:
        wutf(s)
    sidx_arr = r.get("str_idx_arrays")
    new_sidx_arr = []
    ws(len(r["str_arrays"]))
    for fi, arr in enumerate(r["str_arrays"]):
        ws(len(arr))
        orig_idxs = sidx_arr[fi] if (sidx_arr and fi < len(sidx_arr)) else None
        cur_idxs = []
        for j, s in enumerate(arr):
            if orig_idxs and j < len(orig_idxs) and 0 <= orig_idxs[j] < len(strings) and strings[orig_idxs[j]] == s:
                chosen = orig_idxs[j]
            else:
                chosen = sidx[s]
            ws(chosen)
            cur_idxs.append(chosen)
        new_sidx_arr.append(cur_idxs)
    if sidx_arr is not None:
        r["str_idx_arrays"] = new_sidx_arr
    ws(len(r["int_arrays"]))
    for arr in r["int_arrays"]:
        ws(len(arr))
        for v in arr:
            out.extend(struct.pack(">i", v))
    ws(len(r["short_arrays"]))
    for arr in r["short_arrays"]:
        ws(len(arr))
        for v in arr:
            ws(v)
    payload = bytes(out)
    n = len(payload)
    key = str(n).encode()
    enc = bytes(payload[i] ^ key[i % len(key)] for i in range(n))
    return struct.pack(">i", n) + enc


def enc_ins(op, arg=0):
    """Encode non-jump instruction (op 1..14, 23) with arg field (v>>5)-1024."""
    v = (((arg + 1024) << 5) | (op & 0x1F)) & 0xFFFF
    return v - 65536 if v >= 32768 else v


def dec_ins(h):
    v = h & 0xFFFF
    return v & 0x1F, (v >> 5) - 1024


def enc_jump(op, target):
    v = ((target << 5) | (op & 0x1F)) & 0xFFFF
    return v - 65536 if v >= 32768 else v
