"""Giữ nguyên toàn bộ blob PNG gốc trong .ie. Chỉ ghép thêm state khung rộng cho màn 320x240."""
import re
import struct


def panels(raw, name):
    nf, na, np = struct.unpack_from('>3H', raw, 13)
    a = 19 + nf * 8
    b = a + na * 12
    end = b + np * 8
    frames = bytearray(raw[19:a])
    states = bytearray(raw[a:b])
    parts = bytearray(raw[b:end])

    def frame(x, y, w, h):
        index = len(frames) // 8
        frames.extend(struct.pack('>4h', x, y, w, h))
        return index

    def state_xy(x, y, w, h, pieces):
        states.extend(struct.pack('>6h', len(parts) // 2, x, y, w, h, len(pieces)))
        for index, left, top, rotation in pieces:
            parts.extend(struct.pack('>4h', index, left, top, rotation))

    def state(w, h, y, pieces):
        state_xy(-w // 2, y, w, h, pieces)

    if name == '0309.ie':
        top = frame(0, 0, 103, 17)
        mid = frame(69, 0, 34, 17)

        def add_box(width, height, dividers=(), vcols=()):
            body = height - 34
            slices = [body] if body <= 114 else [body // 2, body - body // 2]
            pieces = []
            sides = [(-137, 0), (34, 4)] if width == 274 else [(-103, 0), (0, 4)]
            mids = (-34, 0) if width == 274 else ()
            for left, flip in sides:
                pieces.append((top, left, 0, flip))
                pieces.append((top, left, height - 17, flip ^ 6))
            for left in mids:
                pieces.append((mid, left, 0, 0))
                pieces.append((mid, left, height - 17, 6))
            y_cur = 17
            for sh in slices:
                side_f = frame(0, 17, 103, sh)
                center_f = frame(69, 17, 34, sh) if mids else None
                for left, flip in sides:
                    pieces.append((side_f, left, y_cur, flip))
                for left in mids:
                    pieces.append((center_f, left, y_cur, 0))
                y_cur += sh
            for dy in dividers:
                pieces.append((2, -87, dy, 0))
                pieces.append((2, -18, dy, 0))
            for vx in vcols:
                pieces.append((10, vx, 6, 0))
                pieces.append((10, vx, height - 106, 0))
            state(width, height, 0, pieces)

        # Thứ tự cố định: base + 0..10
        # +0: 76  (menu.cs :: showEquip_0)
        # +1: 116 (menu.cs :: showGoods_0)
        # +2: 110 (menu.cs :: showEquipWeapon_1)
        # +3: 122 (shop.cs :: saleGoods_0)
        # +4: 104 (shop.cs :: convert_0)
        # +5: 146 (shop.cs :: buyGoods_0, menu.cs :: showEquipPart_1, mission.cs :: showMission_0)
        # +6: 158 (menu.cs :: showMission_0)
        # +7: 184 (help.cs :: showHelp_1, about.cs :: showAbout_1)
        # +8: 112 (increase.cs 4 dòng chỉ số kèm vạch ngăn)
        # +9: 130 (story.cs :: cmdChoose_3 hộp lựa chọn rộng 274x130)
        # +10: 196 (menu.cs :: showSkill_0 bảng kỹ năng tinh thần 3 cột rộng 274x196)
        for h in (76, 116, 110, 122, 104, 146, 158, 184):
            add_box(274, h)
        add_box(206, 112, dividers=(32, 53, 74))
        add_box(274, 130)
        add_box(274, 196, vcols=(-43, 42))
    else:
        assert name == '0312.ie'
        # sel + 0: thanh chọn 1 dòng rộng 246x24
        fill = frame(1, 0, 68, 24)
        state(246, 24, -12, [
            (0, -123, -12, 0), (1, -122, -12, 0), (1, -36, -12, 0),
            (fill, 50, -12, 0), (3, 118, -12, 0),
        ])
        # sel + 1: thẻ chọn nhiệm vụ rộng 250x64 (menu.cs :: showMission_0)
        m_top = frame(1, 0, 86, 6)
        m_mid = frame(1, 6, 86, 15)
        m_bot = frame(1, 21, 86, 3)
        card = [(4, -125, -5, 0), (m_top, -38, -5, 0), (m_top, 34, -5, 0), (7, 120, -5, 0)]
        for ty in (1, 16, 31, 41):
            card.extend([(5, -125, ty, 0), (m_mid, -38, ty, 0), (m_mid, 34, ty, 0), (8, 120, ty, 0)])
        card.extend([(6, -125, 56, 0), (m_bot, -38, 56, 0), (m_bot, 34, 56, 0), (9, 120, 56, 0)])
        state(250, 64, -5, card)
        # sel + 2: ô chọn kỹ năng rộng 79x24 (menu.cs :: showSkill_0, neo góc trái trên 0,0)
        sk_body = frame(1, 0, 73, 24)
        state_xy(0, 0, 79, 24, [(0, 0, 0, 0), (sk_body, 1, 0, 0), (3, 74, 0, 0)])

    width_px, height_px = struct.unpack_from('>2i', raw, 4)
    nf_new = len(frames) // 8
    for idx in range(nf_new):
        fx, fy, fw, fh = struct.unpack_from('>4h', frames, idx * 8)
        assert 0 <= fx and 0 <= fy and fx + fw <= width_px and fy + fh <= height_px, (name, idx, fx, fy, fw, fh)
    return (
        raw[:13]
        + struct.pack('>3H', nf_new, len(states) // 12, len(parts) // 8)
        + frames + states + parts + raw[end:]
    )


def weapon_text(raw):
    # 0004.te lưu chữ tách biệt với thông số. Đồng bộ sức mạnh thật của chiêu đầu.
    pos = 4

    def u16():
        nonlocal pos
        value = struct.unpack_from('>H', raw, pos)[0]
        pos += 2
        return value

    strings = []
    for _ in range(u16()):
        size = u16()
        strings.append(raw[pos:pos + size])
        pos += size
    end = pos
    schema = [[u16() for _ in range(u16())] for _ in range(u16())]
    assert schema[0] == [0, 0] and schema[2] == [0, 1, 3, 2, 2, 3, 3, 3]
    offsets = [u16() for _ in range(u16())]
    length = u16()
    assert pos + length == len(raw)
    changes = {}
    for offset in offsets[1::2]:
        row = pos + offset
        sizes = struct.unpack_from('>' + str(len(schema)) + 'H', raw, row)
        head = row + len(schema) * 2
        desc = struct.unpack_from('>H', raw, head + 2)[0]
        text = strings[desc].decode('utf8')
        if not re.search(r'\+\d+', text) or '%' not in text:
            continue
        power, hit = struct.unpack_from('>hb', raw, head + sizes[0] + sizes[1] + 9)
        assert 0 < power <= 32767 and 0 < hit <= 100
        suffix = text.split('%', 1)[1].strip()
        if suffix.startswith('với '):
            suffix = suffix[4:]
        suffix = suffix.replace('Đi kèm với vũ khí địa đồ phạm vi kép và Tất Sát Kỹ', 'Vũ khí địa đồ kép và Tất Sát Kỹ')
        suffix = suffix.replace('Đi kèm với vũ khí địa đồ ba phạm vi và Tất Sát Kỹ', 'Vũ khí địa đồ ba vùng và Tất Sát Kỹ')
        suffix = suffix.replace('Vũ khí địa đồ kèm theo và', 'Vũ khí địa đồ và')
        suffix = suffix.replace('Vũ khí địa kèm theo và', 'Vũ khí địa đồ và')
        suffix = suffix.replace('cùng Vũ Khí Địa Đồ', 'và Vũ Khí Địa Đồ')
        label = f'$A01Công +{power}   Trúng {hit}%'
        if suffix:
            label += '  -  ' + suffix
        assert changes.setdefault(desc, label) == label
    for i, label in changes.items():
        strings[i] = label.encode('utf8')
    result = raw[:6] + b''.join(struct.pack('>H', len(s)) + s for s in strings) + raw[end:]
    return result, len(changes)


def patch_te_strings(raw, replacements):
    """Cập nhật chuỗi hiển thị theo chỉ mục trong bảng .te, giữ nguyên tuyệt đối cấu trúc nhị phân và thông số."""
    if not replacements:
        return raw
    pos = 4
    count = struct.unpack_from('>H', raw, pos)[0]
    pos += 2
    strings = []
    for _ in range(count):
        size = struct.unpack_from('>H', raw, pos)[0]
        pos += 2
        strings.append(raw[pos:pos + size])
        pos += size
    end = pos
    changed = False
    for k, new_text in replacements.items():
        idx = int(k)
        assert 0 <= idx < count, (idx, count)
        new_bytes = new_text.encode('utf8')
        if strings[idx] != new_bytes:
            strings[idx] = new_bytes
            changed = True
    if not changed:
        return raw
    return raw[:6] + b''.join(struct.pack('>H', len(s)) + s for s in strings) + raw[end:]
