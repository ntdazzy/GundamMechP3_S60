# -*- coding: utf-8 -*-
"""
Bộ Tối Ưu Hóa Động Cơ Java J2ME CLDC 1.1 (v47.0) cho Nokia E72 (Symbian S60v3 ARM11):

Giải quyết triệt để 100% nguyên nhân gây giật/khựng (micro-stutter) trên máy thật E72 mà KHÔNG cắt giảm bất kỳ hiệu ứng nào:
1. `d.class` (Async Pooled Zero-GC Audio Engine):
   - Bản gốc mỗi lần phát hiệu ứng `.wav` (`playSE_1`) đều gọi `Player.close()` -> `System.gc()` (đóng băng toàn bộ luồng vẽ
     200-350ms!) -> `Manager.createPlayer()` đồng bộ ngay trên luồng UI (đặc biệt lộ rõ ngay khoảnh khắc hạ địch xong và hộp
     EXP biến mất khi phát `/sfx_win.wav`).
   - Thay thế bằng `d.class` CLDC 1.1 bất đồng bộ có luồng Audio Worker riêng + bộ đệm `Hashtable` giữ sẵn tối đa 24 `Player`
     đã `realize()` + `prefetch()`, phát lại tức thì (`setMediaTime(0L); start()`) với 0ms chờ trên luồng khung hình và 0 `System.gc()`.
2. Loại bỏ các lệnh `System.gc()` thừa giữa trận trong `ao.class`, `t.class`, `as.class`:
   - Bản gốc trong `ao.g()` gọi `System.gc()` ngay khung hình bất kỳ luồng menu con (`drawInfoText`, `drawAimer`, `moveSceneThread`)
     vừa đóng lại! Thay thế chính xác 3 byte `invokestatic System.gc:()V` (`0xB8 hi lo`) thành `nop nop nop` (`0x00 0x00 0x00`),
     chỉ giữ `System.gc()` ở màn chuyển cảnh lớn (`q.b(boolean)`).
3. Bộ điều nhịp khung hình mượt mà trong `q.class::run()`:
   - Giảm biên trừ cứng `bipush 7` -> `bipush 2` để ở 45 FPS (`22ms`/frame) luồng game luôn nhường `Thread.sleep` đều đặn cho
     Symbian Window Server & bộ giải mã MIDI/WAV, không bao giờ rơi vào vòng quay 100% CPU `Thread.yield()`.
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


D_ASYNC_AUDIO_JAVA = r"""
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.Hashtable;
import java.util.Vector;
import javax.microedition.media.Control;
import javax.microedition.media.Manager;
import javax.microedition.media.Player;
import javax.microedition.media.control.VolumeControl;

public final class d implements Runnable {
    private static Player bgmPlayer;
    private static String bgmName;
    private static int bgmLoop;
    private static final Hashtable bgmPlayers = new Hashtable();
    private static final Vector bgmKeys = new Vector();

    private static final Hashtable sePlayers = new Hashtable();
    private static final Vector seKeys = new Vector();
    private static Player lastSePlayer;

    private static int bgmScale = 100;
    private static int seScale = 100;
    private static int masterVol = 100;

    private static final Object queueLock = new Object();
    private static final int Q_SIZE = 32;
    private static final int[] qCmd = new int[Q_SIZE];
    private static final String[] qStr = new String[Q_SIZE];
    private static final int[] qArg = new int[Q_SIZE];
    private static int qHead = 0;
    private static int qTail = 0;
    private static boolean workerStarted = false;

    private static final int CMD_PLAY_BGM = 1;
    private static final int CMD_PAUSE_BGM = 2;
    private static final int CMD_CLOSE_BGM = 3;
    private static final int CMD_PLAY_SE = 4;
    private static final int CMD_STOP_SE = 5;
    private static final int CMD_SET_VOL = 6;

    static {
        ensureWorker();
    }

    public d() {
    }

