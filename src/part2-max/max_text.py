"""Bản vá CLDC 1.1 (major=47, minor=0) cho bộ dựng chữ tiếng Việt U.class và khóa miễn phí SMS cq.class của MAX.

- Sửa dứt điểm lỗi nuốt thẻ xuống dòng $N khi đứng ngay sau chữ/số không có khoảng trắng ('như sau$N$NHướng lên', '2000$N$C22Địa điểm').
- Ngắt dòng tiếng Việt theo ranh giới từ bằng bề rộng thật am.by(char), không cắt đôi âm tiết ('c / ủa'), bỏ khoảng trắng thừa đầu dòng sau khi tự xuống hàng.
- Cấp phát động mảng đệm ký tự dòng (tối thiểu 128 ký tự thay vì cố định char[100]) để màn ngang 320px không bao giờ tràn bộ đệm trong G.class.
- Kiểm tra an toàn thẻ $ ($Axx, $Cxx, $Ixx, $N) bằng isTwoDigits để ký tự '$' tự do không gây lỗi hay nuốt chữ.
- Khóa cứng cq.by(String[]) -> return true (iconst_1; ireturn) chuẩn CLDC 1.1 v47.0 để không bao giờ mở kết nối sms:// hay gửi tin nhắn thật trên SIM Nokia E72.
"""
from hashlib import sha256
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import zipfile

import sys
COMMON_DIR = Path(__file__).resolve().parents[1] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))
from cldc11_compiler import (
    parse_class,
    serialize_class,
    cp_utf8,
    build_code_attr,
    _initial_locals_from_desc,
    _convert_stackmaptable_to_cldc,
    verify_cldc11_class,
)

STUB_AM_JAVA = """
public final class am {
    public static byte _f_am_by_b;
    public static int _m_am_by_cw(char c) { return 0; }
}
"""

STUB_BA_JAVA = """
public final class ba {
    public int[] _f_ba_arr;
    public int _f_ba_len;
    public ba() {}
    public ba(int cap) {}
    public final void _m_ba_add(int v) {}
    public final int _m_ba_rem(int idx) { return 0; }
}
"""

STUB_BM_JAVA = """
public final class bm {
    public static int by(String s, int a, int b) { return 0; }
}
"""

STUB_CP_JAVA = """
public final class cp {
    public static void by(String k, boolean v) {}
}
"""

