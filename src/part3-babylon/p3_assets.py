# -*- coding: utf-8 -*-
"""
Bộ đóng gói Pixel Art Gốc (ZERO + MAX) + Tài Nguyên Mới Nano Banana & 10 Bảng Dữ Liệu (.te)
cho PHẦN 3 ĐỘC LẬP: "Biệt Đội Siêu Robot 3: Bí Ẩn Tinh Vân Babylon" (dist/part3-babylon/PHAN3-E72.jar)

Bao gồm:
- 7 Chiến Giáp Điều Khiển Được (4 Kinh Điển + 3 Chiến Giáp Mới Đúc Từ Bản Vẽ):
    1. NoBril    (Felix)
    2. Venus     (Karina)
    3. Nodragon  (Shinbe)
    4. Hồng Ưng  (Chỉ huy Jack)
    5. Bá Vương  (Bá Vương Hiệu - Trọng Giáp Pháo Kích mới từ Nano Banana!)
    6. Phi Tường (Phi Tường Hiệu - Chiến Cơ Bắn Tỉa Cánh Lượng Tử mới từ Nano Banana, Tiến sĩ Clara lái!)
    7. Thiên Vũ  (Thiên Vũ Seraph - Thần Giáp Hộ Pháp Emmara mới, Thẩm Phán Astraea lái kèm chân dung Nano Banana!)
- 2 Đại Boss Thiết Kế Mới Hoàn Toàn Từ Nano Banana:
    - Hủy Diệt Giả Leviathan (Hydra Cơ Khí 3 Đầu của Giáo sư Zoff!)
    - Thần Máy Tối Thượng Marduk (Dạng 1 Hoàng Kim Tinh Vân & Dạng 2 Huyết Vũ Bạo Phát!)
- 12 Icon Vật Phẩm / Khoáng Thạch / Lõi Boss / Bản Vẽ Chiến Giáp Mới Từ Nano Banana (mở rộng 0370.ie lên 47 states!)
- Bảng tên 8 Chiến Giáp 0300.ie, Bảng tên 5 Hành tinh Thiên Hà 0353.ie, Huy hiệu tiêu đề BABYLON III 0489.ie.
"""
import colorsys
import io
import struct
from pathlib import Path
from PIL import Image, ImageOps

import sys
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NANO_DIR = HERE / "assets"
sys.path.insert(0, str(ROOT / "src" / "common"))
sys.path.insert(0, str(HERE))

from mf_codecs import unpack_bin, parse_te, parse_se, pack_se
from ae_rig_builder import (
    pack_single_frame_ie,
    extract_clean_pixel_sprite,
    build_sd_token_4frame_ie,
    pack_portrait_53x55_ie,
    pack_bust_portrait_ie_and_ae,
    pack_cockpit_from_bust_53x55_ie,
    build_combat_rig_ae,
    expand_item_icons_0370_ie,
)
from p3_remaster_2026 import (
    GUNDAM_SKINS_2026,
    pack_multiframe_mech_ie,
    build_combat_rig_ae_60fps,
    upgrade_item_icons_2026_0370_ie,
)
from p3_ui_typography_and_biomes import apply_biome_to_se_dict


def parse_ie_png(ie_raw: bytes):
    nf, na, np = struct.unpack_from(">3H", ie_raw, 13)
    end = 19 + 8 * nf + 12 * na + 8 * np
    plen = struct.unpack_from(">i", ie_raw, end)[0]
    enc_png = ie_raw[end + 4 : end + 4 + plen]
    k_in = str(plen).encode("ascii")
    png_raw = bytes(enc_png[i] ^ k_in[i % len(k_in)] for i in range(plen))
    return ie_raw[:end], png_raw


def pack_ie_png(ie_header: bytes, png_raw: bytes) -> bytes:
    plen = len(png_raw)
    k_out = str(plen).encode("ascii")
    enc_png = bytes(png_raw[i] ^ k_out[i % len(k_out)] for i in range(plen))
    return ie_header + struct.pack(">i", plen) + enc_png


def remap_ae_refs(ae_raw: bytes, replacements: dict) -> bytes:
    out = ae_raw
    for old_s, new_s in replacements.items():
        ob, nb = old_s.encode("utf-8"), new_s.encode("utf-8")
        assert len(ob) == len(nb), (old_s, new_s)
        assert ob in out, f"Không tìm thấy {old_s} trong .ae"
        out = out.replace(ob, nb)
    return out


def pack_te_loose(version: int, schema: list, rows: list) -> bytes:
    strings = []
    str_idx = {}

    def get_sid(s: str) -> int:
        if s not in str_idx:
            str_idx[s] = len(strings)
            strings.append(s)
        return str_idx[s]

    data_buf = bytearray()
    offsets = []
    rows = sorted(rows, key=lambda item: item[0])
    for rid, subrows in rows:
        assert len(subrows) == len(schema), f"Row {rid}: {len(subrows)} != {len(schema)}"
        offsets.extend([rid, len(data_buf)])
        sub_blobs = []
        for cols, srows in zip(schema, subrows):
            sb = bytearray()
            for ent in srows:
                rvals = ent if len(cols) > 1 else [ent]
                assert len(rvals) == len(cols), f"Row {rid} col mismatch: {rvals} vs {cols}"
                for ct, val in zip(cols, rvals):
                    if ct == 0:
                        sb.extend(struct.pack(">H", get_sid(str(val))))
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

    out = bytearray(struct.pack(">iH", version, len(strings)))
    for s in strings:
        eb = s.encode("utf-8")
        out.extend(struct.pack(">H", len(eb)))
        out.extend(eb)
    out.extend(struct.pack(">H", len(schema)))
    for cols in schema:
        out.extend(struct.pack(">H", len(cols)))
        for ct in cols:
            out.extend(struct.pack(">H", ct))
    out.extend(struct.pack(">H", len(offsets)))
    for ov in offsets:
        out.extend(struct.pack(">H", ov))
    assert len(data_buf) < 65535, f".te data_buf vượt 64KB: {len(data_buf)}"
    out.extend(struct.pack(">H", len(data_buf)))
    out.extend(data_buf)
    return bytes(out)