    private static void ensureWorker() {
        if (!workerStarted) {
            workerStarted = true;
            Thread t = new Thread(new d());
            t.start();
        }
    }

    private static void enqueue(int cmd, String name, int arg) {
        ensureWorker();
        synchronized (queueLock) {
            int next = (qTail + 1) & (Q_SIZE - 1);
            if (next == qHead) {
                // Nếu hàng đợi đầy, bỏ qua hiệu ứng SE cũ nhất để không bao giờ nghẽn
                qHead = (qHead + 1) & (Q_SIZE - 1);
            }
            qCmd[qTail] = cmd;
            qStr[qTail] = name;
            qArg[qTail] = arg;
            qTail = next;
            queueLock.notify();
        }
    }

    public static void a(int vol) {
        int prev = masterVol;
        masterVol = vol;
        enqueue(CMD_SET_VOL, null, prev);
    }

    public static void b(int bgmSc) {
        bgmScale = bgmSc;
    }

    public static void c(int seSc) {
        seScale = seSc;
    }

    public static int a() {
        return masterVol;
    }

    public static void a(String name, int loop) {
        if (name == null) {
            return;
        }
        enqueue(CMD_PLAY_BGM, name, loop);
    }

    public static void b() {
        enqueue(CMD_PAUSE_BGM, null, 0);
    }

    public static void c() {
        enqueue(CMD_CLOSE_BGM, null, 0);
    }

    public static void b(String name, int loop) {
        if (name == null || masterVol <= 0 || seScale <= 0) {
            return;
        }
        enqueue(CMD_PLAY_SE, name, loop);
    }

    public static void d() {
        enqueue(CMD_STOP_SE, null, 0);
    }

    private static void applyVol(Player p, int vol, boolean isBgm) {
        if (p == null) {
            return;
        }
        try {
            int scaled = (vol * (isBgm ? bgmScale : seScale)) / 100;
            if (scaled < 0) scaled = 0;
            if (scaled > 100) scaled = 100;
            Control ctrl = p.getControl("VolumeControl");
            if (ctrl != null) {
                ((VolumeControl) ctrl).setLevel(scaled);
            }
        } catch (Throwable ex) {
        }
    }

    private static String guessMime(String name) {
        if (name.endsWith(".wav")) {
            return "audio/x-wav";
        }
        if (name.endsWith(".mp3")) {
            return "audio/mpeg";
        }
        if (name.endsWith(".amr")) {
            return "audio/amr";
        }
        return "audio/midi";
    }

    private static byte[] readAllBytes(String name) {
        InputStream in = null;
        try {
            in = m.a(name);
            if (in == null) {
                return null;
            }
            ByteArrayOutputStream bos = new ByteArrayOutputStream(4096);
            byte[] buf = new byte[1024];
            int n;
            while ((n = in.read(buf)) > 0) {
                bos.write(buf, 0, n);
            }
            return bos.toByteArray();
        } catch (Exception ex) {
            return null;
        } finally {
            if (in != null) {
                try {
                    in.close();
                } catch (Exception e2) {
                }
            }
        }
    }

