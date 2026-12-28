# -*- coding: utf-8 -*-
"""
Bộ codec nhị phân 2 chiều (lossless round-trip) cho dự án MAX Mở Rộng Full (Nokia E72 320x240):
- .te (Table Element: parse_te / pack_te + kiểm tra bảng ký tự font.bin)
- .se (Scene Element: parse_se / pack_se + helper đóng bản đồ 16x16, cổng chuyển cảnh, NPC/rương)
- .ie (Image Element: parse_ie / recolor_ie_png giữ nguyên 100% nét vẽ Pixel Art 1:1 gốc)
- .cs (Compiled Script: CsFunc & CsScriptBuilder biên dịch kịch bản sang bytecode máy ảo 16-bit)
"""
from pathlib import Path
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from maxbin import unpack_bin, pack_bin  # noqa: E402
from max_cs_codec import decode_script, encode_script, enc_ins, dec_ins, enc_jump  # noqa: E402


# ==============================================================================
# 1. KIỂM TRA BẢNG KÝ TỰ FONT.BIN CỦA MAX (TRÁNH 100% KÝ TỰ THIẾU TRÊN NOKIA E72)
# ==============================================================================
def load_font_charset(font_bin_bytes: bytes) -> set:
    ulen = struct.unpack_from(">H", font_bin_bytes, 0)[0]
    chars = set(font_bin_bytes[2 : 2 + ulen].decode("utf-8"))
    return chars


def sanitize_for_max_font(text: str, allowed_chars: set) -> str:
    # font.bin của MAX có đủ 100% nguyên âm tiếng Việt hoa/thường + đ/Đ, chỉ thiếu dấu '=' và '–'
    rep = (
        text.replace("=", ":")
        .replace("–", "-")
        .replace("“", '"')
        .replace("”", '"')
        .replace("’", "'")
        .replace("‘", "'")
    )
    bad = [ch for ch in rep if ch not in allowed_chars and ch not in "\r\n"]
    if bad:
        raise ValueError(f"Chuỗi chứa ký tự ngoài font.bin {set(bad)}: {text!r}")
    return rep


# ==============================================================================
# 2. CODEC BẢNG DỮ LIỆU .TE (100% KHỚP ct.class)
# ==============================================================================
def parse_te(raw: bytes):
    pos = 0
    ver = struct.unpack_from(">i", raw, pos)[0]
    pos += 4

    def u16():
        nonlocal pos
        v = struct.unpack_from(">H", raw, pos)[0]
        pos += 2
        return v

    strs = []
    for _ in range(u16()):
        sz = u16()
        strs.append(raw[pos : pos + sz].decode("utf-8"))
        pos += sz

    schema = [[u16() for _ in range(u16())] for _ in range(u16())]
    n_off = u16()
    offsets = [u16() for _ in range(n_off)]
    dlen = u16()
    assert pos + dlen == len(raw), (pos, dlen, len(raw))

    rows = []
    for i in range(0, n_off, 2):
        rid, roff = offsets[i], offsets[i + 1]
        rp = pos + roff
        sizes = struct.unpack_from(f">{len(schema)}H", raw, rp)
        rp += 2 * len(schema)
        subrows = []
        for si, cols in enumerate(schema):
            end_s = rp + sizes[si]
            entries = []
            while rp < end_s:
                ent = []
                for ct in cols:
                    if ct == 0:
                        idx = struct.unpack_from(">H", raw, rp)[0]
                        rp += 2
                        ent.append(strs[idx])
                    elif ct == 1:
                        ent.append(struct.unpack_from(">i", raw, rp)[0])
                        rp += 4
                    elif ct == 2:
                        ent.append(struct.unpack_from(">h", raw, rp)[0])
                        rp += 2
                    elif ct == 3:
                        ent.append(struct.unpack_from(">b", raw, rp)[0])
                        rp += 1
                    else:
                        raise ValueError(f"Unknown .te col type {ct}")
                entries.append(ent if len(cols) > 1 else ent[0])
            assert rp == end_s, (rp, end_s)
            subrows.append(entries)
        rows.append((rid, subrows))
    return ver, schema, rows


