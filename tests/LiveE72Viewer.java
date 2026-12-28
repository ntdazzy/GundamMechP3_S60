import java.awt.*;
import java.awt.event.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.List;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import javax.imageio.ImageIO;
import javax.swing.*;
import org.microemu.*;
import org.microemu.app.Headless;
import org.microemu.device.*;
import org.microemu.device.impl.DeviceImpl;

/**
 * Cửa sổ Giả lập Trực quan & Telemetry Phần cứng Nokia E72 (320x240 phóng 3x Nearest-Neighbor = 960x720)
 * Hỗ trợ 2 chế độ:
 *  1. AUTO REVIEW (--auto): Hiển thị trực tiếp toàn bộ quá trình test A-Z lên màn hình máy tính (không cướp focus bàn phím),
 *     tự động quét Scene Graph 9 lớp (c.c[1..9]) bắt lỗi hiển thị và chụp trọn bộ ảnh PNG 320x240 gốc.
 *  2. INTERACTIVE PLAY (--play): Mở cửa sổ chơi trực tiếp bằng bàn phím PC với đầy đủ phím Nokia E72 & chụp nhanh F12.
 */
public class LiveE72Viewer {
    private static volatile boolean bound = false;
    private static Object qCanvas;
    private static Class<?> clsQ, clsJ, clsL, clsAc, clsAf, clsAo, clsAg, clsAw, clsT, clsY, clsC, clsO, clsAl, clsW;

    private static Field fQ_z, fQ_A, fQ_r, fQ_d, fQ_e, fQ_f, fQ_w;
    private static Field fJ_c;
    private static Method mJ_a;
    private static Field fL_a;
    private static Method mL_b, mL_c, mL_e;
    private static Field fAc_a, fAc_b;
    private static Field fAf_a, fAf_b;
    private static Field fAo_b, fAo_c, fAo_r, fAo_s, fAo_t, fAo_y, fAo_z, fAo_A, fAo_I;
    private static Field fAg_a, fAg_b;
    private static Field fAw_a, fAw_b;
    private static Method mT_b;
    private static Field fT_m;
    private static Field fY_hit, fY_miss, fY_cmap, fY_gh;
    private static Method mY_strW;
    private static Field fC_b, fC_c, fC_d;
    private static Field fO_b, fO_c, fO_d, fO_e, fO_f, fO_g, fO_h, fO_i;
    private static Field fAl_a, fAl_b, fAl_c, fAl_d, fAl_f;
    private static Field fW_a, fW_b;

    private static File outDir;
    private static boolean interactiveMode = false;
    private static volatile BufferedImage latestFrame = new BufferedImage(320, 240, BufferedImage.TYPE_INT_RGB);
    private static volatile String stageLabel = "Khởi động máy ảo Nokia E72 (320x240 • 45 FPS)";
    private static volatile String hudTopRight = "FPS: 45 | ARM11: 1.5 ms | 0 LỖI";
    private static volatile String hudBottom1 = "★ NV: Đang tải...";
    private static volatile String hudBottom2 = "Phím: Mũi tên/WASD=Di chuyển | Enter/Space=Chọn(-5) | Q=Trái(-6) | E/Esc=Phải(-7) | 0-9=Số E72 | F12=Chụp PNG";
    private static volatile String lastShotBanner = "";

    private static JFrame window;
    private static JPanel viewportPanel;

    private static long totalFrames = 0;
    private static long fpsWinStart = System.currentTimeMillis();
    private static int fpsCounter = 0;
    private static int liveFps = 45;
    private static int maxDrawCmds = 0;
    private static int minImgCacheKB = Integer.MAX_VALUE;
    private static double sumArm11Ms = 0.0;
    private static int prevFontHits = 0;
    private static int prevFontMisses = 0;
    private static boolean prevScrollingText = false;

    private static final Set<String> seenAnomalies = Collections.synchronizedSet(new LinkedHashSet<>());
    private static final List<String> anomalyRecords = Collections.synchronizedList(new ArrayList<>());
    private static final Set<String> visitedScripts = Collections.synchronizedSet(new LinkedHashSet<>());
    private static final Set<String> observedQuests = Collections.synchronizedSet(new LinkedHashSet<>());

    private static final class TextBox {
        final int layer, x, y, w, h;
        final String text;
        TextBox(int layer, int x, int y, int w, int h, String text) {
            this.layer = layer;
            this.x = x;
            this.y = y;
            this.w = w;
            this.h = h;
            this.text = text;
        }
    }

    private static Field rf(Class<?> c, String name) throws Exception {
        Field f = c.getDeclaredField(name);
        f.setAccessible(true);
        return f;
    }

    private static Method rm(Class<?> c, String name, Class<?>... pts) throws Exception {
        Method m = c.getDeclaredMethod(name, pts);
        m.setAccessible(true);
        return m;
    }