U_JAVA_SOURCE = r"""
public final class U {
    public int _f_by_int;
    private int J;
    private String _f_i_str;
    public int _f_i_int;
    public int cl;
    public int b;
    public String _f_by_str;
    public ba _f_by_ba;
    public char[] _f_by_chars;
    public int ai;
    private int bl;
    public ba _f_i_ba;
    public int ag;

    public U() {
        this.ag = am._f_am_by_b;
        this.bl = this.ag / 2;
        this._f_i_ba = new ba();
        this._f_by_ba = new ba();
    }

    private static boolean isClosePunct(int ch) {
        return ",.!?:;)]}\uff0c\u3002\uff01\uff1f\uff1a\uff1b\u3001\uff09\u300b\u3011\u2026".indexOf(ch) >= 0;
    }

    private static boolean isOpenPunct(int ch) {
        return "([{\uff08\u300a\u3010\u201c\u2018".indexOf(ch) >= 0;
    }

    private static boolean isTwoDigits(String s, int pos) {
        if (pos + 1 >= s.length()) {
            return false;
        }
        char c0 = s.charAt(pos);
        char c1 = s.charAt(pos + 1);
        return c0 >= '0' && c0 <= '9' && c1 >= '0' && c1 <= '9';
    }

    public final int _m_by_lines() {
        return this._f_by_ba._f_ba_len / 2;
    }

    public final boolean _m_by_active() {
        return this._f_by_int > 0;
    }

    public final int i() {
        return this.J;
    }

    public final void _m_by_movie(int speed, int step) {
        this._f_by_int = speed;
        this.ai = step;
        this._f_i_int = speed;
        this.b = 0;
        cp.by("textMovie", speed > 0);
    }

    public final void _m_by_layout(String text, String iconPath, int maxUnits, int defaultColor) {
        int maxPx = maxUnits << 3;
        if (this._f_i_str == text && this._f_by_str == iconPath && this.cl == maxPx) {
            return;
        }
        this._f_i_str = text;
        this._f_by_str = iconPath;
        this.cl = maxPx;
        int cap = text.length() + 1;
        if (cap < 128) {
            cap = 128;
        }
        this._f_by_chars = new char[cap];
        this._f_i_ba._f_ba_len = 0;
        this._f_by_ba._f_ba_len = 0;
        this.J = 0;

        int align = 0;
        int color = defaultColor;
        int icon = 0;
        int textLen = text.length();
        ba tokens = new ba(textLen);

        for (int idx = 0; idx < textLen; idx++) {
            char ch = text.charAt(idx);
            if (ch == '$' && idx + 1 < textLen) {
                idx++;
                char cmd = text.charAt(idx);
                boolean consumed = false;
                switch (cmd) {
                    case 'A':
                    case 'a':
                        if (isTwoDigits(text, idx + 1)) {
                            align = bm.by(text, idx + 1, idx + 3);
                            idx += 2;
                            consumed = true;
                        }
                        break;
                    case 'C':
                    case 'c':
                        if (isTwoDigits(text, idx + 1)) {
                            color = bm.by(text, idx + 1, idx + 3);
                            idx += 2;
                            consumed = true;
                        }
                        break;
                    case 'I':
                    case 'i':
                        if (isTwoDigits(text, idx + 1)) {
                            icon = bm.by(text, idx + 1, idx + 3) + 1;
                            tokens._m_ba_add(0x30000000 | (align << 12));
                            idx += 2;
                            consumed = true;
                        }
                        break;
                    case 'N':
                    case 'n':
                        tokens._m_ba_add(0);
                        consumed = true;
                        break;
                    default:
                        break;
                }
                if (!consumed) {
                    this.J += am._m_am_by_cw(cmd);
                    int fallback = (((int) cmd) << 16) | (align << 12) | (color << 6) | icon;
                    icon = 0;
                    tokens._m_ba_add(fallback);
                }
            } else {
                this.J += am._m_am_by_cw(ch);
                int packed = (((int) ch) << 16) | (align << 12) | (color << 6) | icon;
                icon = 0;
                tokens._m_ba_add(packed);
            }
        }

        if (maxPx < this.ag) {
            maxPx = this.ag;
        }
        int linePx = 0;
        int lineStart = 0;
        boolean afterHardBreak = false;
        boolean softWrapped = false;
        int nTokens = tokens._f_ba_len;
        int[] arr = tokens._f_ba_arr;
        int idx = 0;

        while (idx < nTokens) {
            int tok = arr[idx];
            int ch = (tok >>> 16) & 0xFFFF;

            if (ch == 0) {
                if (linePx != 0 || afterHardBreak) {
                    this._f_by_ba._m_ba_add(lineStart);
                    this._f_by_ba._m_ba_add(linePx);
                    lineStart = this._f_i_ba._f_ba_len;
                    linePx = 0;
                    afterHardBreak = true;
                    softWrapped = false;
                }
                idx++;
                continue;
            }

            if (ch == 32) {
                if (linePx == 0 && softWrapped) {
                    idx++;
                    continue;
                }
                int sw = am._m_am_by_cw((char) 32);
                if (linePx > 0 && linePx + sw > maxPx) {
                    this._f_by_ba._m_ba_add(lineStart);
                    this._f_by_ba._m_ba_add(linePx);
                    lineStart = this._f_i_ba._f_ba_len;
                    linePx = 0;
                    softWrapped = true;
                    afterHardBreak = false;
                } else {
                    this._f_i_ba._m_ba_add(tok);
                    linePx += sw;
                    softWrapped = false;
                }
                idx++;
                continue;
            }

            int end = idx + 1;
            int wordPx = am._m_am_by_cw((char) ch);
            if (ch != 0x3000) {
                boolean keepScanning = true;
                if (ch >= 0x2000 && !isOpenPunct(ch) && !isClosePunct(ch)) {
                    keepScanning = false;
                }
                while (keepScanning && end < nTokens) {
                    int nch = (arr[end] >>> 16) & 0xFFFF;
                    if (nch == 0 || nch == 32 || nch == 0x3000) {
                        break;
                    }
                    if (isClosePunct(nch)) {
                        wordPx += am._m_am_by_cw((char) nch);
                        end++;
                        while (end < nTokens) {
                            int pch = (arr[end] >>> 16) & 0xFFFF;
                            if (pch != 0 && isClosePunct(pch)) {
                                wordPx += am._m_am_by_cw((char) pch);
                                end++;
                            } else {
                                break;
                            }
                        }
                        break;
                    }
                    if (nch >= 0x2000) {
                        break;
                    }
                    wordPx += am._m_am_by_cw((char) nch);
                    end++;
                }
            } else {
                while (end < nTokens) {
                    int pch = (arr[end] >>> 16) & 0xFFFF;
                    if (pch != 0 && isClosePunct(pch)) {
                        wordPx += am._m_am_by_cw((char) pch);
                        end++;
                    } else {
                        break;
                    }
                }
            }

            if (linePx > 0 && linePx + wordPx > maxPx) {
                this._f_by_ba._m_ba_add(lineStart);
                this._f_by_ba._m_ba_add(linePx);
                lineStart = this._f_i_ba._f_ba_len;
                linePx = 0;
                softWrapped = true;
                afterHardBreak = false;
            }

            if (wordPx <= maxPx) {
                for (int p = idx; p < end; p++) {
                    this._f_i_ba._m_ba_add(arr[p]);
                }
                linePx += wordPx;
                softWrapped = false;
                afterHardBreak = false;
            } else {
                for (int p = idx; p < end; p++) {
                    int ptok = arr[p];
                    int pch = (ptok >>> 16) & 0xFFFF;
                    int cw = am._m_am_by_cw((char) pch);
                    if (linePx > 0 && linePx + cw > maxPx) {
                        this._f_by_ba._m_ba_add(lineStart);
                        this._f_by_ba._m_ba_add(linePx);
                        lineStart = this._f_i_ba._f_ba_len;
                        linePx = 0;
                    }
                    this._f_i_ba._m_ba_add(ptok);
                    linePx += cw;
                }
                softWrapped = false;
                afterHardBreak = false;
            }
            idx = end;
        }

        this._f_by_ba._m_ba_add(lineStart);
        this._f_by_ba._m_ba_add(linePx);
        int lastIdx = this._f_by_ba._f_ba_len - 1;
        if (lastIdx >= 1 && this._f_by_ba._f_ba_arr[lastIdx] == 0) {
            this._f_by_ba._m_ba_rem(lastIdx);
            this._f_by_ba._m_ba_rem(lastIdx - 1);
        }
    }
}
"""