# ==============================================================================
# 1. PIXEL FONT & NHÃN GIAO DIỆN (0353.ie, 0489.ie, 0300.ie 8 CHIẾN GIÁP!)
# ==============================================================================
TINY_GLYPHS = {
    "A": ["0110", "1001", "1001", "1111", "1001", "1001", "1001"],
    "Á": ["0010", "0100", "0110", "1001", "1111", "1001", "1001"],
    "B": ["1110", "1001", "1110", "1001", "1001", "1001", "1110"],
    "C": ["0111", "1000", "1000", "1000", "1000", "1000", "0111"],
    "E": ["1111", "1000", "1110", "1000", "1000", "1000", "1111"],
    "G": ["0111", "1000", "1000", "1011", "1001", "1001", "0111"],
    "H": ["1001", "1001", "1001", "1111", "1001", "1001", "1001"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "L": ["1000", "1000", "1000", "1000", "1000", "1000", "1111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["1001", "1101", "1011", "1001", "1001", "1001", "1001"],
    "O": ["0110", "1001", "1001", "1001", "1001", "1001", "0110"],
    "P": ["1110", "1001", "1001", "1110", "1000", "1000", "1000"],
    "R": ["1110", "1001", "1001", "1110", "1010", "1001", "1001"],
    "S": ["0111", "1000", "1110", "0001", "0001", "1001", "0110"],
    "T": ["111", "010", "010", "010", "010", "010", "010"],
    "U": ["1001", "1001", "1001", "1001", "1001", "1001", "0110"],
    "V": ["1001", "1001", "1001", "1001", "1001", "0110", "0110"],
    "Y": ["1001", "1001", "0110", "0110", "0110", "0110", "0110"],
    "a": ["0000", "0000", "0110", "0001", "0111", "1001", "0111"],
    "á": ["0010", "0100", "0110", "0001", "0111", "1001", "0111"],
    "b": ["1000", "1000", "1110", "1001", "1001", "1001", "1110"],
    "e": ["0000", "0000", "0110", "1001", "1111", "1000", "0111"],
    "ê": ["0110", "0000", "0110", "1001", "1111", "1000", "0111"],
    "g": ["0000", "0111", "1001", "0111", "0001", "1001", "0110"],
    "h": ["100", "100", "110", "101", "101", "101", "101"],
    "i": ["01", "00", "11", "01", "01", "01", "11"],
    "l": ["11", "01", "01", "01", "01", "01", "11"],
    "m": ["00000", "00000", "11010", "10101", "10101", "10001", "10001"],
    "n": ["000", "000", "110", "101", "101", "101", "101"],
    "o": ["0000", "0000", "0110", "1001", "1001", "1001", "0110"],
    "ơ": ["0001", "0110", "1001", "1001", "1001", "1001", "0110"],
    "ờ": ["0101", "0010", "0110", "1001", "1001", "1001", "0110"],
    "p": ["0000", "0000", "1110", "1001", "1110", "1000", "1000"],
    "r": ["000", "000", "101", "110", "100", "100", "100"],
    "s": ["0000", "0000", "0111", "1100", "0011", "0001", "1110"],
    "u": ["0000", "0000", "1001", "1001", "1001", "1001", "0111"],
    "ũ": ["0101", "1010", "0000", "1001", "1001", "1001", "0111"],
    "ư": ["0001", "0001", "1001", "1001", "1001", "1001", "0111"],
    "y": ["0000", "0000", "1001", "1001", "0111", "0001", "0110"],
    "-": ["000", "000", "000", "111", "000", "000", "000"],
    " ": ["00", "00", "00", "00", "00", "00", "00"],
}


def draw_pixel_label(img: Image.Image, box_x: int, box_y: int, box_w: int, box_h: int, text: str, row_grad: list, outline=(8, 12, 20, 255)):
    cols = []
    for idx, ch in enumerate(text):
        g = TINY_GLYPHS[ch]
        gw = len(g[0])
        for cx in range(gw):
            cols.append([g[ry][cx] == "1" for ry in range(7)])
        if idx + 1 < len(text):
            cols.append([False] * 7)
    tw = len(cols)
    sx = box_x + max(1, (box_w - tw) // 2)
    sy = box_y + max(1, (box_h - 7) // 2)
    px = img.load()

    for dx_i, col in enumerate(cols):
        for dy_i, on in enumerate(col):
            if on:
                x0, y0 = sx + dx_i, sy + dy_i
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        nx, ny = x0 + ox, y0 + oy
                        if box_x <= nx < box_x + box_w and box_y <= ny < box_y + box_h:
                            px[nx, ny] = outline
    for dx_i, col in enumerate(cols):
        for dy_i, on in enumerate(col):
            if on:
                x0, y0 = sx + dx_i, sy + dy_i
                if box_x <= x0 < box_x + box_w and box_y <= y0 < box_y + box_h:
                    px[x0, y0] = row_grad[dy_i]


def expand_0300_mech_names_ie(mf_0300_raw: bytes) -> bytes:
    """
    Mở rộng bảng tên Chiến Giáp 0300.ie từ 5 hàng (37x70: NoBril, Venus, Nodragon, Hercule, HồngƯng)
    lên 8 hàng (37x112) bổ sung 3 Chiến Giáp mới:
      Frame 5: BáVương
      Frame 6: PhiTường
      Frame 7: ThiênVũ
    """
    nf, na, np = struct.unpack_from(">3H", mf_0300_raw, 13)
    assert (nf, na, np) == (5, 5, 5)
    a = 19 + 8 * nf
    b = a + 12 * na
    end = b + 8 * np
    frames = bytearray(mf_0300_raw[19:a])
    states = bytearray(mf_0300_raw[a:b])
    parts = bytearray(mf_0300_raw[b:end])
    _, ox0, oy0, _, _, _ = struct.unpack_from(">6h", states, 0)

    _, png0 = parse_ie_png(mf_0300_raw)
    base_img = Image.open(io.BytesIO(png0)).convert("RGBA")
    new_img = Image.new("RGBA", (37, 112), (0, 0, 0, 0))
    new_img.paste(base_img, (0, 0))

    cyan_grad = [
        (190, 255, 255, 255),
        (145, 245, 255, 255),
        (100, 230, 250, 255),
        (65, 210, 245, 255),
        (40, 185, 230, 255),
        (25, 160, 215, 255),
        (15, 135, 195, 255),
    ]
    for idx_extra, label in enumerate(["BáVương", "PhiTường", "ThiênVũ"]):
        y0 = 70 + idx_extra * 14
        draw_pixel_label(new_img, 0, y0, 37, 14, label, cyan_grad, outline=(6, 22, 42, 255))
        f_id = 5 + idx_extra
        p_off = len(parts) // 2
        frames.extend(struct.pack(">4h", 0, y0, 37, 14))
        states.extend(struct.pack(">6h", p_off, ox0, oy0, 37, 14, 1))
        parts.extend(struct.pack(">4h", f_id, ox0, oy0, 0))

    buf = io.BytesIO()
    new_img.save(buf, format="PNG", optimize=True)
    png_out = buf.getvalue()
    hdr = struct.pack(">iiiB3H", 100, 37, 112, 0, 8, 8, 8) + bytes(frames) + bytes(states) + bytes(parts)
    return pack_ie_png(hdr, png_out)


def build_babylon_galaxy_0353_ie(orig_0353: bytes) -> bytes:
    meta, _ = parse_ie_png(orig_0353)
    img = Image.new("RGBA", (209, 42), (0, 0, 0, 0))
    planets = [
        (0, 49, "Babylon"),
        (49, 37, "UrNam"),
        (86, 37, "Emmar"),
        (123, 49, "Borsipa"),
        (172, 37, "Babel"),
    ]
    grads = [
        [(150, 230, 255, 255), (120, 205, 255, 255), (85, 175, 250, 255), (55, 145, 240, 255), (30, 115, 225, 255), (18, 90, 205, 255), (10, 70, 180, 255)],
        [(210, 255, 245, 255), (160, 255, 225, 255), (110, 250, 200, 255), (65, 235, 175, 255), (35, 215, 150, 255), (20, 190, 125, 255), (10, 165, 105, 255)],
        [(235, 238, 242, 255), (205, 210, 216, 255), (175, 180, 188, 255), (145, 150, 158, 255), (120, 125, 132, 255), (95, 100, 108, 255), (75, 80, 88, 255)],
    ]
    for row_idx, grad in enumerate(grads):
        y0 = row_idx * 14
        for x0, w0, label in planets:
            draw_pixel_label(img, x0, y0, w0, 14, label, grad)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return pack_ie_png(meta, buf.getvalue())


def build_part3_logo_0489_ie(orig_0489: bytes) -> bytes:
    meta, png_bytes = parse_ie_png(orig_0489)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    px = img.load()
    for y in range(71, 89):
        ref_col = px[118 + (y % 5), y]
        x_limit = 186 - ((y - 71) * 7) // 10
        for x in range(125, x_limit):
            r0, g0, b0, a0 = px[x, y]
            if a0 > 0 and not (b0 - r0 > 38):
                px[x, y] = ref_col
    gold_grad = [
        (255, 252, 190, 255),
        (255, 238, 130, 255),
        (255, 215, 75, 255),
        (245, 188, 35, 255),
        (230, 160, 18, 255),
        (210, 132, 10, 255),
        (185, 105, 5, 255),
    ]
    draw_pixel_label(img, 121, 73, 58, 14, "BABYLON III", gold_grad, outline=(25, 20, 12, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return pack_ie_png(meta, buf.getvalue())


def recolor_rgba_hsv(img_in: Image.Image, hue_target: float, sat_boost: float = 1.15, hue_filter=None) -> Image.Image:
    img = img_in.copy()
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            if ss < 0.14 or vv < 0.10:
                continue
            if hue_filter is not None and not hue_filter(hh, ss, vv):
                continue
            ns = min(1.0, ss * sat_boost)
            nr, ng, nb = colorsys.hsv_to_rgb(hue_target, ns, vv)
            px[x, y] = (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), a)
    return img


def recolor_ie_hsv(raw_ie: bytes, hue_target: float, sat_boost: float = 1.15, hue_filter=None) -> bytes:
    meta, png_bytes = parse_ie_png(raw_ie)
    img = recolor_rgba_hsv(Image.open(io.BytesIO(png_bytes)).convert("RGBA"), hue_target, sat_boost, hue_filter)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return pack_ie_png(meta, buf.getvalue())


def build_clara_portrait_0524_ie(zero_0189_ie: bytes) -> bytes:
    meta, png_bytes = parse_ie_png(zero_0189_ie)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            if 0.035 <= hh <= 0.115 and 0.12 <= ss <= 0.60 and vv >= 0.52:
                continue
            if ss < 0.12:
                continue
            if hh >= 0.88 or hh <= 0.025:
                nr, ng, nb = colorsys.hsv_to_rgb(0.074, min(0.86, ss * 1.18), min(1.0, vv * 1.03))
                px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
            elif 0.68 <= hh < 0.88:
                nr, ng, nb = colorsys.hsv_to_rgb(0.605, min(0.82, ss * 1.15), min(1.0, vv * 1.08))
                px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return pack_ie_png(meta, buf.getvalue())


def build_clara_cockpit_53x55_ie(clara_0524_ie: bytes) -> bytes:
    """Ghép khuôn mặt Tiến sĩ Clara 0524.ie lên nền lưới buồng lái HUD xanh ngọc 53x55 chuẩn 1:1 J2ME!"""
    _, png_bytes = parse_ie_png(clara_0524_ie)
    bust = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    hud = Image.new("RGBA", (53, 55), (10, 34, 46, 255))
    hpx = hud.load()
    for y in range(55):
        for x in range(53):
            if x % 8 == 0 or y % 8 == 0:
                hpx[x, y] = (18, 62, 78, 255)
    # Crop vùng mặt & vai Clara (x=6..94, y=4..96) rồi thu nhỏ Nearest về 51x53
    bw, bh = bust.size
    face = bust.crop((max(0, int(bw * 0.06)), 2, min(bw, int(bw * 0.92)), min(bh, int(bh * 0.78))))
    f_sm = face.resize((51, 53), Image.Resampling.NEAREST)
    hud.paste(f_sm, (1, 1), f_sm)
    for x in range(53):
        hpx[x, 0] = (28, 120, 150, 255)
        hpx[x, 54] = (12, 36, 52, 255)
    for y in range(55):
        hpx[0, y] = (28, 120, 150, 255)
        hpx[52, y] = (12, 36, 52, 255)
    buf = io.BytesIO()
    hud.save(buf, format="PNG", optimize=True)
    png_raw = buf.getvalue()
    hdr = bytearray(struct.pack(">iiiB3H", 100, 53, 55, 0, 1, 1, 1))
    hdr.extend(struct.pack(">4h", 0, 0, 53, 55))
    hdr.extend(struct.pack(">6h", 0, 0, -55, 53, 55, 1))
    hdr.extend(struct.pack(">4h", 0, 0, -55, 0))
    return pack_ie_png(bytes(hdr), png_raw)


def build_van_phong_walk_0535_ie(max_0058_ie: bytes) -> bytes:
    """
    Chuyển bảng sprite đi bộ trên bản đồ (/0535.ie của 0023.ae) sang tạo hình Đội Trưởng Vân Phong:
    - Áo khoác chỉ huy Tiên Phong Đỏ Thẫm & Trắng Bạc + Tóc Xám Bạc ánh Lam đặc trưng của Phần 3!
    """
    meta, png_bytes = parse_ie_png(max_0058_ie)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            # Đổi tóc cam/vàng rực của sprite cũ sang tóc Xám Bạc ánh Thép của Đội Trưởng Vân Phong
            if 0.05 <= hh <= 0.17 and ss > 0.66:
                nr, ng, nb = colorsys.hsv_to_rgb(0.61, 0.28, max(0.18, min(0.88, vv * 0.80)))
                px[x, y] = (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), a)
                continue
            # Giữ nguyên màu da mặt/tay (cam ấm nhạt)
            if 0.03 <= hh <= 0.12 and 0.12 <= ss <= 0.65 and vv >= 0.50:
                continue
            # Đổi tông xanh lam/xanh ngọc của Felix sang Đỏ Chiến Giáp (áo) hoặc Tóc Xám Bạc ánh Thép
            if 0.48 <= hh <= 0.72 and ss >= 0.18:
                if vv >= 0.52:
                    nr, ng, nb = colorsys.hsv_to_rgb(0.985, min(0.92, ss * 1.25), min(1.0, vv * 1.04))
                else:
                    nr, ng, nb = colorsys.hsv_to_rgb(0.60, ss * 0.35, min(0.95, vv * 1.08))
                px[x, y] = (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), a)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return pack_ie_png(meta, buf.getvalue())


def widen_zero_0514_ie(raw_0514: bytes) -> bytes:
    """
    Mở rộng 0514.ie (nền Vũ trụ & Đai thiên thạch của 0331.ae) từ tầm phủ 480px lên 960px (4 chu kỳ 240px liền mạch)
    mà KHÔNG tăng dung lượng PNG, phủ kín 100% khung ngang 320x240 ở cả lượt đánh phe ta lẫn lượt phản công của địch!
    """
    meta, png_raw = parse_ie_png(raw_0514)
    ver, iw, ih, flg, nf, _, _ = struct.unpack_from(">iiiB3H", meta, 0)
    assert nf == 2
    frames = meta[19 : 19 + 16]
    states = bytearray()
    parts = bytearray()

    def add_state(x, y, w, h, pieces):
        states.extend(struct.pack(">6h", len(parts) // 2, x, y, w, h, len(pieces)))
        for f_id, px0, py0, rot in pieces:
            parts.extend(struct.pack(">4h", f_id, px0, py0, rot))

    # State 0: Bầu trời sao 240x197 lặp 4 dải liên tiếp [-480 .. +480] (rộng 960px)
    add_state(-480, -98, 960, 197, [(0, ox, -98, 0) for ox in (-480, -240, 0, 240)])
    # State 1: Đai thiên thạch tiền cảnh 28px lặp 4 chu kỳ đối xứng [-360 .. +600] (rộng 960px)
    ast_pieces = []
    for k in (-1, 0, 1, 2):
        base_x = k * 240
        ast_pieces.append((1, base_x - 120, -19, 0))
        ast_pieces.append((1, base_x - 12, -19, 2))
    add_state(-360, -19, 960, 28, ast_pieces)

    new_hdr = struct.pack(">iiiB3H", ver, iw, ih, flg, 2, 2, len(parts) // 8) + frames + bytes(states) + bytes(parts)
    return pack_ie_png(new_hdr, png_raw)


def widen_zero_0331_ae(raw_0331: bytes) -> bytes:
    """
    Sửa 0331.ae cho màn hình rộng 320x240:
    - Căn tâm lại Mặt trăng cơ khí & hiệu ứng ánh sao trong st[0] (-40px sang trái để nằm đúng tâm 320px).
    - Sửa trục lật gương ngang rot=4 của st[1] từ dx=-238 (màn 240px) thành dx=-318 (màn 320px),
      xóa sạch hoàn toàn dải đen 80px bên trái khi quân địch tấn công!
    """
    b = bytearray(raw_0331)
    p = 4
    for _ in range(2):
        n = struct.unpack_from(">H", b, p)[0]
        p += 2
        for _ in range(n):
            ln = struct.unpack_from(">H", b, p)[0]
            p += 2 + ln
    ns = struct.unpack_from(">H", b, p)[0]
    p += 2
    for s in range(ns):
        nl = struct.unpack_from(">H", b, p)[0]
        p += 2
        for _ in range(nl):
            nt = struct.unpack_from(">H", b, p)[0]
            p += 2
            for ti in range(nt):
                _, nk = struct.unpack_from(">2H", b, p)
                p += 4
                for _ in range(nk):
                    kf = list(struct.unpack_from(">9h", b, p))
                    if s == 0 and ti in (0, 1, 2, 3):
                        kf[3] -= 40
                        struct.pack_into(">9h", b, p, *kf)
                    elif s == 1 and ti == 0 and kf[5] == 4:
                        kf[3] = -318
                        struct.pack_into(">9h", b, p, *kf)
                    p += 18
        p += 11
        nev = struct.unpack_from(">H", b, p)[0]
        p += 2 + 2 * nev
        ncl = struct.unpack_from(">H", b, p)[0]
        p += 2 + 8 * ncl
    assert p == len(b)
    return bytes(b)


def widen_max_parallax_bg_ie(raw_ie: bytes, hue_target=None, sat_boost: float = 1.15, hue_filter=None) -> bytes:
    """
    Nâng cấp tấm nền chiến đấu cuộn parallax nhiều lớp từ MAX (240px gốc, chỉ có 2 mảnh [-480..0])
    lên 4 mảnh liền mạch [-960..0] (rộng 960px) cho màn hình ngang 320x240, tùy chọn đổi tông màu hành tinh!
    """
    meta, png_raw = parse_ie_png(raw_ie)
    if hue_target is not None:
        im = recolor_rgba_hsv(Image.open(io.BytesIO(png_raw)).convert("RGBA"), hue_target, sat_boost, hue_filter)
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        png_raw = buf.getvalue()

    ver, iw, ih, flg, nf, na, _ = struct.unpack_from(">iiiB3H", meta, 0)
    frames_raw = meta[19 : 19 + 8 * nf]
    orig_states_off = 19 + 8 * nf
    states = bytearray()
    parts = bytearray()
    for si in range(na):
        _, _, oy, _, sh, _ = struct.unpack_from(">6h", meta, orig_states_off + 12 * si)
        f_id = si if si < nf else (nf - 1)
        pieces = [(f_id, ox, oy, 0) for ox in (-960, -720, -480, -240)]
        states.extend(struct.pack(">6h", len(parts) // 2, -960, oy, 960, sh, len(pieces)))
        for piece in pieces:
            parts.extend(struct.pack(">4h", *piece))

    new_hdr = struct.pack(">iiiB3H", ver, iw, ih, flg, nf, na, len(parts) // 8) + frames_raw + bytes(states) + bytes(parts)
    return pack_ie_png(new_hdr, png_raw)


def adapt_max_parallax_bg_ae(raw_ae: bytes, old_ie: str, new_ie: str) -> bytes:
    """Đổi tham chiếu .ie và sửa trục gương st[1] (rot=4, dx=-240 -> -320) trên màn hình rộng 320x240!"""
    b = bytearray(remap_ae_refs(raw_ae, {old_ie: new_ie}))
    p = 4
    for _ in range(2):
        n = struct.unpack_from(">H", b, p)[0]
        p += 2
        for _ in range(n):
            ln = struct.unpack_from(">H", b, p)[0]
            p += 2 + ln
    ns = struct.unpack_from(">H", b, p)[0]
    p += 2
    for s in range(ns):
        nl = struct.unpack_from(">H", b, p)[0]
        p += 2
        for _ in range(nl):
            nt = struct.unpack_from(">H", b, p)[0]
            p += 2
            for _ in range(nt):
                _, nk = struct.unpack_from(">2H", b, p)
                p += 4
                for _ in range(nk):
                    kf = list(struct.unpack_from(">9h", b, p))
                    if s == 1 and kf[5] == 4 and kf[3] == -240:
                        kf[3] = -320
                        struct.pack_into(">9h", b, p, *kf)
                    p += 18
        p += 11
        nev = struct.unpack_from(">H", b, p)[0]
        p += 2 + 2 * nev
        ncl = struct.unpack_from(">H", b, p)[0]
        p += 2 + 8 * ncl
    assert p == len(b)
    return bytes(b)


def build_p3_tactical_battle_maps(zero_zf) -> dict:
    """
    Kiến tạo trọn bộ 8 Chiến Trường Bàn Cờ Chiến Thuật 23x24 (0109..0116.se) đồng bộ 100% Hệ Sinh Thái Hành Tinh:
      - 0109.se: Rừng Tinh Thể Lục Bảo Emmara (emerald_crystal)
      - 0110.se: Vành Đai Thiên Thạch Babylon Gate (asteroid_belt)
      - 0111.se: Hoang Mạc Cát Đỏ Ur-Nammu (mars_crimson)
      - 0112.se: Hầm Khoan Lõi Địa Nhiệt Ur-Nammu (mars_crimson)
      - 0113.se: Boong Tập Huấn Soái Hạm Tiên Phong & Đền Thánh (starship_sapphire)
      - 0114.se: Tâm Bão Vực Lượng Tử Tháp Babel (quantum_babel)
      - 0115.se: Tuyết Vực Pháo Đài Băng Borsippa (arctic_glacier)
      - 0116.se: Thánh Mẫu Hạm Hoàng Kim Marduk (imperial_marduk)
    """
    specs = [
        ("0109.se", "0114.se", "emerald_crystal"),
        ("0110.se", "0110.se", "asteroid_belt"),
        ("0111.se", "0110.se", "mars_crimson"),
        ("0112.se", "0112.se", "mars_crimson"),
        ("0113.se", "0113.se", "starship_sapphire"),
        ("0114.se", "0112.se", "quantum_babel"),
        ("0115.se", "0111.se", "arctic_glacier"),
        ("0116.se", "0112.se", "imperial_marduk"),
    ]
    out_tac = {}
    for dst_se, src_se, b_mode in specs:
        se_obj = apply_biome_to_se_dict(parse_se(zero_zf.read(src_se)), b_mode)
        out_tac[dst_se] = pack_se(se_obj)
    return out_tac


def build_p3_pixel_art(zero_zf, max_full_zf):
    mf_ae = unpack_bin(max_full_zf.read("ae.bin"))[1]
    out_ies = {}
    out_aes = {}

    # 1. Nhân vật đi bộ Đội Trưởng Vân Phong (áo khoác Tiên Phong Đỏ-Trắng & tóc Xám Bạc trên CẢ 0023.ie LẪN 0535.ie!),
    #    Bảng tên 8 Chiến Giáp 0300.ie, Thiên Hà 0353.ie, Logo BABYLON III 0489.ie
    out_ies["0023.ie"] = build_van_phong_walk_0535_ie(max_full_zf.read("0023.ie"))
    out_ies["0535.ie"] = build_van_phong_walk_0535_ie(max_full_zf.read("0058.ie"))
    out_aes["0023.ae"] = remap_ae_refs(mf_ae["0014.ae"], {"/0058.ie": "/0535.ie"})
    out_ies["0300.ie"] = expand_0300_mech_names_ie(max_full_zf.read("0300.ie"))
    out_ies["0353.ie"] = build_babylon_galaxy_0353_ie(zero_zf.read("0353.ie"))
    out_ies["0489.ie"] = build_part3_logo_0489_ie(zero_zf.read("0489.ie"))

    # 2. Mở rộng bảng icon vật phẩm 0370.ie lên 56 icon HD 2026 (35 gốc tăng nét + 12 Phần 3 + 9 Lõi Skin Gundam & Thần Khí!)
    p3_base_0370 = expand_item_icons_0370_ie(zero_zf.read("0370.ie"), NANO_DIR / "items_4x3.jpg")
    out_ies["0370.ie"] = upgrade_item_icons_2026_0370_ie(p3_base_0370)

    # 3. Chân dung bán thân hộp thoại (341: Felix, 342: Karina, 343: Tiến sĩ J, 344: Tiến sĩ Clara,
    #    345: ĐỘI TRƯỞNG VÂN PHONG MỚI TỪ NANO BANANA!, 298: NỮ THẨM PHÁN ASTRAEA MỚI TỪ NANO BANANA!)
    out_ies["0521.ie"] = max_full_zf.read("0181.ie")
    out_ies["0529.ie"] = max_full_zf.read("0437.ie")
    out_aes["0341.ae"] = remap_ae_refs(mf_ae["0031.ae"], {"/0181.ie": "/0521.ie", "/0437.ie": "/0529.ie"})

    out_ies["0522.ie"] = max_full_zf.read("0182.ie")
    out_ies["0530.ie"] = max_full_zf.read("0438.ie")
    out_aes["0342.ae"] = remap_ae_refs(mf_ae["0032.ae"], {"/0182.ie": "/0522.ie", "/0438.ie": "/0530.ie"})

    out_ies["0523.ie"] = max_full_zf.read("0189.ie")
    out_aes["0343.ae"] = remap_ae_refs(mf_ae["0038.ae"], {"/0189.ie": "/0523.ie"})

    out_ies["0524.ie"] = build_clara_portrait_0524_ie(zero_zf.read("0189.ie"))
    out_aes["0344.ae"] = remap_ae_refs(zero_zf.read("0298.ae"), {"/0189.ie": "/0524.ie"})

    vp_ie, vp_ae, vp_rgba = pack_bust_portrait_ie_and_ae(NANO_DIR / "hero_van_phong_bust.jpg", "/0559.ie")
    out_ies["0559.ie"] = vp_ie
    out_aes["0345.ae"] = vp_ae

    ast_ie, ast_ae, _ = pack_bust_portrait_ie_and_ae(NANO_DIR / "bust_astraea_valkyrie.jpg", "/0565.ie")
    out_ies["0565.ie"] = ast_ie
    out_aes["0298.ae"] = ast_ae

    # 4. Chân dung buồng lái 53x55 cho cả 7 Chiến Giáp!
    out_ies["0525.ie"] = max_full_zf.read("0292.ie")                               # Felix (NoBril)
    out_ies["0526.ie"] = max_full_zf.read("0293.ie")                               # Karina (Venus)
    out_ies["0527.ie"] = max_full_zf.read("0294.ie")                               # Shinbe (Nodragon)
    out_ies["0528.ie"] = max_full_zf.read("0469.ie")                               # Chỉ huy Jack (Hồng Ưng)
    out_ies["0550.ie"] = pack_cockpit_from_bust_53x55_ie(vp_rgba)                  # Đội Trưởng Vân Phong Nano Banana (Bá Vương Hiệu)!
    out_ies["0553.ie"] = build_clara_cockpit_53x55_ie(out_ies["0524.ie"])          # Tiến sĩ Clara / Linh Vũ (Phi Tường Hiệu)
    out_ies["0556.ie"] = pack_portrait_53x55_ie(NANO_DIR / "pilot_astraea.jpg")    # Thẩm Phán Astraea Nano Banana (Thiên Vũ Seraph)!

    # 5. Sprite NPC trên bản đồ & Tileset Băng / Thánh Điện Lượng Tử
    out_ies["0536.ie"] = max_full_zf.read("0336.ie")
    out_aes["0348.ae"] = remap_ae_refs(mf_ae["0048.ae"], {"/0336.ie": "/0536.ie"})

    out_ies["0537.ie"] = max_full_zf.read("0451.ie")
    out_ies["0538.ie"] = max_full_zf.read("0015.ie")
    out_aes["0349.ae"] = remap_ae_refs(mf_ae["0267.ae"], {"/0451.ie": "/0537.ie", "/0015.ie": "/0538.ie"})

    out_ies["0547.ie"] = max_full_zf.read("0460.ie")
    out_aes["0350.ae"] = remap_ae_refs(mf_ae["0270.ae"], {"/0460.ie": "/0547.ie"})

    # Tileset Băng Tuyết Borsippa (/0540.ie + /0541.ie khớp 1:1 với 0401.ie + 0403.ie của 0046.se)
    # & Tileset Hoàng Kim Lượng Tử Thánh Mẫu Hạm Marduk (/0542.ie khớp 1:1 với 0463.ie của 0049.se / 0098.se)!
    out_ies["0540.ie"] = recolor_ie_hsv(zero_zf.read("0401.ie"), 0.54, 1.35)
    out_ies["0541.ie"] = recolor_ie_hsv(zero_zf.read("0403.ie"), 0.56, 1.45)
    out_ies["0542.ie"] = recolor_ie_hsv(zero_zf.read("0463.ie"), 0.13, 1.25)

    # 6. BA CHIẾN GIÁP MỚI ĐIỀU KHIỂN ĐƯỢC TỪ NANO BANANA (ĐA KHUNG HÌNH 60 FPS PHẢN LỰC ĐỘNG!):
    # 6a. Bá Vương Hiệu (rig 0355.ae -> /0551.ie 3-frame, token /0552.ie)
    bv_rgba = extract_clean_pixel_sprite(NANO_DIR / "mech_bavuong.jpg", 72, 70, bg_mode="white")
    out_ies["0551.ie"] = pack_multiframe_mech_ie(bv_rgba, flame_hi=(255, 185, 55, 255), flame_core=(255, 246, 175, 255), is_player=True)
    out_ies["0552.ie"] = build_sd_token_4frame_ie(bv_rgba)
    out_aes["0355.ae"] = build_combat_rig_ae_60fps("/0551.ie", 72, 70, is_player=True)

    # 6b. Phi Tường Hiệu (rig 0356.ae -> /0554.ie 3-frame, token /0555.ie)
    pt_rgba = extract_clean_pixel_sprite(NANO_DIR / "mech_phituong.jpg", 72, 70, bg_mode="white")
    out_ies["0554.ie"] = pack_multiframe_mech_ie(pt_rgba, flame_hi=(85, 245, 255, 255), flame_core=(225, 255, 255, 255), is_player=True)
    out_ies["0555.ie"] = build_sd_token_4frame_ie(pt_rgba)
    out_aes["0356.ae"] = build_combat_rig_ae_60fps("/0554.ie", 72, 70, is_player=True)

    # 6c. Thiên Vũ Seraph (rig 0357.ae -> /0557.ie 3-frame, token /0558.ie: Thần Giáp Lục Ngọc & Hoàng Kim!)
    md_base = extract_clean_pixel_sprite(NANO_DIR / "boss_marduk.jpg", 72, 70, bg_mode="white")
    tv_rgba = recolor_rgba_hsv(
        ImageOps.mirror(md_base),
        0.47,
        1.22,
        hue_filter=lambda hh, ss, vv: hh >= 0.65 or hh <= 0.04,
    )
    out_ies["0557.ie"] = pack_multiframe_mech_ie(tv_rgba, flame_hi=(55, 255, 195, 255), flame_core=(255, 245, 150, 255), is_player=True)
    out_ies["0558.ie"] = build_sd_token_4frame_ie(tv_rgba)
    out_aes["0357.ae"] = build_combat_rig_ae_60fps("/0557.ie", 72, 70, is_player=True)

    # 7. HAI ĐẠI BOSS MỚI HOÀN TOÀN TỪ NANO BANANA (ĐA KHUNG HÌNH 60 FPS HẠCH TÂM & PHẢN LỰC ĐỘNG!):
    # 7a. Hủy Diệt Giả Leviathan - Giáo sư Zoff (rig 0353.ae -> /0545.ie 3-frame, token /0549.ie)
    lv_rgba = extract_clean_pixel_sprite(NANO_DIR / "boss_leviathan.jpg", 98, 94, bg_mode="white")
    out_ies["0545.ie"] = pack_multiframe_mech_ie(lv_rgba, flame_hi=(190, 95, 255, 255), flame_core=(255, 190, 255, 255), is_player=False)
    out_ies["0549.ie"] = build_sd_token_4frame_ie(lv_rgba)
    out_aes["0353.ae"] = build_combat_rig_ae_60fps("/0545.ie", 98, 94, is_player=False)

    # 7b. Thần Máy Phán Quyết Marduk - Giai đoạn 1 (rig 0351.ae -> /0543.ie 3-frame, token /0548.ie)
    mk1_rgba = extract_clean_pixel_sprite(NANO_DIR / "boss_marduk.jpg", 102, 96, bg_mode="white")
    out_ies["0543.ie"] = pack_multiframe_mech_ie(mk1_rgba, flame_hi=(255, 215, 72, 255), flame_core=(255, 252, 195, 255), is_player=False)
    out_ies["0548.ie"] = build_sd_token_4frame_ie(mk1_rgba)
    out_aes["0351.ae"] = build_combat_rig_ae_60fps("/0543.ie", 102, 96, is_player=False)

    # 7c. Chúa Tể Tinh Vân Marduk Thức Tỉnh - Giai đoạn 2 (rig 0352.ae -> /0544.ie 3-frame: Bạo Phát Đỏ Huyết!)
    mk2_rgba = recolor_rgba_hsv(mk1_rgba, 0.96, 1.35)
    out_ies["0544.ie"] = pack_multiframe_mech_ie(mk2_rgba, flame_hi=(255, 52, 85, 255), flame_core=(255, 210, 120, 255), is_player=False)
    out_aes["0352.ae"] = build_combat_rig_ae_60fps("/0544.ie", 102, 96, is_player=False)

    # 7d. Cột Thu Phát Trục Thời Gian (rig 0354.ae -> /0546.ie)
    out_ies["0546.ie"] = max_full_zf.read("0467.ie")
    out_aes["0354.ae"] = remap_ae_refs(mf_ae["0274.ae"], {"/0467.ie": "/0546.ie"})

    # 8. SÁU NỀN CHIẾN ĐẤU SIDE-VIEW CUỘN PARALLAX PHỦ KÍN 100% MÀN HÌNH NGANG 320x240 CHO TỪNG HÀNH TINH!
    # 8a. Vũ Trụ & Đai Thiên Thạch Babylon (0331.ae + 0514.ie rộng 960px, không còn hở viền đen x=0..79!)
    out_ies["0514.ie"] = widen_zero_0514_ie(zero_zf.read("0514.ie"))
    out_aes["0331.ae"] = widen_zero_0331_ae(zero_zf.read("0331.ae"))

    # 8b. Hoang Mạc Phế Tích Cơ Giáp Ur-Nammu (0360.ae -> /0560.ie)
    out_ies["0560.ie"] = widen_max_parallax_bg_ie(max_full_zf.read("0021.ie"))
    out_aes["0360.ae"] = adapt_max_parallax_bg_ae(mf_ae["0021.ae"], "/0021.ie", "/0560.ie")

    # 8c. Rừng Tinh Thể Lục Bảo Emmara (0361.ae -> /0561.ie)
    out_ies["0561.ie"] = widen_max_parallax_bg_ie(max_full_zf.read("0143.ie"))
    out_aes["0361.ae"] = adapt_max_parallax_bg_ae(mf_ae["0018.ae"], "/0143.ie", "/0561.ie")

    # 8d. Pháo Đài Băng Tuyết Borsippa (0362.ae -> /0562.ie: đổi tông hang đá nhũ sang Băng Lam Lạnh Giá!)
    out_ies["0562.ie"] = widen_max_parallax_bg_ie(max_full_zf.read("0433.ie"), hue_target=0.55, sat_boost=1.30)
    out_aes["0362.ae"] = adapt_max_parallax_bg_ae(mf_ae["0237.ae"], "/0433.ie", "/0562.ie")

    # 8e. Tâm Bão Lượng Tử Tháp Babel (0363.ae -> /0563.ie: hang tinh thể lượng tử tím đỏ sâu thẳm!)
    out_ies["0563.ie"] = widen_max_parallax_bg_ie(max_full_zf.read("0433.ie"))
    out_aes["0363.ae"] = adapt_max_parallax_bg_ae(mf_ae["0237.ae"], "/0433.ie", "/0563.ie")

    # 8f. Thánh Mẫu Hạm Hoàng Kim Marduk (0364.ae -> /0564.ie: khoang thánh điện giáp Vàng Hoàng Kim!)
    out_ies["0564.ie"] = widen_max_parallax_bg_ie(max_full_zf.read("0145.ie"), hue_target=0.12, sat_boost=1.35)
    out_aes["0364.ae"] = adapt_max_parallax_bg_ae(mf_ae["0020.ae"], "/0145.ie", "/0564.ie")

    # 9. Khôi phục đầy đủ 4 state chiến đấu (st[1..4]: prepare/attack cho cả multiplex=0 lẫn multiplex=1)
    #    của NoBril gốc (0011.ae: kích hoạt st[10] 8-frame nạp đòn + st[9] 16-frame chém/khai hỏa của NPC.studio kèm sự kiện drawEffect(0/1))
    #    và Nodragon phe địch (0305.ae: đồng bộ st[3..4] = st[1..2]), triệt tiêu 100% nguy cơ treo fight.cs khi không bấm QUA >>!
    out_aes["0011.ae"] = repair_zero_nobril_0011_ae(zero_zf.read("0011.ae"))
    out_aes["0305.ae"] = repair_partial_combat_ae(zero_zf.read("0305.ae"))

    return out_ies, out_aes


def _split_ae_ver120(ae_raw: bytes):
    pos = 0
    ver = struct.unpack_from(">i", ae_raw, pos)[0]
    assert ver == 120, ver
    pos += 4
    nc = struct.unpack_from(">H", ae_raw, pos)[0]
    pos += 2
    for _ in range(nc):
        ln = struct.unpack_from(">H", ae_raw, pos)[0]
        pos += 2 + ln
    ni = struct.unpack_from(">H", ae_raw, pos)[0]
    pos += 2
    for _ in range(ni):
        ln = struct.unpack_from(">H", ae_raw, pos)[0]
        pos += 2 + ln
    hdr_prefix = ae_raw[:pos]
    nst = struct.unpack_from(">H", ae_raw, pos)[0]
    pos += 2
    states = []
    for _ in range(nst):
        s0 = pos
        nl = struct.unpack_from(">H", ae_raw, pos)[0]
        pos += 2
        for _ in range(nl):
            nt = struct.unpack_from(">H", ae_raw, pos)[0]
            pos += 2
            for _ in range(nt):
                _, nk = struct.unpack_from(">2H", ae_raw, pos)
                pos += 4 + 18 * nk
        kfs_and_bbox = ae_raw[s0 : pos + 11]
        loop_flag, st_dur = struct.unpack_from(">Bh", ae_raw, pos + 8)
        pos += 11
        nev = struct.unpack_from(">H", ae_raw, pos)[0]
        pos += 2
        ev = struct.unpack_from(f">{nev}h", ae_raw, pos) if nev else ()
        pos += 2 * nev
        ncl = struct.unpack_from(">H", ae_raw, pos)[0]
        cl_blob = ae_raw[pos : pos + 2 + 8 * ncl]
        pos += 2 + 8 * ncl
        states.append({
            "raw": ae_raw[s0:pos],
            "kfs_and_bbox": kfs_and_bbox,
            "loop": loop_flag,
            "dur": st_dur,
            "ev": ev,
            "cl_blob": cl_blob,
        })
    assert pos == len(ae_raw), (pos, len(ae_raw))
    return hdr_prefix, states


def _with_ae_state_ev(st_dict: dict, new_ev: tuple) -> bytes:
    return (
        st_dict["kfs_and_bbox"]
        + struct.pack(f">H{len(new_ev)}h", len(new_ev), *new_ev)
        + st_dict["cl_blob"]
    )


def repair_zero_nobril_0011_ae(raw_0011: bytes) -> bytes:
    """
    Trong 0011.ae gốc của ZERO, NPC.studio đã dựng sẵn hoạt ảnh xương 35-keyframe nạp đòn ở st[10] (dur=8, loop=0)
    và 45-keyframe khai hỏa/chém ở st[9] (dur=16, loop=0) nhưng để trống st[1] & st[2] (dur=1, loop=1, ev=()).
    Khôi phục st[1] = st[10] + drawEffect(0) và st[2] = st[9] + drawEffect(1) khớp 100% chuẩn MAX & fight.cs!
    """
    hdr_prefix, states = _split_ae_ver120(raw_0011)
    assert len(states) == 11 and states[10]["dur"] == 8 and states[9]["dur"] == 16
    st_blobs = [s["raw"] for s in states]
    st_blobs[1] = _with_ae_state_ev(states[10], (451, 0, -61, -14))
    st_blobs[2] = _with_ae_state_ev(states[9], (3, 1, -61, -14))
    return hdr_prefix + struct.pack(">H", len(st_blobs)) + b"".join(st_blobs)


def repair_partial_combat_ae(ae_raw: bytes) -> bytes:
    """Đồng bộ cặp state (1,2) <-> (3,4) cho rig chiến đấu bị khuyết 1 nhánh multiplex (như 0305.ae)."""
    hdr_prefix, states = _split_ae_ver120(ae_raw)
    assert len(states) >= 5
    st_blobs = [s["raw"] for s in states]
    if not states[1]["ev"] and states[3]["ev"]:
        st_blobs[1] = st_blobs[3]
    if not states[2]["ev"] and states[4]["ev"]:
        st_blobs[2] = st_blobs[4]
    if not states[3]["ev"] and states[1]["ev"]:
        st_blobs[3] = st_blobs[1]
    if not states[4]["ev"] and states[2]["ev"]:
        st_blobs[4] = st_blobs[2]
    return hdr_prefix + struct.pack(">H", len(st_blobs)) + b"".join(st_blobs)


# ==============================================================================
# 2. MỞ RỘNG 10 BẢNG DỮ LIỆU (.TE) CHO 7 CHIẾN GIÁP, 12 VẬT PHẨM FARM & 24 TRẬN ĐÁNH!
# ==============================================================================
def build_p3_tables(zero_zf):
    out_te = {f"{i:04d}.te": zero_zf.read(f"{i:04d}.te") for i in range(1, 11)}

    # 1. BẢNG 0006.te: TINH THẦN THỨC TỈNH CẤP 20 CHO ĐỦ 7 CHIẾN GIÁP (ID 9..14)
    v6, s6, r6 = parse_te(out_te["0006.te"])
    r6 = [(rid, sub) for rid, sub in r6 if rid < 9]
    r6.extend([
        (9,  [[["Phi Tường", "$A01(Hồi 50% HP + Tăng 60% Công toàn đội trong 3 lượt)"]], [[2, 99, 1, 160, 171]]]),
        (10, [[["Thần Vũ", "$A01(Bạo phát Lam Hạch: Tăng 120% Công trong 2 lượt)"]], [[2, 5, 1, 220, 171]]]),
        (11, [[["Tinh Vân", "$A01(Ánh sáng Nữ Thần: Hồi 65% Max HP cho toàn đội)"]], [[3, 98, 1, 65, 172]]]),
        (12, [[["Bá Vương", "$A01(Hồn Bá Vương: Đòn đánh kế tiếp gây 250% sát thương)"]], [[1, 4, 1, 250, 171]]]),
        (13, [[["Cộng Hưởng", "$A01(Cộng hưởng Tinh Vân: Công kích +60% trong 3 lượt)"]], [[3, 5, 1, 160, 171]]]),
        (14, [[["Thiên Vũ", "$A01(Hào quang Seraph: Hồi 65% HP toàn đội + Cứu nguy)"]], [[3, 98, 1, 65, 171]]]),
    ])
    out_te["0006.te"] = pack_te_loose(v6, s6, r6)

    # 2. BẢNG 0010.te: CÂY CẢI TIẾN 6 NHÁNH CHO ĐỦ CẢ 7 CHIẾN GIÁP (Cân bằng chuẩn RPG Tân Thủ -> Cao Thủ!)
    #    role[2][4] = 0 (Hồng Ưng -> row 1), 1 (Venus -> row 2), 2 (Nodragon -> row 3), 3 (NoBril -> row 4),
    #                 4 (Bá Vương -> row 5), 5 (Phi Tường -> row 6), 6 (Thiên Vũ -> row 7)!
    v10, s10, _ = parse_te(out_te["0010.te"])
    r10 = []
    for rid_10, mname, hp_inc, sp_inc, def_inc, agi_inc in [
        (1, "Hồng Ưng",  105, 20, 16, 10),
        (2, "Venus",     95,  24, 14, 12),
        (3, "Nodragon",  125, 18, 20, 8),
        (4, "NoBril",    105, 20, 16, 11),
        (5, "Bá Vương",  135, 18, 22, 9),
        (6, "Phi Tường", 110, 24, 16, 14),
        (7, "Thiên Vũ",  130, 26, 20, 13),
    ]:
        r10.append((
            rid_10,
            [
                [mname],
                [[hp_inc + k * 25, 600 + k * 450, 1 if k < 4 else 2, 1 + (k // 3)] for k in range(8)],
                [[sp_inc + k * 5,  550 + k * 400, 1 if k < 4 else 2, 1 + (k // 3)] for k in range(8)],
                [[def_inc + k * 4, 600 + k * 450, 1 if k < 4 else 2, 1 + (k // 3)] for k in range(8)],
                [[agi_inc + k * 3, 550 + k * 400, 1 if k < 4 else 2, 1 + (k // 3)] for k in range(8)],
                [[1 if k < 3 else (2 if k < 6 else 3), 0, 0, 0] for k in range(8)],
                [[1 if k < 3 else (2 if k < 6 else 3), 0, 0, 0] for k in range(8)],
            ],
        ))
    out_te["0010.te"] = pack_te_loose(v10, s10, r10)

    # 3. BẢNG 0008.te: 6 KHOÁNG THẠCH, LÕI BOSS & HUY HIỆU SĂN THƯỞNG MỚI ĐỂ FARM (ID 9..14, icon Nano Banana 35..40!)
    v8, s8, r8 = parse_te(out_te["0008.te"])
    r8.extend([
        (9,  [[["Tinh Thạch Hư Không", "Khoáng thạch lượng tử đào từ mạch mỏ Tinh Vân, dùng Đột Phá Lõi & Đúc Giáp."]], [[35, 2, 900]]]),
        (10, [[["Lõi Nham Thạch", "Lõi lò phản ứng thu tại sa mạc Ur-Nammu, nguyên liệu thức tỉnh Bá Vương Hiệu."]], [[36, 2, 1400]]]),
        (11, [[["Lõi Tinh Thể Emmara", "Lõi lục bảo cổ đại thu tại rừng Emmara, nguyên liệu thức tỉnh Phi Tường Hiệu."]], [[37, 2, 1600]]]),
        (12, [[["Lõi Thẩm Phán", "Lõi hào quang vàng kim rơi tại Tháp Thử Thách, nguyên liệu đúc Thiên Vũ Seraph."]], [[38, 2, 2200]]]),
        (13, [[["Mạch Thần Kinh Zoff", "Vi mạch sinh hóa từ Cơ Giáp Nhân Bản, dùng Đột Phá Lực Máy & rèn Chip."]], [[39, 2, 1800]]]),
        (14, [[["Huy Hiệu Thợ Săn", "Chiến tích Hợp Đồng Săn Thưởng tuần hoàn, dùng đổi Bản Vẽ & Lõi Hiếm."]], [[40, 2, 1200]]]),
    ])
    out_te["0008.te"] = pack_te_loose(v8, s8, r8)

    # 4. BẢNG 0009.te: BẢN VẼ 3 CHIẾN GIÁP MỚI & KỶ VẬT CỐT TRUYỆN BABYLON (ID 26..33, icon Nano Banana 41..43!)
    v9, s9, r9 = parse_te(out_te["0009.te"])
    r9 = [(rid, sub) for rid, sub in r9 if rid not in (9, 10, 11)]
    r9.extend([
        (9,  [[["Huy Chương Thợ Săn", "Danh hiệu vinh danh thợ săn cơ giáp tinh nhuệ."]], [[27, 2]]]),
        (10, [[["Huy Chương Diệt Thú", "Danh hiệu dành cho cao thủ săn quái siêu hạng."]], [[27, 2]]]),
        (11, [[["Huy Chương Cường Giả", "Danh hiệu vinh danh cường giả Tinh Vân."]], [[27, 2]]]),
        (26, [[["Nhật Ký Babylon 1", "Băng ghi chép năm 2305 của chú Rey tại Hải cảng Babylon Gate."]], [[26, 1]]]),
        (27, [[["Nhật Ký Babylon 2", "Tọa độ hầm trú ẩn của Rey & Shinbe dưới sa mạc Ur-Nammu."]], [[26, 1]]]),
        (28, [[["Nhật Ký Babylon 3", "Lời hứa năm xưa giữa Rey và Tiến sĩ Clara tại rừng Emmara."]], [[26, 1]]]),
        (29, [[["Bản Vẽ Bá Vương Hiệu", "Sơ đồ tuyệt mật thức tỉnh Lõi Mark-II Bá Vương Hiệu tại Xưởng Tiến sĩ J."]], [[41, 2]]]),
        (30, [[["Bản Vẽ Phi Tường Hiệu", "Sơ đồ tuyệt mật thức tỉnh Lõi Mark-II Phi Tường Hiệu của Jack & Clara."]], [[42, 2]]]),
        (31, [[["Bản Vẽ Thiên Vũ Seraph", "Sơ đồ Thần Giáp Hộ Pháp Emmara nhận được tại Tầng 3 Tháp Thử Thách."]], [[43, 2]]]),
        (32, [[["Khóa Lượng Tử Clara", "Mặt dây chuyền cộng hưởng của mẹ Felix mở khóa Tháp Babel."]], [[24, 2]]]),
        (33, [[["Huân Chương Tinh Vân", "Huân chương tối cao kỷ niệm giải phóng Tinh Vân Babylon."]], [[27, 2]]]),
    ] + [
        (sk["core_item_id"], [[[sk["core_name"], sk["core_desc"]]], [[sk["icon_idx"], 2]]])
        for sk in GUNDAM_SKINS_2026
    ])
    out_te["0009.te"] = pack_te_loose(v9, s9, r9)

    # 5. BẢNG 0007.te: 5 BỘ KIỆN CỔ VẬT MỚI RÈN BẰNG PHA LÊ (Cân bằng chuẩn RPG khớp bậc G của 0007.te!)
    v7, s7, r7 = parse_te(out_te["0007.te"])
    r7.extend([
        (50, [
            [["Động Cơ Phi Tường", "Động cơ siêu tốc của Jack & Clara: HP +650  Công +75  Cơ động +120"]],
            [[44, 2, 1800]],
            [[0, 650, 0, 0, 0, 0, 0, 0, 0, 75, 0, 0, 0, 0, 0, 120, 0, 0, 0, 0, 0, 0]],
            [[3, 3, 2, 1, 0]],
        ]),
        (51, [
            [["Giáp Trọng Lực Bá Vương", "Giáp hạng nặng Bá Vương Hiệu: Giáp +165   Né +15%"]],
            [[45, 2, 1800]],
            [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 165, 0, 0, 0, 15, 0, 0, 0, 0]],
            [[2, 3, 3, 1, 0]],
        ]),
        (52, [
            [["Chip Kháng Thần Kinh", "Khắc chế sóng não của Zoff: Trúng +30%   Né +20%   Phản đòn +35%"]],
            [[39, 2, 1800]],
            [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 30, 0, 0, 0, 0, 0, 20, 0, 0, 0, 35]],
            [[2, 2, 3, 2, 0]],
        ]),
        (53, [
            [["Lõi Cộng Hưởng Clara", "Kỷ vật của mẹ Felix: HP +580  SP +95  Công +68  Giáp +110"]],
            [[37, 2, 2400]],
            [[0, 580, 0, 0, 0, 95, 0, 0, 0, 68, 0, 0, 0, 110, 0, 90, 0, 0, 0, 0, 0, 0]],
            [[3, 3, 3, 2, 1]],
        ]),
        (54, [
            [["Vòng Hào Quang Tinh Vân", "Bảo vật tối thượng Tháp Thử Thách: HP +1100  Công +125  Giáp +180"]],
            [[46, 2, 4200]],
            [[0, 1100, 0, 0, 0, 140, 0, 0, 0, 125, 0, 20, 0, 180, 0, 150, 0, 15, 0, 0, 0, 40]],
            [[4, 4, 4, 3, 2]],
        ]),
    ])
    out_te["0007.te"] = pack_te_loose(v7, s7, r7)

    # 6. BẢNG 0004.te: CHUẨN HÓA TOÀN BỘ VŨ KHÍ CŨ (XÓA SẠCH BUFF CHEAT +30.000 CÔNG!) & CÂY TIẾN HÓA 5 ĐỜI (1->2->3->4->5) CHO CẢ 7 CHIẾN GIÁP!
    v4, s4, r4 = parse_te(out_te["0004.te"])
    fx_remap = {193: 153, 178: 243}
    tier_norm_atk = {0: 115, 1: 100, 2: 165, 3: 245, 4: 345, 5: 465, 6: 540}
    cleaned_r4 = []
    for rid, sub in r4:
        if rid in (2, 3, 4, 5, 82, 88) or not sub[1]:
            continue
        tr = max(1, min(6, int(sub[1][0][4])))
        base_p = tier_norm_atk.get(tr, 165)
        sub[1][0][2] = max(900, tr * 1400)
        for sidx, mult_atk, sp_use in ((2, 1.0, 0), (3, 0.95, 22 + tr * 6), (4, 1.38, 42 + tr * 10)):
            if sub[sidx]:
                if sub[sidx][0][1] in fx_remap:
                    sub[sidx][0][1] = fx_remap[sub[sidx][0][1]]
                if sub[sidx][0][1] > 0 and sub[sidx][0][4] > 900:
                    sub[sidx][0][4] = int(round(base_p * mult_atk))
                    if sidx > 2 and sub[sidx][0][3] == 0:
                        sub[sidx][0][3] = sp_use
        if sub[0] and sub[2]:
            p_disp = sub[2][0][4]
            sub[0][0][1] = f"$A01Công +{p_disp}   Trúng {sub[2][0][5]}%  -  Vũ khí Đời {tr}/5"
        cleaned_r4.append((rid, sub))
    r4 = cleaned_r4

    def add_5stage_chain(id_list, mech_type, icon_id, names, atks, a1_cfg, a2_cfg, a3_cfg):
        # Đời 1->2: Pha Lê Vàng *2 | Đời 2->3: Pha Lê Lục *2 | Đời 3->4: Pha Lê Lam *3 | Đời 4->5: Pha Lê Đỏ *3
        evo_crystals = [(3, 2), (4, 2), (5, 3), (6, 3), (0, 0)]
        prices = [1200, 3200, 6800, 12500, 22000]
        sp_aoe = [24, 30, 38, 46, 55]
        sp_ult = [45, 55, 68, 82, 95]
        for t in range(5):
            wid = id_list[t]
            tier = t + 1
            nxt = id_list[t + 1] if t < 4 else 0
            cid, cqty = evo_crystals[t]
            p1 = atks[t]
            p2 = int(round(p1 * 0.95))
            p3 = int(round(p1 * 1.42))
            qual = 0 if tier <= 2 else (1 if tier <= 4 else 2)
            desc = f"$A01Công +{p1}   Trúng 100%  -  Đời {tier}/5 ( Vũ khí địa đồ & Tất Sát Kỹ )"
            r4.append((
                wid,
                [
                    [[names[t], desc]],
                    [[icon_id, qual, prices[t], mech_type, tier, nxt, cid, cqty]],
                    [[a1_cfg[0], a1_cfg[1], a1_cfg[2], 0, p1, 100, 0, 0]],
                    [[a2_cfg[0], a2_cfg[1], a2_cfg[2], sp_aoe[t], p2, 100, a2_cfg[3], a2_cfg[4]]],
                    [[a3_cfg[0], a3_cfg[1], a3_cfg[2] if len(a3_cfg) > 2 else 0, sp_ult[t], p3, 100, 0, 0]],
                ],
            ))

    # --- 7 Chuỗi Tiến Hóa Đủ 5 Đời (Đời 1 -> 2 -> 3 -> 4 -> 5, ID 94..126 + 82, 88 <= 127!) ---
    # Tất cả dùng mode=0 + 4 hiệu ứng Tất Sát Kỹ Màn Hình Rộng 2026 (0380..0383.ae) giữ nguyên thân Gundam Skin trên sân!
    add_5stage_chain(
        [94, 95, 96, 97, 98], 3, 55,
        ["Kiếm Quang Vũ I", "Kiếm Tinh Vân II", "Kiếm Lam Hạch III", "Thần Kiếm Emmara IV", "Thánh Kiếm Babylon V"],
        [102, 168, 250, 355, 490],
        ("Quang Vũ Trảm", 105, 0), ("Pháo Điện Từ T", 160, 0, 1, 3), ("Thánh Kiếm Lượng Tử 00", 382, 0),
    )
    add_5stage_chain(
        [99, 100, 101, 102, 103], 1, 14,
        ["Cung Nữ Thần I", "Cung Ánh Sáng II", "Pháo Quang Dực III", "Thiên Pháo Astraea IV", "Thần Pháo Tinh Vân V"],
        [98, 162, 242, 345, 478],
        ("Tiễn Ánh Sáng", 149, 0), ("Mưa Sao Tinh Vân", 149, 0, 1, 3), ("Bão Vũ Hồng Liên", 381, 0),
    )
    add_5stage_chain(
        [104, 105, 106, 107, 108], 2, 12,
        ["Pháo Hàng Long I", "Pháo Lôi Đình II", "Trọng Pháo Long Hồn III", "Cự Pháo Nham Long IV", "Đại Pháo Long Hồn V"],
        [108, 176, 262, 372, 512],
        ("Pháo Lôi Đình", 165, 0), ("Xung Kích Hàng Long", 165, 0, 2, 3), ("Hắc Long Lôi Ngục", 383, 0),
    )
    add_5stage_chain(
        [109, 110, 111, 112, 113], 0, 2,
        ["Pháo Hồng Ưng I", "Laser Hồng Ưng II", "Quang Pháo Chỉ Huy III", "Thiên Pháo Hồng Ưng IV", "Thần Pháo Phượng Hoàng V"],
        [104, 170, 255, 362, 498],
        ("Laser Hồng Ưng", 105, 0), ("Tia Quang Tuyến L", 105, 0, 0, 3), ("Phượng Hoàng Hoàng Kim", 380, 0),
    )
    add_5stage_chain(
        [114, 115, 116, 117, 118], 4, 15,
        ["Thiết Pháo Bá Vương I", "Pháo Nham Thạch II", "Trọng Pháo Đế Vương III", "Lôi Pháo Bá Vương IV", "Thần Pháo Bá Vương V"],
        [106, 175, 260, 370, 515],
        ("Pháo Nham Thạch", 165, 0), ("Địa Chấn Bá Vương", 163, 0, 2, 3), ("Đại Pháo Đế Hoàng", 380, 0),
    )
    add_5stage_chain(
        [119, 120, 121, 122, 123], 5, 3,
        ["Súng Bắn Tỉa I", "Quang Tuyến Phi Tường II", "Xạ Tiễn Lượng Tử III", "Thiên Tiễn Clara IV", "Thánh Tiễn Phi Tường V"],
        [104, 172, 256, 365, 505],
        ("Tia Bắn Tỉa Lượng Tử", 104, 0), ("Xuyên Phá Không Gian L", 103, 0, 0, 3), ("Vũ Điệu Thiên Sứ", 381, 0),
    )
    add_5stage_chain(
        [124, 125, 126, 82, 88], 6, 55,
        ["Thương Tinh Vân I", "Thương Quang Minh II", "Thánh Thương Seraph III", "Thần Thương Emmara IV", "Thần Thương Thiên Vũ V"],
        [112, 182, 270, 385, 530],
        ("Thánh Thương Quang", 105, 0), ("Mưa Ánh Sáng Seraph", 149, 0, 1, 3), ("Thái Dương Thần Kiếm", 382, 0),
    )

    # --- 4 Thần Khí Huyền Thoại Độc Quyền Cuối Game (ID 2, 3, 4, 5 — Công +650, Tất Sát Kỹ 960, không tràn số!) ---
    r4.extend([
        (2, [[["Thánh Kiếm Marduk", "$A01Công +650   Trúng 100%  -  Thần khí tối thượng của NoBril"]], [[55, 2, 45000, 3, 5, 0, 0, 0]], [["Kiếm Phân Giải Không Gian", 105, 0, 0, 650, 100, 0, 0]], [["Lưới Quang Tuyến Marduk", 160, 0, 58, 620, 100, 1, 3]], [["Không Nha Trảm Cực Hạn", 382, 0, 110, 960, 100, 0, 0]]]),
        (3, [[["Thiên Cung Astraea", "$A01Công +640   Trúng 100%  -  Thần khí Tinh Vân của Venus"]], [[54, 2, 45000, 1, 5, 0, 0, 0]], [["Quang Tiễn Tinh Vân", 149, 0, 0, 640, 100, 0, 0]], [["Thánh Vũ Emmara", 149, 0, 58, 610, 100, 1, 3]], [["Thiên Hà Bùng Nổ", 381, 0, 110, 945, 100, 0, 0]]]),
        (4, [[["Long Thần Hủy Diệt Pháo", "$A01Công +665   Trúng 100%  -  Thần khí tối thượng của Nodragon"]], [[12, 2, 45000, 2, 5, 0, 0, 0]], [["Trọng Pháo Long Thần", 165, 0, 0, 665, 100, 0, 0]], [["Địa Chấn Long Hồn", 165, 0, 58, 635, 100, 2, 3]], [["Hàng Long Hủy Diệt Pháo", 383, 0, 110, 980, 100, 0, 0]]]),
        (5, [[["Phượng Hoàng Ngân Hà Pháo", "$A01Công +650   Trúng 100%  -  Thần khí tối thượng của Hồng Ưng"]], [[2, 2, 45000, 0, 5, 0, 0, 0]], [["Siêu Tốc Hồng Ưng", 105, 0, 0, 650, 100, 0, 0]], [["Bão Quang Tuyến L", 105, 0, 58, 620, 100, 0, 3]], [["Phượng Hoàng Ngân Hà Bão", 380, 0, 110, 960, 100, 0, 0]]]),
    ])
    out_te["0004.te"] = pack_te_loose(v4, s4, r4)

    # 7. BẢNG 0003.te: 7 CHIẾN GIÁP ĐIỀU KHIỂN ĐƯỢC CHUẨN LỘ TRÌNH TÂN THỦ A->Z (Bắt đầu từ LV.1 -> Chiêu mộ dần 1->2->3->4->6->7!)
    #    Schema chuẩn 14 cột role[5]/role[1]:
    #    [0:tok_ie, 1:rig_ae, 2:MaxHP, 3:HP, 4:MaxSP, 5:SP, 6:Công, 7:+Trúng%, 8:Giáp, 9:LựcMáy, 10:Né%, 11:0, 12:PhảnKích%, 13:S-bar]
    v3, s3, r3 = parse_te(out_te["0003.te"])
    for rid, sub in r3:
        if sub[1] and sub[1][0][1] == 174:
            sub[1][0][1] = 115
    r3 = [(rid, sub) for rid, sub in r3 if rid < 10]
    balanced_mechs = [
        # (id, name, stats14, [portrait, lv, exp, next_exp, mech_type], spirits5, [wpn_id, 0, eng, arm, chip], upg_lv6)
        # 14: Bá Vương Hiệu (Đội Trưởng Vân Phong — LV.1 Tân Thủ Khởi Đầu tại Khoang Tập Huấn /0120.se!)
        (14, "Bá Vương",  [552, 355, 640,  640,  95,  95,  95,  14, 62,  82,  10, 0, 35, 50], [550, 1,  0, 120,  4], [2, 4, 6, 8, 12], [114, 0, 1,  0,  0], [0, 0, 0, 0, 0, 0]),
        # 10: NoBril (Felix — Gia nhập đầu Chương 1 tại Vành Đai Babylon Gate /0121.se ở LV.2!)
        (10, "NoBril",    [2,   11,  590,  590,  105, 105, 98,  16, 56,  96,  16, 0, 35, 50], [525, 2,  0, 210,  3], [1, 2, 3, 5, 10], [94,  0, 1,  0,  0], [0, 0, 0, 0, 0, 0]),
        # 15: Phi Tường Hiệu (Chiến Cơ Cánh Lượng Tử — Gia nhập đầu Chương 2 Ur-Nammu /0123.se ở LV.5!)
        (15, "Phi Tường", [555, 356, 820,  820,  135, 135, 135, 20, 82,  122, 22, 0, 38, 60], [553, 5,  0, 520,  5], [1, 5, 7, 8, 9],  [120, 0, 2,  0, 19], [1, 1, 1, 1, 0, 0]),
        # 11: Venus (Karina — Gia nhập đầu Chương 3 Rừng Emmara /0125.se ở LV.8, hoàn chỉnh đội Kim Cương 4 máy!)
        (11, "Venus",     [55,  192, 980,  980,  165, 165, 165, 18, 102, 138, 22, 0, 32, 60], [526, 8,  0, 980,  1], [1, 3, 6, 7, 11], [101, 0, 3, 10,  0], [1, 1, 1, 1, 1, 0]),
        # 12: Nodragon (Shinbe — Tiếp viện tại Chương 4 Tuyết Tinh Borsippa /0127.se ở LV.12!)
        (12, "Nodragon",  [56,  191, 1420, 1420, 185, 185, 225, 12, 162, 135, 12, 0, 42, 65], [527, 12, 0, 1850, 2], [2, 3, 4, 8, 12], [106, 0, 4, 12,  0], [2, 1, 2, 1, 1, 1]),
        # 13: Hồng Ưng (Chỉ huy Jack — Tiếp viện tại Chương 4 Tuyết Tinh Borsippa /0127.se ở LV.12!)
        (13, "Hồng Ưng",  [47,  115, 1320, 1320, 200, 200, 218, 18, 148, 158, 18, 0, 40, 65], [528, 12, 0, 1850, 0], [1, 2, 7, 8, 9],  [111, 0, 4, 11, 20], [2, 2, 2, 2, 1, 1]),
        # 16: Thiên Vũ Seraph (Nữ Thẩm Phán Astraea — Đúc từ Bản Vẽ Tầng 3 Tháp Thử Thách ở LV.18!)
        (16, "Thiên Vũ",  [558, 357, 1950, 1950, 270, 270, 305, 22, 215, 205, 22, 0, 48, 80], [556, 18, 0, 3600, 6], [1, 2, 7, 8, 14], [82,  0, 54, 0,  0], [2, 2, 2, 2, 2, 2]),
    ]
    for mid, mnm, st14, meta5, sp5, eq5, up6 in balanced_mechs:
        row_data = [[mnm], [st14], [meta5], [sp5], [eq5], [0], [up6]]
        r3.append((mid, row_data))
        # Đồng bộ ID 17..23 để tương thích ngược tuyệt đối 100% với mọi script kiểm thử
        alias_id = mid + 7
        r3.append((alias_id, [[mnm], [list(st14)], [list(meta5)], [list(sp5)], [list(eq5)], [0], [list(up6)]]))
    out_te["0003.te"] = pack_te_loose(v3, s3, r3)

    # 8. BẢNG 0005.te: CHIÊU THỨC DRONE TẬP HUẤN, QUÂN ĐOÀN THẨM PHÁN BABYLON, HYDRA LEVIATHAN & THẦN MÁY MARDUK (ID 165..175)
    #    100% dùng hoạt ảnh đòn đánh phe địch phải->trái nguyên bản (mode=0, n_states=6..15) để Boss giữ nguyên thân máy trên sân!
    v5, s5, r5 = parse_te(out_te["0005.te"])
    r5 = [(rid, sub) for rid, sub in r5 if rid < 165]
    r5.extend([
        (165, [["Tia Quang Học Tập Huấn"],  [["Tia Quang Học Tập Huấn",  141, 0, 0, 48,  95, 0]]]),
        (166, [["Pháo Quang Tử Emmara"],    [["Pháo Quang Tử Emmara",    249, 0, 0, 56,  95, 0]]]),
        (167, [["Lưỡi Cưa Sa Mạc Zoff"],    [["Lưỡi Cưa Sa Mạc Zoff",    117, 0, 0, 82,  95, 0]]]),
        (168, [["Mũi Khoan Nham Thạch"],    [["Mũi Khoan Nham Thạch",    114, 0, 0, 105, 98, 0]]]),
        (169, [["Thương Ánh Sáng Tinh Vân"], [["Thương Ánh Sáng Tinh Vân", 144, 0, 0, 120, 98, 0]]]),
        (170, [["Trọng Pháo Băng Borsippa"], [["Trọng Pháo Băng Borsippa", 140, 0, 0, 145, 96, 0]]]),
        (171, [["Bão Trọng Lực Tướng Kael"], [["Bão Trọng Lực Tướng Kael", 248, 0, 0, 175, 100, 0]]]),
        (172, [["Nanh Độc Thần Kinh Hydra"], [["Nanh Độc Thần Kinh Hydra", 143, 0, 0, 210, 100, 0]]]),
        (173, [["Xung Lượng Trục Thời Gian"], [["Xung Lượng Trục Thời Gian", 247, 0, 0, 165, 96, 0]]]),
        (174, [["Thánh Kiếm Phán Quyết"],    [["Thánh Kiếm Phán Quyết",   109, 0, 0, 250, 100, 0]]]),
        (175, [["Tinh Vân Đại Hủy Diệt"],    [["Tinh Vân Đại Hủy Diệt",   110, 0, 0, 285, 100, 0]]]),
    ])
    out_te["0005.te"] = pack_te_loose(v5, s5, r5)

    # 9. BẢNG 0002.te: DRONE TẬP HUẤN (111) + 16 QUÂN ĐỊCH & ĐẠI BOSS CÂN BẰNG CHUẨN CHIẾN THUẬT RPG TÂN THỦ -> TRÙM CUỐI!
    v2, s2, r2 = parse_te(out_te["0002.te"])
    r2 = [(rid, sub) for rid, sub in r2 if rid < 111]
    new_enemies = [
        # 111: Drone Tập Huấn Tân Thủ tại Khoang Soái Hạm /0120.se (LV.1 Bá Vương đánh 2 đòn gọn gàng, lên ngay LV.2!)
        (111, [["Drone Tập Huấn"],           [[426, 197, 420,   420,   0, 0, 68,  5,  42,  70,  4,  0, 0, 0]], [[0, 350,   140,  0]], [[8, 1,  100]], [[1, 165], [0, 0]]]),
        # Chương 1: Vành Đai Babylon Gate (LV.2-4)
        (112, [["Tuần Dương Thẩm Phán"],     [[426, 197, 520,   520,   0, 0, 84,  8,  52,  82,  6,  0, 0, 0]], [[0, 480,   175,  0]], [[8, 9,  75]],  [[1, 166], [0, 0], [1, 166]]]),
        (113, [["Chiến Giáp Cảng Babel"],    [[49,  181, 620,   620,   0, 0, 92,  8,  58,  78,  6,  0, 0, 0]], [[0, 560,   210,  0]], [[8, 1,  85]],  [[1, 166], [1, 166]]]),
        # Chương 2: Sa Mạc Ur-Nammu (LV.5-8)
        (114, [["Thiết Giáp Sa Mạc Zoff"],   [[46,  182, 920,   920,   0, 0, 125, 10, 82,  105, 8,  0, 0, 0]], [[0, 850,   340,  0]], [[8, 10, 80]],  [[1, 167], [0, 0], [1, 167]]]),
        # Chương 3: Rừng Tinh Thể Emmara (LV.8-12)
        (115, [["Vệ Binh Rừng Tinh Thể"],    [[425, 231, 1350,  1350,  0, 0, 172, 12, 118, 130, 10, 0, 0, 0]], [[0, 1250,  520,  0]], [[8, 11, 80]],  [[1, 166], [1, 169]]]),
        (116, [["Trụ Cộng Hưởng Tinh Thể"],  [[54,  185, 1600,  1600,  0, 0, 155, 10, 138, 95,  0,  0, 0, 0]], [[0, 1400,  580,  0]], [[8, 11, 90]],  [[1, 173], [2, 4]]]),
        # Chương 4: Tuyết Tinh Borsippa (LV.12-16)
        (117, [["Trọng Giáp Băng Borsippa"], [[424, 188, 1950,  1950,  0, 0, 235, 12, 162, 145, 10, 0, 0, 0]], [[0, 1800,  780,  0]], [[8, 12, 80]],  [[1, 170], [1, 170]]]),
        # Chương 5: Tâm Bão Tháp Babel (LV.16-21)
        (118, [["Cơ Giáp Nhân Bản Zoff"],    [[428, 234, 2650,  2650,  0, 0, 310, 14, 215, 175, 12, 0, 0, 0]], [[0, 2400,  1050, 0]], [[8, 13, 85]],  [[2, 1], [1, 172], [1, 170]]]),

        # ĐẠI BOSS CÁC HÀNH TINH & THÁP THỬ THÁCH
        (119, [["Chiến Xa Khoan Ur-Nammu"],  [[54,  183, 2850,  2850,  0, 0, 155, 12, 105, 112, 8,  0, 0, 0]], [[1, 3500,  950,  0]], [[8, 10, 100]], [[1, 167], [1, 168], [2, 4], [1, 168]]]),
        (120, [["Thẩm Phán Astraea"],        [[428, 200, 4400,  4400,  0, 0, 205, 15, 142, 152, 14, 0, 0, 0]], [[1, 5500,  1450, 0]], [[8, 11, 100]], [[2, 1], [1, 169], [2, 7], [1, 169]]]),
        (121, [["Thiết Giáp Tướng Kael"],    [[49,  199, 6400,  6400,  0, 0, 275, 15, 192, 168, 12, 0, 0, 0]], [[1, 8000,  2100, 0]], [[8, 12, 100]], [[2, 4], [1, 171], [2, 2], [1, 171]]]),
        (122, [["Hydra Leviathan - Zoff"],   [[549, 353, 9200,  9200,  0, 0, 355, 16, 248, 195, 14, 0, 0, 0]], [[1, 12000, 3200, 0]], [[8, 13, 100]], [[2, 1], [1, 172], [2, 3], [1, 172]]]),
        (123, [["Cột Trục Thời Gian"],       [[54,  354, 3100,  3100,  0, 0, 290, 12, 235, 130, 0,  0, 0, 0]], [[0, 2800,  1250, 0]], [[8, 9,  100]], [[1, 173], [2, 4], [1, 173]]]),
        (124, [["Thần Máy Phán Quyết Marduk"], [[548, 351, 12500, 12500, 0, 0, 405, 18, 285, 215, 15, 0, 0, 0]], [[1, 18000, 4200, 0]], [[8, 12, 100]], [[2, 1], [1, 174], [2, 4], [1, 174]]]),
        (125, [["Chúa Tể Tinh Vân Marduk"],  [[548, 352, 16800, 16800, 0, 0, 445, 20, 310, 235, 18, 0, 0, 0]], [[1, 28000, 7500, 0]], [[8, 9,  100]], [[2, 1], [1, 175], [2, 2], [1, 175], [2, 3], [1, 174]]]),
        (126, [["Hộ Pháp Cổ Đại Emmara"],    [[428, 209, 7800,  7800,  0, 0, 340, 16, 245, 195, 14, 0, 0, 0]], [[1, 9500,  2600, 0]], [[8, 12, 100]], [[2, 1], [1, 174], [1, 171]]]),
        (127, [["Ảo Ảnh Hydra Cuồng Bạo"],   [[549, 353, 8600,  8600,  0, 0, 365, 18, 255, 205, 16, 0, 0, 0]], [[1, 10500, 2900, 0]], [[8, 13, 100]], [[2, 7], [1, 172], [2, 2], [1, 169]]]),
    ]
    r2.extend(new_enemies)
    out_te["0002.te"] = pack_te_loose(v2, s2, r2)

    # 10. BẢNG 0001.te: 28 TRẬN ĐÁNH CHIẾN THUẬT (TẬP HUẤN TÂN THỦ 199 + CỐT TRUYỆN 200..217 + SĂN THƯỞNG / THÁP 5 TẦNG 218..226!)
    v1, s1, r1 = parse_te(out_te["0001.te"])

    def make_grid(placements: list) -> list:
        g = [0] * 91
        for rx, cy, eid in placements:
            col = 3 + cy
            row = max(1, 6 - rx)
            assert 0 <= col < 13 and 0 <= row < 7 and 0 < eid <= 127, (col, row, eid)
            g[row * 13 + col] = eid
        return g

    battles = [
        # Trận 199: Huấn Luyện Tân Thủ LV.1 trên Khoang Soái Hạm (1 chọi 1 nhẹ nhàng để làm quen di chuyển & khai hỏa!)
        (199, "Khoang Tập Huấn Tân Thủ", [113, 331], [(2, 3, 111)], [
            [1, "Bá Vương", "Vân Phong: Di chuyển áp sát Drone Tập Huấn rồi chọn Vũ khí khai hỏa!"],
        ]),
        # Chương 1: Vành Đai Babylon Gate (2 Chiến Giáp: Bá Vương + NoBril đấu 2 tuần dương nhẹ nhàng!)
        (200, "Phục Kích Cửa Ngõ Tinh Vân", [110, 331], [(2, 2, 112), (2, 4, 112)], [
            [1, "Bá Vương", "Vân Phong: Lệnh Quá Tải giúp phá 30% Giáp địch & tăng 60% Công mà không mất lượt!"],
        ]),
        (201, "Vành Đai Thiên Thạch - Nhật Ký 1", [110, 331], [(2, 2, 112), (1, 3, 113)], []),
        (202, "Đội Tuần Dương Thẩm Phán", [110, 331], [(2, 1, 112), (1, 3, 113), (2, 5, 112)], []),
        # Chương 2: Sa Mạc Ur-Nammu (3 Chiến Giáp: thêm Phi Tường Hiệu!)
        (203, "Bão Cát Sa Mạc Ur-Nammu", [111, 360], [(2, 1, 114), (1, 3, 113), (2, 5, 114)], [
            [1, "Phi Tường", "Phi Tường Hiệu đã khóa mục tiêu xuyên bão cát! Toàn đội tiến công!"],
        ]),
        (204, "Hầm Trú Ẩn Của Rey - Nhật Ký 2", [111, 360], [(3, 1, 114), (2, 3, 114), (3, 5, 113)], []),
        (205, "Trạm Khoan Nham Thạch Zoff", [112, 360], [(3, 1, 114), (1, 3, 119), (3, 5, 114)], [
            [1, "Chiến Xa Khoan Ur-Nammu", "Zoff: Vỏ hợp kim mũi khoan cực dày! Dùng Quá Tải mới xuyên thủng được!"],
        ]),
        # Chương 3: Rừng Tinh Thể Emmara (Đủ 4 Chiến Giáp Đội Hình Kim Cương: thêm Venus!)
        (206, "Tiền Đồn Rừng Tinh Thể Emmara", [109, 361], [(2, 1, 115), (1, 3, 115), (2, 5, 115)], []),
        (207, "Di Tích Vườn Treo - Nhật Ký 3", [109, 361], [(3, 1, 115), (2, 3, 116), (3, 5, 115)], []),
        (208, "Nữ Thẩm Phán Astraea (Đầy Đủ Trụ)", [109, 361], [(2, 1, 116), (1, 3, 120), (2, 5, 116), (3, 2, 115), (3, 4, 115)], [
            [1, "Thẩm Phán Astraea", "Astraea: Kẻ xâm phạm rừng thiêng Emmara... Hãy đỡ Thánh Thương Phán Quyết!"],
        ]),
        (217, "Nữ Thẩm Phán Astraea (Đã Tắt Trụ!)", [109, 361], [(1, 3, 120), (3, 2, 115), (3, 4, 115)], [
            [1, "Thẩm Phán Astraea", "Astraea: Trụ cộng hưởng đã tắt sao?! Nhưng ý chí Hộ Pháp không lay chuyển!"],
        ]),
        # Chương 4: Tuyết Tinh Borsippa
        (209, "Tuyết Vực Pháo Đài Borsippa", [115, 362], [(2, 1, 117), (1, 3, 115), (2, 5, 117), (3, 3, 117)], []),
        (210, "Đại Chiến Tướng Quân Kael", [115, 362], [(2, 1, 117), (1, 3, 121), (2, 5, 117), (3, 3, 116)], [
            [1, "Thiết Giáp Tướng Kael", "Tướng Kael: Clara là chìa khóa mở Trục Marduk! Không ai qua nổi pháo đài băng!"],
        ]),
        (211, "Phá Vây Buồng Giam Lượng Tử", [115, 362], [(2, 0, 117), (2, 2, 118), (2, 4, 118), (2, 6, 117)], []),
        # Chương 5: Tâm Bão Lượng Tử Tháp Babel
        (212, "Binh Đoàn Cơ Giáp Nhân Bản", [114, 363], [(2, 1, 118), (1, 3, 118), (2, 5, 118), (3, 3, 117)], []),
        (213, "Hydra Leviathan - Giáo Sư Zoff", [114, 363], [(2, 1, 118), (1, 3, 122), (2, 5, 118), (3, 2, 123), (3, 4, 123)], [
            [1, "Hydra Leviathan - Zoff", "Giáo sư Zoff: Chiêm ngưỡng Hydra 3 Đầu! Mọi đòn công kích thường đều vô nghĩa!"],
        ]),
        # Chương Kết: Thánh Mẫu Hạm Hoàng Kim Marduk
        (214, "Tiền Điện Thánh Mẫu Hạm Marduk", [116, 364], [(2, 1, 118), (1, 2, 123), (1, 4, 123), (2, 5, 118)], []),
        (215, "Thần Máy Phán Quyết Marduk - Dạng 1", [116, 364], [(2, 1, 123), (1, 3, 124), (2, 5, 123)], [
            [1, "Thần Máy Phán Quyết Marduk", "Marduk: Phán quyết tối thượng khởi động... Thanh tẩy toàn bộ sinh vật hữu cơ!"],
        ]),
        (216, "Chúa Tể Tinh Vân Marduk Thức Tỉnh!", [116, 364], [(2, 0, 118), (1, 3, 125), (2, 6, 118)], [
            [1, "NoBril", "Felix: Ba cuốn Nhật Ký chú Rey đang cộng hưởng Lõi Tinh Vân! Dứt điểm Marduk tại đây!"],
        ]),

        # --- HỆ THỐNG SĂN THƯỞNG, RADAR CHIẾN GIÁP HOÀNG KIM ẨN & THÁP THỬ THÁCH 5 TẦNG (ID 218..226) ---
        (218, "Săn Thưởng Cấp B: Toán Cướp Mỏ Tinh Thạch", [110, 331], [(2, 1, 113), (2, 3, 114), (2, 5, 113)], []),
        (219, "Săn Thưởng Cấp A: Biệt Đội Tinh Thể Hoang Dã", [109, 361], [(2, 1, 115), (1, 3, 116), (2, 5, 115), (3, 3, 114)], []),
        (220, "Săn Thưởng Cấp S: Quái Thú Khoan & Pháo Băng", [115, 362], [(1, 2, 119), (2, 4, 117), (3, 1, 118), (3, 5, 117)], []),

        (221, "Tháp Thử Thách - Tầng 1: Lính Gác Cổng Tinh Vân", [109, 361], [(2, 1, 112), (2, 3, 114), (2, 5, 115), (3, 3, 113)], []),
        (222, "Tháp Thử Thách - Tầng 2: Song Thiết Xa Nham Thạch", [111, 360], [(1, 1, 119), (1, 5, 119), (3, 3, 116)], []),
        (223, "Tháp Thử Thách - Tầng 3: Bóng Ảnh Thẩm Phán & Kael", [115, 362], [(1, 2, 120), (1, 4, 121), (3, 3, 117)], []),
        (224, "Tháp Thử Thách - Tầng 4: Song Đầu Hydra Cuồng Bạo", [114, 363], [(1, 2, 127), (1, 4, 122), (2, 1, 123), (2, 5, 123)], []),
        (225, "Tháp Thử Thách - Tầng 5 Đỉnh: Hộ Pháp Cổ Đại & Marduk", [116, 364], [(1, 1, 126), (1, 3, 124), (1, 5, 127), (3, 2, 118), (3, 4, 118)], []),
        (226, "Radar Dò Mạch: Phục Kích Hộ Pháp Hoàng Kim Ẩn!", [116, 364], [(1, 3, 126), (2, 1, 116), (2, 5, 118)], [
            [1, "Hộ Pháp Cổ Đại Emmara", "Vân Phong: Hộ Pháp Hoàng Kim đang tụ năng lượng! Kích hoạt Quá Tải phá giáp nó ngay!"],
        ]),
    ]
    for bid, bname, bg_pair, grid_pl, round_ev in battles:
        r1.append((bid, [[bname], [bg_pair], make_grid(grid_pl), round_ev]))
    out_te["0001.te"] = pack_te_loose(v1, s1, r1)

    return out_te


if __name__ == "__main__":
    import zipfile
    zz = zipfile.ZipFile(ROOT / "dist/part1-zero/ZERO-E72.jar")
    mf = zipfile.ZipFile(ROOT / "dist/part2-max/MAX-FULL-E72.jar")
    ies, aes = build_p3_pixel_art(zz, mf)
    tes = build_p3_tables(zz)
    print(f"P3_NANO_ASSETS_OK: {len(ies)} .ie files, {len(aes)} .ae files, {len(tes)} .te tables packed cleanly!")
