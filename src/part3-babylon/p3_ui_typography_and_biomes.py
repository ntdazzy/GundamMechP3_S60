# -*- coding: utf-8 -*-
"""
1. Bộ Tái Dựng Pixel-Art Sắc Nét 100% Cho 18 Tấm Giao Diện Tiếng Việt (.ie) Của PHẦN 3:
   - Xóa bỏ hoàn toàn chữ vector bị bóp méo/nhòe/sai chính tả từ bản port 2009:
     `0300.ie` (NoDargon/BáVương/HồnPƯng -> Nodragon / Hồng Ưng / Bá Vương / Phi Tường / Thiên Vũ sắc nét),
     `0303.ie` (lổng tiền : -> Tổng tiền:),
     `0040.ie` (Nh^an -> Nhận + mở rộng khay rơi vật phẩm),
     `0038.ie` (AT/SP/HR -> CÔNG / SP / TRÚNG sắc nét),
     `0319.ie` (6 Tab Menu chính rộng 43px: Chỉ số / Trang bị / Tinh thần / Túi đồ / Nhiệm vụ / Hệ thống),
     `0318.ie` (4 Tab Cửa hàng/Túi: Vũ khí / Bộ kiện / Khoáng / Đạo cụ),
     `0453.ie` (3 Tab Rèn bộ kiện: Động cơ / Giáp / Chip),
     `0307.ie` (7 dòng chỉ số Cải tiến & Thuộc tính),
     `0313.ie` (Chi phí: / Ng.liệu:),
     `0315.ie` & `0510.ie` (Chính tuyến / Nhiệm vụ phụ),
     `0059.ie` & `0314.ie` (Con dấu ĐANG LÀM / HOÀN THÀNH),
     `0118.ie` (Khung Codec ĐANG KẾT NỐI...),
     `0161.ie` (Nút bỏ qua QUA >> đồng bộ Sapphire-Vàng 2026),
     `0298.ie` (Mũi tên nhịp thở Lam-Vàng >>>),
     `0005.ie` (Bắt đầu BATTLE START không bị cắt chữ T),
     `0500.ie` (6 nút Xưởng Nhanh có dấu cách rõ ràng: Giáp / Vũ khí / Pha lê / Đổi đồ / Radar / Skin).

2. Bộ Tileset & Vật Cảnh 8 Hệ Sinh Thái Hành Tinh Độc Quyền Cho Phần 3 (`/0601.ie .. /0628.ie`):
   - Biến đổi hoàn toàn diện mạo bản đồ khám phá (0120..0134.se) và bản đồ chiến thuật (0109..0116.se) theo đúng từng hành tinh:
     Soái Hạm Lam Thép, Vành Đai Thiên Thạch Tím-Lam, Hải Cảng Sao Neon, Sa Mạc Đỏ Nham Thạch Ur-Nammu,
     Rừng Pha Lê Phát Quang Emmara, Tuyết Tinh Băng Vĩnh Cửu Borsippa, Vực Lượng Tử Tím Babel, và Thánh Hạm Hoàng Kim Marduk!
"""
import colorsys
import struct
from PIL import Image, ImageDraw, ImageEnhance

from p3_remaster_2026 import parse_ie_full, pack_ie_from_img


class FontBinRenderer:
    """Trình vẽ chữ Pixel-Art trực tiếp từ `font.bin` 12px đã chuẩn hóa kerning."""

    def __init__(self, font_bin_raw: bytes):
        ulen = struct.unpack_from(">H", font_bin_raw, 0)[0]
        chars = list(font_bin_raw[2 : 2 + ulen].decode("utf-8"))
        pos = 2 + ulen
        self.h = font_bin_raw[pos]
        pos += 1
        widths = list(font_bin_raw[pos : pos + len(chars)])
        pos += len(chars)
        tot_w = sum(widths)
        bmp = [[0] * tot_w for _ in range(self.h)]
        bi = pos
        bit_i = 8
        cur = 0
        for r in range(self.h):
            for c in range(tot_w):
                if bit_i >= 8:
                    bit_i = 0
                    cur = font_bin_raw[bi]
                    bi += 1
                if cur & 1:
                    bmp[r][c] = 1
                cur >>= 1
                bit_i += 1
        self.glyphs = {}
        xc = 0
        for ch, gw in zip(chars, widths):
            self.glyphs[ch] = (gw, [bmp[r][xc : xc + gw] for r in range(self.h)])
            xc += gw

    def measure(self, text: str) -> int:
        return sum(self.glyphs.get(ch, (5, None))[0] for ch in text)

    def draw(
        self,
        img: Image.Image,
        x: int,
        y: int,
        text: str,
        fg=(255, 255, 255, 255),
        outline=(8, 12, 24, 245),
        top_tint=None,
        center_w: int = 0,
    ):
        tw = self.measure(text)
        if center_w > 0:
            x = x + (center_w - tw) // 2
        px = img.load()
        iw, ih = img.size

        # Pass 1: 4-way crisp 1px pixel outline
        if outline is not None:
            cx = x
            for ch in text:
                gw, rows = self.glyphs.get(ch, (4, None))
                if rows:
                    for r in range(self.h):
                        row = rows[r]
                        for c in range(gw):
                            if row[c]:
                                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                                     dx, dy = cx + c + ox, y + r + oy
                                     if 0 <= dx < iw and 0 <= dy < ih:
                                         px[dx, dy] = outline
                cx += gw

        # Pass 2: Main glyph pixels (optional 2-tone vertical highlight for RPG polish)
        cx = x
        for ch in text:
            gw, rows = self.glyphs.get(ch, (4, None))
            if rows:
                for r in range(self.h):
                    row = rows[r]
                    col_use = top_tint if (top_tint is not None and r <= 4) else fg
                    for c in range(gw):
                        if row[c]:
                            dx, dy = cx + c, y + r
                            if 0 <= dx < iw and 0 <= dy < ih:
                                px[dx, dy] = col_use
            cx += gw