def pack_te(ver: int, schema: list, rows: list, allowed_chars: set = None) -> bytes:
    pool = []
    pool_idx = {}

    def intern_str(s: str) -> int:
        if allowed_chars is not None:
            s = sanitize_for_max_font(s, allowed_chars)
        if s not in pool_idx:
            pool_idx[s] = len(pool)
            pool.append(s)
        return pool_idx[s]

    # First pass: pack all row blobs and intern strings in deterministic order
    offsets = []
    data_buf = bytearray()
    for rid, subrows in rows:
        assert len(subrows) == len(schema), (rid, len(subrows), len(schema))
        roff = len(data_buf)
        assert roff < 65536, f".te data offset overflow: {roff}"
        offsets.extend([rid, roff])

        sub_blobs = []
        for cols, entries in zip(schema, subrows):
            sb = bytearray()
            for ent in entries:
                vals = ent if len(cols) > 1 else [ent]
                assert len(vals) == len(cols), (rid, cols, vals)
                for ct, val in zip(cols, vals):
                    if ct == 0:
                        sb.extend(struct.pack(">H", intern_str(str(val))))
                    elif ct == 1:
                        sb.extend(struct.pack(">i", int(val)))
                    elif ct == 2:
                        sb.extend(struct.pack(">h", int(val)))
                    elif ct == 3:
                        sb.extend(struct.pack(">b", int(val)))
                    else:
                        raise ValueError(ct)
            sub_blobs.append(bytes(sb))

        for sb in sub_blobs:
            data_buf.extend(struct.pack(">H", len(sb)))
        for sb in sub_blobs:
            data_buf.extend(sb)

    out = bytearray()
    out.extend(struct.pack(">iH", ver, len(pool)))
    for s in pool:
        b = s.encode("utf-8")
        out.extend(struct.pack(">H", len(b)) + b)

    out.extend(struct.pack(">H", len(schema)))
    for cols in schema:
        out.extend(struct.pack(">H", len(cols)))
        for ct in cols:
            out.extend(struct.pack(">H", ct))

    out.extend(struct.pack(">H", len(offsets)))
    for ov in offsets:
        out.extend(struct.pack(">H", ov))

    assert len(data_buf) < 65536, f".te total data_buf > 64KB: {len(data_buf)}"
    out.extend(struct.pack(">H", len(data_buf)))
    out.extend(data_buf)
    assert len(out) < 32767, f".te total file > 32767 signed short in te.bin: {len(out)}"
    return bytes(out)


# ==============================================================================
# 3. CODEC BẢN ĐỒ .SE (100% KHỚP br.class + cm.class)
# ==============================================================================
def make_tile_word(ts_idx: int, frame_idx: int, rot: int = 0, flag: int = 0) -> int:
    """
    Đóng gói ô gạch 16-bit của bản đồ .se:
    - bits 15..14: tileset index (0..3)
    - bits 13..7 : tile frame index (0..127)
    - bits 6..5  : phép xoay/lật (0..3 -> MIDP transform = rot << 1)
    - bits 4..0  : cờ va chạm / sự kiện (0 = đi được, 1 = tường chặn, 6 + k = gọi sceneEvent_1(k))
    """
    u = ((ts_idx & 3) << 14) | ((frame_idx & 127) << 7) | ((rot & 3) << 5) | (flag & 31)
    return u - 65536 if u >= 32768 else u


