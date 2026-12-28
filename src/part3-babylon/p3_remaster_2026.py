# -*- coding: utf-8 -*-
"""
Bộ Nâng Cấp Đồ Họa, Giao Diện Hologram, Hệ Thống Viền Tướng VIP 5 Bậc, 7 Skin Gundam Mới,
Hoạt Ảnh Chiến Giáp Đa Khung Hình (60 FPS) & Hiệu Ứng Tất Sát Kỹ Màn Hình Rộng 320x240
phiên bản 2026 REMASTERED cho PHAN3-E72.jar ("Biệt Đội Siêu Robot 3: Bí Ẩn Tinh Vân Babylon").

Thành phần xuất ra:
1. Khởi động & Biểu tượng chuẩn 320x240 sắc nét:
   - icon.png (64x64): Huy hiệu V-Fin Gundam Hoàng Kim Babylon III
   - 0000.png (320x240): Khoang Phóng Gundam Đêm Babylon (Nano Banana boot_hangar_2026.jpg)
   - 0001.png (320x240): Đại Chiến Tinh Vân Gundam 320x240 (Nano Banana title_keyart_2026.jpg)
2. Màn Hình Mở Đầu 320x240 Toàn Khung (/0590.ie + /0489.ie nâng cấp + /0365.ie nút Hologram Vàng-Lam).
3. Nâng Cấp Toàn Diện Giao Diện Hologram 2026 (Deep-Sapphire + Neon-Cyan + Imperial-Gold):
   - 0299.ie, 0303..0319.ie, 0326.ie, 0308.ie (nút góc), 0500.ie (thêm nút thứ 6 SKIN GUNDAM),
     0038.ie, 0045.ie, 0081.ie, 0088.ie, 0133.ie, 0159.ie, 0196..0198.ie, 0358.ie.
4. Hệ Thống Viền Tướng & Khung Phẩm Chất VIP 5 Bậc (từ chuẩn [R] -> [SR] -> [SSR] -> [VIP] -> [THẦN]):
   - Nâng cấp 7 chân dung buồng lái 53x55 (0525..0528.ie, 0550.ie, 0553.ie, 0556.ie)
   - /0591.ie (194x66 x 5 bậc): Khung Viền Thẻ Đội Hình động trong menu.cs::showMain_0
   - /0592.ie (84x80 x 5 bậc): Khung Viền Khoang Trưng Bày Chiến Giáp động trong Thuộc Tính / Trang Bị / Cải Tiến
     (Tự động thăng hạng lên viền [THẦN] Vàng-Ngọc Lục Bảo Kim Cương khi Chiến Giáp mặc Skin Gundam VIP!)
5. 7 Bộ Skin Gundam Nano Banana Điều Khiển Được + Hoạt Ảnh Chiến Đấu Đa Khung Hình 60 FPS:
   - 0371.ae (/0571.ie, token /0572.ie): Bá Vương Đế Hoàng (Strike Freedom Crimson-Gold)
   - 0372.ae (/0573.ie, token /0574.ie): Phi Tường Thiên Sứ (Wing Zero Celestial Angel)
   - 0373.ae (/0575.ie, token /0576.ie): Thiên Vũ Thái Dương (Hyper Solar God)
   - 0374.ae (/0577.ie, token /0578.ie): NoBril Lượng Tử 00 (00 Quantum Astray)
   - 0375.ae (/0579.ie, token /0580.ie): Venus Hồng Liên (Crimson Rose Valkyrie)
   - 0376.ae (/0581.ie, token /0582.ie): Nodragon Hắc Long (Dark Dragon Berserker)
   - 0377.ae (/0583.ie, token /0584.ie): Hồng Ưng Phượng Hoàng (Blazing Phoenix Commander)
6. Bảng Icon Vật Phẩm HD 2026 (0370.ie mở rộng lên 56 icon 16x16: tăng nét 35 icon gốc + 12 icon Phần 3 + 9 icon Lõi Skin Gundam).
7. 4 Hoạt Ảnh Tất Sát Kỹ Màn Hình Rộng 2026 (0380.ae..0383.ae + /0585.ie..0588.ie).
"""
import colorsys
import io
import struct
from pathlib import Path
from PIL import Image, ImageEnhance

from ae_rig_builder import extract_clean_pixel_sprite, build_sd_token_4frame_ie

HERE = Path(__file__).resolve().parent
NANO_DIR = HERE / "assets"


# ==============================================================================
# TIỆN ÍCH ĐỌC / GHI .IE & FONT PIXEL MICRO CHO HUY HIỆU VIP / BANNER
# ==============================================================================
def parse_ie_full(ie_raw: bytes):
    ver, iw, ih, flg, nf, na, np = struct.unpack_from(">iiiB3H", ie_raw, 0)
    a = 19 + 8 * nf
    b = a + 12 * na
    end = b + 8 * np
    meta = ie_raw[:end]
    plen = struct.unpack_from(">i", ie_raw, end)[0]
    enc = ie_raw[end + 4 : end + 4 + plen]
    k = str(plen).encode("ascii")
    png_raw = bytes(enc[i] ^ k[i % len(k)] for i in range(plen))
    img = Image.open(io.BytesIO(png_raw)).convert("RGBA")
    return (ver, iw, ih, flg, nf, na, np), meta, img


def pack_ie_from_img(meta: bytes, img: Image.Image, quant_colors: int = 0) -> bytes:
    if quant_colors > 0:
        alpha = img.getchannel("A")
        rgb = img.convert("RGB").quantize(colors=quant_colors, method=Image.Quantize.MEDIANCUT).convert("RGB")
        img = Image.merge("RGBA", (*rgb.split(), alpha))
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    png_raw = buf.getvalue()
    plen = len(png_raw)
    k = str(plen).encode("ascii")
    enc = bytes(png_raw[i] ^ k[i % len(k)] for i in range(plen))
    return meta + struct.pack(">i", plen) + enc


