"""Bản vá CLDC 1.1 (major=47, minor=0) cho bộ dựng chữ tiếng Việt của ZERO (y.class, c.class, al.class).

- Đo bề rộng thật bằng javax.microedition.lcdui.Font (charWidth / stringWidth / charsWidth), giữ 16px cho ký tự giữ chỗ icon $Ixx ('\\u3000').
- Ngắt dòng tiếng Việt theo ranh giới từ trong al.class (không cắt đôi âm tiết như 'di / ện', 'l / ượng', 'c / ủa').
- Sửa lệch tâm $A01/anchor và khoảng trắng thừa sau thẻ đổi màu $Cxx trong c.class.
- Xuất đúng định dạng J2ME CLDC 1.1 (major_version=47, minor_version=0, thuộc tính StackMap chuẩn CLDC, không dùng StackMapTable).
"""
from hashlib import sha256
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

CLDC11_VALID_CP_TAGS = {1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}
import sys

COMMON_DIR = Path(__file__).resolve().parents[1] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

from cldc11_compiler import (
    J2ME_STUBS_JAR,
    parse_class,
    serialize_class,
    cp_utf8,
    cp_class,
    cp_nat,
    cp_methodref,
    parse_code_attr,
    build_code_attr,
    filter_cldc_stackmap,
    downgrade_java8_to_cldc11,
    verify_cldc11_class,
)