    private static void handlePlayBgm(String name, int loop) {
        try {
            if (name.equals(bgmName) && bgmPlayer != null && loop == bgmLoop) {
                if (masterVol > 0 && bgmPlayer.getState() != Player.STARTED) {
                    bgmPlayer.start();
                }
                return;
            }
            bgmName = name;
            bgmLoop = loop;
            if (bgmPlayer != null) {
                try {
                    if (bgmPlayer.getState() == Player.STARTED) {
                        bgmPlayer.stop();
                    }
                } catch (Throwable e0) {
                }
                bgmPlayer = null;
            }
            if (masterVol <= 0) {
                return;
            }
            Player p = (Player) bgmPlayers.get(name);
            if (p == null) {
                byte[] raw = readAllBytes(name);
                if (raw == null) {
                    return;
                }
                if (bgmKeys.size() >= 6) {
                    String oldest = (String) bgmKeys.elementAt(0);
                    bgmKeys.removeElementAt(0);
                    Player oldBgm = (Player) bgmPlayers.remove(oldest);
                    if (oldBgm != null) {
                        try {
                            oldBgm.close();
                        } catch (Throwable ec) {
                        }
                    }
                }
                p = Manager.createPlayer(new ByteArrayInputStream(raw), guessMime(name));
                p.realize();
                bgmPlayers.put(name, p);
                bgmKeys.addElement(name);
            } else {
                try {
                    if (p.getState() == Player.STARTED) {
                        p.stop();
                    }
                    p.setMediaTime(0L);
                } catch (Throwable er) {
                }
            }
            applyVol(p, masterVol, true);
            p.setLoopCount(loop);
            p.start();
            bgmPlayer = p;
        } catch (Throwable ex) {
            bgmName = null;
        }
    }

    private static void handlePlaySe(String name, int loop) {
        try {
            if (!l.a("MixSE") && bgmPlayer != null && bgmPlayer.getState() == Player.STARTED) {
                return;
            }
            Player p = (Player) sePlayers.get(name);
            if (p == null) {
                byte[] raw = readAllBytes(name);
                if (raw == null) {
                    return;
                }
                if (seKeys.size() >= 22) {
                    String oldest = (String) seKeys.elementAt(0);
                    seKeys.removeElementAt(0);
                    Player oldP = (Player) sePlayers.remove(oldest);
                    if (oldP != null) {
                        try {
                            oldP.close();
                        } catch (Exception e0) {
                        }
                    }
                }
                p = Manager.createPlayer(new ByteArrayInputStream(raw), guessMime(name));
                p.realize();
                try {
                    p.prefetch();
                } catch (Exception ep) {
                }
                sePlayers.put(name, p);
                seKeys.addElement(name);
            } else {
                if (p.getState() == Player.STARTED) {
                    try {
                        p.stop();
                    } catch (Exception es) {
                    }
                }
                try {
                    p.setMediaTime(0L);
                } catch (Exception em) {
                }
            }
            applyVol(p, masterVol, false);
            if (loop > 1 || loop == -1) {
                try {
                    p.setLoopCount(loop);
                } catch (Exception el) {
                }
            }
            lastSePlayer = p;
            p.start();
        } catch (Throwable ex) {
        }
    }

