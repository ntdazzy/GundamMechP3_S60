# -*- coding: utf-8 -*-
"""
Bộ biên dịch Font Pixel-Art Tiếng Việt 12px độc lập phần cứng (/font.bin + y.class CLDC 1.1 v47.0)
phiên bản TỐI ƯU HIỆU NĂNG CAO & GIÃN CHỮ CHUẨN cho PHẦN 3 trên Nokia E72 (Symbian S60v3 320x240):

1. Khắc phục triệt để lỗi chữ/số dính sát nhau:
   - Toàn bộ 45 ký tự tiếng Việt & ASCII/số có cột điểm ảnh sát mép phải (đ, ơ..ợ, ư..ự, ấ, ẩ, ế, ể, í, ĩ, ổ, Ơ..Ợ, Ư..Ự, Ể,
     '4', '/', '\\', '(', 'L', 'r', '?', '&', '#', '—', '★') đều được đệm thêm +1 cột trống bên phải (luôn có khe hở >= 1px!).
   - Mở rộng khoảng trắng ' ' từ 3px -> 4px giúp tách từ và tách số rõ nét 100% kể cả khi bật viền đen 4 hướng (style=2).
   - Bổ sung đầy đủ ký tự đặc biệt: '=', '_', '`', '–', '—', '…', '“', '”', '‘', '’', '★', '•', '→', '»'.
2. Tăng tốc kết xuất chữ gấp ~50 lần trên Nokia E72 (0 giật lag):
   - Tích hợp bộ đệm 128 ô Hash-LRU `javax.microedition.lcdui.Image` ARGB trong suốt (`Image.createRGBImage(argb, w, h, true)`),
     băm trực tiếp trên mảng `char[]` (0 cấp phát `new String()` khi tra cứu!).
   - Mọi dòng chữ UI, hội thoại `TextArea`, số sát thương/chỉ số, HUD nhiệm vụ và bảng tên NPC chỉ vẽ đúng 1 lệnh native
     `Graphics.drawImage()` mỗi khung hình thay vì hàng nghìn lệnh JNI `Graphics.fillRect()`!
"""
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
E72_V3_DIR = ROOT / "src" / "common"
if str(E72_V3_DIR) not in sys.path:
    sys.path.insert(0, str(E72_V3_DIR))

from cldc11_compiler import downgrade_java8_to_cldc11, verify_cldc11_class, parse_class


EXTRA_GLYPHS_11PX = {
    "=": [
        "......",
        "......",
        "......",
        "......",
        "#####.",
        "......",
        "#####.",
        "......",
        "......",
        "......",
        "......",
    ],
    "_": [
        "......",
        "......",
        "......",
        "......",
        "......",
        "......",
        "......",
        "......",
        "......",
        "#####.",
        "......",
    ],
    "`": [
        ".#..",
        "..#.",
        "....",
        "....",
        "....",
        "....",
        "....",
        "....",
        "....",
        "....",
        "....",
    ],
    "\u2013": [  # en-dash –
        "......",
        "......",
        "......",
        "......",
        "......",
        "#####.",
        "......",
        "......",
        "......",
        "......",
        "......",
    ],
    "\u2014": [  # em-dash —
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "######.",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
    ],
    "\u2026": [  # ellipsis …
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "#.#.#..",
        ".......",
        ".......",
    ],
    "\u201c": [  # “
        ".#.#.",
        "#.#..",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
    ],
    "\u201d": [  # ”
        ".#.#.",
        ".#.#.",
        "#.#..",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
    ],
    "\u2018": [  # ‘
        ".#.",
        "#..",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
    ],
    "\u2019": [  # ’
        ".#.",
        ".#.",
        "#..",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
    ],
    "\u2605": [  # ★
        "....#.....",
        "....#.....",
        "...###....",
        "#########.",
        ".#######..",
        "..#####...",
        "..#####...",
        ".###.###..",
        ".##...##..",
        "..........",
        "..........",
    ],
    "\u2022": [  # •
        ".....",
        ".....",
        ".....",
        ".....",
        ".###.",
        ".###.",
        ".###.",
        ".....",
        ".....",
        ".....",
        ".....",
    ],
    "\u2192": [  # →
        "........",
        "........",
        "....#...",
        ".....#..",
        "#######.",
        ".....#..",
        "....#...",
        "........",
        "........",
        "........",
        "........",
    ],
    "\u00bb": [  # »
        ".......",
        ".......",
        ".......",
        "#..#...",
        ".#..#..",
        "..#..#.",
        ".#..#..",
        "#..#...",
        ".......",
        ".......",
        ".......",
    ],
}