AL_JAVA_SOURCE = r"""
public final class al {
    public int a;
    public int b;
    public w c;
    public w d;
    private int _field_l;
    private String _field_m;
    public String e;
    public int f;
    public char[] g;
    public int h;
    public int i;
    public int j;
    public int k;

    public al() {
        this.a = y.b();
        this.b = this.a / 2;
        this.c = new w();
        this.d = new w();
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

    public final void a(String text, String iconPath, int maxUnits, int defaultColor) {
        if (this._field_m == text && this.e == iconPath && this.f == maxUnits) {
            return;
        }
        this._field_m = text;
        this.e = iconPath;
        this.f = maxUnits;
        int cap = text.length() + 1;
        if (cap < 128) {
            cap = 128;
        }
        this.g = new char[cap];
        this.c.b = 0;
        this.d.b = 0;
        this._field_l = 0;

        int align = 0;
        int color = defaultColor;
        int icon = 0;
        int textLen = text.length();
        w tokens = new w(textLen);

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
                            align = m.a(text, idx + 1, idx + 3);
                            idx += 2;
                            consumed = true;
                        }
                        break;
                    case 'C':
                    case 'c':
                        if (isTwoDigits(text, idx + 1)) {
                            color = m.a(text, idx + 1, idx + 3);
                            idx += 2;
                            consumed = true;
                        }
                        break;
                    case 'I':
                    case 'i':
                        if (isTwoDigits(text, idx + 1)) {
                            icon = m.a(text, idx + 1, idx + 3) + 1;
                            tokens.b(0x30000000 | (align << 12));
                            idx += 2;
                            consumed = true;
                        }
                        break;
                    case 'N':
                    case 'n':
                        tokens.b(0);
                        consumed = true;
                        break;
                    default:
                        break;
                }
                if (!consumed) {
                    if (cmd < 128) {
                        this._field_l += 1;
                    } else {
                        this._field_l += 2;
                    }
                    int fallback = (((int) cmd) << 16) | (align << 12) | (color << 6) | icon;
                    icon = 0;
                    tokens.b(fallback);
                }
            } else {
                if (ch < 128) {
                    this._field_l += 1;
                } else {
                    this._field_l += 2;
                }
                int packed = (((int) ch) << 16) | (align << 12) | (color << 6) | icon;
                icon = 0;
                tokens.b(packed);
            }
        }

        int maxPx = maxUnits * this.b;
        if (maxPx < this.a) {
            maxPx = this.a;
        }
        int linePx = 0;
        int lineStart = 0;
        boolean afterHardBreak = false;
        boolean softWrapped = false;
        int nTokens = tokens.b;
        int[] arr = tokens.a;
        int idx = 0;

        while (idx < nTokens) {
            int tok = arr[idx];
            int ch = (tok >>> 16) & 0xFFFF;

            if (ch == 0) {
                if (linePx != 0 || afterHardBreak) {
                    this.d.b(lineStart);
                    this.d.b(linePx);
                    lineStart = this.c.b;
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
                int sw = y.b((char) 32);
                if (linePx > 0 && linePx + sw > maxPx) {
                    this.d.b(lineStart);
                    this.d.b(linePx);
                    lineStart = this.c.b;
                    linePx = 0;
                    softWrapped = true;
                    afterHardBreak = false;
                } else {
                    this.c.b(tok);
                    linePx += sw;
                    softWrapped = false;
                }
                idx++;
                continue;
            }

            int end = idx + 1;
            int wordPx = y.b((char) ch);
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
                        wordPx += y.b((char) nch);
                        end++;
                        while (end < nTokens) {
                            int pch = (arr[end] >>> 16) & 0xFFFF;
                            if (pch != 0 && isClosePunct(pch)) {
                                wordPx += y.b((char) pch);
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
                    wordPx += y.b((char) nch);
                    end++;
                }
            } else {
                while (end < nTokens) {
                    int pch = (arr[end] >>> 16) & 0xFFFF;
                    if (pch != 0 && isClosePunct(pch)) {
                        wordPx += y.b((char) pch);
                        end++;
                    } else {
                        break;
                    }
                }
            }

            if (linePx > 0 && linePx + wordPx > maxPx) {
                this.d.b(lineStart);
                this.d.b(linePx);
                lineStart = this.c.b;
                linePx = 0;
                softWrapped = true;
                afterHardBreak = false;
            }

            if (wordPx <= maxPx) {
                for (int p = idx; p < end; p++) {
                    this.c.b(arr[p]);
                }
                linePx += wordPx;
                softWrapped = false;
                afterHardBreak = false;
            } else {
                for (int p = idx; p < end; p++) {
                    int ptok = arr[p];
                    int pch = (ptok >>> 16) & 0xFFFF;
                    int cw = y.b((char) pch);
                    if (linePx > 0 && linePx + cw > maxPx) {
                        this.d.b(lineStart);
                        this.d.b(linePx);
                        lineStart = this.c.b;
                        linePx = 0;
                    }
                    this.c.b(ptok);
                    linePx += cw;
                }
                softWrapped = false;
                afterHardBreak = false;
            }
            idx = end;
        }

        this.d.b(lineStart);
        this.d.b(linePx);
        int lastIdx = this.d.b - 1;
        if (lastIdx >= 1 && this.d.a[lastIdx] == 0) {
            this.d.c(lastIdx);
            this.d.c(lastIdx - 1);
        }
    }

    public final void a(int speed, int step) {
        this.h = speed;
        this.i = step;
        this.j = speed;
        this.k = 0;
        l.a("textMovie", speed > 0);
    }

    public final boolean a() {
        return this.h > 0;
    }

    public final int b() {
        return this._field_l;
    }

    public final int c() {
        return this.d.b / 2;
    }
}
"""


