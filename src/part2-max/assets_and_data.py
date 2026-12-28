# -*- coding: utf-8 -*-
"""
Xây dựng toàn bộ Pixel Art Assets mới (100% chuẩn tỷ lệ 1:1 Pixel Art gốc của ZERO + MAX)
và mở rộng hệ thống 10 bảng dữ liệu .te cho bản MAX Mở Rộng Full (Chiến Dịch Tinh Hệ Linton):
- Bổ sung chân dung gốc của Đô đốc Enoch (/0474.ie + 0302.ae) & Tư lệnh Kháng chiến (/0475.ie + 0303.ae) từ ZERO
- Tạo bộ Giáp & Rig Pixel Art Lam Hạch cho Chiến Giáp thứ 4 (Cha Jack - Hồng Ưng Lam Hạch: /0460.ie, /0461.ie, /0469.ie, 0270.ae)
- Tạo bộ Rig & Token SD cho Cơ Thần Odin Dạng 1 (/0462.ie, /0463.ie, 0271.ae) & Dạng 2 Bạo Phát (/0464.ie, /0465.ie, 0272.ae)
- Tạo Soái hạm Enoch (/0466.ie, 0273.ae), Hộ Vệ Ars Tila / Trụ Khiên (/0467.ie, /0468.ie, 0274.ae)
- Tạo 4 tấm Tileset 16x16 mới: Ngục Băng Niflheim (/0470.ie, /0471.ie) & Thánh Điện Odin Ars Tila (/0472.ie, /0473.ie)
- Mở khóa Ô Tinh Thần Cấp 20 (0006.te ID 9..12), Nhánh Cường Hóa Mech thứ 4 (0010.te ID 4), Vũ khí/Cổ vật/Boss/18 Trận đánh Linton.
"""
from pathlib import Path
import struct
import zipfile
import zlib

import sys
COMMON_DIR = Path(__file__).resolve().parents[1] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))
from mf_codecs import (
    ROOT,
    unpack_bin,
    load_font_charset,
    parse_te,
    pack_te,
    _png_chunks,
    _pack_png_chunks,
    recolor_ie_png,
    palette_blue_core,
    palette_niflheim_ice,
    palette_odin_sanctuary,
    palette_odin_phase2,
)


def clone_ae_swap_refs(ae_raw: bytes, replacements: dict) -> bytes:
    """Đổi đường dẫn .ie/.ae tham chiếu cùng độ dài (8 ký tự '/0xxx.ie') bên trong file .ae, bảo toàn 100% keyframe."""
    out = ae_raw
    for old_s, new_s in replacements.items():
        ob = old_s.encode("utf-8")
        nb = new_s.encode("utf-8")
        assert len(ob) == len(nb), (old_s, new_s)
        assert ob in out, f"Không tìm thấy {old_s} trong .ae"
        out = out.replace(ob, nb)
    return out


def permute_ae_states(ae_raw: bytes, state_indices: list) -> bytes:
    """Tái cấu trúc danh sách state của file .ae theo mảng chỉ mục state_indices (ví dụ [0,3,4,3,4,0,0] cho rig 0115.ae -> 0270.ae)."""
    p = 4
    for _ in range(2):
        cnt = struct.unpack_from(">H", ae_raw, p)[0]
        p += 2
        for _ in range(cnt):
            ln = struct.unpack_from(">H", ae_raw, p)[0]
            p += 2 + ln
    nst_pos = p
    nst = struct.unpack_from(">H", ae_raw, p)[0]
    p += 2
    state_blobs = []
    for _ in range(nst):
        s_start = p
        nl = struct.unpack_from(">H", ae_raw, p)[0]
        p += 2
        for _ in range(nl):
            ntr = struct.unpack_from(">H", ae_raw, p)[0]
            p += 2
            for _ in range(ntr):
                p += 2  # frame_len
                nkf = struct.unpack_from(">H", ae_raw, p)[0]
                p += 2 + 18 * nkf
        # Footer mỗi state M: bbox[4h] (8B) + loop[B] (1B) + dur[h] (2B) + i[H + n*2B] + cl[H + n*2B]
        p += 11
        ni = struct.unpack_from(">H", ae_raw, p)[0]
        p += 2 + 2 * ni
        ncl = struct.unpack_from(">H", ae_raw, p)[0]
        p += 2 + 2 * ncl
        state_blobs.append(ae_raw[s_start:p])
    assert p == len(ae_raw), (p, len(ae_raw))

    out = bytearray(ae_raw[:nst_pos])
    out.extend(struct.pack(">H", len(state_indices)))
    for idx in state_indices:
        out.extend(state_blobs[idx])
    return bytes(out)