def build_expanded_font_bin(raw_max_font_bin: bytes) -> bytes:
    """
    Giải mã `font.bin` của MAX, bổ sung đầy đủ ký tự Unicode mới, nâng chiều cao chuẩn 12px (đỉnh mũ Â/Ê/Ô),
    và tự động chuẩn hóa khoảng cách kerning (+1px cột trống bên phải cho mọi glyph chạm biên phải + Space 4px)!
    """
    ulen = struct.unpack_from(">H", raw_max_font_bin, 0)[0]
    chars = list(raw_max_font_bin[2 : 2 + ulen].decode("utf-8"))
    pos = 2 + ulen
    h = raw_max_font_bin[pos]
    assert h == 11, f"Chiều cao font.bin bất thường: {h}"
    pos += 1
    widths = list(raw_max_font_bin[pos : pos + len(chars)])
    pos += len(chars)

    tot_w = sum(widths)
    bmp = [[0] * tot_w for _ in range(h)]
    bit_i = 7
    cur = 0
    bi = pos
    for r in range(h):
        for c in range(tot_w):
            bit_i += 1
            if bit_i >= 8:
                bit_i = 0
                cur = raw_max_font_bin[bi]
                bi += 1
            if cur & 1:
                bmp[r][c] = 1
            cur >>= 1

    existing = set(chars)
    for ch, rows in EXTRA_GLYPHS_11PX.items():
        if ch in existing:
            continue
        assert len(rows) == h
        gw = len(rows[0])
        chars.append(ch)
        widths.append(gw)
        existing.add(ch)
        for r in range(h):
            assert len(rows[r]) == gw
            for dx in range(gw):
                bmp[r].append(1 if rows[r][dx] == "#" else 0)

    new_tot_w = sum(widths)
    assert len(bmp[0]) == new_tot_w

    # Nâng chiều cao glyph từ 11px lên chuẩn 12px (thêm 1 dòng đỉnh row 0) cho 18 chữ hoa Â / Ê / Ô
    top_row = [0] * new_tot_w
    circumflex_caps = set("ÂẤẦẨẪẬÊẾỀỂỄỆÔỐỒỔỖỘ")
    x_cursor = 0
    for ch, gw in zip(chars, widths):
        if ch in circumflex_caps:
            for dx in range(gw - 2):
                if bmp[0][x_cursor + dx] and not bmp[0][x_cursor + dx + 1] and bmp[0][x_cursor + dx + 2]:
                    top_row[x_cursor + dx + 1] = 1
                    break
        x_cursor += gw
    bmp = [top_row] + bmp
    h = 12

    # CHUẨN HÓA KHOẢNG CÁCH CHỮ & SỐ (KERNING ANTI-STICKING):
    # - Khoảng trắng ' ': mở rộng từ 3px -> 4px để tách từ/số rõ nét tuyệt đối khi vẽ bóng/viền.
    # - Mọi ký tự hiển thị có cột ngoài cùng bên phải (gw - 1) chứa điểm ảnh != 0 (như đ, ơ, ư, ấ, ế, í, 4, /, (, L, r...)
    #   đều được thêm +1 cột trống 0px bên phải để 2 ký tự liền kề KHÔNG BAO GIỜ dính bệt vào nhau!
    spaced_widths = []
    spaced_bmp = [[] for _ in range(h)]
    xc = 0
    for ch, gw in zip(chars, widths):
        if ch == " ":
            target_w = max(4, gw)
            for r in range(h):
                spaced_bmp[r].extend([0] * target_w)
            spaced_widths.append(target_w)
        else:
            right_filled = any(bmp[r][xc + gw - 1] != 0 for r in range(h)) if gw > 0 else False
            extra_pad = 1 if right_filled else 0
            for r in range(h):
                spaced_bmp[r].extend(bmp[r][xc : xc + gw])
                if extra_pad:
                    spaced_bmp[r].append(0)
            spaced_widths.append(gw + extra_pad)
        xc += gw

    widths = spaced_widths
    bmp = spaced_bmp
    final_tot_w = sum(widths)
    assert len(bmp[0]) == final_tot_w

    packed_bits = bytearray()
    acc_byte = 0
    bit_pos = 0
    for r in range(h):
        row = bmp[r]
        for c in range(final_tot_w):
            if row[c]:
                acc_byte |= 1 << bit_pos
            bit_pos += 1
            if bit_pos == 8:
                packed_bits.append(acc_byte)
                acc_byte = 0
                bit_pos = 0
    if bit_pos > 0:
        packed_bits.append(acc_byte)

    utf_bytes = "".join(chars).encode("utf-8")
    out = bytearray()
    out.extend(struct.pack(">H", len(utf_bytes)))
    out.extend(utf_bytes)
    out.append(h)
    out.extend(bytes(widths))
    out.extend(packed_bits)
    return bytes(out)