def patch_y_class(raw):
    cls = parse_class(raw)
    assert (cls['major'], cls['minor']) == (47, 0)
    cp = cls['cp']
    assert cp[21] == (7, cp_utf8(cp, 'javax/microedition/lcdui/Font'))
    assert cp[27] == (7, cp_utf8(cp, 'y'))
    assert cp[30][0] == 9 and cp[33][0] == 9

    m_char_w = cp_methodref(cp, 'javax/microedition/lcdui/Font', 'charWidth', '(C)I')
    m_str_w = cp_methodref(cp, 'javax/microedition/lcdui/Font', 'stringWidth', '(Ljava/lang/String;)I')
    m_chars_w = cp_methodref(cp, 'javax/microedition/lcdui/Font', 'charsWidth', '([CII)I')
    m_yb = cp_methodref(cp, 'y', 'b', '(C)I')

    code_idx = cp_utf8(cp, 'Code')
    sm_idx = cp_utf8(cp, 'StackMap')

    patched = set()
    for m in cls['methods']:
        mname = cp[m[1]][1]
        mdesc = cp[m[2]][1]
        if (mname, mdesc) == ('<init>', '(Ljava/lang/String;)V'):
            for a in m[3]:
                if a[0] == code_idx:
                    ms, ml, code, el, er, subs = parse_code_attr(a[1])
                    assert bytes(code[85:94]) == b'\xb2\x00\x25\xb2\x00\x22\x6c\x04\x60'
                    code[85:94] = b'\x11\x01\x00' + (b'\x00' * 6)  # sipush 256 + nop*6
                    a[1] = build_code_attr(ms, ml, code, el, er, subs)
                    patched.add('init_m256')
        elif (mname, mdesc) == ('a', '(Ljava/lang/String;Ljavax/microedition/lcdui/Graphics;III)V'):
            for a in m[3]:
                if a[0] == code_idx:
                    ms, ml, code, el, er, subs = parse_code_attr(a[1])
                    assert bytes(code[27:42]) == b'\x11\x00\xff\xa4\x00\x09\xb2\x00\x21\xa7\x00\x06\xb2\x00\x22'
                    code[27:42] = struct.pack('>BH', 0xB8, m_yb) + (b'\x00' * 12)
                    for sa in subs:
                        if sa[0] == sm_idx:
                            sa[1] = filter_cldc_stackmap(sa[1], {39, 42})
                    a[1] = build_code_attr(ms, ml, code, el, er, subs)
                    patched.add('draw_str')
        elif (mname, mdesc) == ('a', '(Ljava/lang/String;)I'):
            body = bytes([0xB2, 0x00, 30, 0x2A, 0xB6]) + struct.pack('>H', m_str_w) + bytes([0xAC])
            m[3] = [[code_idx, build_code_attr(2, 1, body, 0, b'', [])]]
            patched.add('str_w')
        elif (mname, mdesc) == ('a', '([CII)I'):
            body = bytes([0xB2, 0x00, 30, 0x2A, 0x1B, 0x1C, 0xB6]) + struct.pack('>H', m_chars_w) + bytes([0xAC])
            m[3] = [[code_idx, build_code_attr(4, 3, body, 0, b'', [])]]
            patched.add('chars_w')

    assert patched == {'init_m256', 'draw_str', 'str_w', 'chars_w'}, patched

    # public static int b(char c): return c == 0x3000 ? y.d : y.a.charWidth(c);
    b_code = (
        bytes([0x1A, 0x11, 0x30, 0x00, 0xA0, 0x00, 0x07, 0xB2, 0x00, 33, 0xAC, 0xB2, 0x00, 30, 0x1A, 0xB6])
        + struct.pack('>H', m_char_w)
        + bytes([0xAC])
    )
    assert len(b_code) == 19
    b_sm = struct.pack('>HHHBH', 1, 11, 1, 1, 0)  # 1 frame at offset 11: locals=[int], stack=[]
    cls['methods'].append([
        0x0009,
        cp_utf8(cp, 'b'),
        cp_utf8(cp, '(C)I'),
        [[code_idx, build_code_attr(2, 1, b_code, 0, b'', [[sm_idx, b_sm]])]],
    ])

    out = serialize_class(cls)
    verify_cldc11_class(out, 'y')
    return out