def parse_se(raw: bytes) -> dict:
    p = 0
    ver = struct.unpack_from(">i", raw, p)[0]
    p += 4
    tw, th, cols, rows, n_ts = struct.unpack_from(">5h", raw, p)
    p += 10
    tilesets = []
    for _ in range(n_ts):
        ul = struct.unpack_from(">H", raw, p)[0]
        p += 2
        tilesets.append(raw[p : p + ul].decode("utf-8"))
        p += ul
    raw_grid = struct.unpack_from(f">{cols * rows}h", raw, p)
    p += 2 * cols * rows
    # Chuyển sang mảng 2 chiều grid[x][y] để dễ chỉnh sửa tọa độ (x, y)
    grid = [list(raw_grid[x * rows : (x + 1) * rows]) for x in range(cols)]

    n_ov = struct.unpack_from(">h", raw, p)[0]
    p += 2
    overlays = []
    for _ in range(n_ov):
        ul = struct.unpack_from(">H", raw, p)[0]
        p += 2
        overlays.append(raw[p : p + ul].decode("utf-8"))
        p += ul

    n_props = struct.unpack_from(">h", raw, p)[0]
    p += 2
    props = [list(struct.unpack_from(">6h", raw, p + 12 * i)) for i in range(n_props)]
    p += 12 * n_props

    n_anim = struct.unpack_from(">h", raw, p)[0]
    p += 2
    anims = []
    for _ in range(n_anim):
        ul = struct.unpack_from(">H", raw, p)[0]
        p += 2
        anims.append(raw[p : p + ul].decode("utf-8"))
        p += ul

    n_img = struct.unpack_from(">h", raw, p)[0]
    p += 2
    imgs = []
    for _ in range(n_img):
        ul = struct.unpack_from(">H", raw, p)[0]
        p += 2
        imgs.append(raw[p : p + ul].decode("utf-8"))
        p += ul

    n_ent = struct.unpack_from(">h", raw, p)[0]
    p += 2
    ents = []
    for _ in range(n_ent):
        eid, kind, ridx, st, x, y, lay, exl = struct.unpack_from(">8h", raw, p)
        p += 16
        ex = list(struct.unpack_from(f">{exl}h", raw, p))
        p += 2 * exl
        ents.append({
            "id": eid, "kind": kind, "ref": ridx, "state": st,
            "x": x, "y": y, "layer": lay, "extra": ex,
        })
    assert p == len(raw), (p, len(raw))
    return {
        "version": ver, "tile_w": tw, "tile_h": th, "cols": cols, "rows": rows,
        "tilesets": tilesets, "grid": grid, "overlays": overlays, "props": props,
        "anims": anims, "imgs": imgs, "ents": ents,
    }


def pack_se(se: dict) -> bytes:
    out = bytearray()
    cols, rows = se["cols"], se["rows"]
    out.extend(struct.pack(">i5h", se.get("version", 110), 16, 16, cols, rows, len(se["tilesets"])))
    for ts in se["tilesets"]:
        b = ts.encode("utf-8")
        out.extend(struct.pack(">H", len(b)) + b)
    for x in range(cols):
        assert len(se["grid"][x]) == rows
        out.extend(struct.pack(f">{rows}h", *se["grid"][x]))
    out.extend(struct.pack(">h", len(se["overlays"])))
    for ov in se["overlays"]:
        b = ov.encode("utf-8")
        out.extend(struct.pack(">H", len(b)) + b)
    out.extend(struct.pack(">h", len(se["props"])))
    for pr in se["props"]:
        out.extend(struct.pack(">6h", *pr))
    out.extend(struct.pack(">h", len(se["anims"])))
    for an in se["anims"]:
        b = an.encode("utf-8")
        out.extend(struct.pack(">H", len(b)) + b)
    out.extend(struct.pack(">h", len(se["imgs"])))
    for im in se["imgs"]:
        b = im.encode("utf-8")
        out.extend(struct.pack(">H", len(b)) + b)
    out.extend(struct.pack(">h", len(se["ents"])))
    for e in se["ents"]:
        ex = e.get("extra", [])
        out.extend(struct.pack(">8h", e["id"], e["kind"], e["ref"], e["state"], e["x"], e["y"], e.get("layer", 0), len(ex)))
        if ex:
            out.extend(struct.pack(f">{len(ex)}h", *ex))
    assert len(out) < 32767, f".se size overflow: {len(out)}"
    return bytes(out)


def set_se_rect_flag(se: dict, x0: int, y0: int, w: int, h: int, flag: int):
    """Gắn cờ va chạm (0=đi được, 1=tường, 6+k=sceneEvent_1(k)) lên vùng ô (x0..x0+w-1, y0..y0+h-1)."""
    cols, rows = se["cols"], se["rows"]
    for x in range(max(0, x0), min(cols, x0 + w)):
        for y in range(max(0, y0), min(rows, y0 + h)):
            u = (se["grid"][x][y] & 0xFFE0) | (flag & 31)
            se["grid"][x][y] = u - 65536 if u >= 32768 else u