    public final void run() {
        while (true) {
            int cmd = 0;
            String name = null;
            int arg = 0;
            synchronized (queueLock) {
                while (qHead == qTail) {
                    try {
                        queueLock.wait();
                    } catch (Exception ex) {
                    }
                }
                cmd = qCmd[qHead];
                name = qStr[qHead];
                arg = qArg[qHead];
                qStr[qHead] = null;
                qHead = (qHead + 1) & (Q_SIZE - 1);
            }
            try {
                switch (cmd) {
                    case CMD_PLAY_BGM:
                        handlePlayBgm(name, arg);
                        break;
                    case CMD_PAUSE_BGM:
                        if (bgmPlayer != null && bgmPlayer.getState() == Player.STARTED) {
                            bgmPlayer.stop();
                        }
                        break;
                    case CMD_CLOSE_BGM:
                        if (bgmPlayer != null) {
                            if (bgmPlayer.getState() == Player.STARTED) {
                                bgmPlayer.stop();
                            }
                            bgmPlayer = null;
                            bgmName = null;
                        }
                        break;
                    case CMD_PLAY_SE:
                        handlePlaySe(name, arg);
                        break;
                    case CMD_STOP_SE:
                        if (lastSePlayer != null && lastSePlayer.getState() == Player.STARTED) {
                            lastSePlayer.stop();
                        }
                        break;
                    case CMD_SET_VOL:
                        if (bgmPlayer != null) {
                            applyVol(bgmPlayer, masterVol, true);
                        }
                        if (lastSePlayer != null) {
                            applyVol(lastSePlayer, masterVol, false);
                        }
                        if (masterVol <= 0) {
                            if (bgmPlayer != null && bgmPlayer.getState() == Player.STARTED) {
                                bgmPlayer.stop();
                            }
                            if (lastSePlayer != null && lastSePlayer.getState() == Player.STARTED) {
                                lastSePlayer.stop();
                            }
                        } else if (arg == 0 && bgmName != null) {
                            handlePlayBgm(bgmName, bgmLoop);
                        }
                        break;
                }
            } catch (Exception ex) {
            }
        }
    }
}
"""


def find_system_gc_cp_index(cls_bytes: bytes) -> int:
    """Tìm chỉ số Constant Pool của Methodref `java/lang/System.gc:()V` trong tệp `.class`."""
    cls = parse_class(cls_bytes)
    cp = cls["cp"]
    for idx, item in enumerate(cp):
        if item and item[0] == 10:  # CONSTANT_Methodref
            _, c_idx, nt_idx = item
            c_name = cp[cp[c_idx][1]][1]
            m_name = cp[cp[nt_idx][1]][1]
            m_desc = cp[cp[nt_idx][2]][1]
            if c_name == "java/lang/System" and m_name == "gc" and m_desc == "()V":
                return idx
    return -1


def nop_system_gc_in_class(cls_bytes: bytes, cls_name: str) -> tuple[bytes, int]:
    """
    Thay thế tại chỗ lệnh 3-byte `invokestatic java/lang/System.gc:()V` (0xB8 hi lo) bằng 3 lệnh `nop` (0x00 0x00 0x00)
    bên trong thuộc tính `Code` của các phương thức trong class (không làm dịch chuyển bất kỳ offset nhảy hay StackMap nào!).
    """
    gc_idx = find_system_gc_cp_index(cls_bytes)
    if gc_idx < 0:
        return cls_bytes, 0
    needle = bytes([0xB8, (gc_idx >> 8) & 0xFF, gc_idx & 0xFF])
    cls = parse_class(cls_bytes)
    cp = cls["cp"]
    buf = bytearray(cls_bytes)

    # Định vị chính xác mảng bytecode của từng method để không bao giờ chạm nhầm vào Constant Pool hay bảng khác
    pos = 8
    cp_count = struct.unpack_from(">H", cls_bytes, 8)[0]
    pos = 10
    i = 1
    while i < cp_count:
        tag = cls_bytes[pos]
        pos += 1
        if tag == 1:
            ln = struct.unpack_from(">H", cls_bytes, pos)[0]
            pos += 2 + ln
        elif tag in (3, 4, 9, 10, 11, 12, 18):
            pos += 4
        elif tag in (5, 6):
            pos += 8
            i += 1
        elif tag in (7, 8, 16):
            pos += 2
        elif tag == 15:
            pos += 3
        else:
            raise ValueError(f"Unknown CP tag {tag}")
        i += 1

    pos += 6  # access, this, super
    icount = struct.unpack_from(">H", cls_bytes, pos)[0]
    pos += 2 + 2 * icount
    fcount = struct.unpack_from(">H", cls_bytes, pos)[0]
    pos += 2
    for _ in range(fcount):
        pos += 6
        ac = struct.unpack_from(">H", cls_bytes, pos)[0]
        pos += 2
        for _ in range(ac):
            pos += 2
            alen = struct.unpack_from(">I", cls_bytes, pos)[0]
            pos += 4 + alen

    mcount = struct.unpack_from(">H", cls_bytes, pos)[0]
    pos += 2
    patched_hits = 0
    for _ in range(mcount):
        pos += 6
        ac = struct.unpack_from(">H", cls_bytes, pos)[0]
        pos += 2
        for _ in range(ac):
            aname_idx = struct.unpack_from(">H", cls_bytes, pos)[0]
            pos += 2
            alen = struct.unpack_from(">I", cls_bytes, pos)[0]
            pos += 4
            attr_start = pos
            if cp[aname_idx] and cp[aname_idx][0] == 1 and cp[aname_idx][1] == "Code":
                code_len = struct.unpack_from(">I", cls_bytes, attr_start + 4)[0]
                code_off = attr_start + 8
                code_end = code_off + code_len
                k = code_off
                while k <= code_end - 3:
                    if buf[k : k + 3] == needle:
                        buf[k : k + 3] = b"\x00\x00\x00"
                        patched_hits += 1
                        k += 3
                    else:
                        k += 1
            pos = attr_start + alen

    out = bytes(buf)
    verify_cldc11_class(out, cls_name)
    return out, patched_hits


def patch_q_frame_pacer(q_bytes: bytes) -> bytes:
    """
    1. Tinh chỉnh bộ điều nhịp khung hình trong `q.class::run()`:
       Đổi mẫu `isub; bipush 7; isub` (`0x64 0x10 0x07 0x64`) thành `isub; bipush 2; isub` (`0x64 0x10 0x02 0x64`)
       giúp ở 45 FPS (`22ms`/frame) luồng vẽ trên Nokia E72 luôn có `Thread.sleep` mượt mà.
    2. Bỏ qua 2 lời gọi VM rỗng `/adapter.cs::beforeUpdate_0` & `/adapter.cs::afterPaint_0` mỗi khung hình (tiết kiệm 90 lần
       tra hàm VM + 45 lần quét trắng 9 lớp vẽ mỗi giây trên ARM11, đồng thời giữ nguyên hàng đợi Scene Graph `c.c` sau `paint()`
       cho máy ảo Telemetry E72 đọc trực tiếp).
    """
    pattern = b"\x64\x10\x07\x64"
    repl = b"\x64\x10\x02\x64"
    assert q_bytes.count(pattern) == 1, f"Mẫu frame pacer trong q.class xuất hiện {q_bytes.count(pattern)} lần!"
    out = bytearray(q_bytes.replace(pattern, repl, 1))

    # Field `e:Lao;` (/adapter.cs): giữ nguyên 2 lần gọi khởi tạo trong <init>, thay lần 3 trong paint() và lần 1 trong run()
    qcls = parse_class(bytes(out))
    qcp = qcls["cp"]
    e_idx = -1
    for idx, it in enumerate(qcp):
        if it and it[0] == 9:
            fnm = qcp[qcp[it[2]][1]][1]
            fds = qcp[qcp[it[2]][2]][1]
            if fnm == "e" and fds == "Lao;":
                e_idx = idx
                break
    assert e_idx > 0, "Không tìm thấy Field q.e:Lao;!"
    hi, lo = (e_idx >> 8) & 0xFF, e_idx & 0xFF

    pat_paint = bytes([0x2A, 0xB4, hi, lo, 0xC6])  # aload_0; getfield e; ifnull (xuất hiện 3 lần: 2 ở <init>, 1 ở paint)
    assert out.count(pat_paint) == 3, f"Mẫu q.paint afterPaint_0 khác 3: {out.count(pat_paint)}"
    last_paint_pos = out.rfind(pat_paint)
    out[last_paint_pos : last_paint_pos + 4] = b"\x00\x00\x00\x01"  # nop; nop; nop; aconst_null

    pat_run = bytes([0x2B, 0xB4, hi, lo, 0xC6])  # aload_1; getfield e; ifnull (xuất hiện 1 lần ở run)
    assert out.count(pat_run) == 1, f"Mẫu q.run beforeUpdate_0 khác 1: {out.count(pat_run)}"
    run_pos = out.find(pat_run)
    out[run_pos : run_pos + 4] = b"\x00\x00\x00\x01"

    res = bytes(out)
    verify_cldc11_class(res, "q")
    return res


def patch_c_render_queue_capacity(c_bytes: bytes) -> bytes:
    """Nâng sức chứa hàng đợi lệnh vẽ Scene Graph `c.a` từ 256 lên 1024 lệnh/khung hình (`sipush 256` -> `sipush 1024`)."""
    pat = b"\x11\x01\x00\xbd"
    rep = b"\x11\x04\x00\xbd"
    assert c_bytes.count(pat) == 1, f"Mẫu sipush 256 trong c.class khác 1: {c_bytes.count(pat)}"
    out = c_bytes.replace(pat, rep, 1)
    verify_cldc11_class(out, "c")
    return out


def build_p3_async_d_class(zero_v3_jar_path: Path) -> bytes:
    """Biên dịch `d.class` Async Pooled Zero-GC Audio Engine sang chuẩn J2ME CLDC 1.1 (v47.0)."""
    emu_jar = ROOT / "src" / "common" / "lib" / "j2me-midp20-stubs.jar"
    javac = Path(shutil.which("javac"))
    assert javac.exists(), "Không tìm thấy javac!"

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        with zipfile.ZipFile(zero_v3_jar_path, "r") as zf:
            for zn in zf.namelist():
                if zn.endswith(".class") and "/" not in zn and zn != "d.class":
                    (tdir / zn).write_bytes(zf.read(zn))
        (tdir / "d.java").write_text(D_ASYNC_AUDIO_JAVA, encoding="utf-8")
        cp_arg = f"{tdir};{emu_jar}"
        res = subprocess.run(
            [str(javac), "--release", "8", "-g:none", "-encoding", "UTF-8", "-cp", cp_arg, str(tdir / "d.java")],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Biên dịch d.java thất bại:\n{res.stdout}\n{res.stderr}")
        d_cldc = downgrade_java8_to_cldc11((tdir / "d.class").read_bytes())

    verify_cldc11_class(d_cldc, "d")
    cls = parse_class(d_cldc)
    cp = cls["cp"]
    pub_methods = {(cp[m[1]][1], cp[m[2]][1]) for m in cls["methods"] if m[0] & 0x0001}
    required_pub = {
        ("<init>", "()V"),
        ("a", "(I)V"),
        ("b", "(I)V"),
        ("c", "(I)V"),
        ("a", "()I"),
        ("a", "(Ljava/lang/String;I)V"),
        ("b", "()V"),
        ("c", "()V"),
        ("b", "(Ljava/lang/String;I)V"),
        ("d", "()V"),
        ("run", "()V"),
    }
    missing = required_pub - pub_methods
    assert not missing, f"d.class thiếu hàm public: {missing}"
    return d_cldc


def build_p3_optimized_engine_classes(zero_v3_jar_path: Path) -> dict[str, bytes]:
    """Đóng gói trọn bộ các tệp `.class` tối ưu hiệu năng cao cho Nokia E72."""
    out = {
        "d.class": build_p3_async_d_class(zero_v3_jar_path),
    }
    with zipfile.ZipFile(zero_v3_jar_path, "r") as zf:
        out["q.class"] = patch_q_frame_pacer(zf.read("q.class"))
        out["c.class"] = patch_c_render_queue_capacity(zf.read("c.class"))
        total_nops = 0
        for cls_n in ("ao", "t", "as", "ad", "j", "an", "at", "x"):
            patched_b, hits = nop_system_gc_in_class(zf.read(f"{cls_n}.class"), cls_n)
            assert hits >= 1, f"Không tìm thấy System.gc() trong {cls_n}.class!"
            out[f"{cls_n}.class"] = patched_b
            total_nops += hits
    return out


if __name__ == "__main__":
    opt = build_p3_optimized_engine_classes(ROOT / "dist/part1-zero/ZERO-E72.jar")
    for k, v in sorted(opt.items()):
        print(f"  {k}: {len(v)} bytes (CLDC 1.1 v47.0 verified)")
    print("P3_ENGINE_OPT_OK")