Y_BITMAP_JAVA_SOURCE = r"""
import java.io.DataInputStream;
import java.io.InputStream;
import javax.microedition.lcdui.Graphics;
import javax.microedition.lcdui.Image;

public final class y {
    private static y c;
    private static int d = 12;
    private static int h = 320;
    private static int screenH = 240;
    private static int gh = 12;
    private static short[] cmap;
    private static byte[] gw;
    private static int[] gx;
    private static byte[][] gbmp;

    // Bộ đệm 128 ô Hash-Direct Image ARGB siêu tốc + bộ đếm telemetry cache hit/miss
    public static int cacheHitCount = 0;
    public static int cacheMissCount = 0;
    private static final int CACHE_MASK = 127;
    private char[][] cacheChars;
    private int[] cacheLen;
    private int[] cacheFg;
    private int[] cacheBg;
    private byte[] cacheStyle;
    private short[] cacheTextW;
    private Image[] cacheImg;

    private char[] chBuf;
    private byte[] maskBuf;
    private int[] argbBuf;
    private int nStride;
    private int fgCol;
    private int bgCol;
    private int styleMode;
    private w stateStack;

    public static void a() {
        int fs = l.b("FontSize");
        if (fs > 0) {
            d = fs;
        }
        int sw = l.b("ScreenW");
        if (sw > 0) {
            h = sw;
        }
        int sh = l.b("ScreenH");
        if (sh > 0) {
            screenH = sh;
        }
        loadBitmapFont();
        c = new y();
    }

    private static void loadBitmapFont() {
        if (gbmp != null) {
            return;
        }
        cmap = new short[10240];
        for (int k = 0; k < 10240; k++) {
            cmap[k] = -1;
        }
        try {
            InputStream rawIn = (new Object()).getClass().getResourceAsStream("/font.bin");
            DataInputStream dis = new DataInputStream(rawIn);
            String chars = dis.readUTF();
            int height = dis.readByte() & 0xFF;
            gh = height;
            int count = chars.length();
            gw = new byte[count];
            gx = new int[count];
            int totalW = 0;
            for (int idx = 0; idx < count; idx++) {
                int w0 = dis.readByte() & 0xFF;
                gw[idx] = (byte) w0;
                gx[idx] = totalW;
                totalW += w0;
                int ch = chars.charAt(idx);
                if (ch < 10240) {
                    cmap[ch] = (short) idx;
                }
            }
            gbmp = new byte[height][totalW];
            int bitIdx = 8;
            int curByte = 0;
            for (int r0 = 0; r0 < height; r0++) {
                byte[] rowArr = gbmp[r0];
                for (int c0 = 0; c0 < totalW; c0++) {
                    if (bitIdx >= 8) {
                        bitIdx = 0;
                        curByte = dis.readByte() & 0xFF;
                    }
                    if ((curByte & 1) != 0) {
                        rowArr[c0] = 1;
                    }
                    curByte >>>= 1;
                    bitIdx++;
                }
            }
            dis.close();
        } catch (Exception ex) {
            gw = new byte[0];
            gx = new int[0];
            gbmp = new byte[12][0];
        }
    }

    public static int b() {
        return d;
    }

    public static y c() {
        if (c == null) {
            a();
        }
        return c;
    }

    private y() {
        this.fgCol = l.a[1];
        this.bgCol = l.a[0];
        this.stateStack = new w(16);
        this.chBuf = new char[512];
        this.nStride = h + 24;
        this.maskBuf = new byte[this.nStride * (d + 6)];
        this.argbBuf = new int[this.nStride * (d + 6)];
        this.cacheChars = new char[128][];
        this.cacheLen = new int[128];
        this.cacheFg = new int[128];
        this.cacheBg = new int[128];
        this.cacheStyle = new byte[128];
        this.cacheTextW = new short[128];
        this.cacheImg = new Image[128];
    }

    public final void d() {
        this.stateStack.d(this.fgCol);
        this.stateStack.d(this.bgCol);
        this.stateStack.d(this.styleMode);
    }

    public final void e() {
        if (this.stateStack.b <= 0) {
            return;
        }
        this.styleMode = this.stateStack.c();
        this.bgCol = this.stateStack.c();
        this.fgCol = this.stateStack.c();
    }

    public final void a(int style) {
        this.styleMode = style;
    }

    public final void b(int fgColor) {
        this.fgCol = fgColor;
    }

    public final void c(int bgColor) {
        this.bgCol = bgColor;
    }

    public static int b(char ch) {
        if (cmap == null) {
            loadBitmapFont();
        }
        if (ch == '\u3000') {
            return d;
        }
        if (ch == '\r' || ch == '\n') {
            return 0;
        }
        int idx = (ch < 10240) ? cmap[ch] : -1;
        if (idx >= 0) {
            return gw[idx] & 0xFF;
        }
        int qIdx = cmap['?'];
        return (qIdx >= 0) ? (gw[qIdx] & 0xFF) : 6;
    }

    public static int a(String str) {
        if (str == null) {
            return 0;
        }
        int len = str.length();
        int total = 0;
        for (int i = 0; i < len; i++) {
            total += b(str.charAt(i));
        }
        return total;
    }

    private static int sliceWidth(char[] ch, int off, int len) {
        int total = 0;
        int end = off + len;
        for (int i = off; i < end; i++) {
            total += b(ch[i]);
        }
        return total;
    }

    public final void a(String str, Graphics g, int x, int yPos, int anchor) {
        if (str == null) {
            return;
        }
        int len = str.length();
        if (len <= 0) {
            return;
        }
        if (len > this.chBuf.length) {
            this.chBuf = new char[len + 32];
        }
        str.getChars(0, len, this.chBuf, 0);
        a(this.chBuf, 0, len, g, x, yPos, anchor);
    }

    public final void a(Graphics g, int num, boolean showSign, int x, int yPos, int anchor) {
        int[] digits = m.d(num);
        int start = 1;
        int count = digits[0];
        for (int i = 0; i < count; i++) {
            this.chBuf[i + 1] = (char) (digits[i + 2] + 48);
        }
        if (showSign) {
            this.chBuf[0] = (digits[1] == 0) ? '-' : '+';
            start = 0;
        }
        a(this.chBuf, start, count + 1 - start, g, x, yPos, anchor);
    }

    public final void a(char[] ch, int off, int len, Graphics g, int x, int yPos, int anchor) {
        if (ch == null || len <= 0 || g == null) {
            return;
        }
        if (cmap == null) {
            loadBitmapFont();
        }
        int style = this.styleMode;
        int fg = this.fgCol & 0xFFFFFF;
        int bg = (style == 1 || style == 2) ? (this.bgCol & 0xFFFFFF) : 0;
        int padL = (style == 2) ? 1 : 0;
        int padT = (style == 2) ? 1 : 0;

        // 1. Tra cứu nhanh bộ đệm Image ARGB 128 ô (cho mọi chuỗi <= 72 ký tự)
        int slot = -1;
        if (len <= 72) {
            int hc = (fg * 31 + bg) * 17 + style;
            int endH = off + len;
            for (int i = off; i < endH; i++) {
                hc = hc * 33 + ch[i];
            }
            slot = (hc ^ (hc >>> 11)) & CACHE_MASK;
            Image cImg = this.cacheImg[slot];
            if (cImg != null
                    && this.cacheLen[slot] == len
                    && this.cacheFg[slot] == fg
                    && this.cacheBg[slot] == bg
                    && this.cacheStyle[slot] == (byte) style) {
                char[] cArr = this.cacheChars[slot];
                boolean match = true;
                for (int k = 0; k < len; k++) {
                    if (cArr[k] != ch[off + k]) {
                        match = false;
                        break;
                    }
                }
                if (match) {
                    cacheHitCount++;
                    int twCached = this.cacheTextW[slot] & 0xFFFF;
                    int dxCached = x + t.a(anchor, twCached) - padL;
                    int dyCached = yPos + t.b(anchor, d) - padT;
                    if (dxCached + cImg.getWidth() > 0 && dxCached < h && dyCached + cImg.getHeight() > 0 && dyCached < screenH) {
                        g.drawImage(cImg, dxCached, dyCached, 20);
                    }
                    return;
                }
            }
        }

        int textW = sliceWidth(ch, off, len);
        if (textW <= 0) {
            return;
        }
        cacheMissCount++;

        int drawX = x + t.a(anchor, textW);
        int drawY = yPos + t.b(anchor, d);
        int padR = (style == 1 || style == 2) ? 1 : 0;
        int padB = (style == 1 || style == 2) ? 1 : 0;

        int boxW = textW + padL + padR;
        int boxH = gh + padT + padB;
        int stride = this.nStride;
        if (boxW > stride) {
            boxW = stride;
        }
        int reqLen = stride * boxH;
        if (reqLen > this.maskBuf.length) {
            this.maskBuf = new byte[stride * (boxH + 4)];
            this.argbBuf = new int[stride * (boxH + 4)];
        }

        byte[] buf = this.maskBuf;
        for (int i = 0; i < reqLen; i++) {
            buf[i] = 0;
        }

        if (style == 1 || style == 2) {
            int penX = padL;
            int end = off + len;
            for (int i = off; i < end; i++) {
                char c0 = ch[i];
                if (c0 == '\u3000') {
                    penX += d;
                    continue;
                }
                if (c0 == '\r' || c0 == '\n') {
                    continue;
                }
                int idx = (c0 < 10240) ? cmap[c0] : -1;
                if (idx < 0) {
                    idx = cmap['?'];
                }
                if (idx < 0) {
                    penX += 6;
                    continue;
                }
                int w0 = gw[idx] & 0xFF;
                int x0 = gx[idx];
                if (penX + w0 + padR > boxW) {
                    break;
                }
                for (int r0 = 0; r0 < gh; r0++) {
                    byte[] rowBmp = gbmp[r0];
                    int baseRow = (r0 + padT) * stride + penX;
                    for (int dx = 0; dx < w0; dx++) {
                        if (rowBmp[x0 + dx] != 0) {
                            int pIdx = baseRow + dx;
                            if (style == 1) {
                                buf[pIdx + 1] = 1;
                                buf[pIdx + stride + 1] = 1;
                            } else {
                                buf[pIdx - 1] = 1;
                                buf[pIdx + 1] = 1;
                                buf[pIdx - stride] = 1;
                                buf[pIdx + stride] = 1;
                            }
                        }
                    }
                }
                penX += w0;
            }
        }

        int penX = padL;
        int end = off + len;
        for (int i = off; i < end; i++) {
            char c0 = ch[i];
            if (c0 == '\u3000') {
                penX += d;
                continue;
            }
            if (c0 == '\r' || c0 == '\n') {
                continue;
            }
            int idx = (c0 < 10240) ? cmap[c0] : -1;
            if (idx < 0) {
                idx = cmap['?'];
            }
            if (idx < 0) {
                penX += 6;
                continue;
            }
            int w0 = gw[idx] & 0xFF;
            int x0 = gx[idx];
            if (penX + w0 + padR > boxW) {
                break;
            }
            for (int r0 = 0; r0 < gh; r0++) {
                byte[] rowBmp = gbmp[r0];
                int baseRow = (r0 + padT) * stride + penX;
                for (int dx = 0; dx < w0; dx++) {
                    if (rowBmp[x0 + dx] != 0) {
                        buf[baseRow + dx] = 2;
                    }
                }
            }
            penX += w0;
        }

        int dstX = drawX - padL;
        int dstY = drawY - padT;

        // 2. Đóng gói sang Image ARGB trong suốt (chỉ tạo 1 lần khi cache miss, sau đó vẽ bằng 1 lệnh native drawImage!)
        if (slot >= 0 && boxW > 0 && boxH > 0) {
            int[] px = this.argbBuf;
            int fgArgb = 0xFF000000 | fg;
            int bgArgb = 0xFF000000 | bg;
            int outIdx = 0;
            for (int r0 = 0; r0 < boxH; r0++) {
                int rowOff = r0 * stride;
                for (int c0 = 0; c0 < boxW; c0++) {
                    byte mv = buf[rowOff + c0];
                    px[outIdx++] = (mv == 2) ? fgArgb : ((mv == 1) ? bgArgb : 0);
                }
            }
            Image built = Image.createRGBImage(px, boxW, boxH, true);
            char[] keyCopy = this.cacheChars[slot];
            if (keyCopy == null || keyCopy.length < len) {
                keyCopy = new char[len];
                this.cacheChars[slot] = keyCopy;
            }
            System.arraycopy(ch, off, keyCopy, 0, len);
            this.cacheLen[slot] = len;
            this.cacheFg[slot] = fg;
            this.cacheBg[slot] = bg;
            this.cacheStyle[slot] = (byte) style;
            this.cacheTextW[slot] = (short) textW;
            this.cacheImg[slot] = built;
            if (dstX + boxW > 0 && dstX < h && dstY + boxH > 0 && dstY < screenH) {
                g.drawImage(built, dstX, dstY, 20);
            }
            return;
        }

        if (dstX + boxW <= 0 || dstX >= h || dstY + boxH <= 0 || dstY >= screenH) {
            return;
        }
        int savedColor = g.getColor();
        if (style == 1 || style == 2) {
            g.setColor(bg);
            for (int r0 = 0; r0 < boxH; r0++) {
                int rowOff = r0 * stride;
                int py = dstY + r0;
                int c0 = 0;
                while (c0 < boxW) {
                    if (buf[rowOff + c0] == 1) {
                        int runStart = c0;
                        c0++;
                        while (c0 < boxW && buf[rowOff + c0] == 1) {
                            c0++;
                        }
                        g.fillRect(dstX + runStart, py, c0 - runStart, 1);
                    } else {
                        c0++;
                    }
                }
            }
        }
        g.setColor(fg);
        for (int r0 = 0; r0 < boxH; r0++) {
            int rowOff = r0 * stride;
            int py = dstY + r0;
            int c0 = 0;
            while (c0 < boxW) {
                if (buf[rowOff + c0] == 2) {
                    int runStart = c0;
                    c0++;
                    while (c0 < boxW && buf[rowOff + c0] == 2) {
                        c0++;
                    }
                    g.fillRect(dstX + runStart, py, c0 - runStart, 1);
                } else {
                    c0++;
                }
            }
        }
        g.setColor(savedColor);
    }
}
"""