def patch_c_class(raw):
    cls = parse_class(raw)
    assert (cls['major'], cls['minor']) == (47, 0)
    cp = cls['cp']
    assert cp[24] == (7, cp_utf8(cp, 'y'))
    m_yb = cp_methodref(cp, 'y', 'b', '(C)I')
    code_idx = cp_utf8(cp, 'Code')
    sm_idx = cp_utf8(cp, 'StackMap')

    done = False
    expected = bytes.fromhex(
        '1521 9b000b 1521 1100ff a40010 '
        '151d 1912 b40019 60 361d a7000d '
        '151d 1912 b4001a 60 361d'
    )
    assert len(expected) == 36
    for m in cls['methods']:
        if (cp[m[1]][1], cp[m[2]][1]) == ('b', '(Ljavax/microedition/lcdui/Graphics;)V'):
            for a in m[3]:
                if a[0] == code_idx:
                    ms, ml, code, el, er, subs = parse_code_attr(a[1])
                    assert bytes(code[1795:1831]) == expected
                    repl = (
                        bytes([0x15, 29, 0x15, 33, 0x92, 0xB8])
                        + struct.pack('>H', m_yb)
                        + bytes([0x60, 0x36, 29])
                        + (b'\x00' * 25)
                    )
                    assert len(repl) == 36
                    code[1795:1831] = repl
                    for sa in subs:
                        if sa[0] == sm_idx:
                            sa[1] = filter_cldc_stackmap(sa[1], {1808, 1821, 1831})
                    a[1] = build_code_attr(ms, ml, code, el, er, subs)
                    done = True
    assert done
    out = serialize_class(cls)
    verify_cldc11_class(out, 'c')
    return out


_AL_CACHE = {}


def build_al_class(patched_y_bytes, src_jar_path):
    import zipfile
    key = sha256(AL_JAVA_SOURCE.encode('utf8') + patched_y_bytes + Path(src_jar_path).read_bytes()).hexdigest()
    if key in _AL_CACHE:
        return _AL_CACHE[key]

    emu_jar = J2ME_STUBS_JAR
    javac = Path(shutil.which('javac'))

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        with zipfile.ZipFile(src_jar_path) as zf:
            for zn in zf.namelist():
                if zn.endswith('.class') and '/' not in zn and zn != 'al.class':
                    (tdir / zn).write_bytes(zf.read(zn))
        (tdir / 'y.class').write_bytes(patched_y_bytes)
        (tdir / 'al.java').write_text(AL_JAVA_SOURCE, encoding='utf8')
        cp_arg = f'{tdir};{emu_jar}'
        res = subprocess.run(
            [str(javac), '--release', '8', '-g:none', '-encoding', 'UTF-8', '-cp', cp_arg, str(tdir / 'al.java')],
            capture_output=True, text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f'javac failed:\n{res.stdout}\n{res.stderr}')
        al_cldc = downgrade_java8_to_cldc11(
            (tdir / 'al.class').read_bytes(),
            field_renames={'_field_l': 'l', '_field_m': 'm'},
        )

    # Kiểm chứng khớp 13 trường và 6 hàm đúng chữ ký gốc
    cls = parse_class(al_cldc)
    cp = cls['cp']
    fields = [(f[0], cp[f[1]][1], cp[f[2]][1]) for f in cls['fields']]
    expected_fields = [
        (1, 'a', 'I'), (1, 'b', 'I'), (1, 'c', 'Lw;'), (1, 'd', 'Lw;'),
        (2, 'l', 'I'), (2, 'm', 'Ljava/lang/String;'), (1, 'e', 'Ljava/lang/String;'),
        (1, 'f', 'I'), (1, 'g', '[C'), (1, 'h', 'I'), (1, 'i', 'I'), (1, 'j', 'I'), (1, 'k', 'I'),
    ]
    assert fields == expected_fields, fields
    pub_methods = {(cp[m[1]][1], cp[m[2]][1]) for m in cls['methods'] if m[0] & 0x0001}
    expected_pub = {
        ('<init>', '()V'),
        ('a', '(Ljava/lang/String;Ljava/lang/String;II)V'),
        ('a', '(II)V'),
        ('a', '()Z'),
        ('b', '()I'),
        ('c', '()I'),
    }
    assert pub_methods == expected_pub, pub_methods

    _AL_CACHE[key] = al_cldc
    return al_cldc