def clear_se_triggers(se: dict):
    """Xóa sạch mọi vùng kích hoạt sự kiện cũ (giữ nguyên gạch nền và tường chặn flag==1), xóa extra trigger cũ."""
    cols, rows = se["cols"], se["rows"]
    for x in range(cols):
        for y in range(rows):
            low = se["grid"][x][y] & 31
            if low >= 2:
                u = se["grid"][x][y] & 0xFFE0
                se["grid"][x][y] = u - 65536 if u >= 32768 else u


def add_se_anim_entity(se: dict, ent_id: int, ae_path: str, state: int, tile_x: int, tile_y: int, interactable: bool = False, layer: int = 0):
    if ae_path not in se["anims"]:
        se["anims"].append(ae_path)
    ridx = se["anims"].index(ae_path)
    se["ents"].append({
        "id": ent_id,
        "kind": 1,
        "ref": ridx,
        "state": state,
        "x": tile_x * 16 + 8,
        "y": tile_y * 16 + 12,
        "layer": layer,
        "extra": [32, 32, 0] if interactable else [],
    })


# ==============================================================================
# 4. ĐỘ BẢNG MÀU PIXEL ART 1:1 TRONG FILE .IE (GIỮ NGUYÊN 100% VIỀN & ĐỘ SẮC NÉT)
# ==============================================================================
def _png_chunks(png_bytes: bytes):
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    chunks = []
    while pos < len(png_bytes):
        ln = struct.unpack_from(">I", png_bytes, pos)[0]
        ctype = png_bytes[pos + 4 : pos + 8]
        cdata = png_bytes[pos + 8 : pos + 8 + ln]
        pos += 12 + ln
        chunks.append((ctype, cdata))
    return chunks


def _pack_png_chunks(chunks) -> bytes:
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    for ctype, cdata in chunks:
        out.extend(struct.pack(">I", len(cdata)))
        out.extend(ctype)
        out.extend(cdata)
        crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        out.extend(struct.pack(">I", crc))
    return bytes(out)