MICRO_FONT_5 = {
    "A": ["0110", "1001", "1111", "1001", "1001"],
    "Ầ": ["0110", "1001", "1111", "1001", "1001"],
    "B": ["1110", "1001", "1110", "1001", "1110"],
    "C": ["0111", "1000", "1000", "1000", "0111"],
    "D": ["1110", "1001", "1001", "1001", "1110"],
    "E": ["1111", "1000", "1110", "1000", "1111"],
    "F": ["1111", "1000", "1110", "1000", "1000"],
    "G": ["0111", "1000", "1011", "1001", "0111"],
    "H": ["1001", "1001", "1111", "1001", "1001"],
    "I": ["111", "010", "010", "010", "111"],
    "K": ["1001", "1010", "1100", "1010", "1001"],
    "L": ["1000", "1000", "1000", "1000", "1111"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "N": ["1001", "1101", "1011", "1001", "1001"],
    "O": ["0110", "1001", "1001", "1001", "0110"],
    "P": ["1110", "1001", "1110", "1000", "1000"],
    "R": ["1110", "1001", "1110", "1010", "1001"],
    "S": ["0111", "1000", "0110", "0001", "1110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["1001", "1001", "1001", "1001", "0110"],
    "V": ["1001", "1001", "1001", "0110", "0110"],
    "X": ["1001", "0110", "0110", "0110", "1001"],
    "Y": ["1001", "1001", "0110", "0110", "0110"],
    "0": ["0110", "1001", "1001", "1001", "0110"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["1110", "0001", "0110", "1000", "1111"],
    "3": ["1110", "0001", "0110", "0001", "1110"],
    "4": ["1001", "1001", "1111", "0001", "0001"],
    "5": ["1111", "1000", "1110", "0001", "1110"],
    "6": ["0111", "1000", "1110", "1001", "0110"],
    "7": ["1111", "0001", "0010", "0100", "0100"],
    "8": ["0110", "1001", "0110", "1001", "0110"],
    "9": ["0110", "1001", "0111", "0001", "1110"],
    "J": ["0001", "0001", "0001", "1001", "0110"],
    "Q": ["0110", "1001", "1001", "1011", "0111"],
    "W": ["10001", "10001", "10101", "11011", "10001"],
    "Z": ["1111", "0001", "0110", "1000", "1111"],
    "+": ["000", "010", "111", "010", "000"],
    ".": ["0", "0", "0", "0", "1"],
    ":": ["0", "1", "0", "1", "0"],
    "/": ["001", "001", "010", "100", "100"],
    "-": ["000", "000", "111", "000", "000"],
    " ": ["00", "00", "00", "00", "00"],
}


def draw_micro_text(
    img: Image.Image,
    cx: int,
    cy: int,
    text: str,
    top_col: tuple,
    bot_col: tuple,
    outline: tuple = (8, 12, 22, 255),
):
    """Vẽ chữ pixel 5px siêu nét căn giữa tại (cx, cy) kèm viền tối 1px."""
    cols = []
    for idx, ch in enumerate(text):
        assert ch in MICRO_FONT_5, f"Thiếu ký tự '{ch}' trong MICRO_FONT_5 khi vẽ '{text}'"
        g = MICRO_FONT_5[ch]
        gw = len(g[0])
        for x in range(gw):
            cols.append([g[y][x] == "1" for y in range(5)])
        if idx + 1 < len(text):
            cols.append([False] * 5)
    tw = len(cols)
    sx = cx - tw // 2
    sy = cy - 2
    w, h = img.size
    px = img.load()
    for dx, col in enumerate(cols):
        for dy, on in enumerate(col):
            if on:
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        nx, ny = sx + dx + ox, sy + dy + oy
                        if 0 <= nx < w and 0 <= ny < h:
                            px[nx, ny] = outline
    for dx, col in enumerate(cols):
        for dy, on in enumerate(col):
            if on:
                nx, ny = sx + dx, sy + dy
                if 0 <= nx < w and 0 <= ny < h:
                    t = dy / 4.0
                    c = tuple(int(round(top_col[k] * (1.0 - t) + bot_col[k] * t)) for k in range(3)) + (255,)
                    px[nx, ny] = c
    # Dấu mũ + huyền sắc nét phía trên chữ 'Ầ' (ví dụ huy hiệu [THẦN]) nằm gọn bên trong lòng khung nhãn
    if "Ầ" in text:
        ax_off = 0
        for ch in text:
            gw = len(MICRO_FONT_5.get(ch, MICRO_FONT_5[" "])[0])
            if ch == "Ầ":
                acx = sx + ax_off + gw // 2
                for ox, oy in ((-1, -2), (0, -3), (1, -2), (2, -3)):
                    if 0 <= acx + ox < w and 0 <= sy + oy < h:
                        px[acx + ox, sy + oy] = top_col + (255,)
            ax_off += gw + 1


def _fit_widescreen_pixel_art(img_path: Path, target_w: int = 320, target_h: int = 240, colors: int = 64) -> Image.Image:
    """Chuyển tranh Pixel Art 4:3 Nano Banana sang đúng khung 320x240 sắc cạnh 100%, không vỡ hạt."""
    src = Image.open(img_path).convert("RGB")
    sw, sh = src.size
    target_ratio = target_w / target_h
    cur_ratio = sw / sh
    if cur_ratio > target_ratio:
        nw = int(round(sh * target_ratio))
        lx = (sw - nw) // 2
        src = src.crop((lx, 0, lx + nw, sh))
    elif cur_ratio < target_ratio:
        nh = int(round(sw / target_ratio))
        ly = (sh - nh) // 2
        src = src.crop((0, ly, sw, ly + nh))
    # Hạ mẫu 2 bước (640x480 Bilinear -> 320x240 Nearest) + tăng độ tương phản Pixel Art
    mid = src.resize((target_w * 2, target_h * 2), Image.Resampling.BILINEAR)
    mid = ImageEnhance.Contrast(mid).enhance(1.12)
    mid = ImageEnhance.Color(mid).enhance(1.14)
    pix = mid.resize((target_w, target_h), Image.Resampling.NEAREST)
    return pix.quantize(colors=colors, method=Image.Quantize.MEDIANCUT).convert("RGBA")


# ==============================================================================
# 1. KHỞI ĐỘNG WIDESCREEN 320x240 (0000.png, 0001.png) & ICON.PNG 64x64
# ==============================================================================
def build_2026_boot_and_icon() -> dict:
    out = {}

    # 1a. App Icon 64x64: Huy hiệu V-Fin Gundam Hoàng Kim Babylon III trên khiên Sapphire
    ic = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    ipx = ic.load()
    for y in range(2, 62):
        for x in range(2, 62):
            # Bo góc 6px chuẩn icon Symbian S60v3
            dx = max(0, 8 - x, x - 55)
            dy = max(0, 8 - y, y - 55)
            if dx * dx + dy * dy > 36:
                continue
            on_outer = (dx * dx + dy * dy >= 20) or x in (2, 3, 60, 61) or y in (2, 3, 60, 61)
            on_inner = x in (4, 59) or y in (4, 59)
            if on_outer:
                ipx[x, y] = (255, 214, 72, 255) if y < 34 else (205, 142, 24, 255)
            elif on_inner:
                ipx[x, y] = (38, 232, 255, 255)
            else:
                # Nền vũ trụ Sapphire + lưới radar mảnh
                g = 18 + (60 - y) // 3
                b = 42 + (60 - y)
                if x % 8 == 0 or y % 8 == 0:
                    ipx[x, y] = (20, min(255, g + 16), min(255, b + 24), 255)
                else:
                    ipx[x, y] = (10, g, min(255, b), 255)

    # Vẽ sừng chữ V-Fin Gundam Hoàng Kim + Đôi mắt Lục Bảo phát sáng ở tâm icon 64x64
    for i in range(22):
        # Cánh V-Fin trái & phải
        lx, rx = 31 - i, 32 + i
        vy = 28 - (i * 15) // 21
        for t in range(3):
            if 5 <= lx < 59 and 5 <= vy + t < 59:
                ipx[lx, vy + t] = (255, 238, 120, 255) if t == 0 else (235, 172, 30, 255)
            if 5 <= rx < 59 and 5 <= vy + t < 59:
                ipx[rx, vy + t] = (255, 238, 120, 255) if t == 0 else (235, 172, 30, 255)
    # Ngọc trán Đỏ Huyết & Mũ giáp Trắng Bạc + Mắt Lục Bảo Gundam
    for y in range(22, 43):
        hw = 12 - abs(y - 32) // 3
        for x in range(32 - hw, 32 + hw):
            ipx[x, y] = (228, 238, 252, 255) if y < 35 else (175, 192, 218, 255)
    for y in range(23, 29):
        for x in range(29, 35):
            ipx[x, y] = (255, 58, 76, 255) if (x in (30, 33) or y == 24) else (255, 130, 145, 255)
    for y in range(31, 35):
        for x in range(23, 29):
            ipx[x, y] = (40, 255, 185, 255)
        for x in range(35, 41):
            ipx[x, y] = (40, 255, 185, 255)
    # Mặt nạ cằm Đỏ Chiến Giáp
    for y in range(37, 44):
        for x in range(28, 36):
            ipx[x, y] = (225, 48, 64, 255)
    draw_micro_text(ic, 32, 52, "BABYLON 3", (255, 244, 150), (245, 182, 36))
    b_ic = io.BytesIO()
    ic.save(b_ic, format="PNG", optimize=True)
    out["icon.png"] = b_ic.getvalue()

    # 1b. Splash 1 (0000.png - 320x240 toàn màn hình): Khoang Phóng Gundam Đêm 2026
    sp0 = _fit_widescreen_pixel_art(NANO_DIR / "boot_hangar_2026.jpg", 320, 240, colors=64)
    px0 = sp0.load()
    # Phủ dải băng Hologram đáy màn hình y=206..234 sắc nét
    for y in range(206, 234):
        for x in range(16, 304):
            r, g, b, _ = px0[x, y]
            if y in (206, 233):
                px0[x, y] = (255, 212, 74, 255)
            elif y in (207, 232):
                px0[x, y] = (36, 228, 255, 255)
            else:
                px0[x, y] = (r // 4 + 6, g // 4 + 14, b // 4 + 32, 255)
    draw_micro_text(sp0, 160, 215, "NPC.STUDIO X BABYLON III", (255, 245, 165), (255, 195, 48))
    draw_micro_text(sp0, 160, 225, "2026 REMASTERED - NOKIA E72 HD", (140, 250, 255), (40, 200, 245))
    b0 = io.BytesIO()
    sp0.convert("RGB").save(b0, format="PNG", optimize=True)
    out["0000.png"] = b0.getvalue()

    # 1c. Splash 2 (0001.png - 320x240 toàn màn hình): Poster Đại Chiến Gundam Tinh Vân
    sp1 = _fit_widescreen_pixel_art(NANO_DIR / "title_keyart_2026.jpg", 320, 240, colors=64)
    px1 = sp1.load()
    # Viền khung điện ảnh Vàng Hoàng Kim 1px sát mép 320x240 + bảng hiệu 2026 nhỏ ở đáy
    for x in range(320):
        px1[x, 0] = (255, 212, 74, 255)
        px1[x, 239] = (255, 212, 74, 255)
    for y in range(240):
        px1[0, y] = (255, 212, 74, 255)
        px1[319, y] = (255, 212, 74, 255)
    for y in range(214, 234):
        for x in range(44, 276):
            r, g, b, _ = px1[x, y]
            if y in (214, 233):
                px1[x, y] = (255, 214, 78, 255)
            else:
                px1[x, y] = (r // 4 + 8, g // 4 + 14, b // 4 + 30, 255)
    draw_micro_text(sp1, 160, 224, "BIET DOI SIEU ROBOT 3 - BABYLON", (255, 248, 175), (255, 192, 42))
    b1 = io.BytesIO()
    sp1.convert("RGB").save(b1, format="PNG", optimize=True)
    out["0001.png"] = b1.getvalue()

    return out


# ==============================================================================
# 2. MÀN HÌNH MỞ ĐẦU (TITLE SCREEN) 320x240 WIDESCREEN (/0590.ie + /0489.ie + /0365.ie)
# ==============================================================================
def build_2026_widescreen_title_assets(zero_zf, p3_0489_ie: bytes) -> dict:
    out_ies = {}

    # 2a. /0590.ie (320x240, neo (0, 0)): Tranh nền Đại Chiến Gundam Tinh Vân phủ kín 100% khung ngang 320x240!
    bg = _fit_widescreen_pixel_art(NANO_DIR / "title_keyart_2026.jpg", 320, 240, colors=64)
    bpx = bg.load()
    # Phủ vignette tối nhẹ ở dải trên (y=0..42) và dải nút menu đáy (y=192..240) để Logo & Nút nổi bật rực rỡ!
    for y in range(44):
        k = 0.52 + 0.48 * (y / 44.0)
        for x in range(320):
            r, g, b, _ = bpx[x, y]
            bpx[x, y] = (int(r * k), int(g * k), int(b * k + 10 * (1.0 - k)), 255)
    for y in range(190, 240):
        t = (y - 190) / 50.0
        k = 1.0 - 0.62 * t
        for x in range(320):
            r, g, b, _ = bpx[x, y]
            bpx[x, y] = (int(r * k + 6 * t), int(g * k + 14 * t), int(b * k + 32 * t), 255)
    # Thanh đế Hologram sang trọng đỡ cụm nút chọn ở y=205..227, x=94..226
    for y in range(205, 228):
        for x in range(96, 224):
            r, g, b, _ = bpx[x, y]
            if y in (205, 227) or x in (96, 223):
                bpx[x, y] = (255, 212, 72, 255)
            elif y in (206, 226) or x in (97, 222):
                bpx[x, y] = (36, 226, 255, 255)
            else:
                bpx[x, y] = (r // 4 + 8, g // 4 + 18, b // 4 + 42, 255)
    # Hai mũi tên chỉ hướng Trái/Phải (<   >) mạ vàng hai bên cụm nút Title!
    for dy in range(-4, 5):
        w_ar = 5 - abs(dy)
        for dx in range(w_ar):
            bpx[90 - dx, 216 + dy] = (255, 224, 92, 255)
            bpx[230 + dx, 216 + dy] = (255, 224, 92, 255)
    draw_micro_text(bg, 160, 234, "2026 REMASTERED - NOKIA E72 HD", (170, 248, 255), (60, 195, 245))

    hdr_590 = bytearray(struct.pack(">iiiB3H", 100, 320, 240, 0, 1, 1, 1))
    hdr_590.extend(struct.pack(">4h", 0, 0, 320, 240))
    hdr_590.extend(struct.pack(">6h", 0, 0, 0, 320, 240, 1))
    hdr_590.extend(struct.pack(">4h", 0, 0, 0, 0))
    out_ies["0590.ie"] = pack_ie_from_img(bytes(hdr_590), bg, quant_colors=64)

    # 2b. Tăng độ rực kim loại & viền sáng cho Logo 0489.ie (BABYLON III)
    _, meta_489, img_489 = parse_ie_full(p3_0489_ie)
    rgb_489 = ImageEnhance.Contrast(img_489.convert("RGB")).enhance(1.18)
    rgb_489 = ImageEnhance.Color(rgb_489).enhance(1.22)
    img_489 = Image.merge("RGBA", (*rgb_489.split(), img_489.getchannel("A")))
    out_ies["0489.ie"] = pack_ie_from_img(meta_489, img_489)

    # 2c. Nâng cấp 0365.ie (8 nhãn menu mở đầu 68x17): Giữ nguyên đường cong khử răng cưa gốc để nét chữ mảnh 1px siêu sắc!
    _, meta_365, img_365 = parse_ie_full(zero_zf.read("0365.ie"))
    px365 = img_365.load()
    w365, h365 = img_365.size
    for y in range(h365):
        ry = y % 17
        t_row = min(1.0, max(0.0, (ry - 3) / 10.0))
        for x in range(w365):
            r, g, b, a = px365[x, y]
            if a == 0:
                continue
            lum = (r * 299 + g * 587 + b * 114) // 1000
            if lum < 135:
                px365[x, y] = (6, 14, 28, a)
            elif lum < 195:
                k = (lum - 135) / 60.0
                px365[x, y] = (int(40 + 195 * k), int(35 + 145 * k), int(24 + 36 * k), a)
            else:
                nr = 255
                ng = int(round(254 * (1.0 - t_row) + 210 * t_row))
                nb = int(round(225 * (1.0 - t_row) + 72 * t_row))
                px365[x, y] = (nr, ng, nb, a)
    out_ies["0365.ie"] = pack_ie_from_img(meta_365, img_365)

    return out_ies


# ==============================================================================
# 3. NÂNG CẤP TOÀN DIỆN GIAO DIỆN HOLOGRAM 2026 (SAPPHIRE + CYAN + GOLD)
# ==============================================================================
def _restyle_ui_hologram(
    img: Image.Image,
    panel_hue: float = 0.595,
    accent_gold: bool = True,
    contrast_boost: float = 1.16,
) -> Image.Image:
    """
    Biến đổi các tấm khung giao diện năm 2009 (xanh xám nhạt / xanh lá chói) sang phong cách
    2026 Holographic Sci-Fi Mecha:
    - Vùng nền tối -> Deep-Space Sapphire (#0B1830..#16325C) sắc sảo.
    - Viền sáng & đèn tín hiệu -> Neon Cyan (#2CE8FF) hoặc Imperial Gold (#FFD452).
    - Giữ nguyên 100% kênh Alpha và bố cục từng pixel để không lệch dù chỉ 1px!
    """
    out = img.copy()
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            # Giữ nguyên màu đỏ/cam cảnh báo hoặc máu (HP/Crit) nhưng tăng độ tươi
            if (hh <= 0.07 or hh >= 0.92) and ss > 0.38:
                nr, ng, nb = colorsys.hsv_to_rgb(hh, min(1.0, ss * 1.18), min(1.0, vv * 1.08))
                px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
                continue
            # Đổi toàn bộ tông xanh lá 2009 (lưới nền tối 0320.ie, mũi tên 0302.ie, nút góc 0308.ie) sang Sapphire / Cyan / Gold!
            if 0.18 <= hh <= 0.46 and ss > 0.10:
                if vv < 0.35:
                    nr, ng, nb = colorsys.hsv_to_rgb(panel_hue, min(0.88, max(0.42, ss * 1.15)), max(0.06, vv * 0.92))
                elif accent_gold and vv > 0.56:
                    nr, ng, nb = colorsys.hsv_to_rgb(0.122, min(0.92, ss * 1.05), min(1.0, vv * 1.06))
                else:
                    nr, ng, nb = colorsys.hsv_to_rgb(0.545, min(0.95, ss * 1.10), min(1.0, vv * 1.04))
                px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
                continue

            # Khung kim loại & nền bảng điều khiển: chuyển về Sapphire sâu + đường viền Cyan/Bạch Kim sắc nét
            if vv < 0.36:
                nv = max(0.05, vv * 0.86)
                nr, ng, nb = colorsys.hsv_to_rgb(panel_hue, min(0.82, max(0.38, ss * 1.25)), nv)
            elif vv < 0.72:
                nv = min(0.76, vv * 0.96)
                nr, ng, nb = colorsys.hsv_to_rgb(panel_hue - 0.02, min(0.86, max(0.34, ss * 1.18)), nv)
            else:
                # Đỉnh sáng kim loại / chữ / viền bevel
                if accent_gold and vv > 0.86 and ss < 0.35:
                    nr, ng, nb = colorsys.hsv_to_rgb(0.125, 0.48, min(1.0, vv * 1.04))
                else:
                    nr, ng, nb = colorsys.hsv_to_rgb(0.535, min(0.78, max(0.28, ss * 1.15)), min(1.0, vv * 1.05))
            px[x, y] = (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), a)

    rgb = ImageEnhance.Contrast(out.convert("RGB")).enhance(contrast_boost)
    return Image.merge("RGBA", (*rgb.split(), out.getchannel("A")))


def build_2026_ui_chrome_reskin(zero_zf) -> dict:
    out_ies = {}

    # 3a. Thẻ Chiến Giáp 0299.ie (194x66): Lưới Carbon Sapphire + Viền Vàng-Lam Công Nghệ Cao
    _, meta_299, img_299 = parse_ie_full(zero_zf.read("0299.ie"))
    img_299 = _restyle_ui_hologram(img_299, panel_hue=0.60, accent_gold=True, contrast_boost=1.20)
    px299 = img_299.load()
    for y in range(4, 62):
        for x in range(62, 188):
            r, g, b, a = px299[x, y]
            if a > 200 and (x + y) % 6 == 0 and max(r, g, b) < 95:
                px299[x, y] = (min(255, r + 10), min(255, g + 18), min(255, b + 28), a)
    out_ies["0299.ie"] = pack_ie_from_img(meta_299, img_299)

    # 3b. Toàn Bộ Khung Menu, Lưới Nền Radar (0320.ie/0043.ie), Mũi Tên Tab (0302.ie/0060.ie), Hộp Thoại & HUD Chiến Đấu
    ui_list = [
        "0037.ie", "0038.ie", "0039.ie", "0040.ie", "0043.ie", "0044.ie", "0045.ie",
        "0057.ie", "0060.ie", "0081.ie", "0088.ie", "0291.ie", "0296.ie",
        "0301.ie", "0302.ie", "0303.ie", "0304.ie", "0305.ie", "0306.ie", "0307.ie", "0308.ie",
        "0309.ie", "0310.ie", "0312.ie", "0313.ie", "0314.ie", "0315.ie", "0316.ie",
        "0317.ie", "0318.ie", "0319.ie", "0320.ie", "0326.ie",
        "0453.ie", "0499.ie", "0501.ie", "0510.ie", "0511.ie",
    ]
    for uname in ui_list:
        if uname in zero_zf.namelist():
            _, meta_u, img_u = parse_ie_full(zero_zf.read(uname))
            gold_acc = uname in (
                "0037.ie", "0060.ie", "0081.ie", "0088.ie", "0302.ie",
                "0303.ie", "0308.ie", "0309.ie", "0315.ie", "0499.ie",
            )
            img_u = _restyle_ui_hologram(img_u, panel_hue=0.595, accent_gold=gold_acc, contrast_boost=1.16)
            out_ies[uname] = pack_ie_from_img(meta_u, img_u)

    # 3c. Thanh HUD Chiến Đấu Màn Hình Rộng 0133.ie + Máu Đa Tầng 0197.ie + Số Sát Thương 0159/0196/0198 + Bạo Kích 0358.ie
    _, meta_133, img_133 = parse_ie_full(zero_zf.read("0133.ie"))
    img_133 = _restyle_ui_hologram(img_133, panel_hue=0.60, accent_gold=True, contrast_boost=1.22)
    out_ies["0133.ie"] = pack_ie_from_img(meta_133, img_133)

    for num_ie in ("0159.ie", "0196.ie", "0198.ie", "0197.ie", "0358.ie"):
        if num_ie in zero_zf.namelist():
            _, meta_n, img_n = parse_ie_full(zero_zf.read(num_ie))
            rgb_n = ImageEnhance.Contrast(img_n.convert("RGB")).enhance(1.22)
            rgb_n = ImageEnhance.Color(rgb_n).enhance(1.25)
            out_ies[num_ie] = pack_ie_from_img(meta_n, Image.merge("RGBA", (*rgb_n.split(), img_n.getchannel("A"))))

    # 3d. Menu Xưởng Di Động Phím Mềm Trái 0500.ie (68x147):
    #     Đổi sang giao diện Hologram 2026 & thay nhãn ô số 6 (y=132..147, cũ là nạp SMS Hợp Kim) thành nhãn 'SKIN'!
    _, meta_500, img_500 = parse_ie_full(zero_zf.read("0500.ie"))
    img_500 = _restyle_ui_hologram(img_500, panel_hue=0.595, accent_gold=True, contrast_boost=1.18)
    px500 = img_500.load()
    # Phủ nền nút Sapphire đồng bộ từ hàng nút phía trên (y=116..131) xuống hàng nút thứ 6 (y=132..147) rồi khắc chữ 'SKIN'
    for dy in range(15):
        bg_row_act = px500[2, 116 + dy]
        bg_row_dim = px500[32, 116 + dy]
        for x in range(0, 29):
            px500[x, 132 + dy] = bg_row_act if (1 <= x <= 27 and 1 <= dy <= 13) else px500[x, 116 + dy]
        for x in range(30, 59):
            px500[x, 132 + dy] = bg_row_dim if (31 <= x <= 57 and 1 <= dy <= 13) else px500[x, 116 + dy]
    draw_micro_text(img_500, 14, 139, "SKIN", (255, 248, 165), (255, 190, 42), outline=(8, 16, 32, 255))
    draw_micro_text(img_500, 44, 139, "SKIN", (170, 185, 205), (110, 125, 145), outline=(12, 18, 28, 255))
    out_ies["0500.ie"] = pack_ie_from_img(meta_500, img_500)

    return out_ies


# ==============================================================================
# 4. HỆ THỐNG VIỀN TƯỚNG & KHUNG PHẨM CHẤT VIP 5 BẬC (R -> SR -> SSR -> VIP -> THẦN)
# ==============================================================================
# Thứ tự 5 bậc phẩm chất (state 0..4 trong /0591.ie và /0592.ie):
#   0: [R]    Thép Xám Quân Sự (Nodragon gốc)
#   1: [SR]   Tím Thạch Anh Bạch Kim (Venus, Hồng Ưng gốc)
#   2: [SSR]  Lam Lượng Tử Viền Vàng (NoBril, Phi Tường gốc)
#   3: [VIP]  Đỏ Đế Vương Hoàng Kim (Bá Vương Hiệu gốc)
#   4: [THẦN] Vàng Hoàng Kim & Ngọc Lục Bảo Kim Cương (Thiên Vũ Seraph & MỌI CHIẾN GIÁP MẶC SKIN GUNDAM 2026!)
RARITY_TIERS = [
    {
        "tag": "R",
        "outer": (142, 158, 180, 255),
        "inner": (78, 92, 114, 255),
        "corner": (195, 210, 228, 255),
        "badge_bg": (28, 36, 50, 245),
        "txt_top": (225, 235, 248),
        "txt_bot": (150, 166, 188),
    },
    {
        "tag": "SR",
        "outer": (206, 114, 255, 255),
        "inner": (122, 48, 205, 255),
        "corner": (245, 195, 255, 255),
        "badge_bg": (44, 16, 76, 245),
        "txt_top": (250, 220, 255),
        "txt_bot": (205, 115, 255),
    },
    {
        "tag": "SSR",
        "outer": (42, 238, 255, 255),
        "inner": (255, 202, 58, 255),
        "corner": (255, 242, 145, 255),
        "badge_bg": (10, 44, 74, 245),
        "txt_top": (190, 255, 255),
        "txt_bot": (48, 225, 255),
    },
    {
        "tag": "VIP",
        "outer": (255, 64, 92, 255),
        "inner": (255, 212, 64, 255),
        "corner": (255, 248, 165, 255),
        "badge_bg": (78, 12, 28, 245),
        "txt_top": (255, 250, 185),
        "txt_bot": (255, 192, 46),
    },
    {
        "tag": "THẦN",
        "outer": (255, 224, 72, 255),
        "inner": (36, 255, 188, 255),
        "corner": (255, 255, 215, 255),
        "badge_bg": (58, 42, 8, 248),
        "txt_top": (255, 255, 195),
        "txt_bot": (48, 255, 195),
    },
]


def _decorate_cockpit_portrait_ie(ie_raw: bytes, tier_idx: int) -> bytes:
    """Đóng khung viền phẩm chất VIP 2 lớp + ngọc góc + huy hiệu bậc ngay trên chân dung buồng lái 53x55!"""
    _, meta, img = parse_ie_full(ie_raw)
    t = RARITY_TIERS[tier_idx]
    px = img.load()
    w, h = img.size  # 53x55

    # Viền ngoài 1px + viền trong 1px
    for x in range(w):
        px[x, 0] = t["outer"]
        px[x, h - 1] = t["outer"]
        px[x, 1] = t["inner"]
        px[x, h - 2] = t["inner"]
    for y in range(h):
        px[0, y] = t["outer"]
        px[w - 1, y] = t["outer"]
        px[1, y] = t["inner"]
        px[w - 2, y] = t["inner"]

    # Chốt kim cương 4 góc (4x4 px) càng bậc cao càng rực rỡ
    for gx, gy in ((0, 0), (w - 4, 0), (0, h - 4), (w - 4, h - 4)):
        for dy in range(4):
            for dx in range(4):
                if dx + dy <= 3 or tier_idx >= 3:
                    px[gx + dx, gy + dy] = t["corner"] if (dx in (1, 2) and dy in (1, 2)) else t["outer"]

    # Nhãn phẩm chất nhỏ gọn ở góc dưới-trái (x=2..26, y=42..52) không che mặt phi công
    tag = t["tag"]
    bw = min(27, len(tag) * 5 + 5)
    top_y = h - 13 if "Ầ" in tag else h - 10
    for yy in range(top_y, h - 2):
        for xx in range(2, 2 + bw):
            px[xx, yy] = t["outer"] if (yy == top_y or xx == 1 + bw) else t["badge_bg"]
    draw_micro_text(img, 2 + bw // 2, h - 6, tag, t["txt_top"], t["txt_bot"])
    return pack_ie_from_img(meta, img)


def build_2026_vip_rarity_assets(base_ies: dict) -> dict:
    """
    1. Nâng cấp toàn bộ 7 chân dung buồng lái 53x55 với khung viền 5 bậc phẩm chất rõ rệt.
    2. Xuất /0591.ie (194x66 x 5 states, neo (0,0)): Khung Viền Thẻ Đội Hình VIP động trong menu.cs::showMain_0!
    3. Xuất /0592.ie (84x80 x 5 states, neo (-42,-40)): Khung Viền Khoang Trưng Bày Chiến Giáp VIP động!
    """
    out = {}
    portrait_tiers = {
        "0527.ie": 0,  # Shinbe (Nodragon)   -> [R]
        "0526.ie": 1,  # Karina (Venus)      -> [SR]
        "0528.ie": 1,  # Jack (Hồng Ưng)     -> [SR]
        "0525.ie": 2,  # Felix (NoBril)      -> [SSR]
        "0553.ie": 2,  # Clara (Phi Tường)   -> [SSR]
        "0550.ie": 3,  # Vân Phong (Bá Vương)-> [VIP]
        "0556.ie": 4,  # Astraea (Thiên Vũ)  -> [THẦN]
    }
    for p_name, t_idx in portrait_tiers.items():
        out[p_name] = _decorate_cockpit_portrait_ie(base_ies[p_name], t_idx)

    # /0591.ie: 5 states x (194x66) xếp dọc (194 x 330), neo (0, 0) đè khớp 1:1 lên thẻ 0299.ie tại (local7, local25)!
    cw, ch = 194, 66
    sheet_591 = Image.new("RGBA", (cw, ch * 5), (0, 0, 0, 0))
    p591 = sheet_591.load()
    frames_591 = bytearray()
    states_591 = bytearray()
    parts_591 = bytearray()

    for idx, t in enumerate(RARITY_TIERS):
        y0 = idx * ch
        # Viền chữ L công nghệ cao 4 góc của thẻ 194x66 + viền sáng bao quanh ô chân dung 53x55 (x=5..59, y=3..59)
        arm = 18 + idx * 5
        for x in range(cw):
            if x < arm or x >= cw - arm or idx >= 3:
                p591[x, y0 + 0] = t["outer"]
                p591[x, y0 + ch - 1] = t["outer"]
            if idx >= 4 and (x % 2 == 0):
                p591[x, y0 + 1] = t["inner"]
                p591[x, y0 + ch - 2] = t["inner"]
        for y in range(ch):
            if y < 14 or y >= ch - 14 or idx >= 3:
                p591[0, y0 + y] = t["outer"]
                p591[cw - 1, y0 + y] = t["outer"]

        # Khung viền bao ô chân dung (x=5..59, y=3..59) để khi thăng hạng lên [THẦN] cả viền tướng cũng rực Vàng-Lục Bảo!
        for x in range(5, 60):
            p591[x, y0 + 3] = t["outer"]
            p591[x, y0 + 59] = t["outer"]
            p591[x, y0 + 4] = t["inner"]
            p591[x, y0 + 58] = t["inner"]
        for y in range(3, 60):
            p591[5, y0 + y] = t["outer"]
            p591[59, y0 + y] = t["outer"]
            p591[6, y0 + y] = t["inner"]
            p591[58, y0 + y] = t["inner"]

        # Chốt ngọc kim cương 4 góc thẻ
        for gx, gy in ((1, 1), (cw - 5, 1), (1, ch - 5), (cw - 5, ch - 5)):
            for dy in range(4):
                for dx in range(4):
                    p591[gx + dx, y0 + gy + dy] = t["corner"] if (dx in (1, 2) and dy in (1, 2)) else t["outer"]

        # Huy hiệu Phẩm Chất (R / SR / SSR / VIP / THAN) đặt gọn ở góc dưới-trái khung chân dung (x=7..33, y=49..57),
        # đồng thời phủ đè lên nhãn gốc của chân dung khi Chiến Giáp kích hoạt Skin Gundam thăng lên bậc [THAN]!
        tag = t["tag"]
        bw = min(27, len(tag) * 5 + 5)
        b_top = (y0 + 46) if "Ầ" in tag else (y0 + 49)
        for yy in range(b_top, y0 + 58):
            for xx in range(7, 7 + bw):
                p591[xx, yy] = t["outer"] if (yy in (b_top, y0 + 57) or xx in (7, 6 + bw)) else t["badge_bg"]
        draw_micro_text(sheet_591, 7 + bw // 2, y0 + 53, tag, t["txt_top"], t["txt_bot"])

        frames_591.extend(struct.pack(">4h", 0, y0, cw, ch))
        states_591.extend(struct.pack(">6h", idx * 4, 0, 0, cw, ch, 1))
        parts_591.extend(struct.pack(">4h", idx, 0, 0, 0))

    hdr_591 = struct.pack(">iiiB3H", 100, cw, ch * 5, 0, 5, 5, 5) + bytes(frames_591) + bytes(states_591) + bytes(parts_591)
    out["0591.ie"] = pack_ie_from_img(hdr_591, sheet_591)

    # /0592.ie: 5 states x (80x80) xếp dọc (80 x 400), neo (-40, -40) ôm khít 100% ô trưng bày 80x80 (x=64..144, y=5..85)!
    sw, sh = 80, 80
    sheet_592 = Image.new("RGBA", (sw, sh * 5), (0, 0, 0, 0))
    p592 = sheet_592.load()
    frames_592 = bytearray()
    states_592 = bytearray()
    parts_592 = bytearray()

    for idx, t in enumerate(RARITY_TIERS):
        y0 = idx * sh
        brk = 16 + idx * 3
        for dx in range(brk):
            for gx in (dx, sw - 1 - dx):
                p592[gx, y0 + 0] = t["outer"]
                p592[gx, y0 + 1] = t["inner"]
                p592[gx, y0 + sh - 1] = t["outer"]
                p592[gx, y0 + sh - 2] = t["inner"]
        for dy in range(brk):
            for gy in (dy, sh - 1 - dy):
                p592[0, y0 + gy] = t["outer"]
                p592[1, y0 + gy] = t["inner"]
                p592[sw - 1, y0 + gy] = t["outer"]
                p592[sw - 2, y0 + gy] = t["inner"]
        if idx >= 3:
            for x in range(10, sw - 10):
                if x % 2 == 0:
                    p592[x, y0 + sh - 3] = t["inner"]
        tag = t["tag"]
        bw = min(28, len(tag) * 5 + 6)
        b_bot = (y0 + 14) if "Ầ" in tag else (y0 + 12)
        cy_t = (y0 + 9) if "Ầ" in tag else (y0 + 7)
        for yy in range(y0 + 2, b_bot):
            for xx in range(2, 2 + bw):
                p592[xx, yy] = t["outer"] if (yy in (y0 + 2, b_bot - 1) or xx in (2, 1 + bw)) else t["badge_bg"]
        draw_micro_text(sheet_592, 2 + bw // 2, cy_t, tag, t["txt_top"], t["txt_bot"])

        frames_592.extend(struct.pack(">4h", 0, y0, sw, sh))
        states_592.extend(struct.pack(">6h", idx * 4, -(sw // 2), -(sh // 2), sw, sh, 1))
        parts_592.extend(struct.pack(">4h", idx, -(sw // 2), -(sh // 2), 0))

    hdr_592 = struct.pack(">iiiB3H", 100, sw, sh * 5, 0, 5, 5, 5) + bytes(frames_592) + bytes(states_592) + bytes(parts_592)
    out["0592.ie"] = pack_ie_from_img(hdr_592, sheet_592)

    return out


# ==============================================================================
# 5. RIG CHIẾN ĐẤU ĐA KHUNG HÌNH 60 FPS & 7 BỘ SKIN GUNDAM 2026 NANO BANANA
# ==============================================================================
def pack_multiframe_mech_ie(
    base_rgba: Image.Image,
    flame_hi: tuple = (120, 248, 255, 255),
    flame_core: tuple = (255, 232, 110, 255),
    is_player: bool = True,
) -> bytes:
    """
    Đóng gói 3 khung hình động (3 frames / 3 states trong 1 tấm .ie ngang 3*W x H) cho từng Chiến Giáp / Skin / Boss:
    - State 0: Tư thế cơ bản sắc nét.
    - State 1: Mắt & Lõi Ngực phát sáng cộng hưởng + tia lửa phản lực Vernier nhấp nháy sau cánh/vai!
    - State 2: Toàn lực bứt tốc khai hỏa (luồng phản lực kép rực cháy + viền hào quang năng lượng vũ khí)!
    """
    w, h = base_rgba.size
    ox, oy = -(w // 2), -(h // 2)
    sheet = Image.new("RGBA", (w * 3, h), (0, 0, 0, 0))

    # Frame 0: Chuẩn
    sheet.paste(base_rgba, (0, 0))

    # Tạo Frame 1 (Pulse) & Frame 2 (Overdrive Boost)
    for mode_idx in (1, 2):
        fr = base_rgba.copy()
        fpx = fr.load()
        boost = 26 if mode_idx == 1 else 52

        # 1. Làm rực mắt Lục Bảo/Đỏ & Lõi Năng Lượng trên thân giáp
        for y in range(h):
            for x in range(w):
                r, g, b, a = fpx[x, y]
                if a == 0:
                    continue
                # Điểm phát sáng sẵn (lục ngọc, lam sáng, vàng rực, đỏ laser)
                if (g > 175 and g > r + 25) or (b > 195 and g > 170) or (r > 220 and g > 190 and b < 120):
                    fpx[x, y] = (
                        min(255, r + boost),
                        min(255, g + boost),
                        min(255, b + boost),
                        255,
                    )

        # 2. Vẽ tia lửa động cơ phản lực (Thruster Plume) phía sau lưng Chiến Giáp!
        #    Phe ta nhìn sang Trái -> lưng ở bên Phải; Boss nhìn sang Phải -> lưng ở bên Trái.
        jet_len = 3 if mode_idx == 1 else 6
        y_top, y_bot = int(h * 0.24), int(h * 0.66)
        plume_pts = []
        for y in range(y_top, y_bot, 3 if mode_idx == 1 else 2):
            if is_player:
                # Quét từ phải sang trái tìm rìa lưng
                edge_x = -1
                for x in range(w - 3, w // 2, -1):
                    if fpx[x, y][3] == 255:
                        edge_x = x
                        break
                if edge_x != -1:
                    for d in range(1, jet_len + 1):
                        nx = edge_x + d
                        if nx < w - 1 and fpx[nx, y][3] == 0:
                            plume_pts.append((nx, y, d))
            else:
                edge_x = -1
                for x in range(2, w // 2):
                    if fpx[x, y][3] == 255:
                        edge_x = x
                        break
                if edge_x != -1:
                    for d in range(1, jet_len + 1):
                        nx = edge_x - d
                        if nx >= 1 and fpx[nx, y][3] == 0:
                            plume_pts.append((nx, y, d))

        for nx, ny, d in plume_pts:
            fpx[nx, ny] = flame_core if d <= 2 else flame_hi

        sheet.paste(fr, (mode_idx * w, 0))

    hdr = bytearray(struct.pack(">iiiB3H", 100, w * 3, h, 1, 3, 3, 3))
    for i in range(3):
        hdr.extend(struct.pack(">4h", i * w, 0, w, h))
    for i in range(3):
        hdr.extend(struct.pack(">6h", i * 4, ox, oy, w, h, 1))
    for i in range(3):
        hdr.extend(struct.pack(">4h", i, ox, oy, 0))
    return pack_ie_from_img(bytes(hdr), sheet, quant_colors=36)


def build_combat_rig_ae_60fps(ie_ref: str, w: int, h: int, is_player: bool = True) -> bytes:
    """
    Rig chiến đấu .AE 60 FPS đa khung hình (đảo liên tục qua 3 state 0/1/2 của .ie phản lực động!):
    - Nhịp thở lơ lửng 20 frame ở 60 FPS (~0.33s/chu kỳ mượt như lụa) kèm lửa phản lực nhấp nháy!
    - Lao tới nạp đòn 12 frame bật phản lực tối đa (state 2) + phát sự kiện drawEffect(0).
    - Khai hỏa giật lùi 16 frame + phát sự kiện drawEffect(1).
    """
    out = bytearray(struct.pack(">iH", 120, 0))
    eb = ie_ref.encode("utf-8")
    out.extend(struct.pack(">HH", 1, len(eb)) + eb)

    bx, by = -(w // 2), -(h // 2) - (10 if is_player else 8)
    bbox = (bx, by, w, h)

    def pack_state(kfs: list, loop_flag: int, dur: int, ev_i: tuple = ()):
        sb = bytearray(struct.pack(">HH2H", 1, 1, dur, len(kfs)))
        for kf in kfs:
            sb.extend(struct.pack(">9h", *kf))
        sb.extend(struct.pack(">4hBh", bbox[0], bbox[1], bbox[2], bbox[3], loop_flag, dur))
        sb.extend(struct.pack(">H", len(ev_i)))
        if ev_i:
            sb.extend(struct.pack(f">{len(ev_i)}h", *ev_i))
        sb.extend(struct.pack(">H", 0))
        return bytes(sb)

    if is_player:
        by0 = -10
        idle_kfs = [
            (0, 1, 0, 4, by0, 0, 0, 0, 0),
            (0, 1, 1, 4, by0 - 1, 0, 5, 0, 0),
            (0, 1, 2, 3, by0 - 3, 0, 10, 0, 0),
            (0, 1, 1, 4, by0 - 1, 0, 15, 0, 0),
            (0, 1, 0, 4, by0, 0, 19, 0, 0),
        ]
        prep_kfs = [
            (0, 1, 1, 4, by0, 0, 0, 0, 0),
            (0, 1, 2, -6, by0 - 2, 0, 4, 0, 0),
            (0, 1, 2, -14, by0 - 3, 0, 10, 0, 0),
        ]
        fire_kfs = [
            (0, 1, 2, -14, by0 - 3, 0, 0, 0, 0),
            (0, 1, 2, -4, by0 - 1, 0, 4, 0, 0),
            (0, 1, 1, 6, by0 + 1, 0, 9, 0, 0),
            (0, 1, 0, 4, by0, 0, 14, 0, 0),
        ]
        show_kfs = [
            (0, 1, 0, 0, 3, 0, 0, 0, 0),
            (0, 1, 1, 0, 2, 0, 10, 0, 0),
            (0, 1, 0, 0, 3, 0, 19, 0, 0),
        ]
        map_kfs = [(0, 0, 0, 0, -18, 0, 0, 0, 0)]
        states = [
            pack_state(idle_kfs, 1, 20, ()),
            pack_state(prep_kfs, 0, 12, ((4 << 6) | 3, 0, -28, -12)),
            pack_state(fire_kfs, 0, 16, ((1 << 6) | 3, 1, -28, -12)),
            pack_state(prep_kfs, 0, 12, ((4 << 6) | 3, 0, -28, -12)),
            pack_state(fire_kfs, 0, 16, ((1 << 6) | 3, 1, -28, -12)),
            pack_state(show_kfs, 1, 20, ()),
            pack_state(map_kfs, 1, 1, ()),
        ]
    else:
        by0 = -8
        idle_kfs = [
            (0, 1, 0, -4, by0, 0, 0, 0, 0),
            (0, 1, 1, -4, by0 - 1, 0, 5, 0, 0),
            (0, 1, 2, -3, by0 - 3, 0, 10, 0, 0),
            (0, 1, 1, -4, by0 - 1, 0, 15, 0, 0),
            (0, 1, 0, -4, by0, 0, 19, 0, 0),
        ]
        prep_kfs = [
            (0, 1, 1, -4, by0, 0, 0, 0, 0),
            (0, 1, 2, 10, by0 - 2, 0, 5, 0, 0),
        ]
        fire_kfs = [
            (0, 1, 2, 12, by0 - 2, 0, 0, 0, 0),
            (0, 1, 1, 2, by0, 0, 5, 0, 0),
            (0, 1, 0, -4, by0, 0, 10, 0, 0),
        ]
        map_kfs = [(0, 0, 0, 0, -24, 0, 0, 0, 0)]
        states = [
            pack_state(idle_kfs, 1, 20, ()),
            pack_state(prep_kfs, 0, 9, ((3 << 6) | 3, 0, 42, -12)),
            pack_state(fire_kfs, 0, 12, ((1 << 6) | 3, 1, 42, -12)),
            pack_state(prep_kfs, 0, 9, ((3 << 6) | 3, 0, 42, -12)),
            pack_state(fire_kfs, 0, 12, ((1 << 6) | 3, 1, 42, -12)),
            pack_state(map_kfs, 1, 1, ()),
        ]

    out.extend(struct.pack(">H", len(states)))
    for st in states:
        out.extend(st)
    return bytes(out)


# Danh sách chuẩn 7 Bộ Skin Gundam VIP 2026 cho đủ 7 Chiến Giáp (mech_type 0..6):
GUNDAM_SKINS_2026 = [
    {
        "mech_type": 4,
        "base_name": "Bá Vương",
        "skin_name": "Bá Vương Đế Hoàng",
        "core_item_id": 34,
        "core_name": "Lõi Skin Đế Hoàng",
        "core_desc": "Kích hoạt Skin Gundam VIP [THẦN] cho Bá Vương Hiệu (+12% Công/Giáp vĩnh viễn).",
        "icon_idx": 47,
        "jpg": "skin_bavuong_emperor.jpg",
        "rig_ie": "0571.ie",
        "tok_ie": "0572.ie",
        "rig_ae": "0371.ae",
        "tok_id": 572,
        "ae_id": 371,
        "orig_tok_id": 552,
        "orig_ae_id": 355,
        "flame_hi": (255, 205, 70, 255),
        "flame_core": (255, 250, 190, 255),
    },
    {
        "mech_type": 5,
        "base_name": "Phi Tường",
        "skin_name": "Phi Tường Thiên Sứ",
        "core_item_id": 35,
        "core_name": "Lõi Skin Thiên Sứ",
        "core_desc": "Kích hoạt Skin Gundam Wing Zero [THẦN] cho Phi Tường Hiệu (+12% Công/Giáp).",
        "icon_idx": 48,
        "jpg": "skin_phituong_angel.jpg",
        "rig_ie": "0573.ie",
        "tok_ie": "0574.ie",
        "rig_ae": "0372.ae",
        "tok_id": 574,
        "ae_id": 372,
        "orig_tok_id": 555,
        "orig_ae_id": 356,
        "flame_hi": (120, 248, 255, 255),
        "flame_core": (230, 255, 255, 255),
    },
    {
        "mech_type": 6,
        "base_name": "Thiên Vũ",
        "skin_name": "Thiên Vũ Thái Dương",
        "core_item_id": 36,
        "core_name": "Lõi Skin Thái Dương",
        "core_desc": "Kích hoạt Skin Thái Dương Thần [THẦN] cho Thiên Vũ Seraph (+12% Công/Giáp).",
        "icon_idx": 49,
        "jpg": "skin_thienvu_solargod.jpg",
        "rig_ie": "0575.ie",
        "tok_ie": "0576.ie",
        "rig_ae": "0373.ae",
        "tok_id": 576,
        "ae_id": 373,
        "orig_tok_id": 558,
        "orig_ae_id": 357,
        "flame_hi": (55, 255, 185, 255),
        "flame_core": (255, 245, 130, 255),
    },
    {
        "mech_type": 3,
        "base_name": "NoBril",
        "skin_name": "NoBril Lượng Tử 00",
        "core_item_id": 37,
        "core_name": "Lõi Skin Lượng Tử 00",
        "core_desc": "Kích hoạt Skin 00 Quantum Gundam [THẦN] cho NoBril (+12% Công/Giáp).",
        "icon_idx": 50,
        "jpg": "skin_nobril_quantum.jpg",
        "rig_ie": "0577.ie",
        "tok_ie": "0578.ie",
        "rig_ae": "0374.ae",
        "tok_id": 578,
        "ae_id": 374,
        "orig_tok_id": 2,
        "orig_ae_id": 11,
        "flame_hi": (48, 255, 210, 255),
        "flame_core": (200, 255, 245, 255),
    },
    {
        "mech_type": 1,
        "base_name": "Venus",
        "skin_name": "Venus Hồng Liên",
        "core_item_id": 38,
        "core_name": "Lõi Skin Hồng Liên",
        "core_desc": "Kích hoạt Skin Hồng Liên Valkyrie [THẦN] cho Venus (+12% Công/Giáp).",
        "icon_idx": 51,
        "jpg": "skin_venus_rose.jpg",
        "rig_ie": "0579.ie",
        "tok_ie": "0580.ie",
        "rig_ae": "0375.ae",
        "tok_id": 580,
        "ae_id": 375,
        "orig_tok_id": 55,
        "orig_ae_id": 192,
        "flame_hi": (255, 110, 185, 255),
        "flame_core": (255, 225, 245, 255),
    },
    {
        "mech_type": 2,
        "base_name": "Nodragon",
        "skin_name": "Nodragon Hắc Long",
        "core_item_id": 39,
        "core_name": "Lõi Skin Hắc Long",
        "core_desc": "Kích hoạt Skin Hắc Long Bạo Chúa [THẦN] cho Nodragon (+12% Công/Giáp).",
        "icon_idx": 52,
        "jpg": "skin_nodragon_darkdragon.jpg",
        "rig_ie": "0581.ie",
        "tok_ie": "0582.ie",
        "rig_ae": "0376.ae",
        "tok_id": 582,
        "ae_id": 376,
        "orig_tok_id": 56,
        "orig_ae_id": 191,
        "flame_hi": (255, 58, 92, 255),
        "flame_core": (215, 120, 255, 255),
    },
    {
        "mech_type": 0,
        "base_name": "Hồng Ưng",
        "skin_name": "Hồng Ưng Phượng Hoàng",
        "core_item_id": 40,
        "core_name": "Lõi Skin Phượng Hoàng",
        "core_desc": "Kích hoạt Skin Phượng Hoàng Lửa [THẦN] cho Hồng Ưng (+12% Công/Giáp).",
        "icon_idx": 53,
        "jpg": "skin_hongung_phoenix.jpg",
        "rig_ie": "0583.ie",
        "tok_ie": "0584.ie",
        "rig_ae": "0377.ae",
        "tok_id": 584,
        "ae_id": 377,
        "orig_tok_id": 47,
        "orig_ae_id": 115,
        "flame_hi": (255, 150, 36, 255),
        "flame_core": (255, 244, 130, 255),
    },
]


def build_2026_gundam_skins() -> tuple:
    out_ies = {}
    out_aes = {}
    for sk in GUNDAM_SKINS_2026:
        rgba = extract_clean_pixel_sprite(NANO_DIR / sk["jpg"], 76, 74, bg_mode="white")
        out_ies[sk["rig_ie"]] = pack_multiframe_mech_ie(
            rgba,
            flame_hi=sk["flame_hi"],
            flame_core=sk["flame_core"],
            is_player=True,
        )
        out_ies[sk["tok_ie"]] = build_sd_token_4frame_ie(rgba)
        out_aes[sk["rig_ae"]] = build_combat_rig_ae_60fps("/" + sk["rig_ie"], 76, 74, is_player=True)
    return out_ies, out_aes


# ==============================================================================
# 6. BẢNG ICON VẬT PHẨM HD 2026 (0370.ie MỞ RỘNG LÊN 56 ICON SẮC NÉT!)
# ==============================================================================
def upgrade_item_icons_2026_0370_ie(p3_0370_raw: bytes) -> bytes:
    """
    Nâng cấp bảng icon 0370.ie (từ 47 states ở bản trước lên 56 states = 112x128):
    - Tăng độ tương phản & độ tươi màu cho toàn bộ 47 icon hiện có (0..46) để sắc nét chuẩn 2026.
    - Trích xuất thêm 9 icon Lõi Skin Gundam & Thần Khí từ items_2026_4x4.jpg (nền trắng #FFFFFF) vào state 47..55!
    """
    (ver, iw, ih, flg, nf, na, np), _, base_img = parse_ie_full(p3_0370_raw)
    assert (nf, na, np) == (47, 47, 47), (nf, na, np)

    a = 19 + 8 * nf
    b = a + 12 * na
    end = b + 8 * np
    frames = bytearray(p3_0370_raw[19:a])
    states = bytearray(p3_0370_raw[a:b])
    parts = bytearray(p3_0370_raw[b:end])
    _, ox0, oy0, _, _, _ = struct.unpack_from(">6h", states, 0)

    # Tăng độ tươi & độ sắc cạnh cho 47 icon 0..46
    enh_rgb = ImageEnhance.Contrast(base_img.convert("RGB")).enhance(1.16)
    enh_rgb = ImageEnhance.Color(enh_rgb).enhance(1.20)
    base_sharp = Image.merge("RGBA", (*enh_rgb.split(), base_img.getchannel("A")))

    new_sheet = Image.new("RGBA", (112, 128), (0, 0, 0, 0))
    new_sheet.paste(base_sharp, (0, 0))

    grid = Image.open(NANO_DIR / "items_2026_4x4.jpg").convert("RGBA")
    gw, gh = grid.size
    cw, ch = gw // 4, gh // 4

    # Lấy 9 ô đẹp nhất trong lưới 4x4 (7 Lõi Skin Gundam + Lò Phản Ứng Omega + Kiếm Hoàng Kim) -> state 47..55
    for add_i in range(9):
        gc, gr = add_i % 4, add_i // 4
        sub = grid.crop((gc * cw + 8, gr * ch + 8, (gc + 1) * cw - 8, (gr + 1) * ch - 8))
        spx = sub.load()
        sw, sh = sub.size
        for yy in range(sh):
            for xx in range(sw):
                r, g, bl, al = spx[xx, yy]
                if al < 40 or (r > 234 and g > 234 and bl > 234 and max(r, g, bl) - min(r, g, bl) < 22):
                    spx[xx, yy] = (0, 0, 0, 0)
        bb = sub.getbbox()
        if bb:
            sub = sub.crop(bb)
        ic14 = sub.resize((28, 28), Image.Resampling.BILINEAR).resize((14, 14), Image.Resampling.NEAREST)
        ic16 = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        ic16.paste(ic14, (1, 1))
        ipx = ic16.load()
        for yy in range(16):
            for xx in range(16):
                r, g, bl, al = ipx[xx, yy]
                if al < 105 or (r > 242 and g > 242 and bl > 242):
                    ipx[xx, yy] = (0, 0, 0, 0)
                else:
                    ipx[xx, yy] = (r, g, bl, 255)
        # Viền tối 1px chuẩn icon RPG 16x16
        opts = []
        for yy in range(16):
            for xx in range(16):
                if ipx[xx, yy][3] == 0:
                    for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = xx + ddx, yy + ddy
                        if 0 <= nx < 16 and 0 <= ny < 16 and ipx[nx, ny][3] == 255:
                            opts.append((xx, yy))
                            break
        for xx, yy in opts:
            ipx[xx, yy] = (10, 14, 24, 255)

        st_id = 47 + add_i
        dst_col = st_id % 7
        dst_row = st_id // 7
        dx, dy = dst_col * 16, dst_row * 16
        new_sheet.paste(ic16, (dx, dy))

        f_idx = len(frames) // 8
        p_off = len(parts) // 2
        frames.extend(struct.pack(">4h", dx, dy, 16, 16))
        states.extend(struct.pack(">6h", p_off, ox0, oy0, 16, 16, 1))
        parts.extend(struct.pack(">4h", f_idx, ox0, oy0, 0))

    nf_new = len(frames) // 8
    na_new = len(states) // 12
    np_new = len(parts) // 8
    hdr = struct.pack(">iiiB3H", 100, 112, 128, 0, nf_new, na_new, np_new) + bytes(frames) + bytes(states) + bytes(parts)
    return pack_ie_from_img(hdr, new_sheet, quant_colors=64)


# ==============================================================================
# 7. BỐN HOẠT ẢNH TẤT SÁT KỸ MÀN HÌNH RỘNG 2026 (0380.ae .. 0383.ae)
# ==============================================================================
def _recolor_fx_ie(ie_raw: bytes, hue_target: float, sat_boost: float = 1.38) -> bytes:
    _, meta, img = parse_ie_full(ie_raw)
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            if vv > 0.90 and ss < 0.16:
                px[x, y] = (255, 255, 245, a)
                continue
            ns = min(1.0, max(0.32, ss * sat_boost))
            nv = min(1.0, vv * 1.12)
            nr, ng, nb = colorsys.hsv_to_rgb(hue_target, ns, nv)
            px[x, y] = (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), a)
    return pack_ie_from_img(meta, img)


def _clone_clean_fx_ae(ae_raw: bytes, ie_remap: dict, fallback_ie: str = "/0227.ie") -> bytes:
    """
    Sao chép cấu trúc hoạt ảnh vũ khí nhiều lớp (có sẵn rung chấn camera, chớp sáng màn hình & kích nổ sát thương),
    thay thế sạch mọi ô rỗng '/' trong bảng .ie và ánh xạ sang tấm hiệu ứng 2026 mới!
    """
    pos = 4
    nc = struct.unpack_from(">H", ae_raw, pos)[0]
    pos += 2
    children = []
    for _ in range(nc):
        ln = struct.unpack_from(">H", ae_raw, pos)[0]
        pos += 2
        children.append(ae_raw[pos : pos + ln].decode("utf-8"))
        pos += ln
    ni = struct.unpack_from(">H", ae_raw, pos)[0]
    pos += 2
    ies = []
    for _ in range(ni):
        ln = struct.unpack_from(">H", ae_raw, pos)[0]
        pos += 2
        s = ae_raw[pos : pos + ln].decode("utf-8")
        pos += ln
        if s == "/" or len(s) < 5:
            s = fallback_ie
        ies.append(ie_remap.get(s, s))
    tail = ae_raw[pos:]

    out = bytearray(ae_raw[:4])
    out.extend(struct.pack(">H", len(children)))
    for c in children:
        cb = c.encode("utf-8")
        out.extend(struct.pack(">H", len(cb)) + cb)
    out.extend(struct.pack(">H", len(ies)))
    for ie_s in ies:
        ib = ie_s.encode("utf-8")
        out.extend(struct.pack(">H", len(ib)) + ib)
    out.extend(tail)
    return bytes(out)


def build_2026_ultimate_fx(zero_zf) -> tuple:
    """
    Tạo 4 hiệu ứng Tất Sát Kỹ Màn Hình Rộng 2026 (mode=0 -> giữ nguyên thân Gundam Skin mới trên sân đấu!):
    - 0380.ae (/0585.ie): Đại Pháo Đế Hoàng Hoàng Kim (Golden Hyper Twin-Beam - Bá Vương & Hồng Ưng)
    - 0381.ae (/0586.ie): Bão Vũ Lông Vũ Thiên Sứ Lam Ngọc (Celestial Feather Laser - Phi Tường & Venus)
    - 0382.ae (/0587.ie): Thái Dương Thần Kiếm Lục Bảo (Solar Emerald Supernova - Thiên Vũ & NoBril)
    - 0383.ae (/0588.ie): Hắc Long Lôi Ngục Đỏ Huyết (Crimson Dark-Dragon Storm - Nodragon)
    """
    out_ies = {
        "0585.ie": _recolor_fx_ie(zero_zf.read("0246.ie"), hue_target=0.118, sat_boost=1.45),  # Hoàng Kim Đế Hoàng
        "0586.ie": _recolor_fx_ie(zero_zf.read("0205.ie"), hue_target=0.525, sat_boost=1.42),  # Lam Lượng Tử Thiên Sứ
        "0587.ie": _recolor_fx_ie(zero_zf.read("0249.ie"), hue_target=0.445, sat_boost=1.45),  # Lục Bảo Thái Dương
        "0588.ie": _recolor_fx_ie(zero_zf.read("0250.ie"), hue_target=0.965, sat_boost=1.48),  # Đỏ Huyết Hắc Long
    }
    out_aes = {
        "0380.ae": _clone_clean_fx_ae(zero_zf.read("0160.ae"), {"/0246.ie": "/0585.ie"}),
        "0381.ae": _clone_clean_fx_ae(zero_zf.read("0105.ae"), {"/0205.ie": "/0586.ie"}),
        "0382.ae": _clone_clean_fx_ae(zero_zf.read("0164.ae"), {"/0249.ie": "/0587.ie"}),
        "0383.ae": _clone_clean_fx_ae(zero_zf.read("0165.ae"), {"/0250.ie": "/0588.ie"}),
    }
    return out_ies, out_aes