RENAMES = {
    '_f_by_int': 'by',
    '_f_by_str': 'by',
    '_f_by_ba': 'by',
    '_f_by_chars': 'by',
    '_f_i_str': 'i',
    '_f_i_int': 'i',
    '_f_i_ba': 'i',
    '_m_by_lines': 'by',
    '_m_by_active': 'by',
    '_m_by_movie': 'by',
    '_m_by_layout': 'by',
    '_f_am_by_b': 'by',
    '_m_am_by_cw': 'by',
    '_f_ba_arr': 'by',
    '_f_ba_len': 'by',
    '_m_ba_add': 'by',
    '_m_ba_rem': 'by',
}

_U_CACHE = {}


def _downgrade_with_symbol_renames(raw, symbol_renames):
    cls = parse_class(raw)
    assert cls['major'] <= 52
    cls['major'] = 47
    cls['minor'] = 0
    cp = cls['cp']

    # Map any placeholder UTF8 names to target obfuscated UTF8 index
    for old_name, new_name in symbol_renames.items():
        new_u = cp_utf8(cp, new_name)
        old_indices = [idx for idx, e in enumerate(cp) if e == (1, old_name)]
        assert old_indices, f'Missing symbol {old_name}'
        for old_u in old_indices:
            for f in cls['fields']:
                if f[1] == old_u:
                    f[1] = new_u
            for m in cls['methods']:
                if m[1] == old_u:
                    m[1] = new_u
            for idx, e in enumerate(cp):
                if e is not None and e[0] == 12 and e[1] == old_u:
                    cp[idx] = (12, new_u, e[2])
            cp[old_u] = (1, f'_unused_{old_u}')

    code_idx = cp_utf8(cp, 'Code')
    smt_indices = {idx for idx, e in enumerate(cp) if e == (1, 'StackMapTable')}
    for idx in smt_indices:
        cp[idx] = (1, 'StackMap')

    cls['attrs'] = []
    for m in cls['methods']:
        mflags, mname_i, mdesc_i, mattrs = m
        mname = cp[mname_i][1]
        mdesc = cp[mdesc_i][1]
        for a in mattrs:
            if a[0] != code_idx:
                continue
            from cldc11_compiler import parse_code_attr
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
    verify_cldc11_class(out, 'U')
    return out