def recolor_ie_png(ie_raw: bytes, rgb_map_fn) -> bytes:
    """
    Đổi bảng màu (PLTE hoặc pixel TrueColor/RGBA) bên trong blob PNG của file .ie.
    Giữ nguyên tuyệt đối kích thước, độ trong suốt (tRNS/Alpha) và viền tối 1px của Pixel Art gốc!
    """
    nf, na, np = struct.unpack_from(">3H", ie_raw, 13)
    end = 19 + 8 * nf + 12 * na + 8 * np
    plen = struct.unpack_from(">i", ie_raw, end)[0]
    enc_png = ie_raw[end + 4 : end + 4 + plen]
    k_in = str(plen).encode("ascii")
    png_raw = bytes(enc_png[i] ^ k_in[i % len(k_in)] for i in range(plen))

    chunks = _png_chunks(png_raw)
    ihdr = next(d for t, d in chunks if t == b"IHDR")
    w, h, bit_depth, color_type = struct.unpack_from(">IIBB", ihdr, 0)

    new_chunks = []
    if color_type == 3:
        # Indexed-color PNG (phổ biến nhất trong Pixel Art J2ME: 16-256 màu!)
        for ctype, cdata in chunks:
            if ctype == b"PLTE":
                pal = bytearray(cdata)
                for i in range(0, len(pal), 3):
                    r, g, b = pal[i], pal[i + 1], pal[i + 2]
                    # Bảo toàn các màu viền đen/sẫm sát 0 để nét vẽ Pixel Art luôn sắc bén
                    if max(r, g, b) > 28:
                        nr, ng, nb = rgb_map_fn(r, g, b)
                        pal[i] = max(0, min(255, int(nr)))
                        pal[i + 1] = max(0, min(255, int(ng)))
                        pal[i + 2] = max(0, min(255, int(nb)))
                new_chunks.append((b"PLTE", bytes(pal)))
            else:
                new_chunks.append((ctype, cdata))
    elif color_type in (2, 6) and bit_depth == 8:
        # RGB (3B) hoặc RGBA (4B): giải nén IDAT, unfilter, đổi RGB, đóng gói lại
        bpp = 3 if color_type == 2 else 4
        idat = b"".join(d for t, d in chunks if t == b"IDAT")
        raw_scan = bytearray(zlib.decompress(idat))
        stride = w * bpp
        out_scan = bytearray()
        prev = bytearray(stride)
        pos = 0
        for _ in range(h):
            flt = raw_scan[pos]
            row = bytearray(raw_scan[pos + 1 : pos + 1 + stride])
            pos += 1 + stride
            if flt == 1:
                for i in range(bpp, stride):
                    row[i] = (row[i] + row[i - bpp]) & 0xFF
            elif flt == 2:
                for i in range(stride):
                    row[i] = (row[i] + prev[i]) & 0xFF
            elif flt == 3:
                for i in range(stride):
                    a = row[i - bpp] if i >= bpp else 0
                    row[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
            elif flt == 4:
                for i in range(stride):
                    a = row[i - bpp] if i >= bpp else 0
                    b_up = prev[i]
                    c = prev[i - bpp] if i >= bpp else 0
                    p_val = a + b_up - c
                    pa, pb, pc = abs(p_val - a), abs(p_val - b_up), abs(p_val - c)
                    pr = a if (pa <= pb and pa <= pc) else (b_up if pb <= pc else c)
                    row[i] = (row[i] + pr) & 0xFF
            prev = bytearray(row)
            for i in range(0, stride, bpp):
                if bpp == 4 and row[i + 3] == 0:
                    continue
                r, g, b = row[i], row[i + 1], row[i + 2]
                if max(r, g, b) > 28:
                    nr, ng, nb = rgb_map_fn(r, g, b)
                    row[i] = max(0, min(255, int(nr)))
                    row[i + 1] = max(0, min(255, int(ng)))
                    row[i + 2] = max(0, min(255, int(nb)))
            out_scan.append(0)
            out_scan.extend(row)
        new_idat = zlib.compress(bytes(out_scan), 9)
        inserted = False
        for ctype, cdata in chunks:
            if ctype == b"IDAT":
                if not inserted:
                    new_chunks.append((b"IDAT", new_idat))
                    inserted = True
            else:
                new_chunks.append((ctype, cdata))
    else:
        return ie_raw

    new_png = _pack_png_chunks(new_chunks)
    k_out = str(len(new_png)).encode("ascii")
    enc_out = bytes(new_png[i] ^ k_out[i % len(k_out)] for i in range(len(new_png)))
    return ie_raw[:end] + struct.pack(">i", len(enc_out)) + enc_out


# Các bộ lọc phối màu Pixel Art đặc trưng cho Phần Mở Rộng Linton:
def palette_blue_core(r, g, b):
    """Phối màu Giáp & Hiệu ứng Lam Hạch (Cyan-Lam rực sáng ánh kim)."""
    lum = (r * 30 + g * 59 + b * 11) // 100
    if r > g + 35 and r > b + 25:
        # Chuyển các mảng giáp đỏ/cam sang Lam Hạch (Electric Cyan-Blue)
        return (lum // 4, min(255, int(lum * 1.05) + 25), min(255, int(lum * 1.35) + 55))
    return (int(r * 0.75), min(255, int(g * 1.05) + 12), min(255, int(b * 1.25) + 28))


def palette_niflheim_ice(r, g, b):
    """Phối màu Hành tinh Ngục Băng Niflheim (Băng tuyết trắng-lam lạnh giá)."""
    lum = (r * 30 + g * 59 + b * 11) // 100
    return (min(255, int(lum * 0.82) + 22), min(255, int(lum * 0.98) + 34), min(255, int(lum * 1.18) + 56))


def palette_odin_sanctuary(r, g, b):
    """Phối màu Thánh Điện Cổ Đại Ars Tila (Kim loại Hoàng Kim - Mạch Lam Hạch)."""
    lum = (r * 30 + g * 59 + b * 11) // 100
    if b > r + 25:
        return (lum // 5, min(255, lum + 45), min(255, int(lum * 1.3) + 65))
    return (min(255, int(lum * 1.12) + 24), min(255, int(lum * 0.92) + 12), int(lum * 0.55) + 18)


def palette_odin_phase2(r, g, b):
    """Phối màu Thần Hủy Diệt Odin Bạo Phát (Huyết Kim - Tử Điện Lam Hạch)."""
    lum = (r * 30 + g * 59 + b * 11) // 100
    if g > r + 20 or b > r + 20:
        return (min(255, int(lum * 0.5) + 40), min(255, int(lum * 1.1) + 35), min(255, int(lum * 1.4) + 60))
    return (min(255, int(lum * 1.32) + 38), int(lum * 0.38), min(255, int(lum * 0.88) + 30))


# ==============================================================================
# 5. TRÌNH BIÊN DỊCH KỊCH BẢN .CS (CsFunc & CsScriptBuilder)
# ==============================================================================
class CsFunc:
    """Bộ phát mã máy ảo 16-bit có nhãn nhảy (labels) tự động phân giải địa chỉ."""
    def __init__(self, name: str, num_params: int = 0, frame_size: int = 6, allowed_chars: set = None):
        self.name = name
        self.num_params = num_params
        self.frame_size = max(frame_size, num_params + 2)
        self.allowed_chars = allowed_chars
        self.strs = []
        self.ints = []
        self.ins = []  # phần tử là int (lệnh 16-bit) hoặc tuple ('JMP', op, label_name)
        self.labels = {}
        self._lbl_seq = 0
        # Lưu các tham số truyền vào từ đỉnh stack vào local[num_params-1 .. 0] giống hệt trình biên dịch gốc
        for p in range(num_params - 1, -1, -1):
            self.emit(22, p)

    def new_label(self, prefix="L") -> str:
        self._lbl_seq += 1
        return f"{prefix}_{self._lbl_seq}"

    def mark(self, label: str):
        self.labels[label] = len(self.ins)

    def str_id(self, s: str) -> int:
        if self.allowed_chars is not None and any(ord(c) > 127 or c in "=–“”’‘" for c in s):
            s = sanitize_for_max_font(s, self.allowed_chars)
        if s not in self.strs:
            self.strs.append(s)
        return self.strs.index(s)

    def int_id(self, v: int) -> int:
        if v not in self.ints:
            self.ints.append(v)
        return self.ints.index(v)

    def emit(self, op: int, arg: int = 0):
        self.ins.append(enc_ins(op, arg))

    def emit_jmp(self, op: int, label: str):
        self.ins.append(("JMP", op, label))

    # --- Nguyên hàm đẩy giá trị ---
    def push_bool(self, b: bool):
        self.emit(1, 1 if b else 0)

    def push_int(self, v: int):
        if -1024 <= v <= 1023:
            self.emit(2, v)
        else:
            self.emit(3, self.int_id(v))

    def push_str(self, s: str):
        self.emit(4, self.str_id(s))

    def push_null(self):
        self.emit(10, 0)

    def push_local(self, idx: int):
        assert 0 <= idx < self.frame_size
        self.emit(5, idx)

    def store_local(self, idx: int):
        assert 0 <= idx < self.frame_size
        self.emit(22, idx)

    def push_array(self, items: list, scratch_local: int):
        """Tạo mảng động trong local[scratch_local] rồi đẩy lên stack (hỗ trợ mảng lồng 2 chiều an toàn)."""
        assert 0 <= scratch_local < self.frame_size, (scratch_local, self.frame_size)
        self.push_null()
        self.store_local(scratch_local)
        for it in items:
            if isinstance(it, list):
                assert scratch_local - 1 >= self.num_params, (scratch_local, self.num_params)
                self.push_val(it, scratch_local - 1)
            else:
                self.push_val(it, scratch_local)
            self.emit(23, scratch_local)
        self.push_local(scratch_local)

    def push_val(self, val, scratch_local: int = None):
        if val is None:
            self.push_null()
        elif isinstance(val, bool):
            self.push_bool(val)
        elif isinstance(val, int):
            self.push_int(val)
        elif isinstance(val, str):
            self.push_str(val)
        elif isinstance(val, list):
            sc = scratch_local if scratch_local is not None else (self.frame_size - 1)
            self.push_array(val, sc)
        elif isinstance(val, tuple) and len(val) == 2 and val[0] == "LOCAL":
            self.push_local(val[1])
        else:
            raise TypeError(f"Unsupported value {val!r}")

    # --- Biến toàn cục / cục bộ theo tên (scope -2 = engine global, -1 = script global) ---
    def get_var(self, name: str, scope: int = -1):
        self.push_str(name)
        self.push_int(1)
        self.emit(6, scope)

    def set_var(self, name: str, val, scope: int = -1):
        self.push_str(name)
        self.push_int(1)
        self.push_val(val)
        self.emit(8, scope)

    # --- Gọi hàm VM / Native ---
    def call_expr(self, fn_name: str, *args):
        for a in args:
            self.push_val(a)
        self.push_int(self.frame_size)
        self.emit(13, self.str_id(fn_name))

    def call(self, fn_name: str, *args):
        self.call_expr(fn_name, *args)
        self.emit(9, 0)

    # --- Cấu trúc điều khiển ---
    def ret(self, val=None):
        self.push_val(val)
        self.emit(14, 0)

    def assemble(self) -> list:
        assert len(self.ins) < 2048, f"{self.name} vượt quá 2048 lệnh: {len(self.ins)}"
        out = []
        for item in self.ins:
            if isinstance(item, tuple):
                _, op, lbl = item
                target = self.labels[lbl]
                out.append(enc_jump(op, target))
            else:
                out.append(item)
        return out


class CsScriptBuilder:
    """Đóng gói một danh sách CsFunc thành file nhị phân .cs hoàn chỉnh."""
    def __init__(self, allowed_chars: set = None):
        self.allowed_chars = allowed_chars
        self.funcs = []

    def add_func(self, name: str, num_params: int = 0, frame_size: int = 6) -> CsFunc:
        fn = CsFunc(name, num_params=num_params, frame_size=frame_size, allowed_chars=self.allowed_chars)
        self.funcs.append(fn)
        return fn

    def build_bytes(self) -> bytes:
        all_strings = []
        s_map = {}
        for fn in self.funcs:
            for s in fn.strs:
                if s not in s_map:
                    s_map[s] = len(all_strings)
                    all_strings.append(s)

        r = {
            "functions": [fn.name for fn in self.funcs],
            "strings": all_strings,
            "str_arrays": [list(fn.strs) for fn in self.funcs],
            "str_idx_arrays": [[s_map[s] for s in fn.strs] for fn in self.funcs],
            "int_arrays": [list(fn.ints) for fn in self.funcs],
            "short_arrays": [fn.assemble() for fn in self.funcs],
        }
        raw = encode_script(r)
        assert len(raw) < 32767, f".cs file > 32767 bytes in cs.bin: {len(raw)}"
        assert decode_script(raw)["functions"] == r["functions"]
        return raw


if __name__ == "__main__":
    import zipfile
    m = zipfile.ZipFile(ROOT / "dist/part2-max/MAX-E72.jar")
    fchars = load_font_charset(m.read("font.bin"))
    te_map = unpack_bin(m.read("te.bin"))[1]
    for k, raw in sorted(te_map.items()):
        v, sch, rows = parse_te(raw)
        repacked = pack_te(v, sch, rows, fchars)
        v2, sch2, rows2 = parse_te(repacked)
        assert (v, sch, rows) == (v2, sch2, rows2), k
    se_map = unpack_bin(m.read("se.bin"))[1]
    for k, raw in sorted(se_map.items()):
        se = parse_se(raw)
        assert pack_se(se) == raw, k
    print(f"CODECS_SELF_TEST_OK: font={len(fchars)} chars, te={len(te_map)}/10 lossless, se={len(se_map)}/149 byte-identical!")
