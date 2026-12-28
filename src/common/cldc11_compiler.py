# -*- coding: utf-8 -*-
"""Trình phân tích, hạ cấp Java 8 -> J2ME CLDC 1.1 (major=47, minor=0, StackMap) và kiểm định bytecode."""
from pathlib import Path
import struct

CLDC11_VALID_CP_TAGS = {1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}
J2ME_STUBS_JAR = Path(__file__).resolve().parent / "lib" / "j2me-midp20-stubs.jar"


def parse_class(raw):
    magic, minor, major, cp_count = struct.unpack_from('>IHHH', raw, 0)
    assert magic == 0xCAFEBABE, hex(magic)
    pos = 10
    cp = [None]
    i = 1
    while i < cp_count:
        tag = raw[pos]
        pos += 1
        if tag == 1:
            ln = struct.unpack_from('>H', raw, pos)[0]
            pos += 2
            cp.append((1, raw[pos:pos + ln].decode('utf8')))
            pos += ln
        elif tag in (3, 4):
            cp.append((tag, raw[pos:pos + 4]))
            pos += 4
        elif tag in (5, 6):
            cp.append((tag, raw[pos:pos + 8]))
            cp.append(None)
            pos += 8
            i += 1
        elif tag in (7, 8):
            cp.append((tag, struct.unpack_from('>H', raw, pos)[0]))
            pos += 2
        elif tag in (9, 10, 11, 12):
            cp.append((tag, *struct.unpack_from('>HH', raw, pos)))
            pos += 4
        else:
            raise ValueError(f'Unsupported CP tag {tag} at index {i}')
        i += 1

    access, this_cls, super_cls, if_count = struct.unpack_from('>4H', raw, pos)
    pos += 8
    interfaces = list(struct.unpack_from(f'>{if_count}H', raw, pos)) if if_count else []
    pos += 2 * if_count

    def read_attrs():
        nonlocal pos
        ac = struct.unpack_from('>H', raw, pos)[0]
        pos += 2
        attrs = []
        for _ in range(ac):
            aname, alen = struct.unpack_from('>HI', raw, pos)
            pos += 6
            attrs.append([aname, raw[pos:pos + alen]])
            pos += alen
        return attrs

    def read_members():
        nonlocal pos
        mc = struct.unpack_from('>H', raw, pos)[0]
        pos += 2
        items = []
        for _ in range(mc):
            mflags, mname, mdesc = struct.unpack_from('>3H', raw, pos)
            pos += 6
            items.append([mflags, mname, mdesc, read_attrs()])
        return items

    fields = read_members()
    methods = read_members()
    attrs = read_attrs()
    assert pos == len(raw), (pos, len(raw))
    return {
        'minor': minor,
        'major': major,
        'cp': cp,
        'access': access,
        'this_cls': this_cls,
        'super_cls': super_cls,
        'interfaces': interfaces,
        'fields': fields,
        'methods': methods,
        'attrs': attrs,
    }


def serialize_class(cls):
    out = bytearray(struct.pack('>IHHH', 0xCAFEBABE, cls['minor'], cls['major'], len(cls['cp'])))
    for entry in cls['cp'][1:]:
        if entry is None:
            continue
        tag = entry[0]
        out.append(tag)
        if tag == 1:
            b = entry[1].encode('utf8')
            out.extend(struct.pack('>H', len(b)) + b)
        elif tag in (3, 4, 5, 6):
            out.extend(entry[1])
        elif tag in (7, 8):
            out.extend(struct.pack('>H', entry[1]))
        elif tag in (9, 10, 11, 12):
            out.extend(struct.pack('>HH', entry[1], entry[2]))
        else:
            raise ValueError(tag)

    out.extend(struct.pack('>4H', cls['access'], cls['this_cls'], cls['super_cls'], len(cls['interfaces'])))
    for iface in cls['interfaces']:
        out.extend(struct.pack('>H', iface))

    def write_attrs(attrs):
        out.extend(struct.pack('>H', len(attrs)))
        for aname, adata in attrs:
            out.extend(struct.pack('>HI', aname, len(adata)) + adata)

    def write_members(items):
        out.extend(struct.pack('>H', len(items)))
        for mflags, mname, mdesc, mattrs in items:
            out.extend(struct.pack('>3H', mflags, mname, mdesc))
            write_attrs(mattrs)

    write_members(cls['fields'])
    write_members(cls['methods'])
    write_attrs(cls['attrs'])
    return bytes(out)


def cp_utf8(cp, s):
    for idx, e in enumerate(cp):
        if e == (1, s):
            return idx
    cp.append((1, s))
    return len(cp) - 1


def cp_class(cp, name):
    u = cp_utf8(cp, name)
    for idx, e in enumerate(cp):
        if e == (7, u):
            return idx
    cp.append((7, u))
    return len(cp) - 1


def cp_nat(cp, name, desc):
    un = cp_utf8(cp, name)
    ud = cp_utf8(cp, desc)
    for idx, e in enumerate(cp):
        if e == (12, un, ud):
            return idx
    cp.append((12, un, ud))
    return len(cp) - 1


