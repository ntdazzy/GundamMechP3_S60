# -*- coding: utf-8 -*-
"""Lõi chuyển hệ màn hình ngang 320x240 Nokia E72 dùng chung cho Phần 1 (ZERO) và Phần 2 (MAX)."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import zipfile

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from max_cs_codec import decode_script, encode_script, enc_ins, dec_ins, enc_jump
from maxbin import unpack_bin, pack_bin
from menu_assets import panels, weapon_text, patch_te_strings


def num(n):
    return enc_ins(2, n)


def code(r, name):
    return r['short_arrays'][r['functions'].index(name)]


def insert(h, pc, block):
    for i, x in enumerate(h):
        op = x & 31
        target = (x & 65535) >> 5
        if op in (15, 16, 17, 24, 25) and target > pc:
            assert target + len(block) < 2048
            h[i] = enc_jump(op, target + len(block))
    h[pc:pc] = block


def change(h, values):
    for pc, value in values.items():
        assert h[pc] & 31 == 2, (pc, dec_ins(h[pc]))
        h[pc] = num(value)


def move_title(data, zero):
    # Chỉnh tọa độ các lớp hoạt ảnh tiêu đề, giữ nguyên 100% điểm ảnh gốc.
    b = bytearray(data)
    p = 4

    def read():
        nonlocal p
        n = struct.unpack_from('>H', b, p)[0]
        p += 2
        return n

    for _ in range(2):
        for _ in range(read()):
            length = read()
            p += length
    read()
    assert read() == 1
    count = read()
    assert count == (19 if zero else 11)
    for track in range(count):
        read()  # frames
        n = read()
        if zero:
            dx, dy = (82, -5)
            if track in (2, 3):
                dx, dy = 40, 6
            elif track == 4:
                dx, dy = 0, 6
            elif track == 16:
                dx, dy = 0, 76
            elif track == 17:
                dx, dy = 40, 76
            elif track == 18:
                dx, dy = 57, 40
        else:
            dx, dy = (68, 60)
            if track == 1:
                dx, dy = 40, 20
            elif track == 2:
                dx, dy = 0, 20
            elif track == 10:
                # y=24..264 của 0351.png: bỏ viền đen y=0..9, giữ đủ 2 đầu robot và kéo sâu chân phi công.
                dx, dy = 0, 56
        for _ in range(n):
            _, _, state, x, y = struct.unpack_from('>5h', b, p)
            if state >= 0:
                struct.pack_into('>hh', b, p + 6, x + dx, y + dy)
            p += 18
    return bytes(b)


def tiles(raw, name):
    # Chỉ sửa bảng ghép mảnh .ie, giữ nguyên tuyệt đối blob PNG phía sau.
    nf, na, np = struct.unpack_from('>3H', raw, 13)
    end = 19 + 8 * nf + 12 * na + 8 * np
    frames = []
    states = []
    parts = []

    def state(x, y, w, h, pieces):
        states.append((4 * len(parts), x, y, w, h, len(pieces)))
        for piece in pieces:
            f, x1, y1, *rot = piece
            parts.append((f, x1, y1, rot[0] if rot else 0))

    if name == '0043.ie':
        frames = [(0, 0, 120, 38), (0, 0, 80, 38)]
        state(0, 0, 320, 38, [(0, 0, 0), (0, 120, 0), (1, 240, 0)])
    elif name == '0439.ie':
        frames = [(0, 0, 128, 128)]
        state(0, 0, 384, 256, [(0, 0, 0), (0, 128, 0), (0, 256, 0), (0, 0, 128), (0, 128, 128), (0, 256, 128)])
    elif name == '0133.ie':
        frames = [(0, 0, 50, 25), (10, 0, 40, 25), (50, 0, 55, 25), (155, 0, 43, 25), (106, 0, 49, 25)]
        state(0, 0, 320, 25, [(0, 0, 0), (1, 50, 0), (1, 90, 0), (2, 130, 0), (3, 185, 0), (3, 228, 0), (4, 271, 0)])
    elif name == '0291.ie':
        frames = [(0, 0, 33, 55), (34, 0, 86, 55), (120, 0, 34, 55), (0, 55, 117, 16), (120, 0, 12, 55)]
        state(-267, -55, 267, 55, [
            (0, -267, -55), (2, -234, -55), (2, -200, -55), (2, -166, -55),
            (2, -132, -55), (4, -98, -55), (1, -86, -55),
        ])
        state(0, 0, 117, 16, [(3, 0, 0)])
    elif name == '0296.ie':
        for y, w, h in [(0, 148, 5), (5, 131, 5), (10, 92, 9)]:
            i = len(frames)
            frames.extend([(0, y, 8, h), (8, y, 40, h), (8, y, w - 8, h)])
            state(0, 0, w + 80, h, [(i, 0, 0), (i + 1, 8, 0), (i + 1, 48, 0), (i + 2, 88, 0)])
    elif name == '0303.ie':
        frames = [(0, 0, 96, 21), (60, 0, 14, 21), (96, 0, 6, 21)]
        state(-49, -21, 116, 21, [(0, -49, -21), (1, 47, -21), (2, 61, -21)])
        frames.extend([
            (0, 0, 2, 17), (48, 0, 19, 17), (2, 0, 42, 17), (100, 0, 2, 17),
            (0, 7, 2, 14), (46, 7, 40, 14), (100, 7, 2, 14),
        ])
        state(0, 0, 84, 31, [
            (3, 0, 0), (4, 2, 0), (5, 21, 0), (4, 63, 0), (6, 82, 0),
            (7, 0, 17), (8, 2, 17), (8, 42, 17), (9, 82, 17),
        ])
    elif name == '0356.ie':
        frames = [(0, 0, 120, 22), (0, 0, 80, 22)]
        state(0, 0, 320, 22, [(0, 0, 0), (0, 120, 0), (1, 240, 0)])
    elif name == '0487.ie':
        frames = [(0, 0, 34, 128)]
        state(-152, -63, 340, 128, [(0, -152 + i * 34, -63) for i in range(10)])
    elif name == '0387.ie':
        frames = [(0, 0, 240, 180)]
        state(-480, -85, 960, 180, [(0, x, -85) for x in (-480, -240, 0, 240)])
    elif name == '0491.ie':
        # Nền trời sao độc quyền của 0310.ae (ZERO title): mở rộng sang phải từ frame 14, không phá intro frame 0..13.
        frames = [(0, 0, 240, 320)]
        state(-120, -160, 480, 320, [(0, -120, -160, 0), (0, 120, -160, 4)])
    elif name == '0038.ie':
        # Nới phần gờ tên chiêu phía trên thêm +68px (136 -> 204px) để tên dài 26+ ký tự nằm gọn trong viền vát.
        frames = [
            (1, 8, 136, 44), (137, 28, 86, 24), (141, 0, 28, 28), (170, 0, 11, 28),
            (185, 10, 5, 9), (191, 10, 5, 9), (224, 2, 12, 48), (283, 2, 13, 48),
            (236, 2, 46, 48), (1, 29, 136, 23), (6, 8, 123, 1),
            (40, 8, 68, 21), (125, 8, 12, 21),
        ]
        state(0, -44, 222, 44, [(0, 0, -44, 0), (1, 136, -24, 0), (11, 125, -44, 0), (12, 193, -44, 0)])
        state(-1, -46, 223, 48, [
            (-1, 0, 0, 0), (6, -1, -46, 0),
            (8, 10, -46, 0), (8, 56, -46, 0), (8, 102, -46, 0), (8, 148, -46, 0),
            (7, 194, -46, 0), (3, 206, -26, 0),
        ])
        state(293, -26, 5, 9, [(4, 293, -26, 0)])
        state(292, -26, 5, 9, [(4, 292, -26, 0)])
        state(291, -26, 5, 9, [(4, 291, -26, 0)])
        state(-102, 0, 222, 24, [(1, 34, 0, 0), (9, -102, 1, 0), (10, -89, 0, 0), (10, -102, 0, 0)])
    elif name == '0138.ie':
        # Nền sao cắt cảnh vũ trụ MAX: nối mượt dải tinh vân tím x=140..194 (không lặp thiên hà xoắn) phủ kín 0..320.
        frames = [(0, 0, 271, 116), (0, 0, 41, 116), (42, 0, 67, 116), (256, 0, 15, 116), (140, 0, 55, 116)]
        state(1, -1, 567, 116, [
            (1, 68, -1, 0), (0, 117, -1, 0), (1, 92, -1, 6), (2, 1, -1, 2),
            (3, 388, -1, 4), (4, 403, -1, 4), (4, 458, -1, 0), (4, 513, -1, 4),
        ])
    elif name == '0152.ie':
        frames = [(0, 0, 120, 28), (0, 0, 120, 13)]
        state(-180, 0, 480, 28, [(0, x, 0, 0) for x in (-180, -60, 60, 180)])
        state(-180, -13, 480, 13, [(1, x, -13, 0) for x in (-180, -60, 60, 180)])
    elif name == '0357.ie':
        frames = [(0, 0, 120, 26)]
        state(-180, 0, 480, 26, [(0, x, 0, 0) for x in (-180, -60, 60, 180)])
    else:
        assert name == '0483.ie'
        # Nền vũ trụ ZERO: state 0 cho cắt cảnh (0290/0308), state 1 phủ kín toàn màn bản đồ thiên hà (galaxy.cs).
        frames = [(0, 86, 274, 116), (0, 0, 39, 86), (39, 0, 235, 86), (0, 202, 274, 118)]
        state(-108, -87, 456, 116, [
            (0, -69, -87, 0), (1, -108, -57, 0), (1, -108, -87, 6),
            (1, 205, -87, 6), (1, 205, -57, 0), (1, 231, -87, 6), (1, 231, -57, 0),
            (1, 270, -87, 6), (1, 270, -57, 0), (1, 309, -87, 6), (1, 309, -57, 0),
        ])
        state(-176, -160, 352, 327, [
            (2, -98, 81, 6), (1, -137, 81, 6), (0, -137, -74, 0), (1, -137, -160, 0),
            (2, -98, -160, 0), (3, -137, 42, 0),
            (1, -176, -160, 4), (1, -176, -74, 2), (1, -176, 12, 4), (1, -176, 81, 2),
            (1, 137, -160, 0), (1, 137, -74, 6), (1, 137, 12, 0), (1, 137, 81, 6),
        ])

    assert len(states) == na + int(name == '0303.ie')
    width, height = struct.unpack_from('>2i', raw, 4)
    assert all(x + w <= width and y + h <= height for x, y, w, h in frames)
    b = raw[:13] + struct.pack('>3H', len(frames), len(states), len(parts))
    for row in frames + states + parts:
        b += struct.pack('>' + str(len(row)) + 'h', *row)
    return b + raw[end:]


def patch_0321_ae(raw):
    # State 0: nhấc thanh 6 nút căn cứ bên trái lên -16px để nút thứ 6 (ThuThập) không chạm đáy y=240.
    # State 1: bố cục xưởng ghép pha lê 320x240 đối xứng hai cánh trên quanh lõi lò phản ứng, không chồng lấp.
    b = bytearray(raw)
    # State 0: 12 track đầu tiên (ref 4 hoặc 5, x=8 hoặc 6)
    s0_tracks = [
        (4, 4, 8, -151), (5, 1, 6, -152), (4, 6, 8, -125), (5, 1, 6, -126),
        (4, 8, 8, -100), (5, 1, 6, -100), (4, 10, 8, -73), (5, 1, 6, -74),
        (4, 12, 8, -47), (5, 1, 6, -48), (4, 14, 8, -21), (5, 1, 6, -22),
    ]
    for ref, st, x, y in s0_tracks:
        part = struct.pack('>5h', 0, ref, st, x, y)
        assert b.count(part) == 1
        struct.pack_into('>h', b, b.index(part) + 8, y - 16)

    # State 1: L0T0 lõi lò phản ứng /0319.ae (0, -138) -> (0, -115) => tâm màn y=105 (17..193, không cụt đỉnh)
    core = struct.pack('>5h', 0, -1, 0, 0, -138)
    assert b.count(core) == 1
    struct.pack_into('>h', b, b.index(core) + 8, -115)

    # State 1: 4 ô nguyên liệu đầu vào tách đối xứng sang hai cánh trên (-130, -80, +80, +130), y=-194 (màn y=26)
    for old_x, new_x in [(76, 130), (-74, -130), (-24, -80), (26, 80)]:
        part = struct.pack('>5h', 0, 4, 2, old_x, -260)
        assert b.count(part) == 1
        struct.pack_into('>2h', b, b.index(part) + 6, new_x, -194)

    # State 1: ẩn 2 thanh viền ngang 241px cũ ở đỉnh để không cắt ngang lõi lò phản ứng
    for x, y in [(0, -280), (1, -242)]:
        part = struct.pack('>5h', 0, 4, 0, x, y)
        assert b.count(part) == 1
        struct.pack_into('>h', b, b.index(part) + 4, -1)

    # State 1: hạ cụm 5 ô pha lê sở hữu + 2 thanh viền đáy xuống +17px (màn y=200..235, tách hẳn lõi y=193)
    for st, x, y in [(2, 96, -25), (2, 48, -25), (2, 0, -24), (2, -48, -24), (2, -96, -25), (0, 0, -17), (0, 0, -33)]:
        part = struct.pack('>5h', 0, 4, st, x, y)
        assert b.count(part) == 1
        struct.pack_into('>h', b, b.index(part) + 8, y + 17)

    return bytes(b)


def patch_0304_ae(raw):
    # Đồng bộ tọa độ 5 hành tinh trên bản đồ thiên hà với galaxy.cs để không hành tinh nào tràn khỏi 320x240.
    b = bytearray(raw)
    planets = [
        (2, 0, -53, -103, -77, -66),
        (2, 1, 63, -40, 83, -27),
        (1, 0, -59, 41, -79, 24),
        (1, 1, 88, 77, 104, 49),
        (1, 2, 5, 131, -4, 84),
    ]
    for ref, st, ox, oy, nx, ny in planets:
        part = struct.pack('>5h', 0, ref, st, ox, oy)
        assert b.count(part) == 1
        struct.pack_into('>2h', b, b.index(part) + 6, nx, ny)
    return bytes(b)


def patch_0262_ae(raw, zero):
    # Phủ kín hiệu ứng thời tiết (mưa state 0, phủ sương MAX state 2, bão cát/gió state 3&7 MAX / 2&6 ZERO) trên toàn khung 320x240.
    b = bytearray(raw)
    p = 4

    def u16():
        nonlocal p
        v = struct.unpack_from('>H', b, p)[0]
        p += 2
        return v

    for _ in range(2):
        for _ in range(u16()):
            ln = u16()
            p += ln
    nst = u16()
    assert nst == (7 if zero else 8)
    wind_wave_st = 2 if zero else 3
    wind_cloud_st = 6 if zero else 7

    for st in range(nst):
        assert u16() == 1
        ntr = u16()
        for _ in range(ntr):
            u16()  # frame_len
            nkf = u16()
            kfs = [list(struct.unpack_from('>9h', b, p + k * 18)) for k in range(nkf)]
            if st == 0:
                for k, kf in enumerate(kfs):
                    if kf[1] >= 0:
                        nx = round(kf[3] * 320 / 240)
                        ny = round(kf[4] * 240 / 320)
                        struct.pack_into('>2h', b, p + k * 18 + 6, nx, ny)
            elif st == wind_wave_st:
                for k, kf in enumerate(kfs):
                    if kf[1] >= 0:
                        ny = round(kf[4] * 240 / 320)
                        struct.pack_into('>h', b, p + k * 18 + 8, ny)
            elif st == wind_cloud_st:
                act = [k for k, kf in enumerate(kfs) if kf[1] >= 0]
                assert len(act) == 2
                k0, k1 = act
                f0, x0 = kfs[k0][0], kfs[k0][3] + 80
                f1, x1 = kfs[k1][0], kfs[k1][3]
                vx = ((x1 - x0) * 64) // (f1 - f0)
                struct.pack_into('>h', b, p + k0 * 18 + 6, x0)
                struct.pack_into('>h', b, p + k0 * 18 + 14, vx)
            p += nkf * 18

        if st == 0:
            struct.pack_into('>4h', b, p, -57, -148, 415, 477)
        elif not zero and st == 2:
            struct.pack_into('>4h', b, p, 0, 0, 384, 256)
        elif st == wind_wave_st:
            struct.pack_into('>4h', b, p, -28, -4, 488, 212)
        elif st == wind_cloud_st:
            struct.pack_into('>4h', b, p, -134, -77, 589, 104)
        p += 15

    assert p == len(b)
    return bytes(b)


def menu(r, z):
    def edit(fn, d):
        change(code(r, fn), d)

    base = 13 if z else 10
    sel = 6 if z else 4

    h = code(r, 'showMain_0')
    change(h, {72: 46, 74: 28, 76: 8, 217: 11, 218: 17, 226: 11, 228: 17, 238: 1, 281: 35, 464: 1})
    h[38] = num(244)
    h[239] = num(454)
    h[253] = num(542)
    h[242] = num(119)
    h[258] = num(142)
    h[261] = num(1)

    edit('showProperty_0', {
        121: 108, 172: 4, 182: 4, 190: 88, 195: 153, 197: 14, 241: 104, 242: 48, 251: 85, 253: 27,
        **{i + (0 if z else 9): v for i, v in [(528, 64), (529, 44), (536, 150), (537, 44)]},
    })

    off = 0 if z else 8
    edit('showEquip_0', {
        142: 1, 254: 153, 302: 104, 303: 44, 312: 85, 442: 76,
        (511 if z else 483): 80,
        **{i + off: v for i, v in [
            (554, 130), (558, base + 0), (565, 16), (585, sel + 0), (602, 114),
            (625, 66), (650, 44), (657, 22), (681, 36), (700, 206),
            (707, 62), (708, 41), (715, 144), (716, 41),
        ]},
    })

    edit('showEquipWeapon_1', {
        190: 2, 193: base + 2, 200: 19, 229: sel + 0, 247: 112, 272: 86, 287: 110,
        315: 114, 327: 114, 337: 114, 354: 36, 361: 125, 381: 1, 460: 23, 475: 200,
        429: 34 if z else 62, 441: 19 if z else 12, 453: 98 if z else 82,
    })

    edit('showEquipPart_1', {
        206: 3, 209: base + 5, 216: 21, 245: sel + 0, 263: 114, 288: 90, 310: 114, 319: 21,
        338: 153, 350: 153, 360: 153, 374: 32 if z else 36, 386: 168,
    })

    edit('showSkill_0', {
        166: 34, 190: base + 10, 192: 2, 198: 125,
        218: 75, 227: 80, 247: sel + 2, 260: 40, 265: 1,
        269: 23, 276: 85, 293: 202,
    })
    hsk = code(r, 'showSkill_0')
    assert dec_ins(hsk[217]) == (5, 17)
    insert(hsk, 218, [num(13), enc_ins(19, 11)])

    edit('showGoods_0', {
        212: 4, 218: 64, 220: 48, 222: 4, 289: base + 1, 291: 28, 296: 49, 324: sel + 0,
        342: 114, 367: 90, 382: 114, 391: 22,
        414: 148, 426: 148, 436: 148, 450: 32 if z else 36, 462: 166, 470: 14, 480: 14,
    })

    edit('showMission_0', {
        89: 24 if z else 27, 159: 2, 161: 96, 163: 96, 165: 4,
        216: base + 6, 218: 26, 223: 44, 245: sel + 1, 277: 98, 286: 66,
        296: 15, 306: 15, 328: 196, 340: 196, 350: 196,
    })
    hm = code(r, 'showMission_0')
    assert hm[262] & 31 == 5
    hm[262] = num(138 if z else 136)

    if z:
        edit('showEquip_0', {321: 62, 634: 20})
        edit('showEquipWeapon_1', {256: 20})
        edit('showEquipPart_1', {272: 20})
        edit('showGoods_0', {351: 20})
        edit('showProperty_0', {258: 62})

    hw = code(r, 'showEquipWeapon_1')
    for pc in (456, 444, 432):
        assert dec_ins(hw[pc - 1]) == (5, 28)
        insert(hw, pc, [num(1), enc_ins(19, 11)] if z else [num(4), enc_ins(19, 12)])

    edit('showSystem_0', {55: 7})


CUTSCENE_COORDS_MAX = {
    ('/0078.ae', 0): (120, 285),  # Giữ hành tinh 0135.ie sát mép trái x=0, dải 116px tại y=4..120, chữ cuộn ở dưới
    ('/0078.ae', 6): (148, 304),  # Hành tinh sát mép trái x=0, dải 116px tại y=23..139 không cụt đỉnh
    ('/0078.ae', 7): (148, 304),
    ('/0268.ae', 0): (148, 304),
    ('/0268.ae', 3): (148, 304),
    ('/0204.ae', 0): (40, 12),    # Thẻ giới thiệu NoBril/Venus/NoDargon 215px căn giữa y=12..227, phủ kín ngang 0..320
    ('/0204.ae', 1): (40, 12),
    ('/0204.ae', 2): (40, 12),
    ('/0257.ae', 0): (40, -36),   # Cắt cảnh chiến đấu mở đầu: đưa cả mech trên và mech dưới vào khung 320x240
}

CUTSCENE_COORDS_ZERO = {
    ('/0312.ae', 0): (160, 322),  # CG 240x235 hiển thị trọn vẹn đầu và thân tại y=2..237
    ('/0338.ae', 0): (120, 224),  # Mở khóa 5 nút thanh bên trái: sát mép trái x=0, khớp y=224 với showShop_0
    ('/0338.ae', 1): (120, 224),
    ('/0338.ae', 2): (120, 224),
    ('/0338.ae', 3): (120, 224),
    ('/0338.ae', 4): (120, 224),
    ('/0290.ae', 0): (160, 285),  # Mở đầu Năm 2991: dải 116px tại y=4..120 + chữ cuộn bên dưới
    ('/0308.ae', 0): (160, 285),  # Tàu bay chuyển hành tinh (library.cs :: takeOff_3)
    ('/0292.ae', 0): (160, 88),   # Hành lang căn cứ (nhường chỗ hộp thoại bên dưới)
    ('/0291.ae', 0): (140, 145),  # Cảnh xuất kích / nổ khoang tàu y=58..219 không tràn đáy
    ('/0336.ae', 0): (160, 298),  # Chuỗi cắt cảnh trận cuối 0098.cs & 0101.cs không cụt đầu mech
    ('/0337.ae', 0): (160, 232),
    ('/0330.ae', 0): (160, 286),
    ('/0332.ae', 0): (160, 282),
    ('/0333.ae', 0): (160, 298),
    ('/0339.ae', 0): (120, 284),
}


def patch_cutscenes_in_script(r, zero):
    table = CUTSCENE_COORDS_ZERO if zero else CUTSCENE_COORDS_MAX
    for idx, s in enumerate(r['str_arrays']):
        if 'cmdShowAnimation_4' not in s:
            continue
        h = r['short_arrays'][idx]
        call_ins = enc_ins(13, s.index('cmdShowAnimation_4'))
        for i, x in enumerate(h):
            if x != call_ins:
                continue
            anim_op, anim_idx = dec_ins(h[i - 5])
            st_op, st_val = dec_ins(h[i - 4])
            assert anim_op == 4 and st_op == 2
            key = (s[anim_idx], st_val)
            assert key in table, f'Chưa khai báo tọa độ cắt cảnh {key}'
            nx, ny = table[key]
            change(h, {i - 3: nx, i - 2: ny})


def apply_cs_strings(r, str_patch):
    if not str_patch:
        return
    for k, new_val in str_patch.items():
        idx = int(k)
        assert 0 <= idx < len(r['strings']), (idx, len(r['strings']))
        r['strings'][idx] = new_val
    sidx_arr = r['str_idx_arrays']
    for fi, idxs in enumerate(sidx_arr):
        for j, pool_idx in enumerate(idxs):
            if str(pool_idx) in str_patch:
                r['str_arrays'][fi][j] = r['strings'][pool_idx]


def patch_cs(name, raw, zero, cs_patches=None):
    str_patch = (cs_patches or {}).get(name, {})
    handled = {
        'adapter.cs', 'config.cs', 'logo.cs', 'system.cs', 'title.cs', 'menu.cs', 'story.cs',
        'help.cs', 'about.cs', 'mission.cs', 'shop.cs', 'library.cs', 'increase.cs',
        'rise.cs', 'fusion.cs', 'galaxy.cs', 'map.cs', 'battle.cs', 'fight.cs',
    }
    if name not in handled and not name[0].isdigit() and not str_patch:
        return raw
    r = decode_script(raw)
    apply_cs_strings(r, str_patch)
    base = 13 if zero else 10
    sel = 6 if zero else 4

    if name == 'adapter.cs':
        h = code(r, 'Main_0')
        change(h, {4: -1, 6: -2, 8: -3, 10: -4, 26: 12, 30: 18, 34: 14, 38: 16, 64: 320, 68: 240})
        h[72] = enc_ins(1, 0)
    elif name == 'config.cs':
        if zero:
            # Tăng tốc độ khung hình ZERO lên x2 (PerSecondFrame: 15 -> 30 FPS) mượt ngang bản MAX trên Nokia E72.
            h = code(r, 'Main_0')
            assert r['str_arrays'][0][dec_ins(h[4])[1]] == 'PerSecondFrame'
            change(h, {6: 30})
    elif name == 'logo.cs':
        if zero:
            # Rút ngắn thời gian chờ 3 logo khởi động [3, 3, 4] -> [1, 1, 2] giây.
            change(code(r, 'Main_0'), {9: 1, 11: 1, 13: 2})
    elif name == 'system.cs':
        if zero:
            f = r['functions'].index('showPause_1')
            s = r['str_arrays'][f]
            hp = r['short_arrays'][f]
            op19, idx19 = dec_ins(hp[19])
            assert op19 == 4
            if s[idx19] == '按任意键继续':
                vn_pause = 'Nhấn phím bất kỳ để tiếp tục'
                if vn_pause not in r['strings']:
                    r['strings'].append(vn_pause)
                if vn_pause not in s:
                    s.append(vn_pause)
                hp[19] = enc_ins(4, s.index(vn_pause))
    elif name == 'title.cs':
        change(code(r, 'showTitle_2'), {29: 24 if zero else 22})
        change(code(r, 'confirm_1'), {43: 16})
        if not zero:
            change(code(r, 'drawLogoMovie_0'), {31: 40, 32: 0})
            f = r['functions'].index('drawBackground_0')
            s = r['str_arrays'][f]
            s.append('clearScreen_1')
            if s[-1] not in r['strings']:
                r['strings'].append(s[-1])
            insert(r['short_arrays'][f], 24, [num(1), num(3), enc_ins(13, len(s) - 1), enc_ins(9)])
    elif name == 'menu.cs':
        menu(r, zero)
    elif name == 'battle.cs':
        change(code(r, 'drawEnemyPanel_1'), {48: 226, 52: 177, 54: 76})
        change(code(r, 'drawPlayerPanel_1'), {143: 130})
        insert(code(r, 'showActionMenu_4'), 49, [num(9), num(11), enc_ins(11, 8)])
        guide = code(r, 'guideInfo_0')
        assert dec_ins(guide[60]) == (5, 4)
        insert(guide, 61, [num(7), enc_ins(19, 13), num(10), enc_ins(19, 14)])
        if not zero:
            change(code(r, 'showWeaponMenu_3'), {156: 68, 168: 6, 185: 67, 194: 85})
    elif name == 'fight.cs':
        change(code(r, 'drawRolePanel_1'), {34: 226, 38: 177, 40: 76})
    elif name in ('help.cs', 'about.cs'):
        h = code(r, 'showHelp_1' if name == 'help.cs' else 'showAbout_1')
        change(h, {15: 33, 44: 8, 69: base + 7, 71: 8, 83: 24})
    elif name == 'mission.cs':
        h = code(r, 'showMission_0')
        if zero:
            change(h, {
                81: 5, 85: 92, 87: 4, 138: base + 5, 140: 26, 145: 47,
                173: sel + 0, 198: 112, 209: 98, 223: 100, 234: 114,
                241: 23, 255: 180, 296: 14, 306: 14,
            })
        else:
            change(h, {
                76: 2, 79: base + 5, 89: 90, 101: 62, 110: 44, 139: sel + 0,
                173: 112, 185: 46, 194: 76, 206: 106, 215: 24,
                225: 150, 281: 36, 293: 161,
            })
    elif name == 'increase.cs':
        k = 0 if zero else -11
        h = code(r, 'showMenu_1' if zero else 'showProperty_1')
        change(h, {
            37: 32 if zero else 38,
            165: 14,
            352 + k: 104,
            354 + k: 40,
            365 + k: base + 8,
            368 + k: 60,
            375 + k: 74,
            527 + k: 21,
            541 + k: 189,
            **({554: 2, 568: 3, 581: 2, 595: 3, 608: 2, 622: 3} if zero else {543: 2, 557: 3, 570: 2, 584: 3}),
        })
    elif name == 'rise.cs' and zero:
        h = code(r, 'showMenu_1')
        change(h, {
            16: 4, 107: 36, 201: 66, 203: 3, 217: 42, 233: 42,
            276: 2, 277: 2, 280: 90,
        })
    elif name == 'fusion.cs' and zero:
        change(code(r, 'fusion_1'), {16: 115})
        h = code(r, 'showMenu_0')
        # 5 ô sở hữu dưới đáy (y = 220 - 16 - 8 = 196..222), 4 ô đầu vào ở hai cánh trên (y = 220 - 202 = 18..34)
        change(h, {
            118: 16, 166: 138, 170: 202,
            228: 150, 231: 194, 240: 150, 243: 194,
            254: 130, 262: 194,
        })
        # Tách 4 ô đầu vào sang 2 cánh đối xứng (-130, -80, +80, +130) bằng + (idx / 2) * 60
        for pc, var_idx in [(260, 12), (204, 16), (188, 16)]:
            insert(h, pc, [enc_ins(5, var_idx), num(2), enc_ins(19, 14), num(60), enc_ins(19, 13), enc_ins(19, 11)])
    elif name == 'galaxy.cs' and zero:
        change(code(r, 'Main_0'), {
            16: -78, 18: -66, 20: 2,
            26: 84, 28: -26, 30: 22,
            36: -80, 38: 24, 40: -23,
            46: 104, 48: 50, 50: 56,
            56: -4, 58: 84, 60: 45,
        })
    elif name == 'map.cs' and zero:
        f = r['functions'].index('showMap_4')
        s = r['str_arrays'][f]
        if 'max_2' not in s:
            s.append('max_2')
        if 'max_2' not in r['strings']:
            r['strings'].append('max_2')
        m2 = s.index('max_2')
        hm = r['short_arrays'][f]
        assert dec_ins(hm[98]) == (22, 18) and dec_ins(hm[107]) == (22, 19)
        insert(hm, 107, [num(20), enc_ins(13, m2)])
        insert(hm, 99, [enc_ins(5, 13), enc_ins(5, 11), enc_ins(19, 12)])
        insert(hm, 98, [num(19), enc_ins(13, m2)])
        insert(hm, 90, [enc_ins(5, 12), enc_ins(5, 10), enc_ins(19, 12)])
    elif name == 'shop.cs':
        hb = code(r, 'buyGoods_0')
        change(hb, {
            159: 2, 162: base + 5, 169: 21, 198: sel + 0,
            216: 114, 241: 90, 256: 114, 265: 21,
            288: 151, 300: 151, 310: 151, 324: 36, 336: 166,
        })

        hs = code(r, 'saleGoods_0')
        change(hs, {
            160: 5, 182: 18, 185: base + 3, 192: 20, 221: sel + 0,
            239: 114, 264: 90, 279: 114, 288: 21,
            311: 144, 323: 144, 333: 144, 347: 36, 359: 159,
            371: 26, 372: 2, 392: 64 if zero else 106, 393: 3,
        })

        hc = code(r, 'convert_0')
        change(hc, {
            192: 80, 194: 64, 196: 4,
            263: base + 4, 265: 22, 270: 41, 303: sel + 0,
            316: 146, 318: 178, 321: 24, 323: 0, 348: 34, 365: 34,
            387: 114, 412: 90, 419: 21,
            442: 129, 454: 129, 464: 129, 478: 32 if zero else 36, 490: 144,
            495: 64, 497: 214,
        })
    elif name == 'story.cs' and 'cmdMovieText_1' in r['functions']:
        change(code(r, 'cmdMovieText_1'), {15: 26, 52: 122})
        change(code(r, 'computePrompt_0'), {50: 24, 77: 24})
        change(code(r, 'cmdChoose_3'), {114: base + 9, 142: sel + 0, 153: 114})
        hpay = code(r, 'cmdPayment_3')
        change(hpay, {83: 16})
        # Khóa cứng miễn phí 100% ở cả MAX và ZERO: bấm Xác nhận trả về True ngay, không bao giờ gọi sms_Pay_0.
        f_pay = r['functions'].index('cmdPayment_3')
        pc_pay = 180 if zero else 169
        assert dec_ins(hpay[pc_pay]) == (2, 14) and r['str_arrays'][f_pay][dec_ins(hpay[pc_pay + 1])[1]] == 'sms_Pay_0'
        hpay[pc_pay] = enc_ins(1, 1)
        hpay[pc_pay + 1] = enc_ins(14, 0)
        if 'cmdRestartGame_0' in r['functions']:
            hrg = code(r, 'cmdRestartGame_0')
            for pc_rg, ins_rg in enumerate(hrg):
                if dec_ins(ins_rg) == (2, 30) and pc_rg + 1 < len(hrg) and dec_ins(hrg[pc_rg + 1]) == (2, 20):
                    hrg[pc_rg] = num(13)
                    break
        hst = code(r, 'cmdShowText_5')
        assert dec_ins(hst[9]) == (19, 13) and dec_ins(hst[46]) == (5, 4)
        if not zero:
            insert(hst, 47, [num(22), enc_ins(19, 12)])
        insert(hst, 10, [num(10), enc_ins(19, 11)])
        if zero and 'showShop_0' in r['functions']:
            change(code(r, 'showShop_0'), {22: 166})
    elif name == 'library.cs':
        patch_cutscenes_in_script(r, zero)
        if zero and 'takeOff_3' in r['functions']:
            change(code(r, 'takeOff_3'), {37: 13, 39: 178})
    elif name[0].isdigit():
        patch_cutscenes_in_script(r, zero)

    old = decode_script(raw)
    if old == r:
        return raw
    same_len = all(len(a) == len(b) for a, b in zip(old['short_arrays'], r['short_arrays']))
    if same_len and old['strings'] == r['strings'] and old['str_arrays'] == r['str_arrays']:
        new = bytearray(raw)
        pos = len(raw)
        for a, b in reversed(list(zip(old['short_arrays'], r['short_arrays']))):
            pos -= 2 * len(a)
            for j, (before, after) in enumerate(zip(a, b)):
                if before != after:
                    mask = (before ^ after) & 65535
                    new[pos + j * 2] ^= mask >> 8
                    new[pos + j * 2 + 1] ^= mask & 255
            pos -= 2
        new = bytes(new)
    else:
        assert encode_script(old) == raw, f'encode_script mismatch on {name}'
        new = encode_script(r)
    assert decode_script(new) == r
    assert old['int_arrays'] == r['int_arrays']
    assert all(
        a == b or str(idx) in str_patch
        for idx, (a, b) in enumerate(zip(old['strings'], r['strings']))
    )
    return new



def build_widescreen_remaster(
    game: str,
    src_jar: Path,
    expected_src_sha256: str,
    dest_jar: Path,
    vn_patches_path: Path,
    class_overrides_fn,
    expected_dest_sha256: str = None,
) -> dict:
    zero = (game == "ZERO")
    vn_patches = json.loads(vn_patches_path.read_text(encoding="utf-8")) if vn_patches_path.exists() else {"cs": {}, "te": {}}
    cs_patches = vn_patches.get("cs", {})
    te_patches = vn_patches.get("te", {})
    assert src_jar.exists(), f"Thiếu ROM nền: {src_jar}"
    actual_src_sha = sha256(src_jar.read_bytes()).hexdigest()
    assert actual_src_sha == expected_src_sha256, f"Sai SHA-256 ROM nền {src_jar}: {actual_src_sha}"
    dest_jar.parent.mkdir(parents=True, exist_ok=True)

    diff = []
    tile_set = {"0038.ie", "0043.ie", "0133.ie", "0291.ie", "0296.ie", "0303.ie", "0356.ie"}
    if zero:
        tile_set |= {"0387.ie", "0483.ie", "0487.ie", "0491.ie"}
    else:
        tile_set |= {"0138.ie", "0152.ie", "0357.ie", "0439.ie"}

    with zipfile.ZipFile(src_jar, "r") as a:
        cls_map = class_overrides_fn(a, src_jar)

        def patch(name, raw):
            new = raw
            if zero and name == "META-INF/MANIFEST.MF":
                old_name = "星际战魂ZERO".encode("utf-8")
                new_name = "Biệt Đội Siêu Robot ZERO".encode("utf-8")
                assert raw.count(old_name) == 2
                new = raw.replace(old_name, new_name)
                assert all(len(line) <= 72 for line in new.splitlines())
            elif name in cls_map:
                new = cls_map[name]
            elif name.endswith(".cs"):
                new = patch_cs(name, raw, zero, cs_patches)
            elif name in ("0309.ie", "0312.ie"):
                new = panels(raw, name)
            elif name == "0004.te":
                new = weapon_text(raw)[0]
                if name in te_patches:
                    new = patch_te_strings(new, te_patches[name])
            elif name.endswith(".te") and name in te_patches:
                new = patch_te_strings(raw, te_patches[name])
            elif name == ("0310.ae" if zero else "0202.ae"):
                new = move_title(raw, zero)
            elif name == "0262.ae":
                new = patch_0262_ae(raw, zero)
            elif name in tile_set:
                new = tiles(raw, name)
            elif zero and name == "0321.ae":
                new = patch_0321_ae(raw)
            elif zero and name == "0304.ae":
                new = patch_0304_ae(raw)
            if new != raw:
                diff.append(name)
            return new

        data = {}
        for n in a.namelist():
            b = a.read(n)
            if n in ["cs.bin", "ae.bin", "te.bin"]:
                entries = unpack_bin(b)[1]
                assert pack_bin(entries.items()) == b
                data[n] = pack_bin([(k, patch(k, v)) for k, v in entries.items()])
            else:
                data[n] = patch(n, b)
        with zipfile.ZipFile(dest_jar, "w") as b:
            for info in a.infolist():
                b.writestr(info, data[info.filename])
        with zipfile.ZipFile(dest_jar, "r") as b:
            assert a.namelist() == b.namelist() and b.testzip() is None
            assert all(data[n] == b.read(n) for n in data)

    out_sha = sha256(dest_jar.read_bytes()).hexdigest()
    if expected_dest_sha256 is not None:
        assert out_sha == expected_dest_sha256, f"SHA-256 {dest_jar.name} lệch: {out_sha} != {expected_dest_sha256}"
    return {"game": game, "jar_bytes": dest_jar.stat().st_size, "patched_entries": len(diff), "sha256": out_sha}