    private static synchronized void ensureBound() {
        if (bound) return;
        try {
            MIDletAccess ma = MIDletBridge.getMIDletAccess();
            if (ma == null || ma.getDisplayAccess() == null) return;
            javax.microedition.lcdui.Displayable cur = ma.getDisplayAccess().getCurrent();
            if (cur == null || !"q".equals(cur.getClass().getName())) return;
            ClassLoader cl = cur.getClass().getClassLoader();
            if (cl == null) return;
            clsQ = cur.getClass();
            qCanvas = cur;

            clsJ = Class.forName("j", true, cl);
            clsL = Class.forName("l", true, cl);
            clsAc = Class.forName("ac", true, cl);
            clsAf = Class.forName("af", true, cl);
            clsAo = Class.forName("ao", true, cl);
            clsAg = Class.forName("ag", true, cl);
            clsAw = Class.forName("aw", true, cl);
            clsT = Class.forName("t", true, cl);
            clsY = Class.forName("y", true, cl);
            clsC = Class.forName("c", true, cl);
            clsO = Class.forName("o", true, cl);
            clsAl = Class.forName("al", true, cl);
            clsW = Class.forName("w", true, cl);

            fQ_z = rf(clsQ, "z");
            fQ_A = rf(clsQ, "A");
            fQ_r = rf(clsQ, "r");
            fQ_d = rf(clsQ, "d");
            fQ_e = rf(clsQ, "e");
            fQ_f = rf(clsQ, "f");
            fQ_w = rf(clsQ, "w");
            fJ_c = rf(clsJ, "c");
            mJ_a = rm(clsJ, "a");

            fL_a = rf(clsL, "a");
            mL_b = rm(clsL, "b", String.class);
            mL_c = rm(clsL, "c", String.class);
            mL_e = rm(clsL, "e", String.class);

            fAc_a = rf(clsAc, "a");
            fAc_b = rf(clsAc, "b");
            fAf_a = rf(clsAf, "a");
            fAf_b = rf(clsAf, "b");

            fAo_b = rf(clsAo, "b");
            fAo_c = rf(clsAo, "c");
            fAo_r = rf(clsAo, "r");
            fAo_s = rf(clsAo, "s");
            fAo_t = rf(clsAo, "t");
            fAo_y = rf(clsAo, "y");
            fAo_z = rf(clsAo, "z");
            fAo_A = rf(clsAo, "A");
            fAo_I = rf(clsAo, "I");

            fAg_a = rf(clsAg, "a");
            fAg_b = rf(clsAg, "b");
            fAw_a = rf(clsAw, "a");
            fAw_b = rf(clsAw, "b");

            mT_b = rm(clsT, "b");
            fT_m = rf(clsT, "m");

            try {
                fY_hit = rf(clsY, "cacheHitCount");
                fY_miss = rf(clsY, "cacheMissCount");
            } catch (Exception ignore) {
            }
            try {
                fY_cmap = rf(clsY, "cmap");
                fY_gh = rf(clsY, "gh");
            } catch (Exception ignore) {
            }
            mY_strW = rm(clsY, "a", String.class);

            fC_b = rf(clsC, "b");
            fC_c = rf(clsC, "c");
            fC_d = rf(clsC, "d");

            fO_b = rf(clsO, "b");
            fO_c = rf(clsO, "c");
            fO_d = rf(clsO, "d");
            fO_e = rf(clsO, "e");
            fO_f = rf(clsO, "f");
            fO_g = rf(clsO, "g");
            fO_h = rf(clsO, "h");
            fO_i = rf(clsO, "i");

            fAl_a = rf(clsAl, "a");
            fAl_b = rf(clsAl, "b");
            fAl_c = rf(clsAl, "c");
            fAl_d = rf(clsAl, "d");
            fAl_f = rf(clsAl, "f");
            fW_a = rf(clsW, "a");
            fW_b = rf(clsW, "b");

            bound = true;
        } catch (Throwable ignore) {
        }
    }

    private static int anchorDx(int anchor, int w) {
        if (anchor == 1 || anchor == 8 || anchor == 5) return -w / 2;
        if (anchor == 2 || anchor == 3 || anchor == 4) return -w;
        return 0;
    }

    private static int anchorDy(int anchor, int h) {
        if (anchor == 7 || anchor == 8 || anchor == 3) return -h / 2;
        if (anchor == 6 || anchor == 5 || anchor == 4) return -h;
        return 0;
    }