def cp_methodref(cp, cls_name, name, desc):
    ci = cp_class(cp, cls_name)
    ni = cp_nat(cp, name, desc)
    for idx, e in enumerate(cp):
        if e == (10, ci, ni):
            return idx
    cp.append((10, ci, ni))
    return len(cp) - 1


def parse_code_attr(data):
    max_stack, max_locals, code_len = struct.unpack_from('>HHI', data, 0)
    pos = 8
    code = bytearray(data[pos:pos + code_len])
    pos += code_len
    ex_len = struct.unpack_from('>H', data, pos)[0]
    pos += 2
    ex_raw = data[pos:pos + ex_len * 8]
    pos += ex_len * 8
    ac = struct.unpack_from('>H', data, pos)[0]
    pos += 2
    sub_attrs = []
    for _ in range(ac):
        aname, alen = struct.unpack_from('>HI', data, pos)
        pos += 6
        sub_attrs.append([aname, data[pos:pos + alen]])
        pos += alen
    assert pos == len(data)
    return max_stack, max_locals, code, ex_len, ex_raw, sub_attrs


def build_code_attr(max_stack, max_locals, code, ex_len, ex_raw, sub_attrs):
    out = bytearray(struct.pack('>HHI', max_stack, max_locals, len(code)))
    out.extend(code)
    out.extend(struct.pack('>H', ex_len) + ex_raw)
    out.extend(struct.pack('>H', len(sub_attrs)))
    for aname, adata in sub_attrs:
        out.extend(struct.pack('>HI', aname, len(adata)) + adata)
    return bytes(out)


def filter_cldc_stackmap(sm_bytes, drop_offsets):
    pos = 0
    count = struct.unpack_from('>H', sm_bytes, pos)[0]
    pos += 2
    kept = []

    def read_vtypes(n):
        nonlocal pos
        start = pos
        for _ in range(n):
            tag = sm_bytes[pos]
            pos += 1
            if tag in (7, 8):
                pos += 2
        return sm_bytes[start:pos]

    removed = set()
    for _ in range(count):
        rec_start = pos
        offset, n_locals = struct.unpack_from('>HH', sm_bytes, pos)
        pos += 4
        read_vtypes(n_locals)
        n_stack = struct.unpack_from('>H', sm_bytes, pos)[0]
        pos += 2
        read_vtypes(n_stack)
        if offset in drop_offsets:
            removed.add(offset)
        else:
            kept.append(sm_bytes[rec_start:pos])
    assert pos == len(sm_bytes)
    assert removed == set(drop_offsets), (removed, drop_offsets)
    return struct.pack('>H', len(kept)) + b''.join(kept)


def _initial_locals_from_desc(cp, this_cls, mflags, mdesc, mname):
    locs = []
    if not (mflags & 0x0008):
        locs.append(bytes([6]) if mname == '<init>' else struct.pack('>BH', 7, this_cls))
    assert mdesc[0] == '('
    i = 1
    while mdesc[i] != ')':
        ch = mdesc[i]
        if ch in 'BCISZ':
            locs.append(bytes([1]))
            i += 1
        elif ch == 'F':
            locs.append(bytes([2]))
            i += 1
        elif ch == 'D':
            locs.append(bytes([3]))
            i += 1
        elif ch == 'J':
            locs.append(bytes([4]))
            i += 1
        elif ch == 'L':
            semi = mdesc.index(';', i)
            cname = mdesc[i + 1:semi]
            locs.append(struct.pack('>BH', 7, cp_class(cp, cname)))
            i = semi + 1
        elif ch == '[':
            start = i
            while mdesc[i] == '[':
                i += 1
            if mdesc[i] == 'L':
                semi = mdesc.index(';', i)
                i = semi + 1
            else:
                i += 1
            aname = mdesc[start:i]
            locs.append(struct.pack('>BH', 7, cp_class(cp, aname)))
        else:
            raise ValueError(f'Unknown descriptor token {ch} in {mdesc}')
    return locs