def build_max_u_class():
    key = sha256(U_JAVA_SOURCE.encode('utf8')).hexdigest()
    if key in _U_CACHE:
        return _U_CACHE[key]

    javac = Path(shutil.which('javac'))
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        (tdir / 'am.java').write_text(STUB_AM_JAVA, encoding='utf8')
        (tdir / 'ba.java').write_text(STUB_BA_JAVA, encoding='utf8')
        (tdir / 'bm.java').write_text(STUB_BM_JAVA, encoding='utf8')
        (tdir / 'cp.java').write_text(STUB_CP_JAVA, encoding='utf8')
        (tdir / 'U.java').write_text(U_JAVA_SOURCE, encoding='utf8')
        res = subprocess.run(
            [
                str(javac), '--release', '8', '-g:none', '-encoding', 'UTF-8',
                str(tdir / 'am.java'), str(tdir / 'ba.java'),
                str(tdir / 'bm.java'), str(tdir / 'cp.java'), str(tdir / 'U.java'),
            ],
            capture_output=True, text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f'javac failed on U.java:\n{res.stdout}\n{res.stderr}')
        u_cldc = _downgrade_with_symbol_renames((tdir / 'U.class').read_bytes(), RENAMES)

    cls = parse_class(u_cldc)
    cp = cls['cp']
    fields = [(f[0], cp[f[1]][1], cp[f[2]][1]) for f in cls['fields']]
    expected_fields = [
        (1, 'by', 'I'),
        (2, 'J', 'I'),
        (2, 'i', 'Ljava/lang/String;'),
        (1, 'i', 'I'),
        (1, 'cl', 'I'),
        (1, 'b', 'I'),
        (1, 'by', 'Ljava/lang/String;'),
        (1, 'by', 'Lba;'),
        (1, 'by', '[C'),
        (1, 'ai', 'I'),
        (2, 'bl', 'I'),
        (1, 'i', 'Lba;'),
        (1, 'ag', 'I'),
    ]
    assert fields == expected_fields, fields
    pub_methods = {(cp[m[1]][1], cp[m[2]][1]) for m in cls['methods'] if m[0] & 0x0001}
    expected_pub = {
        ('<init>', '()V'),
        ('by', '()I'),
        ('by', '()Z'),
        ('i', '()I'),
        ('by', '(II)V'),
        ('by', '(Ljava/lang/String;Ljava/lang/String;II)V'),
    }
    assert pub_methods == expected_pub, pub_methods
    _U_CACHE[key] = u_cldc
    return u_cldc


def patch_max_cq_class(raw):
    """Khóa cứng cq.by(String[]) -> return true (iconst_1; ireturn) chuẩn CLDC 1.1 v47.0."""
    cls = parse_class(raw)
    assert 45 <= cls['major'] <= 47, (cls['major'], cls['minor'])
    cls['major'] = 47
    cls['minor'] = 0
    cp = cls['cp']
    code_idx = cp_utf8(cp, 'Code')
    done = False
    for m in cls['methods']:
        if (cp[m[1]][1], cp[m[2]][1]) == ('by', '([Ljava/lang/String;)Z'):
            # iconst_1 (0x04), ireturn (0xAC), không nhảy nhánh nên không cần StackMap hay bảng Exception
            m[3] = [[code_idx, build_code_attr(1, 1, bytes([0x04, 0xAC]), 0, b'', [])]]
            done = True
    assert done
    out = serialize_class(cls)
    verify_cldc11_class(out, 'cq')
    return out


def patch_max_mran_b_class(raw):
    """
    Sửa lỗi StringIndexOutOfBoundsException (begin 78, end 64) trong MrAn/b.class (Threak.java) từ bản mod gốc:
    Đặt sẵn haveData = true (iconst_1) cùng accType = 0, imin = 10L, ipara = 10L ngay trong <clinit>
    để giữ nguyên 100% nhịp khung hình 10ms mà không đọc /TungND lỗi định dạng hay bắn Exception ra stderr.
    """
    cls = parse_class(raw)
    cls['major'] = 47
    cls['minor'] = 0
    cp = cls['cp']
    code_idx = cp_utf8(cp, 'Code')
    done = False
    for m in cls['methods']:
        if (cp[m[1]][1], cp[m[2]][1]) == ('<clinit>', '()V'):
            for attr in m[3]:
                if cp[attr[0]][1] == 'Code':
                    cdata = bytearray(attr[1])
                    code_len = struct.unpack('>I', cdata[4:8])[0]
                    assert code_len == 21 and cdata[8] == 0x03, (code_len, cdata[8])
                    cdata[8] = 0x04  # iconst_0 -> iconst_1 (haveData = true)
                    attr[1] = bytes(cdata)
                    done = True
    assert done
    out = serialize_class(cls)
    verify_cldc11_class(out, 'MrAn/b')
    return out


def patch_max_javm_system_class(raw):
    """
    Tối ưu hiệu năng phần cứng Nokia E72 cho Phần 2 (MAX):
    Triệt tiêu lệnh ép System.gc() liên tục (~6 lần/giây qua javm/lang/system.gc()) gây khựng khung hình.
    """
    cls = parse_class(raw)
    cls['major'] = 47
    cls['minor'] = 0
    cp = cls['cp']
    code_idx = cp_utf8(cp, 'Code')
    done = False
    for m in cls['methods']:
        if (cp[m[1]][1], cp[m[2]][1]) == ('gc', '()V'):
            m[3] = [[code_idx, build_code_attr(0, 0, bytes([0xB1]), 0, b'', [])]]
            done = True
    assert done
    out = serialize_class(cls)
    verify_cldc11_class(out, 'javm/lang/system')
    return out