TINY_5X7 = {
    "A": ["0110", "1001", "1111", "1001", "1001"],
    "C": ["0111", "1000", "1000", "1000", "0111"],
    "G": ["0111", "1000", "1011", "1001", "0111"],
    "I": ["111", "010", "010", "010", "111"],
    "K": ["1001", "1010", "1100", "1010", "1001"],
    "L": ["1000", "1000", "1000", "1000", "1111"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "N": ["1001", "1101", "1011", "1001", "1001"],
    "O": ["0110", "1001", "1001", "1001", "0110"],
    "Ô": ["0110", "1001", "1001", "1001", "0110"],
    "P": ["1110", "1001", "1110", "1000", "1000"],
    "Q": ["0110", "1001", "1001", "0111", "0001"],
    "R": ["1110", "1001", "1110", "1010", "1001"],
    "S": ["0111", "1000", "0110", "0001", "1110"],
    "T": ["11111", "00100", "00100", "00100", "00100"],
    "U": ["1001", "1001", "1001", "1001", "0110"],
    "Ú": ["1001", "1001", "1001", "1001", "0110"],
    "Đ": ["1110", "1001", "1101", "1001", "1110"],
    "À": ["0110", "1001", "1111", "1001", "1001"],
    "Á": ["0110", "1001", "1111", "1001", "1001"],
    "Ã": ["0110", "1001", "1111", "1001", "1001"],
    "Ầ": ["0110", "1001", "1111", "1001", "1001"],
    "H": ["1001", "1001", "1111", "1001", "1001"],
    "X": ["1001", "1001", "0110", "1001", "1001"],
    ">": ["100", "010", "001", "010", "100"],
    ".": ["1", "0", "0", "0", "1"],
    " ": ["00", "00", "00", "00", "00"],
}


def _draw_tiny5(img: Image.Image, x: int, y: int, txt: str, fg=(255, 232, 92, 255), outline=(8, 12, 22, 255)):
    px = img.load()
    iw, ih = img.size
    cx = x
    for ch in txt:
        pat = TINY_5X7.get(ch, TINY_5X7[" "])
        gw = len(pat[0])
        pts = []
        for r in range(5):
            for c in range(gw):
                if pat[r][c] == "1":
                    pts.append((cx + c, y + r))
        if ch in ("Ô", "Ầ"):
            pts.extend([(cx + 1, y - 2), (cx + 2, y - 3), (cx + 3, y - 2)])
        if ch in ("Ú", "Á"):
            pts.extend([(cx + 2, y - 2), (cx + 3, y - 3)])
        if ch == "Ã":
            pts.extend([(cx, y - 2), (cx + 1, y - 3), (cx + 2, y - 2), (cx + 3, y - 3)])
        if ch in ("À", "Ầ"):
            pts.extend([(cx, y - 3), (cx + 1, y - 2)])
        for px0, py0 in pts:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if 0 <= px0 + ox < iw and 0 <= py0 + oy < ih and px[px0 + ox, py0 + oy] != fg:
                    px[px0 + ox, py0 + oy] = outline
        for px0, py0 in pts:
            if 0 <= px0 < iw and 0 <= py0 < ih:
                px[px0, py0] = fg
        cx += gw + 1


def _build_simple_stack_ie(labels: list[str], w: int, row_h: int, fbr: FontBinRenderer, mode: str = "single", ox: int = 0, oy: int = 0) -> bytes:
    """Tạo tấm .ie chuẩn (nf = na = np) xếp dọc từng nhãn tiếng Việt sắc nét."""
    n = len(labels)
    ih = n * row_h
    sheet = Image.new("RGBA", (w, ih), (0, 0, 0, 0))
    frames = bytearray()
    anims = bytearray()
    plc = bytearray()

    for i, text in enumerate(labels):
        y0 = i * row_h
        if mode == "tab_pair":
            is_active = (i % 2 == 0)
            fg = (255, 230, 82, 255) if is_active else (148, 205, 240, 255)
            top = (255, 252, 196, 255) if is_active else (196, 235, 255, 255)
            outl = (8, 16, 34, 250) if is_active else (8, 14, 28, 225)
        elif mode == "mech_name":
            fg = (102, 238, 255, 255) if i < 4 else (255, 224, 78, 255)
            top = (224, 252, 255, 255) if i < 4 else (255, 250, 192, 255)
            outl = (6, 12, 26, 250)
        else:
            fg = (120, 232, 255, 255)
            top = (220, 250, 255, 255)
            outl = (8, 14, 28, 245)

        ty = y0 + max(0, (row_h - 12) // 2)
        if mode in ("tab_pair",):
            fbr.draw(sheet, 0, ty, text, fg=fg, outline=outl, top_tint=top, center_w=w)
        else:
            fbr.draw(sheet, 1, ty, text, fg=fg, outline=outl, top_tint=top, center_w=0)

        frames.extend(struct.pack(">4h", 0, y0, w, row_h))
        anims.extend(struct.pack(">6h", i * 4, ox, oy, w, row_h, 1))
        plc.extend(struct.pack(">4h", i, ox, oy, 0))

    meta = struct.pack(">iiiB3H", 100, w, ih, 0, n, n, n) + bytes(frames) + bytes(anims) + bytes(plc)
    return pack_ie_from_img(meta, sheet)


def build_crisp_viet_ui_sheets(zero_zf, base_ui_ies: dict[str, bytes], font_bin_raw: bytes) -> dict[str, bytes]:
    """Tái dựng 18 tấm giao diện tiếng Việt sắc nét tuyệt đối cho 320x240."""
    fbr = FontBinRenderer(font_bin_raw)
    out = {}

    def get_src(name: str) -> bytes:
        return base_ui_ies[name] if name in base_ui_ies else zero_zf.read(name)

    # 1. 0300.ie: Tên 8 Chiến Giáp trên thẻ đội hình menu.cs (sửa NoDargon, HồngƯng, BáVương, PhiTường, ThiênVũ!)
    out["0300.ie"] = _build_simple_stack_ie(
        ["NoBril", "Venus", "Nodragon", "Hercules", "Hồng Ưng", "Bá Vương", "Phi Tường", "Thiên Vũ"],
        w=54,
        row_h=14,
        fbr=fbr,
        mode="mech_name",
        ox=0,
        oy=0,
    )

    # 2. 0319.ie: 6 Tab Menu chính x 2 trạng thái = 12 frames (rộng 43px canh giữa nút 45px 0317.ie: ox = -5)
    tab6 = []
    for lbl in ("Chỉ số", "Trang bị", "Tinh thần", "Túi đồ", "Nhiệm vụ", "Hệ thống"):
        tab6.extend([lbl, lbl])
    out["0319.ie"] = _build_simple_stack_ie(tab6, w=43, row_h=17, fbr=fbr, mode="tab_pair", ox=-5, oy=0)

    # 3. 0318.ie: 4 Tab Cửa hàng / Túi đồ x 2 trạng thái = 8 frames
    tab4 = []
    for lbl in ("Vũ khí", "Bộ kiện", "Khoáng", "Đạo cụ"):
        tab4.extend([lbl, lbl])
    out["0318.ie"] = _build_simple_stack_ie(tab4, w=43, row_h=17, fbr=fbr, mode="tab_pair", ox=-5, oy=0)

    # 4. 0453.ie: 3 Tab Quy đổi Bộ kiện x 2 trạng thái = 6 frames (giữ nền khay kim loại + vẽ chữ sắc nét!)
    _, meta453, img453 = parse_ie_full(get_src("0453.ie"))
    dr453 = ImageDraw.Draw(img453)
    for idx, lbl in enumerate(["Động cơ", "Động cơ", "Giáp", "Giáp", "Chip", "Chip"]):
        y0 = idx * 17
        act = (idx % 2 == 0)
        bg = (22, 64, 118, 245) if act else (14, 34, 66, 235)
        bd = (92, 238, 255, 255) if act else (52, 112, 168, 240)
        dr453.rectangle([0, y0, 31, y0 + 16], fill=bg, outline=bd)
        fg = (255, 230, 82, 255) if act else (156, 208, 240, 255)
        # Dùng chữ gọn sắc nét vừa khít 32px
        short_lbl = "Đ.Cơ" if lbl == "Động cơ" else lbl
        fbr.draw(img453, 0, y0 + 2, short_lbl, fg=fg, outline=(8, 12, 24, 245), center_w=32)
    out["0453.ie"] = pack_ie_from_img(meta453, img453)

    # 5. 0307.ie: 7 dòng chỉ số trong Thuộc Tính & Cải Tiến 6 Nhánh (vừa khít 40px, rõ nét 100%)
    out["0307.ie"] = _build_simple_stack_ie(
        ["Công:", "Giáp:", "Cơ động", "Né tránh", "Phản đòn", "Sinh lực", "Nội năng"],
        w=42,
        row_h=14,
        fbr=fbr,
        mode="stat",
        ox=0,
        oy=0,
    )

    # 6. 0303.ie: Vẽ 'Số vàng:' nằm gọn 100% trong frame 5 (x=2..44), không tràn sang frame 4/8 (x>=46) & không dính số tiền!
    _, meta303, img303 = parse_ie_full(get_src("0303.ie"))
    dr303 = ImageDraw.Draw(img303)
    dr303.rectangle([2, 2, 47, 16], fill=(10, 24, 46, 255))
    fbr.draw(
        img303, 4, 3, "Số vàng:",
        fg=(255, 224, 72, 255),
        outline=(6, 10, 20, 250),
        top_tint=(255, 248, 184, 255),
    )
    out["0303.ie"] = pack_ie_from_img(meta303, img303)

    # 7. 0038.ie: Hộp hiển thị chiêu thức / vũ khí chiến đấu (/0082.ae) — thay AT / SP / HR thành CÔNG / SP / TRÚNG sắc nét!
    _, meta38, img38 = parse_ie_full(get_src("0038.ie"))
    dr38 = ImageDraw.Draw(img38)
    # Vùng nhãn AT: (4..28, 31..49), SP: (79..99, 31..49), HR: (139..162, 31..49)
    dr38.rectangle([4, 31, 29, 48], fill=(14, 36, 72, 255))
    dr38.rectangle([79, 31, 99, 48], fill=(14, 36, 72, 255))
    dr38.rectangle([139, 31, 165, 48], fill=(14, 36, 72, 255))
    _draw_tiny5(img38, 6, 38, "CÔNG", fg=(255, 120, 108, 255))
    _draw_tiny5(img38, 83, 38, "SP", fg=(92, 238, 255, 255))
    _draw_tiny5(img38, 140, 38, "TRÚNG", fg=(255, 228, 84, 255))
    out["0038.ie"] = pack_ie_from_img(meta38, img38)

    # 8. 0040.ie: Sửa chữ 'Nh^an' lỗi dấu mũ trong hộp rơi chiến lợi phẩm sau trận -> 'Nhận' Hoàng Kim sắc nét!
    _, meta40, img40 = parse_ie_full(get_src("0040.ie"))
    dr40 = ImageDraw.Draw(img40)
    dr40.rectangle([3, 48, 36, 67], fill=(14, 52, 98, 255))
    fbr.draw(img40, 3, 51, "Nhận", fg=(255, 228, 82, 255), outline=(6, 12, 26, 250), center_w=34)
    out["0040.ie"] = pack_ie_from_img(meta40, img40)

    # 9. 0313.ie: 'Phí tổn: / N.liệu:' bị nhòe -> 'Vàng: / Đá:' sắc nét trong Cải Tiến 6 Nhánh
    _, meta313, _ = parse_ie_full(get_src("0313.ie"))
    img313 = Image.new("RGBA", (40, 30), (0, 0, 0, 0))
    fbr.draw(img313, 1, 1, "Chi phí:", fg=(255, 224, 72, 255), outline=(6, 12, 24, 250))
    fbr.draw(img313, 1, 16, "Vật liệu:", fg=(108, 236, 255, 255), outline=(6, 12, 24, 250))
    out["0313.ie"] = pack_ie_from_img(meta313, img313)

    # 10. 0315.ie & 0510.ie: Nút 'Nhiệm vụ chính / Nhiệm vụ phụ' sắc nét 100% không bóp chữ
    for m_fn in ("0315.ie", "0510.ie"):
        _, meta_m, img_m = parse_ie_full(get_src(m_fn))
        dr_m = ImageDraw.Draw(img_m)
        for idx, (lbl, act) in enumerate([
            ("Chính tuyến", True),
            ("Chính tuyến", False),
            ("Nhiệm vụ phụ", True),
            ("Nhiệm vụ phụ", False),
        ]):
            y0 = idx * 26
            fill_c = (22, 72, 132, 255) if act else (14, 34, 64, 255)
            dr_m.rectangle([7, y0 + 5, 74, y0 + 20], fill=fill_c)
            fg = (255, 230, 84, 255) if act else (148, 202, 238, 255)
            fbr.draw(img_m, 6, y0 + 7, lbl, fg=fg, outline=(6, 12, 26, 245), center_w=70)
        out[m_fn] = pack_ie_from_img(meta_m, img_m)

    # 11. 0161.ie: Nút bỏ qua hoạt ảnh chiến đấu 'Qua' màu xanh lá cũ -> Nút Hologram Sapphire-Vàng '[QUA >>]'
    _, meta161, _ = parse_ie_full(get_src("0161.ie"))
    img161 = Image.new("RGBA", (32, 18), (0, 0, 0, 0))
    dr161 = ImageDraw.Draw(img161)
    dr161.rectangle([0, 1, 31, 16], fill=(12, 34, 68, 235), outline=(92, 232, 255, 255))
    dr161.line([(1, 2), (30, 2)], fill=(255, 218, 72, 240))
    _draw_tiny5(img161, 4, 7, "QUA >>", fg=(255, 232, 88, 255))
    out["0161.ie"] = pack_ie_from_img(meta161, img161)

    # 12. 0298.ie: Mũi tên xanh lá cũ '>>>' -> Mũi tên Năng lượng Lam-Vàng 2026
    _, meta298, img298 = parse_ie_full(get_src("0298.ie"))
    px298 = img298.load()
    for yy in range(img298.height):
        for xx in range(img298.width):
            r, g, b, a = px298[xx, yy]
            if a > 0:
                if xx < 30:
                    px298[xx, yy] = (72, 236, 255, a)
                else:
                    px298[xx, yy] = (255, 220, 68, a)
    out["0298.ie"] = pack_ie_from_img(meta298, img298)

    # 13. 0059.ie (Đang làm) & 0314.ie (Hoàn thành): Con dấu nhiệm vụ rõ nét 2026
    _, meta59, _ = parse_ie_full(get_src("0059.ie"))
    img59 = Image.new("RGBA", (47, 29), (0, 0, 0, 0))
    dr59 = ImageDraw.Draw(img59)
    dr59.rectangle([1, 6, 45, 22], fill=(10, 44, 82, 225), outline=(72, 236, 255, 255))
    _draw_tiny5(img59, 4, 12, "ĐANG LÀM", fg=(92, 244, 255, 255))
    out["0059.ie"] = pack_ie_from_img(meta59, img59)

    _, meta314, _ = parse_ie_full(get_src("0314.ie"))
    img314 = Image.new("RGBA", (45, 27), (0, 0, 0, 0))
    dr314 = ImageDraw.Draw(img314)
    dr314.rectangle([1, 5, 43, 21], fill=(64, 18, 24, 230), outline=(255, 214, 72, 255))
    _draw_tiny5(img314, 6, 11, "ĐÃ XONG", fg=(255, 228, 84, 255))
    out["0314.ie"] = pack_ie_from_img(meta314, img314)

    # 14. 0118.ie: Khung liên lạc Hologram Codec ('đang gọi...' bị bóp mờ -> 'TÍN HIỆU...' sắc nét!)
    _, meta118, img118 = parse_ie_full(get_src("0118.ie"))
    dr118 = ImageDraw.Draw(img118)
    dr118.rectangle([120, 29, 182, 46], fill=(0, 0, 0, 0))
    fbr.draw(img118, 121, 32, "Đang gọi...", fg=(92, 238, 255, 255), outline=(6, 14, 28, 245))
    out["0118.ie"] = pack_ie_from_img(meta118, img118)

    # 15. 0005.ie: Bổ sung nét chữ T bị cụt ở 'BATTLE START' (frame 6 tại (213, 35, 9, 9) ghép vào x=97 của frame 5!)
    _, meta05, img05 = parse_ie_full(get_src("0005.ie"))
    dr05 = ImageDraw.Draw(img05)
    # Vẽ mũ ngang chữ T đồng bộ gradient Lam-Tím tại frame 6 (213..221, 35..43) và đầu phải frame 5 (216..220, 48..52)
    dr05.rectangle([213, 37, 220, 39], fill=(104, 232, 255, 255))
    dr05.rectangle([215, 40, 217, 43], fill=(138, 168, 255, 255))
    out["0005.ie"] = pack_ie_from_img(meta05, img05)

    # 16. 0500.ie: Mở rộng nhãn 6 nút Xưởng Nhanh (Phím mềm Trái -6) từ 29px -> 35px (ox=-3) để có dấu cách rõ ràng:
    #     'Giáp', 'Vũ khí', 'Pha lê', 'Đổi quà', 'Radar', 'Skin'
    (ver5, iw5, ih5, flg5, nf5, na5, np5), meta500, img500 = parse_ie_full(get_src("0500.ie"))
    new_img500 = Image.new("RGBA", (74, ih5), (0, 0, 0, 0))
    new_img500.paste(img500.crop((0, 0, 68, 52)), (0, 0))
    dr500 = ImageDraw.Draw(new_img500)

    a5 = 19 + 8 * nf5
    b5 = a5 + 12 * na5
    end5 = b5 + 8 * np5
    fr5 = bytearray(meta500[19:a5])
    an5 = bytearray(meta500[a5:b5])
    pl5 = bytearray(meta500[b5:end5])

    quick_labels = ["Giáp", "Vũ khí", "Pha lê", "Đổi quà", "Radar", "Skin"]
    for bi, qlbl in enumerate(quick_labels):
        y_btn = 52 + bi * 16
        if y_btn + 15 > ih5:
            y_btn = ih5 - 15
        for st_col, is_sel in ((0, True), (1, False)):
            x_btn = st_col * 37
            f_id = 3 + bi * 2 + st_col
            bg_c = (32, 74, 136, 245) if is_sel else (12, 26, 52, 235)
            bd_c = (255, 222, 76, 255) if is_sel else (56, 128, 192, 235)
            dr500.rectangle([x_btn, y_btn, x_btn + 35, y_btn + 14], fill=bg_c, outline=bd_c)
            fg_c = (255, 234, 92, 255) if is_sel else (156, 214, 246, 255)
            fbr.draw(new_img500, x_btn, y_btn + 1, qlbl, fg=fg_c, outline=(6, 10, 22, 250), center_w=36)
            struct.pack_into(">4h", fr5, f_id * 8, x_btn, y_btn, 36, 15)
            struct.pack_into(">6h", an5, f_id * 12, (5 + (f_id - 3)) * 4, -3, 0, 36, 15, 1)
            struct.pack_into(">4h", pl5, (5 + (f_id - 3)) * 8, f_id, -3, 0, 0)

    meta500_new = struct.pack(">iiiB3H", ver5, 74, ih5, flg5, nf5, na5, np5) + bytes(fr5) + bytes(an5) + bytes(pl5)
    out["0500.ie"] = pack_ie_from_img(meta500_new, new_img500)

    # 17. /0599.ie: Bảng số Đỏ Thẫm Cảnh Báo Thiếu Tài Nguyên (bản sao 1:1 kích thước & neo của /0310.ie cho drawNumber_7!)
    _, meta310, img310 = parse_ie_full(get_src("0310.ie"))
    red_310 = img310.copy()
    px310 = red_310.load()
    w310, h310 = red_310.size
    for yy in range(h310):
        for xx in range(w310):
            r0, g0, b0, a0 = px310[xx, yy]
            if a0 == 0:
                continue
            lum = (r0 * 299 + g0 * 587 + b0 * 114) // 1000
            if lum < 68:
                px310[xx, yy] = (28, 6, 12, a0)
            elif lum < 155:
                px310[xx, yy] = (218, 36, 48, a0)
            else:
                px310[xx, yy] = (255, 92, 92, a0)
    out["0599.ie"] = pack_ie_from_img(meta310, red_310)

    # 18. 0365.ie: Bảng 8 mục chọn Màn hình Mở đầu (sửa lỗi 'Chơi mói' mất dấu móc ơ & chữ mờ mỏng -> chữ Vàng Hoàng Kim viền đen sắc nét!)
    out["0365.ie"] = _build_simple_stack_ie(
        ["Chơi mới", "Chơi tiếp", "Âm thanh", "Hướng dẫn", "Giới thiệu", "Game khác", "Game khác", "Thoát"],
        w=68,
        row_h=17,
        fbr=fbr,
        mode="mech_name",
        ox=-34,
        oy=-8,
    )

    return out


# ==============================================================================
# 2. TILESET & VẬT CẢNH 8 HỆ SINH THÁI HÀNH TINH ĐỘC QUYỀN CHO PHẦN 3 (/0601..0628.ie)
# ==============================================================================
def _transform_biome_ie(
    ie_raw: bytes,
    mode: str,
    quant_colors: int = 96,
) -> bytes:
    """
    Chuyển đổi bảng màu vật lý có chọn lọc theo dải sắc độ gốc (cỏ xanh / đất nâu / đá xám / mái kim loại)
    để kiến tạo 8 hệ sinh thái hành tinh hoàn toàn khác biệt, giữ trọn độ sắc nét pixel-art 1px!
    """
    _, meta, img = parse_ie_full(ie_raw)
    px = img.load()
    w, h = img.size

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)

            if mode == "starship_sapphire":
                # Khoang Soái Hạm Tiên Phong: thép xanh vũ trụ thẫm + đường dẫn quang năng Lam Lượng Tử
                if 0.20 <= hh <= 0.48 and ss > 0.22:
                    nh, ns, nv = 0.53, min(1.0, ss * 1.25), min(1.0, vv * 1.15)
                elif ss < 0.18:
                    nh, ns, nv = 0.60, 0.34, vv * 0.88
                else:
                    nh, ns, nv = 0.58, min(0.85, ss * 0.9 + 0.18), vv * 0.94

            elif mode == "asteroid_belt":
                # Vành Đai Thiên Thạch Babylon: xóa sạch cỏ xanh nấm cam -> đá thiên thạch chàm tím & tinh thể Lam Ngọc phát sáng!
                if 0.18 <= hh <= 0.46:  # Cỏ & lá cây -> đá thiên thạch xanh chàm vũ trụ
                    nh, ns, nv = 0.64, min(0.62, 0.28 + ss * 0.42), max(0.14, vv * 0.72)
                elif hh < 0.14 and ss > 0.35:  # Nấm cam / đất đỏ -> tinh thể thạch anh Tím-Lam phát sáng!
                    nh, ns, nv = 0.54 if (x + y) % 7 else 0.76, min(1.0, ss * 1.25), min(1.0, vv * 1.12)
                else:  # Vách đá nâu -> bazan thiên thạch xám-tím
                    nh, ns, nv = 0.68, min(0.45, ss * 0.55 + 0.12), vv * 0.84

            elif mode == "starport_citadel":
                # Hải Cảng Tự Do Babylon: sàn hợp kim Lam-Bạch Kim sạch đẹp + viền chỉ huy Vàng Hoàng Kim
                if 0.22 <= hh <= 0.46:
                    nh, ns, nv = 0.52, min(0.95, ss * 1.15), min(1.0, vv * 1.08)
                elif 0.06 <= hh < 0.18 and ss > 0.25:
                    nh, ns, nv = 0.12, min(1.0, ss * 1.30), min(1.0, vv * 1.12)
                else:
                    nh, ns, nv = 0.59, min(0.50, ss * 0.65 + 0.20), min(1.0, vv * 0.96)

            elif mode == "mars_crimson":
                # Hành Tinh Đỏ Ur-Nammu: cát đỏ sao Hỏa rực rỡ, hẻm núi đá đen bazan & khe dung nham cam lửa!
                if 0.18 <= hh <= 0.48:  # Bụi cỏ -> đá xỉ núi lửa đỏ sẫm
                    nh, ns, nv = 0.03, min(0.88, 0.45 + ss * 0.45), max(0.16, vv * 0.78)
                elif 0.05 <= hh < 0.18:  # Cát vàng/nâu -> cát oxit sắt Đỏ-Cam Ur-Nammu
                    nh, ns, nv = 0.045, min(0.92, ss * 1.32 + 0.12), min(1.0, vv * 1.02)
                else:
                    nh, ns, nv = 0.02, min(0.75, ss * 0.85 + 0.14), vv * 0.86

            elif mode == "emerald_crystal":
                # Rừng Tinh Thể Lục Bảo Emmara: thảm thực vật Lam-Lục phát quang đêm & cột pha lê Ngọc Lục Bảo / Tím
                if 0.18 <= hh <= 0.46:  # Cỏ lá -> rừng sinh học Lam-Lục Bảo phát quang (Bioluminescent Teal)
                    nh, ns, nv = 0.46, min(0.96, ss * 1.18 + 0.14), min(1.0, vv * 0.92)
                elif hh < 0.16 and ss > 0.25:  # Đá nâu / thân cây -> đá huyền vũ tím sẫm & pha lê hồng ngọc
                    nh, ns, nv = 0.78, min(0.68, ss * 0.80 + 0.15), max(0.15, vv * 0.78)
                else:
                    nh, ns, nv = 0.49, min(0.85, ss * 1.05 + 0.15), min(1.0, vv * 1.04)

            elif mode == "arctic_glacier":
                # Tuyết Tinh Borsippa: cánh đồng tuyết trắng ánh lam & vách băng vĩnh cửu Sapphire sắc lạnh!
                if 0.16 <= hh <= 0.48:  # Mặt đất/cỏ -> lớp tuyết trắng-lam lấp lánh!
                    nh, ns, nv = 0.56, min(0.32, 0.10 + ss * 0.22), min(1.0, 0.52 + vv * 0.52)
                elif hh < 0.16:  # Vách đất/đá -> vách băng giá Lam Ngọc sâu thẳm
                    nh, ns, nv = 0.58, min(0.68, 0.28 + ss * 0.42), min(1.0, 0.26 + vv * 0.76)
                else:
                    nh, ns, nv = 0.57, min(0.52, ss * 0.75 + 0.12), min(1.0, vv * 1.08)

            elif mode == "quantum_babel":
                # Vực Lượng Tử Tháp Babel: kiến trúc Hắc Diện Thạch Tím-Chàm + mạch quang tử Hồng-Tím Neon
                if vv > 0.68 and ss > 0.20:
                    nh, ns, nv = 0.80, min(1.0, ss * 1.35 + 0.25), min(1.0, vv * 1.12)
                else:
                    nh, ns, nv = 0.74, min(0.72, 0.30 + ss * 0.55), max(0.10, vv * 0.76)

            elif mode == "imperial_marduk":
                # Thánh Mẫu Hạm Hoàng Kim Marduk: giáp Vàng Hoàng Kim Đế Chế & sàn Hắc Kim uy nghiêm!
                if vv > 0.44:
                    nh, ns, nv = 0.118, min(0.95, 0.46 + ss * 0.50), min(1.0, vv * 1.12)
                else:
                    nh, ns, nv = 0.64, min(0.42, 0.18 + ss * 0.35), max(0.08, vv * 0.74)

            else:
                nh, ns, nv = hh, ss, vv

            nr, ng, nb = colorsys.hsv_to_rgb(nh % 1.0, max(0.0, min(1.0, ns)), max(0.0, min(1.0, nv)))
            px[x, y] = (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), a)

    # Tăng nhẹ độ nét tương phản cho bề mặt gạch/đá hành tinh
    rgb = ImageEnhance.Contrast(img.convert("RGB")).enhance(1.08)
    sharp_img = Image.merge("RGBA", (*rgb.split(), img.getchannel("A")))
    return pack_ie_from_img(meta, sharp_img, quant_colors=quant_colors)


