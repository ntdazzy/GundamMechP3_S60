# -*- coding: utf-8 -*-
"""
Bộ biên dịch hoạt ảnh .AE & tấm cắt .IE chuẩn 1:1 Pixel Art J2ME (al.class + M.class + cv.class)
dành riêng cho các Chiến Giáp mới, Đại Boss mới, Chân dung buồng lái & Bảng Icon Vật phẩm mới
được tạo bằng Nano Banana (image-generator):
- Tự động tách nền trắng/đen sạch sẽ, cắt sát khung (crop), thu phóng Nearest-Neighbor + khử răng cưa viền,
  lượng tử hóa về bảng màu kim loại 24-32 màu kèm viền tối 1px sắc bén đúng chuẩn họa sĩ gốc NPC.studio!
- Đóng gói đầy đủ 7 trạng thái chiến đấu cho Chiến Giáp phe ta (st[0..6]) và 6 trạng thái cho Đại Boss (st[0..5]),
  kèm sự kiện drawEffect(0) & drawEffect(1) khớp 100% với fight.cs, menu.cs và increase.cs!
"""
import io
import struct
from collections import deque
from PIL import Image


def pack_single_frame_ie(png_rgba: Image.Image, anchor_cx: bool = True, anchor_cy: bool = True) -> bytes:
    """Đóng gói 1 ảnh RGBA thành file .ie 1 frame / 1 state chuẩn ver=100 (khớp t.class của ZERO & MAX!)."""
    w, h = png_rgba.size
    ox = -(w // 2) if anchor_cx else 0
    oy = -(h // 2) if anchor_cy else 0

    # Quantize về 28 màu RGB sạch nét kiểu J2ME nhưng lưu RGBA PNG tối ưu để giữ alpha 1-bit sắc bén
    alpha = png_rgba.getchannel("A")
    rgb = png_rgba.convert("RGB").quantize(colors=28, method=Image.Quantize.MEDIANCUT).convert("RGB")
    clean = Image.merge("RGBA", (*rgb.split(), alpha))

    buf = io.BytesIO()
    clean.save(buf, format="PNG", optimize=True)
    png_raw = buf.getvalue()

    header = bytearray(struct.pack(">iiiB3H", 100, w, h, 1, 1, 1, 1))
    header.extend(struct.pack(">4h", 0, 0, w, h))              # 1 frame
    header.extend(struct.pack(">6h", 0, ox, oy, w, h, 1))      # 1 state
    header.extend(struct.pack(">4h", 0, ox, oy, 0))            # 1 part

    plen = len(png_raw)
    k = str(plen).encode("ascii")
    enc = bytes(png_raw[i] ^ k[i % len(k)] for i in range(plen))
    return bytes(header) + struct.pack(">i", plen) + enc


def extract_clean_pixel_sprite(img_path, target_w: int, target_h: int, bg_mode: str = "white", add_outline: bool = True) -> Image.Image:
    """
    Tách nền bằng flood-fill từ 4 biên (tránh xóa nhầm chi tiết trắng/sáng bên trong thân giáp!),
    crop sát vật thể, thu nhỏ về kích thước chuẩn J2ME (vd 76x78 cho Chiến Giáp, 96x92 cho Đại Boss),
    khóa kênh Alpha nhị phân (0 hoặc 255) và bọc viền tối 1px chuẩn Pixel Art gốc!
    """
    src = Image.open(img_path).convert("RGBA")
    # Hạ mẫu sơ bộ về tối đa 320x320 để flood-fill cực nhanh và sạch
    if max(src.size) > 320:
        src = src.resize((320, 320), Image.Resampling.BILINEAR)
    w, h = src.size
    px = src.load()

    def is_bg(r, g, b, a):
        if a < 30:
            return True
        if bg_mode == "white":
            return r > 232 and g > 232 and b > 232 and (max(r, g, b) - min(r, g, b) < 24)
        else:
            return r < 26 and g < 26 and b < 26

    vis = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg(*px[x, y]) and not vis[y][x]:
                vis[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg(*px[x, y]) and not vis[y][x]:
                vis[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        px[cx, cy] = (0, 0, 0, 0)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not vis[ny][nx]:
                if is_bg(*px[nx, ny]):
                    vis[ny][nx] = True
                    q.append((nx, ny))

    bbox = src.getbbox()
    if bbox:
        src = src.crop(bbox)

    cw, ch = src.size
    inner_w = target_w - (4 if add_outline else 0)
    inner_h = target_h - (4 if add_outline else 0)
    scale = min(inner_w / max(1, cw), inner_h / max(1, ch))
    nw = max(8, int(round(cw * scale)))
    nh = max(8, int(round(ch * scale)))

    # Lọc Box -> Nearest để giữ mảng màu sắc nét kiểu Pixel Art mà không mất chi tiết mảnh
    scaled = src.resize((nw * 2, nh * 2), Image.Resampling.BILINEAR).resize((nw, nh), Image.Resampling.NEAREST)

    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    ox = (target_w - nw) // 2
    oy = (target_h - nh) // 2
    canvas.paste(scaled, (ox, oy))

    cpx = canvas.load()
    # Nhị phân hóa Alpha & khử rìa trắng halo
    for y in range(target_h):
        for x in range(target_w):
            r, g, b, a = cpx[x, y]
            if a < 115 or (bg_mode == "white" and r > 240 and g > 240 and b > 240):
                cpx[x, y] = (0, 0, 0, 0)
            else:
                cpx[x, y] = (r, g, b, 255)

    if add_outline:
        outline_pts = []
        for y in range(target_h):
            for x in range(target_w):
                if cpx[x, y][3] == 0:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < target_w and 0 <= ny < target_h and cpx[nx, ny][3] == 255:
                            outline_pts.append((x, y))
                            break
        for x, y in outline_pts:
            cpx[x, y] = (14, 18, 28, 255)

    return canvas


def build_sd_token_4frame_ie(sprite_rgba: Image.Image) -> bytes:
    """
    Tạo token SD 4 khung động (100x27, 4 frame 25x27) trên bàn cờ chiến thuật 13x7 từ sprite Chiến Giáp / Boss:
    - Khung 0, 2: tư thế chuẩn
    - Khung 1   : nhích lên 1px (hover thở)
    - Khung 3   : sáng lõi năng lượng nhẹ
    """
    w_cell, h_cell = 25, 27
    base_tok = sprite_rgba.copy()
    bbox = base_tok.getbbox()
    if bbox:
        base_tok = base_tok.crop(bbox)
    cw, ch = base_tok.size
    sc = min(21 / max(1, cw), 23 / max(1, ch))
    nw, nh = max(12, int(round(cw * sc))), max(12, int(round(ch * sc)))
    mini = base_tok.resize((nw, nh), Image.Resampling.NEAREST)

    mpx = mini.load()
    for y in range(nh):
        for x in range(nw):
            r, g, b, a = mpx[x, y]
            mpx[x, y] = (r, g, b, 255) if a >= 100 else (0, 0, 0, 0)

    sheet = Image.new("RGBA", (w_cell * 4, h_cell), (0, 0, 0, 0))
    spx = sheet.load()
    for f_idx, dy in enumerate((0, -1, 0, -1)):
        cell = Image.new("RGBA", (w_cell, h_cell), (0, 0, 0, 0))
        ox = (w_cell - nw) // 2
        oy = (h_cell - nh) // 2 + dy
        cell.paste(mini, (ox, max(1, oy)))
        cpx = cell.load()
        # Viền đen 1px cho token SD nổi bật tuyệt đối trên mọi mặt sân đấu
        out_pts = []
        for y in range(h_cell):
            for x in range(w_cell):
                if cpx[x, y][3] == 0:
                    for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + ddx, y + ddy
                        if 0 <= nx < w_cell and 0 <= ny < h_cell and cpx[nx, ny][3] == 255:
                            out_pts.append((x, y))
                            break
        for x, y in out_pts:
            cpx[x, y] = (10, 14, 22, 255)
        if f_idx == 3:
            for y in range(h_cell):
                for x in range(w_cell):
                    r, g, b, a = cpx[x, y]
                    if a == 255 and max(r, g, b) > 90:
                        cpx[x, y] = (min(255, r + 18), min(255, g + 18), min(255, b + 18), 255)
        sheet.paste(cell, (f_idx * w_cell, 0))

    alpha = sheet.getchannel("A")
    rgb = sheet.convert("RGB").quantize(colors=28, method=Image.Quantize.MEDIANCUT).convert("RGB")
    sheet = Image.merge("RGBA", (*rgb.split(), alpha))
    buf = io.BytesIO()
    sheet.save(buf, format="PNG", optimize=True)
    png_raw = buf.getvalue()

    # Header 4 frames / 4 states / 4 parts khớp 1:1 với 0047.ie & khung neo 0009.ae (dx=-11, dy=-26)!
    # Tuyệt đối KHÔNG trừ thêm (-w//2, -h+3) ở đây để tránh lệch kép (-12, -24) khỏi thanh máu (y-31), bóng chân (/0012.ie) và tâm ngắm đỏ (/0074.ae)!
    hdr = bytearray(struct.pack(">iiiB3H", 100, w_cell * 4, h_cell, 0, 4, 4, 4))
    for i in range(4):
        hdr.extend(struct.pack(">4h", i * w_cell, 0, w_cell, h_cell))
    for i in range(4):
        oy_tok = -1 if i == 0 else 0
        hdr.extend(struct.pack(">6h", i * 4, -1, oy_tok, w_cell, h_cell, 1))
    for i in range(4):
        oy_tok = -1 if i == 0 else 0
        hdr.extend(struct.pack(">4h", i, -1, oy_tok, 0))

    plen = len(png_raw)
    k = str(plen).encode("ascii")
    enc = bytes(png_raw[i] ^ k[i % len(k)] for i in range(plen))
    return bytes(hdr) + struct.pack(">i", plen) + enc


def pack_bust_portrait_ie_and_ae(
    img_path,
    ie_ref: str,
    target_w: int = 124,
    target_h: int = 156,
) -> tuple:
    """
    Trích xuất chân dung bán thân Nano Banana (nền trắng #FFFFFF) thành cặp (.ie, .ae 61-byte)
    chuẩn hộp thoại J2ME (khớp 1:1 với 0295.ae / 0298.ae trong story.cs::cmdSay_4):
    - Căn sát cạnh đáy (bottom-aligned) để phần thân áo nối liền mượt mà phía sau hộp thoại (y = 84..240).
    - Neo tọa độ state/part tại (-w, -h) khớp drawPlayer_5(..., ScreenW, ScreenH, 0).
    """
    src = Image.open(img_path).convert("RGBA")
    if max(src.size) > 360:
        src = src.resize((360, 360), Image.Resampling.BILINEAR)
    sw, sh = src.size
    px = src.load()

    def is_white_bg(r, g, b, a):
        return a < 30 or (r > 234 and g > 234 and b > 234 and (max(r, g, b) - min(r, g, b) < 22))

    vis = [[False] * sw for _ in range(sh)]
    q = deque()
    for x in range(sw):
        for y in (0, sh - 1):
            if is_white_bg(*px[x, y]) and not vis[y][x]:
                vis[y][x] = True
                q.append((x, y))
    for y in range(sh):
        for x in (0, sw - 1):
            if is_white_bg(*px[x, y]) and not vis[y][x]:
                vis[y][x] = True
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        px[cx, cy] = (0, 0, 0, 0)
        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + ddx, cy + ddy
            if 0 <= nx < sw and 0 <= ny < sh and not vis[ny][nx] and is_white_bg(*px[nx, ny]):
                vis[ny][nx] = True
                q.append((nx, ny))

    bbox = src.getbbox()
    if bbox:
        src = src.crop(bbox)
    cw, ch = src.size
    scale = min((target_w - 4) / max(1, cw), (target_h - 2) / max(1, ch))
    nw = max(16, int(round(cw * scale)))
    nh = max(16, int(round(ch * scale)))
    scaled = src.resize((nw * 2, nh * 2), Image.Resampling.BILINEAR).resize((nw, nh), Image.Resampling.NEAREST)

    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    ox_p = (target_w - nw) // 2
    # Đỉnh đầu nhân vật luôn neo tại screen_y ≈ 88 (canvas_y = 4), phần ngực/thân dưới lồng mượt sau hộp thoại đen (y = 186..240)!
    oy_p = max(2, min(target_h - nh, max(4, 116 - nh)))
    canvas.paste(scaled, (ox_p, oy_p))

    cpx = canvas.load()
    for y in range(target_h):
        for x in range(target_w):
            r, g, b, a = cpx[x, y]
            if a < 115 or (r > 244 and g > 244 and b > 244):
                cpx[x, y] = (0, 0, 0, 0)
            else:
                cpx[x, y] = (r, g, b, 255)

    # Viền pixel tối 1px sắc nét (trừ cạnh đáy y == target_h - 1)
    outline_pts = []
    for y in range(target_h - 1):
        for x in range(target_w):
            if cpx[x, y][3] == 0:
                for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + ddx, y + ddy
                    if 0 <= nx < target_w and 0 <= ny < target_h and cpx[nx, ny][3] == 255:
                        outline_pts.append((x, y))
                        break
    for x, y in outline_pts:
        cpx[x, y] = (16, 20, 32, 255)

    alpha = canvas.getchannel("A")
    rgb = canvas.convert("RGB").quantize(colors=32, method=Image.Quantize.MEDIANCUT).convert("RGB")
    clean = Image.merge("RGBA", (*rgb.split(), alpha))
    buf = io.BytesIO()
    clean.save(buf, format="PNG", optimize=True)
    png_raw = buf.getvalue()

    hdr = bytearray(struct.pack(">iiiB3H", 100, target_w, target_h, 1, 1, 1, 1))
    hdr.extend(struct.pack(">4h", 0, 0, target_w, target_h))
    hdr.extend(struct.pack(">6h", 0, -target_w, -target_h, target_w, target_h, 1))
    hdr.extend(struct.pack(">4h", 0, -target_w, -target_h, 0))
    plen = len(png_raw)
    k = str(plen).encode("ascii")
    enc = bytes(png_raw[i] ^ k[i % len(k)] for i in range(plen))
    ie_bytes = bytes(hdr) + struct.pack(">i", plen) + enc

    eb = ie_ref.encode("utf-8")
    ae_out = bytearray(struct.pack(">iH", 120, 0))
    ae_out.extend(struct.pack(">HH", 1, len(eb)) + eb)
    ae_out.extend(struct.pack(">HHH2H", 1, 1, 1, 1, 1))
    ae_out.extend(struct.pack(">9h", 0, 1, 0, 0, 0, 0, 0, 0, 0))
    ae_out.extend(struct.pack(">4hBhHH", -target_w, -target_h, target_w, target_h, 1, 1, 0, 0))
    return ie_bytes, bytes(ae_out), clean


def pack_cockpit_from_bust_53x55_ie(
    bust_rgba: Image.Image,
    bg_rgb: tuple = (12, 28, 44),
    grid_rgb: tuple = (22, 64, 88),
    border_hi: tuple = (220, 68, 72),
) -> bytes:
    """Tạo chân dung buồng lái HUD 53x55 sắc nét từ khuôn mặt nhân vật bán thân Nano Banana!"""
    hud = Image.new("RGBA", (53, 55), (*bg_rgb, 255))
    hpx = hud.load()
    for y in range(55):
        for x in range(53):
            if x % 8 == 0 or y % 8 == 0:
                hpx[x, y] = (*grid_rgb, 255)
    bw, bh = bust_rgba.size
    head_crop = bust_rgba.crop((max(0, int(bw * 0.14)), 0, min(bw, int(bw * 0.86)), min(bh, int(bh * 0.60))))
    bb = head_crop.getbbox()
    if bb:
        head_crop = head_crop.crop(bb)
    cw, ch = head_crop.size
    sc = min(49 / max(1, cw), 52 / max(1, ch))
    nw, nh = max(16, int(round(cw * sc))), max(16, int(round(ch * sc)))
    f_sm = head_crop.resize((nw, nh), Image.Resampling.NEAREST)
    hud.paste(f_sm, ((53 - nw) // 2, 54 - nh), f_sm)
    for x in range(53):
        hpx[x, 0] = (*border_hi, 255)
        hpx[x, 54] = (14, 22, 36, 255)
    for y in range(55):
        hpx[0, y] = (*border_hi, 255)
        hpx[52, y] = (14, 22, 36, 255)

    rgb = hud.convert("RGB").quantize(colors=32, method=Image.Quantize.MEDIANCUT).convert("RGBA")
    buf = io.BytesIO()
    rgb.save(buf, format="PNG", optimize=True)
    png_raw = buf.getvalue()
    hdr = bytearray(struct.pack(">iiiB3H", 100, 53, 55, 0, 1, 1, 1))
    hdr.extend(struct.pack(">4h", 0, 0, 53, 55))
    hdr.extend(struct.pack(">6h", 0, 0, -55, 53, 55, 1))
    hdr.extend(struct.pack(">4h", 0, 0, -55, 0))
    plen = len(png_raw)
    k = str(plen).encode("ascii")
    enc = bytes(png_raw[i] ^ k[i % len(k)] for i in range(plen))
    return bytes(hdr) + struct.pack(">i", plen) + enc


def pack_portrait_53x55_ie(img_path) -> bytes:
    """Chuyển ảnh chân dung phi công Nano Banana thành đúng kích thước 53x55 chuẩn buồng lái 0292..0295.ie!"""
    src = Image.open(img_path).convert("RGBA")
    w, h = src.size
    side = min(w, h)
    lx = (w - side) // 2
    ly = max(0, (h - side) // 3)
    sq = src.crop((lx, ly, lx + side, ly + side))
    p53 = sq.resize((106, 110), Image.Resampling.BILINEAR).resize((53, 55), Image.Resampling.NEAREST)
    # Viền khung buồng lái 1px xanh đen giống hệt 0292..0295.ie
    px = p53.load()
    for x in range(53):
        px[x, 0] = (16, 48, 68, 255)
        px[x, 54] = (12, 28, 42, 255)
    for y in range(55):
        px[0, y] = (16, 48, 68, 255)
        px[52, y] = (12, 28, 42, 255)

    rgb = p53.convert("RGB").quantize(colors=32, method=Image.Quantize.MEDIANCUT).convert("RGBA")
    buf = io.BytesIO()
    rgb.save(buf, format="PNG", optimize=True)
    png_raw = buf.getvalue()

    # Lưu ý: các file chân dung 0292..0295.ie dùng ver=100, flg=0, offset (0, -55)!
    hdr = bytearray(struct.pack(">iiiB3H", 100, 53, 55, 0, 1, 1, 1))
    hdr.extend(struct.pack(">4h", 0, 0, 53, 55))
    hdr.extend(struct.pack(">6h", 0, 0, -55, 53, 55, 1))
    hdr.extend(struct.pack(">4h", 0, 0, -55, 0))
    plen = len(png_raw)
    k = str(plen).encode("ascii")
    enc = bytes(png_raw[i] ^ k[i % len(k)] for i in range(plen))
    return bytes(hdr) + struct.pack(">i", plen) + enc


def build_combat_rig_ae(ie_ref: str, w: int, h: int, is_player: bool = True) -> bytes:
    """
    Biên dịch file .ae chuẩn ver=120 (al.class + M.class + cv.class) cho Chiến Giáp mới hoặc Đại Boss mới:
    - Phe ta (is_player=True, 7 states):
        st[0]: Idle bay lơ lửng (6 frame thở mượt -2px)
        st[1], st[3]: Lao tới nạp đòn + phát sự kiện drawEffect(0) (i=(3, 0, -28, -12))
        st[2], st[4]: Khai hỏa giật lùi + phát sự kiện drawEffect(1) (i=(3, 1, -28, -12))
        st[5]: Tư thế trưng bày trong Xưởng Cải Tiến (increase.cs) & Thuộc Tính (menu.cs)
        st[6]: Tư thế đứng trên bản đồ đi cảnh / trúng đòn
    - Đại Boss (is_player=False, 6 states, giống 0183.ae):
        st[0]: Idle Boss uy nghi (6 frame thở mượt)
        st[1], st[3]: Nạp đòn + drawEffect(0) (i=(3, 0, +42, -10))
        st[2], st[4]: Khai hỏa + drawEffect(1) (i=(3, 1, +42, -10))
        st[5]: Tư thế đứng trên bản đồ đi cảnh
    """
    out = bytearray(struct.pack(">i", 120))
    # 0 child .ae
    out.extend(struct.pack(">H", 0))
    # 1 .ie sheet
    eb = ie_ref.encode("utf-8")
    out.extend(struct.pack(">HH", 1, len(eb)) + eb)

    bx, by = -(w // 2), -(h // 2) - (10 if is_player else 8)
    bbox = (bx, by, w, h)

    def pack_state(kfs: list, loop_flag: int, dur: int, ev_i: tuple = ()):
        sb = bytearray(struct.pack(">HH", 1, 1))  # 1 layer, 1 track
        sb.extend(struct.pack(">2H", dur, len(kfs)))
        for kf in kfs:
            sb.extend(struct.pack(">9h", *kf))
        sb.extend(struct.pack(">4hBh", bbox[0], bbox[1], bbox[2], bbox[3], loop_flag, dur))
        sb.extend(struct.pack(">H", len(ev_i)))
        if ev_i:
            sb.extend(struct.pack(f">{len(ev_i)}h", *ev_i))
        sb.extend(struct.pack(">H", 0))  # ncl = 0
        return bytes(sb)

    # Định dạng keyframe 9 short (khớp 0183.ae / 0115.ae):
    # (src_idx=0, flag1=1, state_idx=0, dx, dy, rot=0, time_frame, z0=0, z1=0)
    if is_player:
        base_y = -10
        idle_kfs = [
            (0, 1, 0, 4, base_y, 0, 0, 0, 0),
            (0, 1, 0, 4, base_y - 2, 0, 3, 0, 0),
            (0, 1, 0, 4, base_y, 0, 6, 0, 0),
        ]
        prep_kfs = [
            (0, 1, 0, 4, base_y, 0, 0, 0, 0),
            (0, 1, 0, -8, base_y - 2, 0, 2, 0, 0),
            (0, 1, 0, -12, base_y - 2, 0, 5, 0, 0),
        ]
        fire_kfs = [
            (0, 1, 0, -12, base_y - 2, 0, 0, 0, 0),
            (0, 1, 0, -2, base_y, 0, 3, 0, 0),
            (0, 1, 0, 4, base_y, 0, 7, 0, 0),
        ]
        show_kfs = [(0, 0, 0, 0, 3, 0, 0, 0, 0)]
        map_kfs = [(0, 0, 0, 0, -18, 0, 0, 0, 0)]
        states = [
            pack_state(idle_kfs, 1, 8, ()),
            pack_state(prep_kfs, 0, 6, (3, 0, -28, -12)),
            pack_state(fire_kfs, 0, 8, (3, 1, -28, -12)),
            pack_state(prep_kfs, 0, 6, (3, 0, -28, -12)),
            pack_state(fire_kfs, 0, 8, (3, 1, -28, -12)),
            pack_state(show_kfs, 1, 1, ()),
            pack_state(map_kfs, 1, 1, ()),
        ]
    else:
        base_y = -8
        idle_kfs = [
            (0, 1, 0, -4, base_y, 0, 0, 0, 0),
            (0, 1, 0, -4, base_y - 2, 0, 3, 0, 0),
            (0, 1, 0, -4, base_y, 0, 6, 0, 0),
        ]
        prep_kfs = [
            (0, 1, 0, -4, base_y, 0, 0, 0, 0),
            (0, 1, 0, 8, base_y - 2, 0, 2, 0, 0),
        ]
        fire_kfs = [
            (0, 1, 0, 10, base_y - 2, 0, 0, 0, 0),
            (0, 1, 0, -4, base_y, 0, 4, 0, 0),
        ]
        map_kfs = [(0, 0, 0, 0, -24, 0, 0, 0, 0)]
        states = [
            pack_state(idle_kfs, 1, 8, ()),
            pack_state(prep_kfs, 0, 4, (3, 0, 42, -12)),
            pack_state(fire_kfs, 0, 6, (3, 1, 42, -12)),
            pack_state(prep_kfs, 0, 4, (3, 0, 42, -12)),
            pack_state(fire_kfs, 0, 6, (3, 1, 42, -12)),
            pack_state(map_kfs, 1, 1, ()),
        ]

    out.extend(struct.pack(">H", len(states)))
    for st in states:
        out.extend(st)
    return bytes(out)


def expand_item_icons_0370_ie(orig_0370_raw: bytes, nano_grid_path) -> bytes:
    """
    Mở rộng bảng icon vật phẩm 0370.ie gốc (112x80 = 7 cột x 5 hàng = 35 icon 16x16, state 0..34)
    lên 112x112 (7 cột x 7 hàng = 49 icon 16x16, thêm 12+ icon vật phẩm/lõi/bản vẽ mới ở state 35..46)!
    Giữ nguyên 100% 35 icon gốc ở y=0..79!
    """
    nf, na, np = struct.unpack_from(">3H", orig_0370_raw, 13)
    a = 19 + 8 * nf
    b = a + 12 * na
    end = b + 8 * np
    frames = bytearray(orig_0370_raw[19:a])
    states = bytearray(orig_0370_raw[a:b])
    parts = bytearray(orig_0370_raw[b:end])

    plen = struct.unpack_from(">i", orig_0370_raw, end)[0]
    enc = orig_0370_raw[end + 4 : end + 4 + plen]
    k0 = str(plen).encode("ascii")
    png0 = bytes(enc[i] ^ k0[i % len(k0)] for i in range(plen))
    base_img = Image.open(io.BytesIO(png0)).convert("RGBA")
    assert base_img.size == (112, 80), base_img.size

    # Kiểm tra state offset mẫu của 0370.ie gốc để neo tọa độ (ox, oy) khớp 100% với shop.cs / menu.cs / rise.cs
    _, ox0, oy0, _, _, _ = struct.unpack_from(">6h", states, 0)

    new_sheet = Image.new("RGBA", (112, 112), (0, 0, 0, 0))
    new_sheet.paste(base_img, (0, 0))

    grid_img = Image.open(nano_grid_path).convert("RGBA")
    gw, gh = grid_img.size
    cell_w, cell_h = gw // 4, gh // 3

    for idx in range(12):
        gc, gr = idx % 4, idx // 4
        sub = grid_img.crop((gc * cell_w + 4, gr * cell_h + 4, (gc + 1) * cell_w - 4, (gr + 1) * cell_h - 4))
        # Tách nền đen (#000000)
        spx = sub.load()
        sw, sh = sub.size
        for yy in range(sh):
            for xx in range(sw):
                r, g, bl, al = spx[xx, yy]
                if al < 40 or (r < 32 and g < 32 and bl < 32):
                    spx[xx, yy] = (0, 0, 0, 0)
        bb = sub.getbbox()
        if bb:
            sub = sub.crop(bb)
        ic14 = sub.resize((14, 14), Image.Resampling.NEAREST)
        ic16 = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        ic16.paste(ic14, (1, 1))
        ipx = ic16.load()
        for yy in range(16):
            for xx in range(16):
                r, g, bl, al = ipx[xx, yy]
                ipx[xx, yy] = (r, g, bl, 255) if al >= 90 else (0, 0, 0, 0)
        # Viền đen 1px cho icon 16x16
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
            ipx[xx, yy] = (12, 16, 24, 255)

        dst_col = idx % 7
        dst_row = 5 + (idx // 7)
        dx, dy = dst_col * 16, dst_row * 16
        new_sheet.paste(ic16, (dx, dy))

        f_idx = len(frames) // 8
        p_off = len(parts) // 2
        frames.extend(struct.pack(">4h", dx, dy, 16, 16))
        states.extend(struct.pack(">6h", p_off, ox0, oy0, 16, 16, 1))
        parts.extend(struct.pack(">4h", f_idx, ox0, oy0, 0))

    alpha = new_sheet.getchannel("A")
    rgb = new_sheet.convert("RGB").quantize(colors=48, method=Image.Quantize.MEDIANCUT).convert("RGB")
    final_sheet = Image.merge("RGBA", (*rgb.split(), alpha))
    buf = io.BytesIO()
    final_sheet.save(buf, format="PNG", optimize=True)
    png_out = buf.getvalue()

    nf_new = len(frames) // 8
    na_new = len(states) // 12
    np_new = len(parts) // 8
    hdr = struct.pack(">iiiB3H", 100, 112, 112, 0, nf_new, na_new, np_new)
    plen_out = len(png_out)
    k_out = str(plen_out).encode("ascii")
    enc_out = bytes(png_out[i] ^ k_out[i % len(k_out)] for i in range(plen_out))
    return hdr + bytes(frames) + bytes(states) + bytes(parts) + struct.pack(">i", plen_out) + enc_out