def _convert_stackmaptable_to_cldc(smt_bytes, init_locals):
    pos = 0
    n_entries = struct.unpack_from('>H', smt_bytes, pos)[0]
    pos += 2

    def read_vtype():
        nonlocal pos
        tag = smt_bytes[pos]
        pos += 1
        if tag <= 6:
            return bytes([tag])
        if tag in (7, 8):
            raw = smt_bytes[pos:pos + 2]
            pos += 2
            return bytes([tag]) + raw
        raise ValueError(f'Invalid verification_type_info tag {tag}')

    cur_locals = list(init_locals)
    prev_offset = -1
    frames = []

    for _ in range(n_entries):
        ft = smt_bytes[pos]
        pos += 1
        if ft <= 63:
            delta = ft
            cur_stack = []
        elif ft <= 127:
            delta = ft - 64
            cur_stack = [read_vtype()]
        elif ft == 247:
            delta = struct.unpack_from('>H', smt_bytes, pos)[0]
            pos += 2
            cur_stack = [read_vtype()]
        elif 248 <= ft <= 250:
            k = 251 - ft
            delta = struct.unpack_from('>H', smt_bytes, pos)[0]
            pos += 2
            cur_locals = cur_locals[:-k]
            cur_stack = []
        elif ft == 251:
            delta = struct.unpack_from('>H', smt_bytes, pos)[0]
            pos += 2
            cur_stack = []
        elif 252 <= ft <= 254:
            k = ft - 251
            delta = struct.unpack_from('>H', smt_bytes, pos)[0]
            pos += 2
            for _ in range(k):
                cur_locals.append(read_vtype())
            cur_stack = []
        elif ft == 255:
            delta, nl = struct.unpack_from('>HH', smt_bytes, pos)
            pos += 4
            cur_locals = [read_vtype() for _ in range(nl)]
            ns = struct.unpack_from('>H', smt_bytes, pos)[0]
            pos += 2
            cur_stack = [read_vtype() for _ in range(ns)]
        else:
            raise ValueError(f'Reserved StackMapTable frame_type {ft}')

        offset = delta if prev_offset == -1 else (prev_offset + delta + 1)
        prev_offset = offset
        frames.append(
            struct.pack('>HH', offset, len(cur_locals))
            + b''.join(cur_locals)
            + struct.pack('>H', len(cur_stack))
            + b''.join(cur_stack)
        )

    assert pos == len(smt_bytes)
    return struct.pack('>H', len(frames)) + b''.join(frames)


def downgrade_java8_to_cldc11(raw, field_renames=None):
    cls = parse_class(raw)
    assert cls['major'] <= 52
    cls['major'] = 47
    cls['minor'] = 0
    cp = cls['cp']
    if field_renames:
        for old_name, new_name in field_renames.items():
            new_u = cp_utf8(cp, new_name)
            old_u = None
            for idx, e in enumerate(cp):
                if e == (1, old_name):
                    old_u = idx
                    break
            assert old_u is not None
            for f in cls['fields']:
                if f[1] == old_u:
                    f[1] = new_u
            for idx, e in enumerate(cp):
                if e is not None and e[0] == 12 and e[1] == old_u:
                    cp[idx] = (12, new_u, e[2])
            cp[old_u] = (1, new_name)
    code_idx = cp_utf8(cp, 'Code')
    smt_name = 'StackMapTable'
    sm_idx = None

    smt_indices = {idx for idx, e in enumerate(cp) if e == (1, smt_name)}
    for idx in smt_indices:
        cp[idx] = (1, 'StackMap')

    # Strip non-CLDC class-level debug attributes if any
    cls['attrs'] = []

    for m in cls['methods']:
        mflags, mname_i, mdesc_i, mattrs = m
        mname = cp[mname_i][1]
        mdesc = cp[mdesc_i][1]
        for a in mattrs:
            if a[0] != code_idx:
                continue
            ms, ml, code, el, er, subs = parse_code_attr(a[1])
            new_subs = []
            for sname_i, sdata in subs:
                if sname_i in smt_indices:
                    init_locs = _initial_locals_from_desc(cp, cls['this_cls'], mflags, mdesc, mname)
                    new_subs.append([sname_i, _convert_stackmaptable_to_cldc(sdata, init_locs)])
                elif cp[sname_i][1] == 'StackMap':
                    new_subs.append([sname_i, sdata])
            a[1] = build_code_attr(ms, ml, code, el, er, new_subs)

    out = serialize_class(cls)
    verify_cldc11_class(out, cp[cp[cls['this_cls']][1]][1])
    return out


def verify_cldc11_class(raw, expected_name=None):
    cls = parse_class(raw)
    assert (cls['major'], cls['minor']) == (47, 0), (cls['major'], cls['minor'])
    cp = cls['cp']
    for idx, e in enumerate(cp[1:], 1):
        if e is not None:
            assert e[0] in CLDC11_VALID_CP_TAGS, (idx, e[0])
    if expected_name is not None:
        cname = cp[cp[cls['this_cls']][1]][1]
        assert cname == expected_name, (cname, expected_name)
    code_idx = None
    for idx, e in enumerate(cp):
        if e == (1, 'Code'):
            code_idx = idx
            break
    for m in cls['methods']:
        for a in m[3]:
            if a[0] == code_idx:
                _, _, code, _, _, subs = parse_code_attr(a[1])
                for sname_i, sdata in subs:
                    sname = cp[sname_i][1]
                    assert sname != 'StackMapTable', f'StackMapTable forbidden in CLDC 1.1 ({expected_name})'
                    if sname == 'StackMap':
                        # Validate every frame offset is inside code bounds
                        pos = 0
                        cnt = struct.unpack_from('>H', sdata, pos)[0]
                        pos += 2
                        prev = -1
                        for _ in range(cnt):
                            off, nl = struct.unpack_from('>HH', sdata, pos)
                            pos += 4
                            assert prev < off < len(code), (prev, off, len(code))
                            prev = off
                            for _ in range(nl):
                                t = sdata[pos]
                                pos += 1 + (2 if t in (7, 8) else 0)
                            ns = struct.unpack_from('>H', sdata, pos)[0]
                            pos += 2
                            for _ in range(ns):
                                t = sdata[pos]
                                pos += 1 + (2 if t in (7, 8) else 0)
                        assert pos == len(sdata)
    return True