# Bảng ánh xạ Tileset, Overlay & Vật cảnh cho từng Hệ Sinh Thái Hành Tinh Phần 3
def _make_biome_specs() -> dict[str, dict[str, tuple[str, str]]]:
    groups = {
        "starship_sapphire": [
            "0342.ie", "0061.ie", "0063.ie", "0073.ie", "0075.ie", "0082.ie", "0127.ie", "0129.ie",
        ],
        "asteroid_belt": [
            "0001.ie", "0333.ie", "0460.ie", "0405.ie", "0350.ie", "0087.ie", "0097.ie",
            "0098.ie", "0014.ie", "0105.ie", "0107.ie", "0110.ie", "0024.ie", "0027.ie",
            "0459.ie", "0461.ie", "0462.ie",
        ],
        "starport_citadel": [
            "0342.ie", "0061.ie", "0062.ie", "0063.ie", "0064.ie", "0066.ie", "0073.ie", "0075.ie", "0082.ie", "0127.ie",
        ],
        "mars_crimson": [
            "0460.ie", "0405.ie", "0463.ie", "0087.ie", "0097.ie", "0461.ie", "0462.ie",
            "0437.ie", "0438.ie", "0400.ie", "0404.ie", "0406.ie", "0407.ie", "0469.ie", "0131.ie",
        ],
        "emerald_crystal": [
            "0001.ie", "0333.ie", "0401.ie", "0403.ie", "0463.ie", "0342.ie",
            "0350.ie", "0087.ie", "0098.ie", "0014.ie", "0105.ie", "0107.ie", "0110.ie",
            "0031.ie", "0077.ie", "0093.ie", "0130.ie", "0437.ie", "0438.ie",
        ],
        "arctic_glacier": [
            "0401.ie", "0403.ie", "0463.ie", "0342.ie", "0465.ie", "0466.ie", "0468.ie", "0470.ie",
            "0471.ie", "0472.ie", "0448.ie", "0400.ie", "0404.ie", "0407.ie", "0438.ie", "0469.ie",
        ],
        "quantum_babel": [
            "0463.ie", "0401.ie", "0403.ie", "0437.ie", "0438.ie", "0471.ie",
            "0400.ie", "0404.ie", "0406.ie", "0407.ie", "0469.ie", "0131.ie",
            "0465.ie", "0466.ie", "0468.ie",
        ],
        "imperial_marduk": [
            "0463.ie", "0437.ie", "0438.ie", "0471.ie", "0400.ie", "0404.ie", "0406.ie", "0407.ie", "0131.ie",
        ],
    }
    specs: dict[str, dict[str, tuple[str, str]]] = {}
    next_id = 601
    for b_mode, src_list in groups.items():
        b_map = {}
        for src_fn in src_list:
            dst_ref = f"/{next_id:04d}.ie"
            b_map["/" + src_fn] = (dst_ref, src_fn)
            next_id += 1
        specs[b_mode] = b_map
    return specs