    private static String esc(String s) {
        if (s == null) return "";
        StringBuilder sb = new StringBuilder(s.length() + 8);
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '\\') sb.append("\\\\");
            else if (c == '"') sb.append("\\\"");
            else if (c == '\n') sb.append("\\n");
            else if (c == '\r') sb.append("\\r");
            else if (c < 32) sb.append(String.format("\\u%04x", (int) c));
            else sb.append(c);
        }
        return sb.toString();
    }

    private static void recordAnomaly(String kind, List<String> threads, String detail) {
        String key = kind + "|" + detail;
        if (!seenAnomalies.add(key)) return;
        String rec = String.format(
            "{\"frame\":%d,\"kind\":\"%s\",\"threads\":\"%s\",\"detail\":\"%s\"}",
            totalFrames, esc(kind), esc(String.join(",", threads)), esc(detail)
        );
        anomalyRecords.add(rec);
    }

    private static void collectAoThread(Object aoObj, Set<Object> seenAo, Set<String> out) {
        if (aoObj == null || !seenAo.add(aoObj)) return;
        try {
            String r = (String) fAo_r.get(aoObj);
            if (r != null && !r.isEmpty()) visitedScripts.add(r);
            int depth = fAo_A.getInt(aoObj);
            Object[] frames = (Object[]) fAo_z.get(aoObj);
            if (frames != null) {
                for (int k = 0; k < depth && k < frames.length; k++) {
                    Object awObj = frames[k];
                    if (awObj == null) continue;
                    Object agCaller = fAw_a.get(awObj);
                    if (agCaller != null) {
                        String sa = (String) fAg_a.get(agCaller);
                        String fn = (String) fAg_b.get(agCaller);
                        int pc = fAw_b.getInt(awObj);
                        if (sa != null && !sa.isEmpty()) visitedScripts.add(sa);
                        out.add((sa != null ? sa : r) + "::" + fn + "@" + pc);
                    }
                }
            }
            Object agObj = fAo_y.get(aoObj);
            if (agObj != null) {
                String sa = (String) fAg_a.get(agObj);
                String fn = (String) fAg_b.get(agObj);
                int pc = fAo_I.getInt(aoObj);
                if (sa != null && !sa.isEmpty()) visitedScripts.add(sa);
                out.add((sa != null ? sa : r) + "::" + fn + "@" + pc);
            } else if (r != null && !r.isEmpty()) {
                out.add(r);
            }
            for (Field subPool : new Field[]{fAo_s, fAo_t}) {
                Object afSub = subPool.get(aoObj);
                if (afSub != null && clsAf.isInstance(afSub)) {
                    int n = fAf_b.getInt(afSub);
                    Object[] arr = (Object[]) fAf_a.get(afSub);
                    for (int i = 0; i < n && i < arr.length; i++) {
                        collectAoThread(arr[i], seenAo, out);
                    }
                }
            }
        } catch (Throwable ignore) {
        }
    }

    private static List<String> readActiveThreads() {
        Set<String> set = new LinkedHashSet<>();
        Set<Object> seenAo = Collections.newSetFromMap(new IdentityHashMap<>());
        try {
            if (qCanvas != null) {
                for (Field fj : new Field[]{fQ_r, fQ_d}) {
                    Object jMod = fj.get(qCanvas);
                    if (jMod != null && clsJ.isInstance(jMod)) {
                        collectAoThread(fJ_c.get(jMod), seenAo, set);
                    }
                }
                collectAoThread(fQ_e.get(qCanvas), seenAo, set);
                collectAoThread(fQ_f.get(qCanvas), seenAo, set);
            }
            for (Field fPool : new Field[]{fAo_b, fAo_c}) {
                Object afObj = fPool.get(null);
                if (afObj == null) continue;
                int len = fAf_b.getInt(afObj);
                Object[] arr = (Object[]) fAf_a.get(afObj);
                for (int i = 0; i < len && i < arr.length; i++) {
                    collectAoThread(arr[i], seenAo, set);
                }
            }
        } catch (Throwable ignore) {
        }
        return new ArrayList<>(set);
    }

    private static boolean hasThreadFunc(List<String> threads, String sub) {
        for (String t : threads) {
            if (t.contains(sub)) return true;
        }
        return false;
    }

    private static String extractFirstStr(Object subAc) {
        try {
            Object af = fAc_a.get(subAc);
            if (af != null && clsAf.isInstance(af) && fAf_b.getInt(af) > 0) {
                Object e0 = ((Object[]) fAf_a.get(af))[0];
                Object v0 = fAc_a.get(e0);
                if (v0 instanceof String) return (String) v0;
                if (v0 != null && clsAf.isInstance(v0) && fAf_b.getInt(v0) > 0) {
                    Object e00 = ((Object[]) fAf_a.get(v0))[0];
                    Object s = fAc_a.get(e00);
                    if (s instanceof String) return (String) s;
                }
            }
        } catch (Throwable ignore) {
        }
        return "?";
    }

    private static int[] extractIntRow(Object subAc) {
        try {
            Object af = fAc_a.get(subAc);
            if (af != null && clsAf.isInstance(af) && fAf_b.getInt(af) > 0) {
                Object[] arr = (Object[]) fAf_a.get(af);
                Object first = fAc_a.get(arr[0]);
                if (first != null && clsAf.isInstance(first)) {
                    int m = fAf_b.getInt(first);
                    Object[] subArr = (Object[]) fAf_a.get(first);
                    int[] out = new int[m];
                    for (int k = 0; k < m; k++) out[k] = fAc_b.getInt(subArr[k]);
                    return out;
                }
                int n = fAf_b.getInt(af);
                int[] out = new int[n];
                for (int k = 0; k < n; k++) out[k] = fAc_b.getInt(arr[k]);
                return out;
            }
        } catch (Throwable ignore) {
        }
        return new int[0];
    }

    private static void inspectAndRefreshHud() {
        ensureBound();
        fpsCounter++;
        long now = System.currentTimeMillis();
        if (now - fpsWinStart >= 500) {
            liveFps = Math.max(1, (int) Math.round(fpsCounter * 1000.0 / (now - fpsWinStart)));
            fpsCounter = 0;
            fpsWinStart = now;
        }
        if (!bound || qCanvas == null) return;
        try {
            if (fQ_w.getBoolean(qCanvas)) return;
            totalFrames++;

            int vmLogicMs = fQ_A.getInt(qCanvas);
            int imgFreeKB = ((Integer) mT_b.invoke(null)) / 1024;
            if (imgFreeKB < minImgCacheKB) minImgCacheKB = imgFreeKB;

            int fontHits = (fY_hit != null) ? fY_hit.getInt(null) : 0;
            int fontMisses = (fY_miss != null) ? fY_miss.getInt(null) : 0;
            int dMiss = Math.max(0, fontMisses - prevFontMisses);
            prevFontHits = fontHits;
            prevFontMisses = fontMisses;

            int drawCmds = fC_b.getInt(null);
            if (drawCmds > maxDrawCmds) maxDrawCmds = drawCmds;

            List<String> threads = readActiveThreads();
            String curQuest = (String) mL_c.invoke(null, "curQuest");
            if (curQuest != null && !curQuest.isEmpty()) observedQuests.add(curQuest);

            short[] cmap = (fY_cmap != null) ? (short[]) fY_cmap.get(null) : null;
            int gh = (fY_gh != null) ? fY_gh.getInt(null) : 12;
            if (gh <= 0) gh = 12;

            Object[] layerQueues = (Object[]) fC_c.get(null);
            boolean[] layerEnabled = (boolean[]) fC_d.get(null);

            int blits = 0, maskPixels = 0, fillRects = 0;
            List<TextBox> textBoxes = new ArrayList<>();

            boolean isSayActive = hasThreadFunc(threads, "cmdSay_4") || hasThreadFunc(threads, "machSay_2") || hasThreadFunc(threads, "guideSay_1");
            boolean isScrollingNow = hasThreadFunc(threads, "cmdMovieText_1") || hasThreadFunc(threads, "0007.cs");
            boolean isScrollingText = isScrollingNow || prevScrollingText;
            prevScrollingText = isScrollingNow;
            boolean isPlaceBanner = hasThreadFunc(threads, "drawPlace_4") || hasThreadFunc(threads, "drawPlace_1");

            if (layerQueues != null && layerEnabled != null) {
                for (int layer = 1; layer < layerQueues.length; layer++) {
                    if (!layerEnabled[layer] || layerQueues[layer] == null) continue;
                    int qLen = fAf_b.getInt(layerQueues[layer]);
                    Object[] cmds = (Object[]) fAf_a.get(layerQueues[layer]);
                    for (int ci = 0; ci < qLen && ci < cmds.length; ci++) {
                        Object o = cmds[ci];
                        if (o == null) continue;
                        int op = fO_c.getInt(o);
                        if (op == 2) {
                            int mw = Math.max(0, Math.min(320, fO_d.getInt(o) + fO_f.getInt(o)) - Math.max(0, fO_d.getInt(o)));
                            int mh = Math.max(0, Math.min(240, fO_e.getInt(o) + fO_g.getInt(o)) - Math.max(0, fO_e.getInt(o)));
                            maskPixels += mw * mh;
                        } else if (op == 13) {
                            fillRects++;
                        } else if (op == 30 || op == 31 || op == 32 || op == 70 || op == 90) {
                            blits++;
                        } else if (op == 60) {
                            String s = (String) fO_b.get(o);
                            if (s == null || s.isEmpty()) continue;
                            if (cmap != null) {
                                for (int k = 0; k < s.length(); k++) {
                                    char ch = s.charAt(k);
                                    if (ch != '\r' && ch != '\n' && ch != '\u3000' && (ch >= cmap.length || cmap[ch] < 0)) {
                                        recordAnomaly("MISSING_GLYPH", threads, "Thiếu ký tự '" + ch + "' trong: " + s);
                                        break;
                                    }
                                }
                            }
                            int tw = (Integer) mY_strW.invoke(null, s);
                            int sx = fO_d.getInt(o) + anchorDx(fO_f.getInt(o), tw);
                            int sy = fO_e.getInt(o) + anchorDy(fO_f.getInt(o), gh);
                            boolean slidePlace = isPlaceBanner && sy >= 20 && sy <= 30;
                            if (!isScrollingText && !slidePlace && (sx < -2 || sx + tw > 322 || sy < -2 || sy + gh > 242)) {
                                recordAnomaly("SCREEN_OVERFLOW", threads, String.format("Tràn biên (%d,%d,%dx%d): '%s'", sx, sy, tw, gh, s));
                            }
                            textBoxes.add(new TextBox(layer, sx, sy, tw, gh, s));
                        } else if (op == 62) {
                            Object alObj = fO_b.get(o);
                            if (alObj == null || !clsAl.isInstance(alObj)) continue;
                            int startLine = fO_d.getInt(o), reqLines = fO_e.getInt(o), lineGap = fO_f.getInt(o);
                            int ax = fO_g.getInt(o), ay = fO_h.getInt(o), anc = fO_i.getInt(o);
                            int fontA = fAl_a.getInt(alObj), unitB = fAl_b.getInt(alObj), maxUnits = fAl_f.getInt(alObj);
                            int[] cArr = (int[]) fW_a.get(fAl_c.get(alObj));
                            int cLen = fW_b.getInt(fAl_c.get(alObj));
                            int[] dArr = (int[]) fW_a.get(fAl_d.get(alObj));
                            int totalLines = fW_b.getInt(fAl_d.get(alObj)) / 2;
                            int effCount = (reqLines < 0) ? totalLines : reqLines;
                            int endLine = Math.min(totalLines, startLine + effCount);
                            int boxW = maxUnits * unitB;
                            int boxH = (fontA + lineGap) * effCount - lineGap;
                            int topX = ax + anchorDx(anc, boxW);
                            int topY = ay + anchorDy(anc, boxH);
                            for (int li = startLine; li < endLine; li++) {
                                int tokStart = dArr[li * 2], linePx = dArr[li * 2 + 1];
                                int tokEnd = (li + 1 < totalLines) ? dArr[(li + 1) * 2] : cLen;
                                StringBuilder lsb = new StringBuilder();
                                int align = 0;
                                for (int ti = tokStart; ti < tokEnd && ti < cLen; ti++) {
                                    int tok = cArr[ti];
                                    if (ti == tokStart) align = (tok >>> 12) & 0xF;
                                    if ((tok & 0x30000000) == 0x30000000) lsb.append('\u3000');
                                    else {
                                        char ch = (char) ((tok >>> 16) & 0xFFFF);
                                        if (ch != 0) lsb.append(ch);
                                    }
                                }
                                String lineStr = lsb.toString();
                                if (lineStr.isEmpty()) continue;
                                int lx = topX + (align == 1 ? (boxW - linePx) / 2 : (align == 2 ? (boxW - linePx) : 0));
                                int ly = topY + (li - startLine) * (fontA + lineGap);
                                if (lx < -2 || lx + linePx > 322 || (!isScrollingText && (ly < -2 || ly + gh > 242))) {
                                    recordAnomaly("SCREEN_OVERFLOW", threads, String.format("TextArea tràn biên (%d,%d,%dx%d): '%s'", lx, ly, linePx, gh, lineStr));
                                }
                                if (!isScrollingText && isSayActive && ly >= 190 && lx + linePx >= 305) {
                                    recordAnomaly("ARROW_COLLISION", threads, "Đè mũi tên thoại: " + lineStr);
                                }
                                textBoxes.add(new TextBox(layer, lx, ly, linePx, gh, lineStr));
                            }
                        }
                    }
                }
            }

            for (int i = 0; i < textBoxes.size(); i++) {
                TextBox a = textBoxes.get(i);
                for (int j = i + 1; j < textBoxes.size(); j++) {
                    TextBox b = textBoxes.get(j);
                    if (a.layer != b.layer) continue;
                    if (a.layer == 5 && a.y > 18 && b.y > 18) continue;
                    int ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
                    int oy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
                    if (ox >= 3 && oy >= 4) {
                        recordAnomaly("SAME_LAYER_OVERLAP", threads, String.format("Đè chữ layer %d: '%s' vs '%s'", a.layer, a.text, b.text));
                    }
                }
            }

            double arm11EstMs = 0.35 + (vmLogicMs * 1.45) + (0.014 * drawCmds) + (0.032 * blits)
                + (0.000018 * maskPixels) + (0.24 * dMiss) + (0.008 * fillRects);
            sumArm11Ms += arm11EstMs;

            if (totalFrames % 4 == 0) {
                int money = (Integer) mL_b.invoke(null, "money");
                String topScript = threads.isEmpty() ? "idle" : threads.get(0);
                hudTopRight = String.format(Locale.US, "FPS: %d | ARM11: %.2f ms | c.b: %d/1024 | LỖI: %d",
                    liveFps, arm11EstMs, drawCmds, anomalyRecords.size());
                StringBuilder psb = new StringBuilder();
                Object acList = mL_e.invoke(null, "charList");
                if (acList != null) {
                    Object afList = fAc_a.get(acList);
                    if (afList != null && clsAf.isInstance(afList)) {
                        int n = fAf_b.getInt(afList);
                        Object[] roles = (Object[]) fAf_a.get(afList);
                        for (int i = 0; i < n && i < roles.length; i++) {
                            Object rAf = fAc_a.get(roles[i]);
                            if (rAf == null || !clsAf.isInstance(rAf)) continue;
                            Object[] rs = (Object[]) fAf_a.get(rAf);
                            String nm = extractFirstStr(rs[0]);
                            int[] st = extractIntRow(rs[1]);
                            int[] mt = extractIntRow(rs[2]);
                            if (psb.length() > 0) psb.append(" • ");
                            psb.append(nm).append(" Lv.").append(mt.length > 1 ? mt[1] : 1)
                                .append(" (").append(st.length > 3 ? st[3] : 0).append(" HP)");
                        }
                    }
                }
                hudBottom1 = String.format("Vàng: %,d | Đội: %s | %s",
                    money, psb.length() > 0 ? psb.toString() : "Chưa vào trận",
                    (curQuest != null && !curQuest.isEmpty()) ? curQuest : ("VM: " + topScript));
            }
        } catch (Throwable ignore) {
        }
    }

    private static int mapPcKeyToE72(KeyEvent e) {
        switch (e.getKeyCode()) {
            case KeyEvent.VK_UP:
            case KeyEvent.VK_W:
                return -1;
            case KeyEvent.VK_DOWN:
            case KeyEvent.VK_S:
                return -2;
            case KeyEvent.VK_LEFT:
            case KeyEvent.VK_A:
                return -3;
            case KeyEvent.VK_RIGHT:
            case KeyEvent.VK_D:
                return -4;
            case KeyEvent.VK_ENTER:
            case KeyEvent.VK_SPACE:
                return -5;
            case KeyEvent.VK_Q:
            case KeyEvent.VK_F1:
                return -6;
            case KeyEvent.VK_E:
            case KeyEvent.VK_ESCAPE:
            case KeyEvent.VK_BACK_SPACE:
            case KeyEvent.VK_F2:
                return -7;
            case KeyEvent.VK_0:
            case KeyEvent.VK_NUMPAD0:
                return 48;
            case KeyEvent.VK_1:
            case KeyEvent.VK_NUMPAD1:
                return 49;
            case KeyEvent.VK_2:
            case KeyEvent.VK_NUMPAD2:
                return 50;
            case KeyEvent.VK_3:
            case KeyEvent.VK_NUMPAD3:
                return 51;
            case KeyEvent.VK_4:
            case KeyEvent.VK_NUMPAD4:
                return 52;
            case KeyEvent.VK_5:
            case KeyEvent.VK_NUMPAD5:
                return 53;
            case KeyEvent.VK_6:
            case KeyEvent.VK_NUMPAD6:
                return 54;
            case KeyEvent.VK_7:
            case KeyEvent.VK_NUMPAD7:
                return 55;
            case KeyEvent.VK_8:
            case KeyEvent.VK_NUMPAD8:
                return 56;
            case KeyEvent.VK_9:
            case KeyEvent.VK_NUMPAD9:
                return 57;
            default:
                return Integer.MIN_VALUE;
        }
    }

    private static void createLiveWindow(String windowTitle) {
        SwingUtilities.invokeLater(() -> {
            window = new JFrame(windowTitle);
            window.setDefaultCloseOperation(interactiveMode ? WindowConstants.EXIT_ON_CLOSE : WindowConstants.DISPOSE_ON_CLOSE);
            window.setAutoRequestFocus(interactiveMode);

            viewportPanel = new JPanel() {
                @Override
                protected void paintComponent(Graphics g0) {
                    super.paintComponent(g0);
                    Graphics2D g = (Graphics2D) g0;
                    int pw = getWidth(), ph = getHeight();
                    g.setColor(new Color(11, 15, 25));
                    g.fillRect(0, 0, pw, ph);

                    g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
                    // Header bar (42px)
                    g.setColor(new Color(18, 26, 44));
                    g.fillRect(0, 0, pw, 42);
                    g.setColor(new Color(56, 189, 248));
                    g.fillRect(0, 41, pw, 1);

                    g.setFont(new Font("SansSerif", Font.BOLD, 14));
                    g.setColor(new Color(250, 204, 21));
                    g.drawString(stageLabel, 14, 26);

                    g.setFont(new Font("Monospaced", Font.BOLD, 13));
                    int rw = g.getFontMetrics().stringWidth(hudTopRight);
                    g.setColor(anomalyRecords.isEmpty() ? new Color(74, 222, 128) : new Color(248, 113, 113));
                    g.drawString(hudTopRight, Math.max(420, pw - rw - 14), 26);

                    // Crisp Nearest-Neighbor 320x240 game viewport centered
                    int availH = Math.max(240, ph - 98);
                    int scale = Math.max(1, Math.min(pw / 320, availH / 240));
                    int gw = 320 * scale, gh = 240 * scale;
                    int gx = (pw - gw) / 2;
                    int gy = 42 + (availH - gh) / 2;

                    g.setColor(new Color(250, 204, 21, 160));
                    g.drawRect(gx - 2, gy - 2, gw + 3, gh + 3);
                    g.setColor(new Color(14, 165, 233, 180));
                    g.drawRect(gx - 1, gy - 1, gw + 1, gh + 1);

                    g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_NEAREST_NEIGHBOR);
                    g.drawImage(latestFrame, gx, gy, gw, gh, null);

                    if (!lastShotBanner.isEmpty()) {
                        g.setFont(new Font("SansSerif", Font.BOLD, 12));
                        int bw = g.getFontMetrics().stringWidth(lastShotBanner) + 20;
                        g.setColor(new Color(15, 23, 42, 215));
                        g.fillRoundRect(gx + gw - bw - 8, gy + 8, bw, 24, 8, 8);
                        g.setColor(new Color(56, 189, 248));
                        g.drawRoundRect(gx + gw - bw - 8, gy + 8, bw, 24, 8, 8);
                        g.setColor(new Color(224, 242, 254));
                        g.drawString(lastShotBanner, gx + gw - bw + 2, gy + 24);
                    }

                    // Footer telemetry & controls bar (56px)
                    int fy = ph - 56;
                    g.setColor(new Color(18, 26, 44));
                    g.fillRect(0, fy, pw, 56);
                    g.setColor(new Color(56, 189, 248));
                    g.fillRect(0, fy, pw, 1);

                    g.setFont(new Font("SansSerif", Font.BOLD, 13));
                    g.setColor(new Color(226, 232, 240));
                    g.drawString(hudBottom1, 14, fy + 21);

                    g.setFont(new Font("SansSerif", Font.PLAIN, 12));
                    g.setColor(new Color(148, 163, 184));
                    g.drawString(hudBottom2, 14, fy + 43);
                }
            };
            viewportPanel.setPreferredSize(new Dimension(984, 830));
            viewportPanel.setFocusable(true);

            viewportPanel.addKeyListener(new KeyAdapter() {
                @Override
                public void keyPressed(KeyEvent e) {
                    if (e.getKeyCode() == KeyEvent.VK_F12) {
                        try {
                            String fn = String.format("manual_snap_%d.png", System.currentTimeMillis() / 1000);
                            ImageIO.write(latestFrame, "PNG", new File(outDir, fn));
                            lastShotBanner = "Đã chụp: " + fn;
                            viewportPanel.repaint();
                        } catch (Exception ignore) {
                        }
                        return;
                    }
                    int k = mapPcKeyToE72(e);
                    if (k != Integer.MIN_VALUE) {
                        try {
                            MIDletBridge.getMIDletAccess().getDisplayAccess().keyPressed(k);
                        } catch (Throwable ignore) {
                        }
                    }
                }

                @Override
                public void keyReleased(KeyEvent e) {
                    int k = mapPcKeyToE72(e);
                    if (k != Integer.MIN_VALUE) {
                        try {
                            MIDletBridge.getMIDletAccess().getDisplayAccess().keyReleased(k);
                        } catch (Throwable ignore) {
                        }
                    }
                }
            });

            window.setContentPane(viewportPanel);
            window.pack();
            window.setLocationRelativeTo(null);
            window.setVisible(true);
            if (interactiveMode) {
                viewportPanel.requestFocusInWindow();
            }
        });
    }

    private static String buildLiveStateJson() {
        ensureBound();
        if (!bound || qCanvas == null) return "{\"bound\":false}";
        try {
            boolean loading = fQ_w.getBoolean(qCanvas);
            List<String> threads = readActiveThreads();
            int money = (Integer) mL_b.invoke(null, "money");
            String curQuest = (String) mL_c.invoke(null, "curQuest");
            int fontHits = (fY_hit != null) ? fY_hit.getInt(null) : 0;
            int fontMisses = (fY_miss != null) ? fY_miss.getInt(null) : 0;
            double hitPct = (fontHits + fontMisses > 0) ? (100.0 * fontHits / (fontHits + fontMisses)) : 100.0;
            double avgArm = (totalFrames > 0) ? (sumArm11Ms / totalFrames) : 0.0;
            int imgFreeKB = ((Integer) mT_b.invoke(null)) / 1024;

            StringBuilder partySb = new StringBuilder("[");
            int partyCount = appendRoleJson(partySb, "charList");
            partySb.append("]");

            StringBuilder resSb = new StringBuilder("[");
            int resCount = appendRoleJson(resSb, "awayList");
            resSb.append("]");

            return String.format(
                Locale.US,
                "{\"bound\":true,\"loading\":%b,\"frames\":%d,\"threads\":\"%s\",\"money\":%d,\"quest\":\"%s\","
                    + "\"partyCount\":%d,\"reserveCount\":%d,\"party\":%s,\"reserve\":%s,"
                    + "\"maxDrawCmds\":%d,\"imgFreeKB\":%d,\"fontHitPct\":%.2f,\"avgArm11Ms\":%.2f,"
                    + "\"anomalies\":%d,\"visitedScripts\":%d,\"questsSeen\":%d}",
                loading, totalFrames, esc(String.join(",", threads)), money, esc(curQuest),
                partyCount, resCount, partySb.toString(), resSb.toString(),
                maxDrawCmds, imgFreeKB, hitPct, avgArm,
                anomalyRecords.size(), visitedScripts.size(), observedQuests.size()
            );
        } catch (Throwable t) {
            return "{\"bound\":false,\"err\":\"" + esc(t.toString()) + "\"}";
        }
    }

    private static int appendRoleJson(StringBuilder sb, String key) {
        int count = 0;
        try {
            Object acList = mL_e.invoke(null, key);
            if (acList == null) return 0;
            Object afList = fAc_a.get(acList);
            if (afList == null || !clsAf.isInstance(afList)) return 0;
            int n = fAf_b.getInt(afList);
            Object[] roles = (Object[]) fAf_a.get(afList);
            for (int i = 0; i < n && i < roles.length; i++) {
                Object rAf = fAc_a.get(roles[i]);
                if (rAf == null || !clsAf.isInstance(rAf)) continue;
                Object[] rs = (Object[]) fAf_a.get(rAf);
                String nm = extractFirstStr(rs[0]);
                int[] st = extractIntRow(rs[1]);
                int[] mt = extractIntRow(rs[2]);
                if (count > 0) sb.append(",");
                sb.append(String.format("{\"name\":\"%s\",\"lv\":%d,\"hp\":%d,\"maxHp\":%d}",
                    esc(nm), mt.length > 1 ? mt[1] : 1, st.length > 3 ? st[3] : 0, st.length > 2 ? st[2] : 0));
                count++;
            }
        } catch (Throwable ignore) {
        }
        return count;
    }

    public static void main(String[] args) throws Exception {
        System.setProperty("sun.reflect.inflationThreshold", "2147483647");
        System.setOut(new PrintStream(new FileOutputStream(FileDescriptor.out), true, "UTF-8"));
        System.setErr(new PrintStream(new FileOutputStream(FileDescriptor.err), true, "UTF-8"));

        outDir = new File(args[0]);
        outDir.mkdirs();
        String rmsMode = args.length > 5 ? args[5] : "memory";
        interactiveMode = args.length > 6 && "play".equalsIgnoreCase(args[6]);
        String winTitle = args.length > 7 ? args[7] : "Nokia E72 (320x240 • 3x Pixel-Art) — Biệt Đội Siêu Robot 3: Babylon 2026";
        if (interactiveMode) {
            stageLabel = "CHẾ ĐỘ CHƠI TRỰC TIẾP TRÊN MÀN HÌNH — Bấm phím Mũi tên / Enter / Q / E / 0-9 để điều khiển";
        }

        createLiveWindow(winTitle);

        Headless.main(new String[]{
            "--resizableDevice", args[1], args[2], "--rms", rmsMode,
            "--appclasspath", args[3], "game.GameMIDlet", "--propertiesjad", args[4]
        });

        BlockingQueue<BufferedImage> snapQueue = new ArrayBlockingQueue<>(1);
        AtomicBoolean snapReq = new AtomicBoolean(false);

        DeviceImpl.getEmulatorContext().getDisplayComponent().addDisplayRepaintListener(img -> {
            int w = img.getWidth(), h = img.getHeight();
            int[] pixels = new int[w * h];
            img.getRGB(pixels, 0, w, 0, 0, w, h);
            BufferedImage copy = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
            copy.setRGB(0, 0, w, h, pixels, 0, w);

            latestFrame = copy;
            inspectAndRefreshHud();
            if (viewportPanel != null) {
                viewportPanel.repaint();
            }
            if (snapReq.getAndSet(false)) {
                snapQueue.offer(copy);
            }
        });

        if (interactiveMode) {
            // Giữ cửa sổ mở cho người dùng chơi trực tiếp đến khi đóng cửa sổ
            while (window == null || !window.isDisplayable()) {
                Thread.sleep(100);
            }
            while (window.isVisible()) {
                Thread.sleep(250);
            }
            System.exit(0);
        }

        try {
            BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
            System.out.println("READY");
            System.out.flush();

            String line;
            while ((line = in.readLine()) != null) {
                String trimmed = line.trim();
                if (trimmed.isEmpty()) continue;
                if (trimmed.equals("QUIT")) break;
                if (trimmed.startsWith("LABEL:")) {
                    stageLabel = trimmed.substring(6).trim();
                    if (viewportPanel != null) viewportPanel.repaint();
                    System.out.println("DONE");
                    System.out.flush();
                    continue;
                }
                if (trimmed.equals("STATE")) {
                    System.out.println("STATE_JSON:" + buildLiveStateJson());
                    System.out.flush();
                    continue;
                }
                if (trimmed.equals("ANOMALIES")) {
                    System.out.println("ANOMALIES_COUNT:" + anomalyRecords.size());
                    for (String a : anomalyRecords) System.out.println("ANOMALY_ITEM:" + a);
                    System.out.flush();
                    continue;
                }

                for (String token : trimmed.split(" +")) {
                    if (token.startsWith("@")) {
                        snapReq.set(true);
                        BufferedImage out = snapQueue.poll(6, TimeUnit.SECONDS);
                        if (out == null) throw new IOException("Timeout waiting frame for " + token);
                        String pngName = token.substring(1) + ".png";
                        ImageIO.write(out, "PNG", new File(outDir, pngName));
                        lastShotBanner = "Đã chụp: " + pngName;
                        if (viewportPanel != null) viewportPanel.repaint();
                        System.out.println("SNAP_OK " + token + " " + out.getWidth() + "x" + out.getHeight());
                    } else if (token.equals("PAUSE")) {
                        MIDletAccess ma = MIDletBridge.getMIDletAccess();
                        javax.microedition.lcdui.Displayable cur = ma.getDisplayAccess().getCurrent();
                        Method hn = javax.microedition.lcdui.Canvas.class.getDeclaredMethod("hideNotify");
                        Method sn = javax.microedition.lcdui.Canvas.class.getDeclaredMethod("showNotify");
                        hn.setAccessible(true);
                        sn.setAccessible(true);
                        ma.pauseApp();
                        hn.invoke(cur);
                        Thread.sleep(160);
                        sn.invoke(cur);
                        ma.startApp();
                    } else if (token.startsWith("K:")) {
                        String[] parts = token.substring(2).split(":");
                        int k = Integer.parseInt(parts[0]);
                        int hold = parts.length > 1 ? Integer.parseInt(parts[1]) : 95;
                        DisplayAccess d = MIDletBridge.getMIDletAccess().getDisplayAccess();
                        d.keyPressed(k);
                        Thread.sleep(hold);
                        d.keyReleased(k);
                    } else if (token.startsWith("-") || token.startsWith("+")) {
                        DisplayAccess d = MIDletBridge.getMIDletAccess().getDisplayAccess();
                        int k = Integer.parseInt(token);
                        d.keyPressed(k);
                        Thread.sleep(95);
                        d.keyReleased(k);
                    } else if (!token.isEmpty()) {
                        Thread.sleep(Integer.parseInt(token));
                    }
                }
                System.out.println("DONE");
                System.out.flush();
            }
        } finally {
            if (window != null) {
                SwingUtilities.invokeLater(() -> window.dispose());
            }
            System.exit(0);
        }
    }
}