def build_5frame_0300_ie(ie_0300_raw: bytes) -> bytes:
    """
    Mở rộng 0300.ie (37x56, 4 frame: NoBril / Venus / NoDargon / Hercules) thành 37x70 (5 frame),
    vẽ thêm frame 4 'HồngƯng' đúng 3 màu bảng màu Pixel Art gốc:
      0 = trong suốt, 1 = Cyan sáng (32,255,247), 2 = Viền xanh đậm 1px (21,57,82).
    """
    nf, na, np = struct.unpack_from(">3H", ie_0300_raw, 13)
    assert (nf, na, np) == (4, 4, 4)
    end = 19 + 8 * nf + 12 * na + 8 * np
    plen = struct.unpack_from(">i", ie_0300_raw, end)[0]
    k_in = str(plen).encode("ascii")
    png_raw = bytes(ie_0300_raw[end + 4 + i] ^ k_in[i % len(k_in)] for i in range(plen))

    chunks = _png_chunks(png_raw)
    ihdr = next(d for t, d in chunks if t == b"IHDR")
    w, h, bd, ct = struct.unpack_from(">IIBB", ihdr, 0)
    assert (w, h, bd, ct) == (37, 56, 2, 3)
    plte = next(d for t, d in chunks if t == b"PLTE")
    trns = next(d for t, d in chunks if t == b"tRNS")
    idat = b"".join(d for t, d in chunks if t == b"IDAT")

    # Giải nén 56 dòng 2-bit (mỗi dòng 1 byte filter + 10 byte = 40 mẫu 2-bit, lấy 37 pixel đầu)
    raw2 = zlib.decompress(idat)
    stride2 = (w * 2 + 7) // 8  # 10 bytes
    rows_8bit = []
    prev = bytearray(stride2)
    pos = 0
    for _ in range(h):
        flt = raw2[pos]
        row = bytearray(raw2[pos + 1 : pos + 1 + stride2])
        pos += 1 + stride2
        if flt == 1:
            for i in range(1, stride2):
                row[i] = (row[i] + row[i - 1]) & 0xFF
        elif flt == 2:
            for i in range(stride2):
                row[i] = (row[i] + prev[i]) & 0xFF
        prev = bytearray(row)
        px_row = []
        for x in range(w):
            b_val = row[x // 4]
            shift = 6 - 2 * (x % 4)
            px_row.append((b_val >> shift) & 3)
        rows_8bit.append(px_row)

    # Vẽ bitmap chữ Pixel Art 'HồngƯng' (cao 11px bên trong khung 37x14, chữ Cyan=1, viền tự động 8 hướng=2)
    glyph_rows = [
        "..#.......#..............",  # dấu huyền + mũ ồ, râu Ư
        "....###................#.",
        "#..#...#...........#..#..",
        "#..#..#.#.###..###.#..#..",
        "####.#..#.#..#.#.#.#..#..",
        "#..#.#..#.#..#.#.#.#..#..",
        "#..#..##..#..#.###..##...",
        ".................#.......",
        "...............##........",
    ]
    # Bổ sung chữ 'ng' phía sau 'HồngƯ' -> tổng ngang 35px căn giữa trong 37px!
    full_bitmap = [
        "......#..........................",
        ".......##.............#..........",
        "#..#..###............#.#.........",
        "#..#.....###..###..#..#..###..###",
        "####.###.#..#.#..#.#..#..#..#.#.#",
        "#..#.#.#.#..#.#..#.#..#..#..#.#.#",
        "#..#.#.#.#..#.###..#..#..#..#.###",
        "#..#.###......#.....##........#..",
        "............##..............##...",
    ]
    extra = [[0] * w for _ in range(14)]
    ox, oy = 1, 2
    for gy, line in enumerate(full_bitmap):
        for gx, ch in enumerate(line):
            if ch == "#" and 0 <= ox + gx < w and 0 <= oy + gy < 14:
                extra[oy + gy][ox + gx] = 1
    # Tạo viền xanh sẫm 1px (color=2) bao quanh toàn bộ nét chữ Cyan (color=1) giống hệt 4 chữ gốc!
    for y in range(14):
        for x in range(w):
            if extra[y][x] == 1:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < 14 and 0 <= nx < w and extra[ny][nx] == 0:
                            extra[ny][nx] = 2
    rows_8bit.extend(extra)
    assert len(rows_8bit) == 70

    # Đóng gói lại PNG 8-bit indexed (37x70) giữ nguyên PLTE & tRNS
    scan8 = bytearray()
    for r8 in rows_8bit:
        scan8.append(0)
        scan8.extend(r8)
    new_ihdr = struct.pack(">IIBBBBB", 37, 70, 8, 3, 0, 0, 0)
    new_png = _pack_png_chunks([
        (b"IHDR", new_ihdr),
        (b"PLTE", plte),
        (b"tRNS", trns),
        (b"IDAT", zlib.compress(bytes(scan8), 9)),
        (b"IEND", b""),
    ])
    k_out = str(len(new_png)).encode("ascii")
    enc_png = bytes(new_png[i] ^ k_out[i % len(k_out)] for i in range(len(new_png)))

    hdr = bytearray(ie_0300_raw[:13])
    struct.pack_into(">2i", hdr, 4, 37, 70)
    hdr.extend(struct.pack(">3H", 5, 5, 5))
    for i in range(5):
        hdr.extend(struct.pack(">4h", 0, i * 14, 37, 14))
    for i in range(5):
        hdr.extend(struct.pack(">6h", i * 4, 0, 0, 37, 14, 1))
    for i in range(5):
        hdr.extend(struct.pack(">4h", i, 0, 0, 0))
    hdr.extend(struct.pack(">i", len(enc_png)))
    hdr.extend(enc_png)
    return bytes(hdr)


def build_new_pixel_art_assets(max_zf: zipfile.ZipFile, zero_zf: zipfile.ZipFile, ae_entries: dict):
    """
    Trả về:
      - new_jar_ies: dict[filename_in_jar -> bytes] (các file .ie thêm mới vào root của JAR)
      - new_bin_aes: dict[filename_in_aebin -> bytes] (các file .ae thêm mới vào ae.bin)
    """
    new_jar_ies = {}
    new_bin_aes = {}

    # 1. Mang trực tiếp Pixel Art gốc của Đô đốc Enoch & Cố vấn Kháng chiến từ bản ZERO sang!
    new_jar_ies["0474.ie"] = zero_zf.read("0474.ie")  # Đô đốc Enoch (chân dung bán thân gốc NPC.studio)
    new_bin_aes["0302.ae"] = zero_zf.read("0302.ae")
    new_jar_ies["0475.ie"] = zero_zf.read("0475.ie")  # Tư lệnh Kháng chiến Linton (chân dung gốc NPC.studio)
    new_bin_aes["0303.ae"] = zero_zf.read("0303.ae")

    # 2. Chiến Giáp thứ 4 của Cha Jack: Hồng Ưng Lam Hạch
    #    - Rig chính 7-state 0270.ae từ 0115.ae (rig Hồng Ưng chiến đấu gốc + state 5 & 6 đứng yên mới tinh không khói!)
    #    - Vá đồng bộ 0011.ae (bổ sung st[3]=st[1] cho kỹ năng địa đồ L của NoBril) & 0115.ae (bổ sung st[1..2]=st[3..4]) để 0 bao giờ treo fight.cs!
    new_bin_aes["0011.ae"] = permute_ae_states(
        ae_entries["0011.ae"],
        [0, 1, 2, 1, 4] + list(range(5, 17)),
    )
    new_bin_aes["0115.ae"] = permute_ae_states(
        ae_entries["0115.ae"],
        [0, 3, 4, 3, 4],
    )
    #    - Bổ sung chữ Pixel Art 'HồngƯng' (frame 4) vào 0300.ie cho Menu chính / Thuộc tính / Trang bị!
    new_jar_ies["0300.ie"] = build_5frame_0300_ie(max_zf.read("0300.ie"))
    new_jar_ies["0460.ie"] = recolor_ie_png(max_zf.read("0286.ie"), palette_blue_core)
    new_bin_aes["0270.ae"] = permute_ae_states(
        clone_ae_swap_refs(ae_entries["0115.ae"], {"/0286.ie": "/0460.ie"}),
        [0, 3, 4, 3, 4, 0, 0],
    )
    new_bin_aes["0275.ae"] = clone_ae_swap_refs(ae_entries["0116.ae"], {"/0286.ie": "/0460.ie"})
    new_bin_aes["0276.ae"] = clone_ae_swap_refs(ae_entries["0118.ae"], {"/0286.ie": "/0460.ie"})
    new_jar_ies["0461.ie"] = recolor_ie_png(max_zf.read("0047.ie"), palette_blue_core)
    new_jar_ies["0469.ie"] = recolor_ie_png(max_zf.read("0295.ie"), palette_blue_core)
    # Rig quay sang phải Lam Hạch riêng cho Boss Mô Phỏng 'Bóng Ảnh Hồng Ưng' (phe địch bên trái màn hình Đấu Trường 117):
    new_jar_ies["0476.ie"] = recolor_ie_png(max_zf.read("0274.ie"), palette_blue_core)
    new_bin_aes["0277.ae"] = clone_ae_swap_refs(ae_entries["0200.ae"], {"/0274.ie": "/0476.ie"})

    # 3. Trùm cuối Cơ Thần Odin Dạng 1 (Hoàng Kim Cổ Đại Ars Tila: Rig /0462.ie + 0271.ae, Token SD /0463.ie)
    new_jar_ies["0462.ie"] = recolor_ie_png(max_zf.read("0285.ie"), palette_odin_sanctuary)
    new_bin_aes["0271.ae"] = clone_ae_swap_refs(ae_entries["0229.ae"], {"/0285.ie": "/0462.ie"})
    new_jar_ies["0463.ie"] = recolor_ie_png(max_zf.read("0428.ie"), palette_odin_sanctuary)

    # 4. Trùm cuối Thần Hủy Diệt Odin Bạo Phát Dạng 2 (Huyết Kim - Tử Điện Lam Hạch: Rig /0464.ie + 0272.ae, Token SD /0465.ie)
    new_jar_ies["0464.ie"] = recolor_ie_png(max_zf.read("0285.ie"), palette_odin_phase2)
    new_bin_aes["0272.ae"] = clone_ae_swap_refs(ae_entries["0229.ae"], {"/0285.ie": "/0464.ie"})
    new_jar_ies["0465.ie"] = recolor_ie_png(max_zf.read("0428.ie"), palette_odin_phase2)

    # 5. Soái Hạm Chiến Giáp Đô Đốc Enoch (Rig /0466.ie + 0273.ae)
    new_jar_ies["0466.ie"] = recolor_ie_png(max_zf.read("0275.ie"), palette_blue_core)
    new_bin_aes["0273.ae"] = clone_ae_swap_refs(ae_entries["0209.ae"], {"/0275.ie": "/0466.ie"})

    # 6. Hộ Vệ Cổ Đại Ars Tila & Trụ Khiên Hấp Dẫn Lam Hạch (Rig /0467.ie + 0274.ae, Token SD /0468.ie)
    new_jar_ies["0467.ie"] = recolor_ie_png(max_zf.read("0280.ie"), palette_odin_sanctuary)
    new_bin_aes["0274.ae"] = clone_ae_swap_refs(ae_entries["0225.ae"], {"/0280.ie": "/0467.ie"})
    new_jar_ies["0468.ie"] = recolor_ie_png(max_zf.read("0054.ie"), palette_odin_sanctuary)

    # 7. Hai bộ gạch bản đồ 16x16 Pixel Art mới: Ngục Băng Niflheim (/0470.ie, /0471.ie) & Thánh Điện Odin (/0472.ie, /0473.ie)
    new_jar_ies["0470.ie"] = recolor_ie_png(max_zf.read("0025.ie"), palette_niflheim_ice)
    new_jar_ies["0471.ie"] = recolor_ie_png(max_zf.read("0042.ie"), palette_niflheim_ice)
    new_jar_ies["0472.ie"] = recolor_ie_png(max_zf.read("0042.ie"), palette_odin_sanctuary)
    new_jar_ies["0473.ie"] = recolor_ie_png(max_zf.read("0026.ie"), palette_odin_sanctuary)

    return new_jar_ies, new_bin_aes


def make_grid_91(placements: dict) -> list:
    """
    Tạo sơ đồ bàn cờ chiến thuật 91 ô (13 cột x 7 hàng, đánh chỉ mục 0..90).
    Phe địch nằm nửa trên (hàng y=0..3, cột x=0..12 -> idx = y * 13 + x hoặc x + y*13).
    Kiểm tra thực tế 0001.te: idx = y * 13 + x (0..90).
    """
    grid = [0] * 91
    for pos_idx, enemy_id in placements.items():
        assert 0 <= pos_idx < 91, pos_idx
        grid[pos_idx] = enemy_id
    return grid


def expand_all_te_tables(te_entries: dict, allowed_chars: set) -> dict:
    """Mở rộng 10 bảng .te cho Chiến Dịch Tinh Hệ Linton, bảo toàn 100% ID cũ của Chương 1..6."""
    out_te = dict(te_entries)

    # ------------------------------------------------------------------
    # 1. BẢNG 0006.te: KHAI MỞ Ô TINH THẦN CẤP 20 (ID 9..12)
    # ------------------------------------------------------------------
    v6, s6, r6 = parse_te(out_te["0006.te"])
    r6_dict = dict(r6)
    # Thay thế dòng id=9 bị hãng gốc bỏ dở ('???') thành Tinh Thần Thức Tỉnh Toàn Đội: Lam Hạch!
    # effect_id = 99: xử lý trong battle.cs::playerControl_0 -> Hồi 50% HP + Buff 160% Công toàn đội (3 lượt)!
    r6_dict[9] = [
        [["Lam Hạch", "$A01Cộng hưởng toàn đội: Hồi 50% HP và tăng 60% Công (3 lượt)"]],
        [[3, 99, 1, 160, 171]],
    ]
    # Tinh thần thức tỉnh Cấp 20 riêng của Felix (NoBril)
    r6_dict[10] = [
        [["Thần Vũ", "$A01Quá tải Thần Vũ: Tăng 120% Công kích trong 2 lượt"]],
        [[2, 4, 1, 220, 171]],
    ]
    # Tinh thần thức tỉnh Cấp 20 riêng của Karina (Venus) -> effect_id = 98: Hồi 65% HP cho toàn bộ phe ta!
    r6_dict[11] = [
        [["Nữ Thần", "$A01Hào quang Nữ Thần: Hồi phục 65% HP cho toàn bộ đồng đội"]],
        [[0, 98, 1, 65, 172]],
    ]
    # Tinh thần thức tỉnh Cấp 20 riêng của Shinbe (NoDargon)
    r6_dict[12] = [
        [["Hàng Long", "$A01Cuồng nộ Hàng Long: Sát thương đòn kế tăng 250%"]],
        [[1, 4, 1, 250, 171]],
    ]
    # Trạng thái phụ trợ nội bộ cho Tinh thần toàn đội Lam Hạch (effect_id=4: +60% Công trong 3 lượt)
    r6_dict[13] = [
        [["Cộng Hưởng Lam", "$A01Cộng hưởng Lam Hạch: Tăng 60% Công kích trong 3 lượt"]],
        [[3, 4, 1, 160, 171]],
    ]
    out_te["0006.te"] = pack_te(v6, s6, sorted(r6_dict.items()), allowed_chars)

    # ------------------------------------------------------------------
    # 2. BẢNG 0004.te: VŨ KHÍ LAM HẠCH & THÁNH KHÍ ARS TILA (ID 47..52)
    # ------------------------------------------------------------------
    v4, s4, r4 = parse_te(out_te["0004.te"])
    new_weapons = [
        (47, [
            [["Kiếm Thần Vũ Lam Hạch", "$A01Công +32767   Trúng 100%  -  Vũ khí địa đồ L và Tất Sát Kỹ Lam Hạch"]],
            [[5, 2, 35000, 0, 6]],
            [["Trảm Quang Lam Hạch", 105, 0, 0, 32767, 100, 0, 0]],
            [["Pháo Quang Tuyến L", 105, 0, 0, 32767, 100, 0, 3]],
            [["Thần Vũ Phá Thiên", 193, 1, 0, 32767, 100, 0, 0]],
        ]),
        (48, [
            [["Pháo Nữ Thần Lam Hạch", "$A01Công +32767   Trúng 100%  -  Vũ khí địa đồ T và Tất Sát Kỹ Lam Hạch"]],
            [[17, 2, 35000, 1, 6]],
            [["Tiễn Ánh Sáng Lam", 149, 0, 0, 32767, 100, 0, 0]],
            [["Mưa Sao Băng T", 149, 0, 0, 32767, 100, 1, 3]],
            [["Tinh Hà Phán Quyết", 178, 1, 0, 32767, 100, 0, 0]],
        ]),
        (49, [
            [["Pháo Hàng Long Lôi Hạch", "$A01Công +32767   Trúng 100%  -  Vũ khí địa đồ M và Tất Sát Kỹ Lam Hạch"]],
            [[11, 2, 35000, 2, 6]],
            [["Pháo Lôi Hạch", 165, 0, 0, 32767, 100, 0, 0]],
            [["Sóng Lôi Từ M", 165, 0, 0, 32767, 100, 2, 3]],
            [["Hàng Long Hủy Diệt", 246, 1, 0, 32767, 100, 0, 0]],
        ]),
        (50, [
            [["Pháo Hồng Ưng Lam Hạch", "$A01Công +32767   Trúng 100%  -  Vũ khí chuyên dụng của Chỉ huy Jack"]],
            [[5, 2, 38000, 3, 6]],
            [["Xạ Kích Xoắn Ốc Lam", 275, 1, 0, 32767, 100, 0, 0]],
            [["Cánh Chim Lửa T", 160, 0, 0, 32767, 100, 1, 3]],
            [["Phượng Hoàng Bão Táp", 276, 1, 0, 32767, 100, 0, 0]],
        ]),
        (51, [
            [["Thánh Kiếm Ars Tila", "$A01Công +32767   Trúng 100%  -  Cổ vật rèn từ Lõi Hộ Vệ Ars Tila"]],
            [[5, 2, 50000, 0, 6]],
            [["Thánh Quang Trảm", 164, 0, 0, 32767, 100, 0, 0]],
            [["Kiếm Trận Cổ Đại L", 105, 0, 0, 32767, 100, 0, 3]],
            [["Thiên Kiếm Phán Quyết", 193, 1, 0, 32767, 100, 0, 0]],
        ]),
        (52, [
            [["Thần Pháo Odin Lõi Lam", "$A01Công +32767   Trúng 100%  -  Thần khí tối thượng chế tác tại Linton"]],
            [[11, 2, 55000, 2, 6]],
            [["Pháo Trọng Lực Odin", 165, 0, 0, 32767, 100, 0, 0]],
            [["Trường Hấp Dẫn M", 165, 0, 0, 32767, 100, 2, 3]],
            [["Kỷ Nguyên Chung Kết", 246, 1, 0, 32767, 100, 0, 0]],
        ]),
        # Bộ vũ khí Chuẩn Chiến Thuật RPG (ID 53..57):
        (53, [
            [["Kiếm Thần Vũ Chuẩn", "$A01Công +8500   Trúng 98%  -  Vũ khí địa đồ L và Tất Sát Kỹ"]],
            [[5, 2, 24000, 0, 5]],
            [["Trảm Quang", 105, 0, 0, 8500, 98, 0, 0]],
            [["Pháo Quang Tuyến L", 105, 0, 0, 7800, 96, 0, 3]],
            [["Thần Vũ Phá Thiên", 193, 1, 0, 14500, 100, 0, 0]],
        ]),
        (54, [
            [["Pháo Nữ Thần Chuẩn", "$A01Công +8200   Trúng 100%  -  Vũ khí địa đồ T và Tất Sát Kỹ"]],
            [[17, 2, 24000, 1, 5]],
            [["Tiễn Ánh Sáng", 149, 0, 0, 8200, 100, 0, 0]],
            [["Mưa Sao Băng T", 149, 0, 0, 7600, 98, 1, 3]],
            [["Tinh Hà Phán Quyết", 178, 1, 0, 14000, 100, 0, 0]],
        ]),
        (55, [
            [["Pháo Hàng Long Chuẩn", "$A01Công +9000   Trúng 95%  -  Vũ khí địa đồ M và Tất Sát Kỹ"]],
            [[11, 2, 24000, 2, 5]],
            [["Pháo Lôi Hạch", 165, 0, 0, 9000, 95, 0, 0]],
            [["Sóng Lôi Từ M", 165, 0, 0, 8200, 95, 2, 3]],
            [["Hàng Long Hủy Diệt", 246, 1, 0, 15200, 100, 0, 0]],
        ]),
        (56, [
            [["Pháo Hồng Ưng Chuẩn", "$A01Công +8800   Trúng 100%  -  Vũ khí chỉ huy của Jack"]],
            [[5, 2, 26000, 3, 5]],
            [["Xạ Kích Hồng Ưng", 275, 1, 0, 8800, 100, 0, 0]],
            [["Cánh Chim Lửa T", 160, 0, 0, 8000, 98, 1, 3]],
            [["Phượng Hoàng Bão Táp", 276, 1, 0, 14800, 100, 0, 0]],
        ]),
        (57, [
            [["Thánh Pháo Phượng Hoàng", "$A01Công +32767   Trúng 100%  -  Thần khí tối thượng của Hồng Ưng Lam Hạch"]],
            [[5, 2, 52000, 3, 6]],
            [["Thánh Quang Xoắn Ốc", 275, 1, 0, 32767, 100, 0, 0]],
            [["Bão Lửa Thiên Hà T", 160, 0, 0, 32767, 100, 1, 3]],
            [["Niết Bàn Vĩnh Cửu", 276, 1, 0, 32767, 100, 0, 0]],
        ]),
    ]
    r4.extend(new_weapons)
    out_te["0004.te"] = pack_te(v4, s4, r4, allowed_chars)

    # ------------------------------------------------------------------
    # 3. BẢNG 0007.te: CỔ VẬT ARS TILA RÈN BẰNG PHA LÊ (ID 50..52)
    # ------------------------------------------------------------------
    v7, s7, r7 = parse_te(out_te["0007.te"])
    r7.extend([
        (50, [
            [["Động Cơ Lam Hạch", "Cổ vật Lam Hạch: Sinh mệnh +12000   Lực máy +1800"]],
            [[25, 2, 100]],
            [[0, 12000, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1800, 0, 0, 0, 0, 0, 0]],
            [[3, 4, 3, 3, 3]],
        ]),
        (51, [
            [["Giáp Thần Ars Tila", "Hợp kim cổ đại Ars Tila: Phòng ngự +2500   Né tránh +25%"]],
            [[29, 2, 100]],
            [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2500, 0, 0, 0, 25, 0, 0, 0, 0]],
            [[4, 4, 4, 4, 4]],
        ]),
        (52, [
            [["Chip Khóa Ngược Lượng Tử", "Chip do Jack chế tạo: Trúng +45%   Né +35%   Phản kích +75%"]],
            [[26, 2, 100]],
            [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 45, 0, 0, 0, 0, 0, 35, 0, 0, 0, 75]],
            [[5, 5, 0, 5, 5]],
        ]),
    ])
    out_te["0007.te"] = pack_te(v7, s7, r7, allowed_chars)

    # ------------------------------------------------------------------
    # 4. BẢNG 0009.te: VẬT PHẨM CỐT TRUYỆN LINTON & 3 HỘP ĐEN CỦA REY (ID 26..30)
    # ------------------------------------------------------------------
    v9, s9, r9 = parse_te(out_te["0009.te"])
    r9.extend([
        (26, [[["Hộp Đen Ký Ức 1", "Dữ liệu chiến đấu của chú Rey thu hồi tại tiền đồn Kratos"]], [[26, 2]]]),
        (27, [[["Hộp Đen Ký Ức 2", "Nhật ký buồng lái Hồng Ưng thu hồi tại xưởng đúc Vulcan"]], [[26, 2]]]),
        (28, [[["Hộp Đen Ký Ức 3", "Hồ sơ tuyệt mật Kế hoạch U tìm thấy dưới ngục băng Niflheim"]], [[26, 2]]]),
        (29, [[["Lõi Động Cơ Phi Tường", "Lõi động cơ siêu tốc giúp Jack khôi phục Hồng Ưng Hiệu"]], [[19, 2]]]),
        (30, [[["Huân Chương Linton", "Huân chương tối cao kỷ niệm giải phóng Tinh Hệ Linton"]], [[27, 2]]]),
    ])
    out_te["0009.te"] = pack_te(v9, s9, r9, allowed_chars)

    # ------------------------------------------------------------------
    # 5. BẢNG 0010.te: BẢNG CƯỜNG HÓA 6 NHÁNH CHO CHIẾN GIÁP THỨ 4 (ID 4: HỒNG ƯNG)
    # ------------------------------------------------------------------
    v10, s10, r10 = parse_te(out_te["0010.te"])
    r10.append((
        4,
        [
            ["Hồng Ưng"],
            [[350, 1000, 1, 1], [350, 1000, 1, 1], [400, 1000, 1, 1], [400, 1000, 1, 1], [450, 1000, 1, 1], [450, 1000, 2, 1], [500, 1000, 2, 1], [550, 1000, 2, 1]],
            [[30, 1000, 1, 1], [30, 1000, 1, 1], [35, 1000, 1, 1], [35, 1000, 1, 1], [40, 1000, 1, 1], [40, 1000, 2, 1], [45, 1000, 2, 1], [50, 1000, 2, 1]],
            [[45, 1000, 1, 1], [45, 1000, 1, 1], [50, 1000, 1, 1], [50, 1000, 1, 1], [55, 1000, 1, 1], [55, 1000, 2, 1], [60, 1000, 2, 1], [65, 1000, 2, 1]],
            [[30, 1000, 1, 1], [30, 1000, 1, 1], [35, 1000, 1, 1], [35, 1000, 1, 1], [40, 1000, 1, 1], [40, 1000, 2, 1], [45, 1000, 2, 1], [50, 1000, 2, 1]],
            [[1, 0, 0, 0], [1, 0, 0, 0], [2, 0, 0, 0], [2, 0, 0, 0], [2, 0, 0, 0], [3, 0, 0, 0], [3, 0, 0, 0], [3, 0, 0, 0]],
            [[1, 0, 0, 0], [1, 0, 0, 0], [2, 0, 0, 0], [2, 0, 0, 0], [2, 0, 0, 0], [3, 0, 0, 0], [3, 0, 0, 0], [3, 0, 0, 0]],
        ],
    ))
    out_te["0010.te"] = pack_te(v10, s10, r10, allowed_chars)

    # ------------------------------------------------------------------
    # 6. BẢNG 0003.te: 4 CHIẾN GIÁP LAM HẠCH (CHẾ ĐỘ SIÊU CẤP ID 10..13 & CHUẨN RPG ID 14..17)
    # ------------------------------------------------------------------
    v3, s3, r3 = parse_te(out_te["0003.te"])
    r3.extend([
        # Chế độ Siêu Cấp / Tiếp nối trực tiếp Save Mod cuối Chương 6 (ID 10..13):
        (10, [["Hồng Ưng"], [[461, 270, 28000, 28000, 12000, 12000, 12000, 100, 11000, 10000, 100, 0, 100, 70]], [[469, 22, 0, 0, 3]], [[1, 2, 7, 8, 9]], [[50, 0, 52, 0, 0]], [0], [[3, 3, 3, 3, 2, 2]]]),
        (11, [["NoBril"], [[2, 11, 18000, 18000, 12000, 12000, 12500, 100, 11500, 8200, 100, 0, 100, 70]], [[292, 20, 0, 0, 0]], [[1, 2, 3, 5, 10]], [[47, 0, 50, 0, 0]], [0], [[3, 3, 3, 3, 2, 2]]]),
        (12, [["Venus"], [[55, 192, 26000, 26000, 12000, 12000, 11500, 100, 8000, 10000, 100, 0, 100, 70]], [[293, 20, 0, 0, 1]], [[1, 3, 6, 7, 11]], [[48, 0, 51, 0, 0]], [0], [[3, 3, 3, 3, 2, 1]]]),
        (13, [["NoDargon"], [[56, 191, 34000, 34000, 12000, 12000, 13000, 100, 10000, 10000, 100, 0, 100, 70]], [[294, 20, 0, 0, 2]], [[2, 3, 4, 8, 12]], [[49, 0, 51, 0, 0]], [0], [[4, 3, 4, 3, 2, 2]]]),
        # Chế độ Chuẩn Chiến Thuật RPG (ID 14..17): cân bằng chặt chẽ, đấu trí từng nước đi!
        (14, [["NoBril"], [[2, 11, 14500, 14500, 900, 900, 2200, 95, 1800, 35, 105, 0, 100, 70]], [[292, 20, 0, 0, 0]], [[1, 2, 3, 5, 10]], [[53, 0, 8, 0, 0]], [0], [[2, 2, 2, 2, 1, 1]]]),
        (15, [["Venus"], [[55, 192, 12800, 12800, 950, 950, 2000, 98, 1600, 45, 118, 0, 100, 70]], [[293, 20, 0, 0, 1]], [[1, 3, 6, 7, 11]], [[54, 0, 17, 0, 0]], [0], [[2, 2, 2, 2, 1, 1]]]),
        (16, [["NoDargon"], [[56, 191, 16800, 16800, 850, 850, 2500, 92, 2200, 28, 96, 0, 100, 70]], [[294, 20, 0, 0, 2]], [[2, 3, 4, 8, 12]], [[55, 0, 18, 0, 0]], [0], [[3, 2, 3, 2, 1, 1]]]),
        (17, [["Hồng Ưng"], [[461, 270, 15200, 15200, 950, 950, 2400, 98, 1950, 42, 115, 0, 100, 70]], [[469, 22, 0, 0, 3]], [[1, 2, 7, 8, 9]], [[56, 0, 52, 0, 0]], [0], [[3, 2, 3, 2, 2, 2]]]),
    ])
    out_te["0003.te"] = pack_te(v3, s3, r3, allowed_chars)

    # ------------------------------------------------------------------
    # 7. BẢNG 0005.te: CHIÊU THỨC QUÂN ĐOÀN LINTON & CƠ THẦN ODIN (ID 118..127)
    # ------------------------------------------------------------------
    v5, s5, r5 = parse_te(out_te["0005.te"])
    r5.extend([
        (118, [["Xung Kích Lam Hạch"], [["Xung Kích Lam Hạch", 109, 0, 0, 3800, 100, 0]]]),
        (119, [["Lưới Pháo Từ Trường"], [["Lưới Pháo Từ Trường", 249, 0, 0, 3400, 100, 1]]]),
        (120, [["Thiết Pháo Gerrard"], [["Thiết Pháo Gerrard", 140, 0, 0, 4500, 100, 0]]]),
        (121, [["Hắc Lôi Hủy Diệt"], [["Hắc Lôi Hủy Diệt", 110, 0, 0, 5200, 100, 1]]]),
        (122, [["Ám Ảnh Trảm Guillian"], [["Ám Ảnh Trảm Guillian", 110, 0, 0, 5800, 100, 0]]]),
        (123, [["Pháo Quang Năng Ars Tila"], [["Pháo Quang Năng Ars Tila", 109, 0, 0, 4600, 100, 0]]]),
        (124, [["Chủ Pháo Soái Hạm Enoch"], [["Chủ Pháo Soái Hạm Enoch", 249, 0, 0, 5600, 100, 1]]]),
        (125, [["Thần Phạt Odin"], [["Thần Phạt Odin", 110, 0, 0, 6200, 100, 0]]]),
        (126, [["Trường Hấp Dẫn Ma Trận"], [["Trường Hấp Dẫn Ma Trận", 249, 0, 0, 6500, 100, 1]]]),
        (127, [["Kỷ Nguyên Hủy Diệt"], [["Kỷ Nguyên Hủy Diệt", 110, 0, 0, 7800, 100, 1]]]),
    ])
    out_te["0005.te"] = pack_te(v5, s5, r5, allowed_chars)

    # ------------------------------------------------------------------
    # 8. BẢNG 0002.te: QUÂN ĐOÀN LINTON, TRỤ KHIÊN & 6 ĐẠI BOSS (ID 95..108)
    # ------------------------------------------------------------------
    v2, s2, r2 = parse_te(out_te["0002.te"])
    r2.extend([
        # Quái tinh nhuệ & Hộ vệ cổ đại
        (95, [["Ma Binh Lam Hạch"], [[54, 225, 85000, 85000, 0, 0, 0, 0, 800, 180, 0, 0, 0, 0]], [[1, 8000, 6000, 0]], [[8, 1, 60], [8, 4, 40]], [[1, 118], [1, 118], [1, 119]]]),
        (96, [["Thiết Giáp Từ Trường"], [[51, 198, 95000, 95000, 0, 0, 0, 0, 950, 160, 0, 0, 0, 0]], [[1, 9000, 7000, 0]], [[8, 2, 45], [8, 3, 40]], [[1, 119], [1, 118], [1, 119]]]),
        (97, [["Chiến Cơ Hắc Hạm"], [[52, 152, 92000, 92000, 0, 0, 0, 0, 850, 240, 0, 0, 0, 0]], [[1, 9500, 7500, 0]], [[8, 5, 50], [8, 6, 40]], [[1, 113], [1, 118], [1, 113]]]),
        (98, [["Hộ Vệ Băng Niflheim"], [[468, 274, 115000, 115000, 0, 0, 0, 0, 1100, 200, 0, 0, 0, 0]], [[1, 12000, 9000, 0]], [[8, 2, 65], [8, 7, 45]], [[1, 123], [1, 119], [1, 123]]]),
        (99, [["Thần Binh Ars Tila"], [[468, 274, 135000, 135000, 0, 0, 0, 0, 1300, 220, 0, 0, 0, 0]], [[1, 15000, 11000, 0]], [[8, 2, 80], [8, 7, 60]], [[1, 123], [2, 1], [1, 123], [1, 119]]]),
        (100, [["Trụ Khiên Lam Hạch"], [[468, 274, 140000, 140000, 0, 0, 0, 0, 1500, 50, 0, 0, 0, 0]], [[0, 18000, 15000, 0]], [[8, 4, 100], [8, 7, 100]], [[1, 119], [2, 3], [1, 119]]]),
        # 6 Đại Boss Cốt Truyện Linton + 2 Boss Đấu Trường Huyền Thoại True Ending:
        (101, [["Gerrard Lam Hạch"], [[3, 183, 220000, 220000, 0, 0, 0, 0, 1200, 260, 0, 0, 0, 0]], [[0, 30000, 25000, 0]], [[8, 2, 100], [8, 4, 100]], [[1, 120], [2, 1], [1, 119], [1, 120], [2, 3], [1, 120]]]),
        (102, [["Normand Chỉ Huy"], [[50, 199, 280000, 280000, 0, 0, 0, 0, 1500, 280, 0, 0, 0, 0]], [[0, 30000, 30000, 0]], [[8, 2, 100], [8, 7, 100]], [[1, 121], [2, 2], [1, 62], [1, 121], [2, 3], [1, 121]]]),
        (103, [["Guillian Ám Ảnh"], [[52, 200, 340000, 340000, 0, 0, 0, 0, 1700, 340, 0, 0, 0, 0]], [[0, 30000, 30000, 0]], [[8, 2, 100], [8, 8, 100]], [[2, 2], [1, 122], [2, 1], [1, 122], [2, 3], [1, 119], [1, 122]]]),
        (104, [["Soái Hạm Enoch"], [[428, 273, 400000, 400000, 0, 0, 0, 0, 2000, 300, 0, 0, 0, 0]], [[0, 30000, 30000, 0]], [[8, 2, 100], [8, 7, 100]], [[1, 124], [2, 1], [1, 123], [2, 3], [1, 124], [1, 124]]]),
        (105, [["Cơ Thần Odin"], [[463, 271, 440000, 440000, 0, 0, 0, 0, 2200, 310, 0, 0, 0, 0]], [[0, 30000, 30000, 0]], [[8, 2, 100], [8, 7, 100]], [[1, 125], [2, 1], [1, 126], [2, 3], [1, 125], [1, 126]]]),
        (106, [["Odin Bạo Phát"], [[465, 272, 560000, 560000, 0, 0, 0, 0, 2500, 360, 0, 0, 0, 0]], [[0, 30000, 30000, 0]], [[8, 2, 100], [8, 8, 100]], [[2, 2], [1, 126], [1, 127], [2, 3], [1, 125], [2, 2], [1, 127]]]),
        # Boss ẩn True Ending (khôi phục trận Demo huyền thoại dòng 1 của hãng gốc ở đẳng cấp Siêu Cấp 4v2!)
        (107, [["William III Bá Chủ"], [[50, 152, 380000, 380000, 0, 0, 0, 0, 1900, 320, 0, 0, 0, 0]], [[0, 30000, 30000, 0]], [[8, 2, 100]], [[2, 2], [1, 121], [1, 125], [2, 3], [1, 121]]]),
        (108, [["Bóng Ảnh Hồng Ưng"], [[461, 277, 420000, 420000, 0, 0, 0, 0, 2100, 380, 0, 0, 0, 0]], [[0, 30000, 30000, 0]], [[8, 7, 100]], [[2, 2], [1, 122], [1, 127], [2, 3], [1, 122]]]),
    ])
    out_te["0002.te"] = pack_te(v2, s2, r2, allowed_chars)

    # ------------------------------------------------------------------
    # 9. BẢNG 0001.te: 18 TRẬN ĐÁNH CHIẾN THUẬT MỚI CỦA LINTON (ID 100..117)
    # ------------------------------------------------------------------
    # Ghi chú bg_bgm trong MAX 0001.te: [se_battle_bg_id, ae_or_bgm_param] -> (26, 20), (24, 18), (28, 237) là 3 sân chuẩn 320x240
    v1, s1, r1 = parse_te(out_te["0001.te"])
    new_battles = [
        # Chương 7 - Kratos:
        (100, [["Đột phá Lưới Tuần Tra Kratos"], [[26, 20]], make_grid_91({4: 95, 6: 95, 8: 96}), [
            [0, "NoBril", "$C22Felix: $C20Lưới pháo từ trường phía trước chính là của Chiến Quốc Ma Thần! Mở đường máu tiến vào Kratos thôi!"],
        ]]),
        (101, [["Giải vây Quân Kháng Chiến Linton"], [[24, 18]], make_grid_91({3: 96, 6: 95, 9: 96, 19: 95}), []]),
        (102, [["Thu hồi Hộp Đen Ký Ức Số 1"], [[24, 18]], make_grid_91({5: 97, 7: 97, 19: 96}), []]),
        (103, [["Đại chiến Gerrard tại Pháo Đài Từ Trường"], [[26, 20]], make_grid_91({4: 96, 6: 101, 8: 96, 19: 95}), [
            [0, "Gerrard Lam Hạch", "$C22Gerrard: $C20Ha ha ha! Lũ nhóc các ngươi tự chui đầu vào rọ ở Linton sao? Nếm thử Thiết Giáp Lam Hạch mới của ta đây!"],
            [0, "NoBril", "$C22Felix: $C20Gerrard! Mau khai ra cha ta đang bị giam ở đâu!"],
        ]]),
        # Chương 8 - Vulcan:
        (104, [["Đột kích Xưởng Đúc Lò Lửa Vulcan"], [[28, 237]], make_grid_91({4: 95, 6: 97, 8: 95, 19: 96}), []]),
        (105, [["Phá dây chuyền Chip Khống Chế Não"], [[28, 237]], make_grid_91({3: 97, 5: 96, 7: 96, 9: 97}), []]),
        (106, [["Báo thù cho chú Rey - Quyết chiến Normand"], [[28, 237]], make_grid_91({4: 97, 6: 102, 8: 97, 18: 95, 20: 95}), [
            [0, "Normand Chỉ Huy", "$C22Normand: $C20Nhìn xem ta mang thứ gì tới đây? Chính là cái xác máy Hồng Ưng của ông chú ngu ngốc nhà ngươi đấy!"],
            [0, "Venus", "$C22Karina: $C20Normand!! Hôm nay ta nhất định bắt ngươi đền mạng cho chú Rey!"],
            [2, "NoDargon", "$C22Shinbe: $C20Ông bạn già trên trời cứ nhìn cho rõ đây! Bọn ta lấy lại Hồng Ưng Hiệu về ngay!"],
        ]]),
        # Chương 9 - Pháo đài quỹ đạo Aegis:
        (107, [["Mở cửa Trạm Quỹ Đạo Aegis"], [[26, 20]], make_grid_91({4: 97, 6: 98, 8: 97}), []]),
        (108, [["Tái đấu Chỉ Huy Ám Ảnh Guillian"], [[26, 20]], make_grid_91({4: 98, 6: 103, 8: 98, 19: 97}), [
            [0, "Guillian Ám Ảnh", "$C22Guillian: $C20Ở nhà máy điện Orcon ta đã tha mạng cho hai đứa ngươi một lần. Lần này sẽ không có phép màu đâu."],
            [0, "NoBril", "$C22Felix: $C20Chúng ta không còn là lũ nhóc ở Orcon ngày đó nữa! Tiến lên!"],
            [2, "Guillian Ám Ảnh", "$C22Guillian: $C20Không thể nào... Uy lực cộng hưởng Lam Hạch của bọn chúng sao lại mạnh tới mức này?!"],
        ]]),
        # Chương 10 - Ngục Băng Niflheim (Giải cứu Cha Jack -> Trận 4 Chiến Giáp đầu tiên!):
        (109, [["Xuyên qua Bão Tuyết Niflheim"], [[24, 18]], make_grid_91({4: 98, 6: 98, 8: 98, 19: 96}), []]),
        (110, [["Đội vệ binh Kho Mật Kế Hoạch U"], [[24, 18]], make_grid_91({5: 99, 7: 99, 19: 98}), []]),
        (111, [["4 Chiến Giáp Xuất Kích - Phá Vây Ngục Băng"], [[24, 18]], make_grid_91({3: 98, 5: 99, 7: 99, 9: 98, 19: 99}), [
            [0, "Hồng Ưng", "$C22Jack: $C20Felix, Karina, Shinbe! Để cha cho lũ chó săn của Simon thấy uy lực thật sự của Hồng Ưng Lam Hạch!"],
            [0, "NoBril", "$C22Felix: $C20Vâng thưa cha! Bốn Chiến Giáp cùng xông lên!"],
        ]]),
        # Chương 11 - Plinton Prime (Lật mặt Đô đốc Enoch):
        (112, [["Tiền tuyến Hạm Đội Đen Liên Bang"], [[26, 20]], make_grid_91({3: 97, 5: 99, 7: 99, 9: 97}), []]),
        (113, [["Phán quyết kẻ giật dây - Đô Đốc Enoch"], [[26, 20]], make_grid_91({4: 99, 6: 104, 8: 99, 18: 97, 20: 97}), [
            [0, "Soái Hạm Enoch", "$C22Đô đốc Enoch: $C20Jack, Shinbe! Hai mươi năm trước từ chiến dịch Tháp Ma Trận các ngươi đã chỉ là quân cờ trong tay ta!"],
            [0, "Hồng Ưng", "$C22Jack: $C20Enoch! Mọi bằng chứng về Kế hoạch U của ông đã được phát sóng khắp Liên Bang rồi!"],
        ]]),
        # Chương 12 - Thánh Điện Ars Tila & Đại Chiến Cơ Thần Odin 2 Giai Đoạn:
        (114, [["Phá hủy Trận Địa Hộ Vệ Ars Tila"], [[28, 237]], make_grid_91({3: 99, 6: 100, 9: 99, 19: 99}), []]),
        (115, [["Đại Chiến Cơ Thần Odin - Giai Đoạn 1"], [[28, 237]], make_grid_91({3: 100, 6: 105, 9: 100, 18: 99, 20: 99}), [
            [0, "Cơ Thần Odin", "$C22Simon: $C20Quỳ xuống trước tuyệt tác vĩ đại nhất của nền văn minh Ars Tila đi! Hai Trụ Khiên Lam Hạch sẽ nghiền nát các ngươi!"],
            [0, "Hồng Ưng", "$C22Jack: $C20Mọi người chú ý! Hãy tập trung hỏa lực phá hủy 2 Trụ Khiên Lam Hạch hai bên cánh trước!"],
        ]]),
        (116, [["Quyết Chiến Cuối Cùng - Thần Hủy Diệt Odin Bạo Phát"], [[28, 237]], make_grid_91({4: 100, 6: 106, 8: 100, 19: 99}), [
            [0, "Odin Bạo Phát", "$C22Simon - Odin: $C20TA CHÍNH LÀ THẦN! Trường Hấp Dẫn Ma Trận đã mở, mọi vũ khí của các ngươi đều vô nghĩa!"],
            [0, "Hồng Ưng", "$C22Jack: $C20Felix, Karina, Shinbe! Kích hoạt đồng loạt Ô Tinh Thần Thức Tỉnh thứ 5 phá tan Trường Hấp Dẫn của hắn!"],
            [1, "NoBril", "$C22Felix: $C20Lõi Lam Hạch của cả 4 Chiến Giáp đã cộng hưởng cực đại - kết liễu hắn thôi!"],
        ]]),
        # Trận Ẩn Hậu Kỳ / True Ending (Khôi phục & Nâng tầm trận Demo dòng 1 của hãng gốc):
        (117, [["Đấu Trường Huyền Thoại - Ký Ức Hồng Ưng & Hải Tặc Vương"], [[26, 20]], make_grid_91({5: 107, 7: 108, 18: 99, 20: 99}), [
            [0, "Bóng Ảnh Hồng Ưng", "$C22Dữ liệu Mô phỏng Rey: $C20Ha ha, để chú xem bốn người các cháu đã vượt qua thế hệ của chú tới mức nào rồi!"],
            [0, "William III Bá Chủ", "$C22William III: $C20Lần này không chỉ có Thưởng Kim Đại Sư, cả bốn Chiến Giáp mạnh nhất thiên hà cùng lên đi!"],
        ]]),
        # Biến thể Trận Gerrard khi người chơi đã phá hủy Trạm Tụ Điện Từ Trường (mất 2 Thiết Giáp Từ Trường hộ vệ!):
        (118, [["Đại chiến Gerrard - Lồng Từ Trường Sụp Đổ"], [[26, 20]], make_grid_91({6: 101, 19: 95}), [
            [0, "Gerrard Lam Hạch", "$C22Gerrard: $C20Chết tiệt! Vụ nổ tụ điện làm hai Thiết Giáp Từ Trường hộ vệ của ta tê liệt hết rồi!"],
            [0, "NoBril", "$C22Felix: $C20Lá chắn pháo đài của ngươi sập rồi Gerrard! Mau khai ra cha ta đang ở đâu!"],
        ]]),
    ]
    r1.extend(new_battles)
    out_te["0001.te"] = pack_te(v1, s1, r1, allowed_chars)

    return out_te


if __name__ == "__main__":
    m = zipfile.ZipFile(ROOT / "dist/part2-max/MAX-E72.jar")
    z = zipfile.ZipFile(ROOT / "dist/part1-zero/ZERO-E72.jar")
    fchars = load_font_charset(m.read("font.bin"))
    ae_map = unpack_bin(m.read("ae.bin"))[1]
    te_map = unpack_bin(m.read("te.bin"))[1]
    ies, aes = build_new_pixel_art_assets(m, z, ae_map)
    new_tes = expand_all_te_tables(te_map, fchars)
    print(f"ASSETS_AND_DATA_OK: new_ie={len(ies)}, new_ae={len(aes)}, expanded_te_sizes={{k: len(v) for k, v in new_tes.items()}}")