BIOME_REMAP_SPECS = _make_biome_specs()


def build_planetary_biome_tilesets(zero_zf) -> dict[str, bytes]:
    """Sinh trọn bộ các tấm `.ie` hệ sinh thái hành tinh độc quyền (`/0601.ie ..`)."""
    out_ies = {}
    names = set(zero_zf.namelist())
    for biome_mode, mapping in BIOME_REMAP_SPECS.items():
        for _, (dst_ref, src_name) in mapping.items():
            dst_fn = dst_ref.lstrip("/")
            if dst_fn not in out_ies and src_name in names:
                raw = zero_zf.read(src_name)
                if len(raw) >= 23:
                    out_ies[dst_fn] = _transform_biome_ie(raw, biome_mode)
    return out_ies


def apply_biome_to_se_dict(se: dict, biome_mode: str) -> dict:
    """Ánh xạ đồng bộ cả `tilesets`, `overlays` và `imgs` của bản đồ `.se` sang hệ sinh thái hành tinh tương ứng!"""
    mapping = BIOME_REMAP_SPECS[biome_mode]
    se["tilesets"] = [mapping[t][0] if t in mapping else t for t in se["tilesets"]]
    se["overlays"] = [mapping[ov][0] if ov in mapping else ov for ov in se["overlays"]]
    se["imgs"] = [mapping[im][0] if im in mapping else im for im in se["imgs"]]
    return se