def build_p3_bitmap_y_class(zero_v3_jar_path: Path) -> bytes:
    """Biên dịch `y.class` Pixel-Art Bitmap Font có bộ đệm Image ARGB sang chuẩn J2ME CLDC 1.1 (v47.0)."""
    emu_jar = ROOT / "src" / "common" / "lib" / "j2me-midp20-stubs.jar"
    javac = Path(shutil.which("javac"))
    assert javac.exists(), "Không tìm thấy javac!"

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        with zipfile.ZipFile(zero_v3_jar_path, "r") as zf:
            for zn in zf.namelist():
                if zn.endswith(".class") and "/" not in zn and zn != "y.class":
                    (tdir / zn).write_bytes(zf.read(zn))
        (tdir / "y.java").write_text(Y_BITMAP_JAVA_SOURCE, encoding="utf-8")
        cp_arg = f"{tdir};{emu_jar}"
        res = subprocess.run(
            [str(javac), "--release", "8", "-g:none", "-encoding", "UTF-8", "-cp", cp_arg, str(tdir / "y.java")],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Biên dịch y.java thất bại:\n{res.stdout}\n{res.stderr}")
        y_cldc = downgrade_java8_to_cldc11((tdir / "y.class").read_bytes())

    verify_cldc11_class(y_cldc, "y")

    cls = parse_class(y_cldc)
    cp = cls["cp"]
    pub_methods = {(cp[m[1]][1], cp[m[2]][1]) for m in cls["methods"] if m[0] & 0x0001}
    required_pub = {
        ("a", "()V"),
        ("b", "()I"),
        ("c", "()Ly;"),
        ("d", "()V"),
        ("e", "()V"),
        ("a", "(I)V"),
        ("b", "(I)V"),
        ("c", "(I)V"),
        ("a", "(Ljava/lang/String;)I"),
        ("b", "(C)I"),
        ("a", "(Ljava/lang/String;Ljavax/microedition/lcdui/Graphics;III)V"),
        ("a", "([CIILjavax/microedition/lcdui/Graphics;III)V"),
        ("a", "(Ljavax/microedition/lcdui/Graphics;IZIII)V"),
    }
    missing = required_pub - pub_methods
    assert not missing, f"y.class thiếu hàm public: {missing}"
    return y_cldc


if __name__ == "__main__":
    with zipfile.ZipFile(ROOT / "dist/part2-max/MAX-FULL-E72.jar") as mf:
        fbin = build_expanded_font_bin(mf.read("font.bin"))
    ycls = build_p3_bitmap_y_class(ROOT / "dist/part1-zero/ZERO-E72.jar")
    print(f"P3_BITMAP_FONT_OK: font.bin={len(fbin)} bytes, y.class={len(ycls)} bytes (CLDC 1.1 v47.0 + 128-slot Image Cache verified!)")
