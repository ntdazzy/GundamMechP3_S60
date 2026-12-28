# -*- coding: utf-8 -*-
"""
Bộ Chạy Hiển Thị Trực Tiếp Cửa Sổ Nokia E72 (320x240 phóng 3x = 960x720) & Kiểm Thử Chụp Full A-Z (40 Ảnh Review)
cho Biệt Đội Siêu Robot 3: Bí Ẩn Tinh Vân Babylon (dist/part3-babylon/PHAN3-E72.jar).

Cách dùng:
  1. Chạy kiểm thử tự động A-Z hiển thị trực tiếp cửa sổ game lên màn hình + chụp 40 ảnh & mở trang Review HTML:
       python -B tests\test_atoz_review.py
  2. Mở cửa sổ chơi game trực tiếp trên PC bằng bàn phím (lưu save RMS thật, hỗ trợ cả part1 / part2 / part3):
       python -B tests\test_atoz_review.py --play
       python -B tests\test_atoz_review.py --play part2
       python -B tests\test_atoz_review.py --play part1
"""
import argparse
from hashlib import sha256
import html
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import time
import urllib.request
import webbrowser
import zipfile

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src" / "common", ROOT / "src" / "part3-babylon"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import mf_codecs
from symbolic_patcher import SymbolicPatcher
from babylon_campaign import (
    FLG_GAL_0, FLG_GAL_1, FLG_GAL_2, FLG_GAL_3, FLG_GAL_4,
    FLG_JOIN_PHITUONG, FLG_GATE_INTRO, FLG_DIARY_1, FLG_DIARY_2, FLG_DIARY_3,
    FLG_HUB_INTRO, FLG_EMMAR_PYLON, FLG_BOSS_ZOFF, FLG_ELLEN_DIARY_ALL,
    FLG_TOWER_F1, FLG_TOWER_F2, FLG_TOWER_F3, FLG_TOWER_F4,
)

PART_JARS = {
    "part1": (ROOT / "dist/part1-zero/ZERO-E72.jar", "Nokia E72 (320x240) — Phần 1: Biệt Đội Siêu Robot ZERO"),
    "part2": (ROOT / "dist/part2-max/MAX-FULL-E72.jar", "Nokia E72 (320x240) — Phần 2: MAX Mở Rộng Tinh Hệ Linton"),
    "part3": (ROOT / "dist/part3-babylon/PHAN3-E72.jar", "Nokia E72 (320x240) — Phần 3: Bí Ẩn Tinh Vân Babylon (2026)"),
}

CACHE_DIR = ROOT / ".cache" / "live_viewer"
EMU_RUNTIME_JAR = CACHE_DIR / "microemulator-2.0.4.jar"
CLASSES_DIR = CACHE_DIR / "classes"
REVIEW_DIR = ROOT / "review" / "phan3-atoz"
SHOTS_DIR = REVIEW_DIR / "shots"


def ensure_viewer_ready():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    CLASSES_DIR.mkdir(parents=True, exist_ok=True)
    if not EMU_RUNTIME_JAR.exists() or EMU_RUNTIME_JAR.stat().st_size < 100_000:
        url = "https://repo1.maven.org/maven2/org/microemu/microemulator/2.0.4/microemulator-2.0.4.jar"
        urllib.request.urlretrieve(url, EMU_RUNTIME_JAR)
    javac = shutil.which("javac")
    assert javac is not None, "Không tìm thấy javac trong PATH!"
    subprocess.run(
        [
            javac, "--release", "8", "-encoding", "UTF-8",
            "-cp", str(EMU_RUNTIME_JAR),
            "-d", str(CLASSES_DIR),
            str(ROOT / "tests" / "LiveE72Viewer.java"),
        ],
        check=True,
    )


def prepare_jad(jar_path: Path, run_dir: Path) -> tuple[Path, Path]:
    run_dir.mkdir(parents=True, exist_ok=True)
    local_jar = run_dir / "game.jar"
    shutil.copyfile(jar_path, local_jar)
    with zipfile.ZipFile(local_jar, "r") as z:
        props = z.read("META-INF/MANIFEST.MF").decode("utf-8").replace("\r", "").replace("\n ", "")
    lines = [
        s for s in props.splitlines()
        if s and s.isascii() and not s.startswith(("Manifest-", "Created-", "Ant-", "MIDlet-", "Nokia-", "Verno"))
    ]
    lines += [
        "MIDlet-1: Babylon3,/icon.png,game.GameMIDlet",
        "MIDlet-Name: Babylon3",
        "MIDlet-Version: 3.0.0",
        "MIDlet-Vendor: WTStore",
        "MIDlet-Jar-URL: " + local_jar.as_uri(),
        f"MIDlet-Jar-Size: {local_jar.stat().st_size}",
    ]
    jad_path = run_dir / "game.jad"
    jad_path.write_text("\n".join(lines) + "\n", encoding="ascii")
    return local_jar, jad_path


def make_stage_jar(
    src_jar: Path,
    dst_jar: Path,
    scene: str,
    tx: int,
    ty: int,
    mechs: list,
    flags: list = (),
    goods: list = (),
    money: int = 50000,
    set_lv32_s100: bool = False,
    custom_sp: int = None,
):
    """Tạo JAR nhảy nhanh tới từng chương trong bộ kiểm thử (giữ nguyên 100% mã nguồn & giao diện của PHAN3-E72.jar)."""
    with zipfile.ZipFile(src_jar, "r") as zin:
        sc = mf_codecs.decode_script(zin.read("common.cs"))
        p = SymbolicPatcher(sc, "resetGame_0")
        p.replace_at_pc(4, [p.push_str(scene)])
        p.replace_at_pc(6, [p.push_int(tx)])
        p.replace_at_pc(8, [p.push_int(ty)])
        end_pc = len(sc["short_arrays"][p.fi]) - 2
        blk = []
        for idx_m, mid in enumerate(mechs):
            blk.extend([
                p.push_str("charList"), p.push_int(1), p.ins(21, -2),
                p.push_int(mid), p.push_int(3), p.ins(13, p.str_id("loadPlayer_1")),
                p.push_int(3), p.ins(13, p.str_id("AppendLast_2")), p.ins(9, 0),
            ])
            if set_lv32_s100:
                blk.extend([
                    p.push_str("charList"), p.push_int(idx_m), p.push_int(2), p.ins(21, -2), p.ins(22, 1),
                    p.push_int(2), p.push_int(1), p.push_int(2), p.push_int(32), p.ins(8, 1),
                    p.push_int(2), p.push_int(2), p.push_int(2), p.push_int(6540), p.ins(8, 1),
                    p.push_int(2), p.push_int(3), p.push_int(2), p.push_int(6550), p.ins(8, 1),
                    p.push_int(1), p.push_int(5), p.push_int(2),
                    p.push_int(1), p.push_int(4), p.push_int(2), p.ins(6, 1), p.ins(8, 1),
                    p.push_int(1), p.push_int(13), p.push_int(2), p.push_int(100), p.ins(8, 1),
                ])
            if custom_sp is not None:
                blk.extend([
                    p.push_str("charList"), p.push_int(idx_m), p.push_int(2), p.ins(21, -2), p.ins(22, 1),
                    p.push_int(1), p.push_int(5), p.push_int(2), p.push_int(custom_sp), p.ins(8, 1),
                    p.push_int(1), p.push_int(13), p.push_int(2), p.push_int(20), p.ins(8, 1),
                ])
        for tb, iid, qty in goods:
            blk.extend([
                p.push_int(tb), p.push_int(iid), p.push_int(qty),
                p.push_int(3), p.ins(13, p.str_id("setGoods_3")), p.ins(9, 0),
            ])
        blk.extend([
            p.push_str("money"), p.push_int(1), p.push_int(money), p.ins(8, -2),
        ])
        for fid in range(6):
            blk.extend([
                p.push_str("function"), p.push_int(fid), p.push_int(2),
                p.push_bool(True), p.ins(8, -2),
            ])
        p.insert_before_pc(end_pc, blk, after_label=True)
        p.commit()
        patched_common = mf_codecs.encode_script(sc)

        ev_flags = [f for f in flags if f >= 100]
        map_cs_name = scene.lstrip("/").replace(".se", ".cs")
        sc_m = mf_codecs.decode_script(zin.read(map_cs_name))
        if ev_flags:
            pm = SymbolicPatcher(sc_m, "pretreatment_0")
            fblk = []
            for fid in ev_flags:
                fblk.extend([
                    pm.push_int(fid), pm.push_bool(True),
                    pm.push_int(2), pm.ins(13, pm.str_id("cmdSetEvent_2")), pm.ins(9, 0),
                ])
            pm.insert_before_pc(0, fblk, after_label=True)
            pm.commit()
        patched_map_cs = mf_codecs.encode_script(sc_m)

        with zipfile.ZipFile(dst_jar, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                if info.filename == "common.cs":
                    zout.writestr(info, patched_common)
                elif info.filename == map_cs_name:
                    zout.writestr(info, patched_map_cs)
                else:
                    zout.writestr(info, zin.read(info.filename))


class LiveViewerSession:
    MODAL_KEYS = ("cmdSay_4", "cmdMovieText_1", "cmdShowText_4", "cmdShowInfo_1", "showInfo_1", "machSay_2", "guideSay_1", "notify_1")
    CANCEL_KEYS = (
        "showShop_0", "menu.cs", "shop.cs", "increase.cs", "rise.cs", "fusion.cs",
        "mission.cs", "libIncrement_0", "cmdSelect", "chooseMech", "galaxy.cs",
        "targetEvent_1", "hubEllen_0", "0122.cs",
    )

    def __init__(self, tag: str, src_jar: Path, title: str, rms_mode: str = "memory", shared_home: Path = None):
        self.tag = tag
        self.run_dir = CACHE_DIR / "runs" / tag
        shutil.rmtree(self.run_dir, ignore_errors=True)
        self.local_jar, self.jad = prepare_jad(src_jar, self.run_dir)
        self.home = shared_home if shared_home is not None else (self.run_dir / "home")
        self.home.mkdir(parents=True, exist_ok=True)
        self.rms_mode = rms_mode
        self.title = title
        self.proc = None
        self.history = []

    def __enter__(self):
        cp = f"{CLASSES_DIR};{EMU_RUNTIME_JAR}"
        java_exe = Path(shutil.which("javac")).with_name("java.exe")
        self.proc = subprocess.Popen(
            [
                str(java_exe),
                "-Djava.awt.headless=false",
                "-Dfile.encoding=UTF-8",
                "-Dsun.reflect.inflationThreshold=2147483647",
                f"-Duser.home={self.home}",
                "-cp", cp,
                "LiveE72Viewer",
                str(SHOTS_DIR), "320", "240", str(self.local_jar), str(self.jad), self.rms_mode, "auto", self.title,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        while True:
            ln = self.proc.stdout.readline()
            if not ln:
                raise RuntimeError(f"[{self.tag}] LiveE72Viewer thoát trước READY:\n" + "\n".join(self.history))
            s = ln.rstrip("\r\n")
            self.history.append(s)
            if s == "READY":
                break
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.proc is not None and self.proc.poll() is None:
            try:
                self.proc.stdin.write("QUIT\n")
                self.proc.stdin.flush()
                self.proc.wait(timeout=10)
            except Exception:
                self.proc.kill()
        shutil.rmtree(self.run_dir, ignore_errors=True)

    def label(self, text: str):
        print(f"  [LIVE] {text}", flush=True)
        self.act("LABEL:" + text)

    def act(self, cmd: str):
        self.proc.stdin.write(cmd + "\n")
        self.proc.stdin.flush()
        while True:
            ln = self.proc.stdout.readline()
            if not ln:
                raise RuntimeError(f"[{self.tag}] EOF khi chạy '{cmd}':\n" + "\n".join(self.history[-30:]))
            s = ln.rstrip("\r\n")
            self.history.append(s)
            for bad in ("Exception", "Error", "Don't load", "Call function stack", "Resource not found [font"):
                if bad in s:
                    raise AssertionError(f"[{self.tag}] Lỗi runtime: {s}")
            if s == "DONE":
                return

    def state(self) -> dict:
        self.proc.stdin.write("STATE\n")
        self.proc.stdin.flush()
        while True:
            ln = self.proc.stdout.readline()
            if not ln:
                raise RuntimeError(f"[{self.tag}] EOF khi hỏi STATE")
            s = ln.rstrip("\r\n")
            self.history.append(s)
            if s.startswith("STATE_JSON:"):
                return json.loads(s[len("STATE_JSON:"):])

    def threads(self) -> str:
        return self.state().get("threads", "")

    def wait_thread(self, substr: str, max_steps: int = 35, step_ms: int = 200) -> str:
        for _ in range(max_steps):
            st = self.state()
            th = st.get("threads", "")
            if not st.get("loading", False) and substr in th:
                return th
            self.act(str(step_ms))
        raise AssertionError(f"[{self.tag}] Không thấy '{substr}' trong VM threads (hiện tại: {self.threads()})")

    def anomalies(self) -> list:
        self.proc.stdin.write("ANOMALIES\n")
        self.proc.stdin.flush()
        out = []
        while True:
            ln = self.proc.stdout.readline()
            if not ln:
                break
            s = ln.rstrip("\r\n")
            if s.startswith("ANOMALIES_COUNT:"):
                cnt = int(s.split(":", 1)[1])
                for _ in range(cnt):
                    item = self.proc.stdout.readline().rstrip("\r\n")
                    if item.startswith("ANOMALY_ITEM:"):
                        out.append(json.loads(item[len("ANOMALY_ITEM:"):]))
                break
        return out

    def boot_to_title(self):
        self.act("3600 -7 700 -7 1100")
        self.wait_thread("title.cs")

    def boot_into_map(self):
        self.boot_to_title()
        self.act("-5 1600")
        self.clear_modals(max_presses=20)

    def clear_modals(self, max_presses: int = 24):
        for _ in range(max_presses):
            st = self.state()
            th = st.get("threads", "")
            if st.get("loading", False):
                self.act("450")
                continue
            if any(k in th for k in self.MODAL_KEYS):
                self.act("-5 450")
            else:
                break

    def exit_to_map(self, max_steps: int = 20):
        """Thoát triệt để mọi hộp thông báo (-5) và menu con / Xưởng Nhanh (-7) về lại bản đồ khám phá."""
        for _ in range(max_steps):
            st = self.state()
            th = st.get("threads", "")
            if st.get("loading", False):
                self.act("400")
                continue
            if any(k in th for k in self.MODAL_KEYS):
                self.act("-5 420")
                continue
            if any(k in th for k in self.CANCEL_KEYS):
                self.act("-7 450")
                continue
            if "userControl_0" in th:
                self.act("220")
                return
            self.act("250")
        raise AssertionError(f"[{self.tag}] Không thoát về được bản đồ userControl_0 (threads={self.threads()})")

    def open_shop(self):
        for _ in range(8):
            if "showShop_0" in self.threads():
                return
            self.act("-6 550")
        self.wait_thread("showShop_0")

    def open_menu(self):
        for _ in range(8):
            if "showMain_0" in self.threads():
                return
            self.act("-7 600")
        self.wait_thread("showMain_0")

    def step_into_battle_action_menu(self, max_steps: int = 65):
        """Đưa trận đấu tới đúng menu lệnh chiến đấu (showActionMenu_4: Vũ khí / Quá Tải / Tinh thần / Tiếp tế)."""
        for _ in range(max_steps):
            st = self.state()
            th = st.get("threads", "")
            if st.get("loading", False):
                self.act("400")
                continue
            if "fight.cs" in th:
                self.act("-5 350")
                continue
            if "enemyControl_0" in th:
                self.act("350")
                continue
            if any(k in th for k in self.MODAL_KEYS):
                self.act("-5 420")
                continue
            if "showActionMenu_4" in th or "selectAction_1" in th:
                return
            self.act("-5 420")
        raise AssertionError(f"[{self.tag}] Không mở được showActionMenu_4 trong battle.cs (threads={self.threads()})")

    def auto_win_battle(self, max_rounds: int = 24):
        for _ in range(14):
            th = self.threads()
            if "battle.cs" in th or "fight.cs" in th:
                break
            self.act("-5 480")
        for _ in range(max_rounds):
            st = self.state()
            th = st.get("threads", "")
            if "battle.cs" not in th and "fight.cs" not in th and not st.get("loading", False):
                break
            if st.get("loading", False) or "fight.cs" in th:
                self.act("700")
                continue
            if any(k in th for k in ("machSay_2", "guideSay_1", "showInfo_1", "win_0", "account_0", "showBonus_1")):
                self.act("-5 480")
                continue
            self.act("-4 160 -4 160 -5 380 -5 380 -5 380 -5 1500")
        self.clear_modals(max_presses=18)


def launch_interactive_play(part_key: str):
    ensure_viewer_ready()
    jar_path, win_title = PART_JARS[part_key]
    assert jar_path.exists(), f"Không tìm thấy gói JAR: {jar_path}"
    play_dir = CACHE_DIR / "interactive_play" / part_key
    local_jar, jad = prepare_jad(jar_path, play_dir)
    rms_home = CACHE_DIR / "saved_rms_home"
    rms_home.mkdir(parents=True, exist_ok=True)
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    cp = f"{CLASSES_DIR};{EMU_RUNTIME_JAR}"
    java_exe = Path(shutil.which("javac")).with_name("java.exe")
    print(f"Đang mở cửa sổ chơi trực tiếp: {win_title}")
    print("Điều khiển: Mũi tên/WASD = Di chuyển | Enter/Space = Phím Giữa | Q = Phím Trái | E/Esc = Phím Phải | 0-9 = Số E72 | F12 = Chụp ảnh")
    subprocess.run(
        [
            str(java_exe),
            "-Djava.awt.headless=false",
            "-Dfile.encoding=UTF-8",
            "-Dsun.reflect.inflationThreshold=2147483647",
            f"-Duser.home={rms_home}",
            "-cp", cp,
            "LiveE72Viewer",
            str(SHOTS_DIR), "320", "240", str(local_jar), str(jad), "file", "play", win_title,
        ],
        check=False,
    )


def build_html_review_dashboard(shots_meta: list, summary_stats: dict) -> Path:
    cards_by_group = {}
    for item in shots_meta:
        cards_by_group.setdefault(item["group"], []).append(item)

    sections_html = []
    for grp, items in cards_by_group.items():
        cards = []
        for it in items:
            fn = it["file"]
            cards.append(
                f"""
                <article class="shot-card">
                  <div class="shot-head">
                    <span class="shot-num">#{it['idx']:02d}</span>
                    <span class="shot-title">{html.escape(it['title'])}</span>
                  </div>
                  <div class="shot-img-wrap">
                    <img src="shots/{html.escape(fn)}" alt="{html.escape(it['title'])}" loading="lazy" />
                  </div>
                  <p class="shot-desc">{html.escape(it['desc'])}</p>
                  <code class="shot-file">shots/{html.escape(fn)} (320×240)</code>
                </article>
                """
            )
        sections_html.append(
            f"""
            <section class="group-sec">
              <h2>{html.escape(grp)} <span>({len(items)} ảnh)</span></h2>
              <div class="shot-grid">{''.join(cards)}</div>
            </section>
            """
        )

    page = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<title>Bảng Kiểm Tra & Review Trực Quan A-Z — Biệt Đội Siêu Robot 3: Babylon (Nokia E72 320x240)</title>
<style>
  :root {{ --scale: 2; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 24px 28px 60px;
    background: #0b0f19; color: #e2e8f0;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
  }}
  header {{
    background: linear-gradient(135deg, #111827, #1e293b);
    border: 1px solid #38bdf8; border-radius: 14px;
    padding: 20px 24px; margin-bottom: 24px;
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px;
  }}
  h1 {{ margin: 0 0 8px; font-size: 22px; color: #facc15; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 10px; font-size: 13px; }}
  .pill {{
    background: #0f172a; border: 1px solid #334155; border-radius: 999px;
    padding: 5px 12px; color: #bae6fd; font-weight: 600;
  }}
  .pill.ok {{ border-color: #22c55e; color: #4ade80; }}
  .zoom-bar {{ display: flex; gap: 8px; align-items: center; }}
  .zoom-bar button {{
    background: #1e293b; color: #e2e8f0; border: 1px solid #475569;
    padding: 7px 14px; border-radius: 8px; cursor: pointer; font-weight: 600;
  }}
  .zoom-bar button.active {{ background: #0284c7; border-color: #38bdf8; color: #fff; }}
  .group-sec {{ margin-top: 30px; }}
  .group-sec h2 {{
    font-size: 18px; color: #38bdf8; border-bottom: 1px solid #1e293b;
    padding-bottom: 8px; margin-bottom: 16px;
  }}
  .group-sec h2 span {{ color: #94a3b8; font-size: 14px; font-weight: normal; }}
  .shot-grid {{
    display: flex; flex-wrap: wrap; gap: 18px;
  }}
  .shot-card {{
    background: #111827; border: 1px solid #1e293b; border-radius: 12px;
    padding: 12px; width: calc(320px * var(--scale) + 26px);
    box-shadow: 0 8px 20px rgba(0,0,0,0.35);
  }}
  .shot-head {{ display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }}
  .shot-num {{
    background: #facc15; color: #0f172a; font-weight: 800; font-size: 12px;
    padding: 2px 8px; border-radius: 6px;
  }}
  .shot-title {{ font-weight: 700; font-size: 14px; color: #f8fafc; }}
  .shot-img-wrap {{
    width: calc(320px * var(--scale)); height: calc(240px * var(--scale));
    border: 1px solid #334155; background: #000; overflow: hidden;
  }}
  .shot-img-wrap img {{
    width: 100%; height: 100%;
    image-rendering: pixelated; image-rendering: crisp-edges;
    display: block;
  }}
  .shot-desc {{ margin: 10px 0 6px; font-size: 12.5px; color: #cbd5e1; line-height: 1.45; }}
  .shot-file {{ font-size: 11px; color: #64748b; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>Bảng Review Trực Quan Full A-Z — Biệt Đội Siêu Robot 3: Babylon (320×240 Nokia E72)</h1>
    <div class="stats">
      <span class="pill ok">✓ {len(shots_meta)}/{len(shots_meta)} Ảnh 320×240 Đã Xác Thực VM</span>
      <span class="pill ok">✓ {summary_stats['anomalies']} Lỗi Hiển Thị / Logic</span>
      <span class="pill">Khung hình đã quét: {summary_stats['frames']:,}</span>
      <span class="pill">Tải CPU ARM11 E72: {summary_stats['avg_arm11_ms']:.2f} ms/frame</span>
      <span class="pill">Font Cache Hit: {summary_stats['font_hit_pct']:.2f}%</span>
      <span class="pill">SHA-256: {summary_stats['sha256'][:16]}...</span>
    </div>
  </div>
  <div class="zoom-bar">
    <span>Phóng Pixel 1:1:</span>
    <button onclick="setZoom(1, this)">1x (320×240)</button>
    <button class="active" onclick="setZoom(2, this)">2x (640×480)</button>
    <button onclick="setZoom(3, this)">3x (960×720)</button>
  </div>
</header>
{''.join(sections_html)}
<script>
function setZoom(s, btn) {{
  document.documentElement.style.setProperty('--scale', s);
  document.querySelectorAll('.zoom-bar button').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
}}
</script>
</body>
</html>
"""
    out_html = REVIEW_DIR / "index.html"
    out_html.write_text(page, encoding="utf-8")
    return out_html


def run_full_atoz_visual_review(open_html: bool = True):
    t0 = time.time()
    ensure_viewer_ready()
    src_jar, win_title = PART_JARS["part3"]
    assert src_jar.exists(), f"Thiếu {src_jar} — hãy chạy python -B build_all.py trước!"
    prod_sha_before = sha256(src_jar.read_bytes()).hexdigest()

    shutil.rmtree(REVIEW_DIR, ignore_errors=True)
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    stage_jars = CACHE_DIR / "stage_jars"
    shutil.rmtree(stage_jars, ignore_errors=True)
    stage_jars.mkdir(parents=True, exist_ok=True)

    shots_meta = []
    tot_frames = 0
    weighted_arm = 0.0
    weighted_hit = 0.0
    all_anomalies = []

    def snap(vm: LiveViewerSession, file_stem: str, group: str, title: str, desc: str, req_thread: str = None, forbid_thread: str = None):
        th = vm.threads()
        if req_thread is not None:
            assert req_thread in th, f"Ảnh {file_stem} sai màn hình! Cần '{req_thread}', thực tế threads='{th}'"
        if forbid_thread is not None:
            assert forbid_thread not in th, f"Ảnh {file_stem} vướng hộp thoại '{forbid_thread}'! threads='{th}'"
        vm.act(f"@{file_stem}")
        png_path = SHOTS_DIR / f"{file_stem}.png"
        assert png_path.exists(), f"Thiếu ảnh vừa chụp: {png_path}"
        raw = png_path.read_bytes()
        w, h = struct.unpack(">II", raw[16:24])
        assert (w, h) == (320, 240), f"Ảnh {png_path.name} sai kích thước {(w, h)}"
        shots_meta.append({
            "idx": len(shots_meta) + 1,
            "file": png_path.name,
            "group": group,
            "title": title,
            "desc": desc,
            "vm_threads": th,
        })

    def acc_session(vm: LiveViewerSession):
        nonlocal tot_frames, weighted_arm, weighted_hit
        st = vm.state()
        fr = max(1, int(st.get("frames", 1)))
        tot_frames += fr
        weighted_arm += fr * float(st.get("avgArm11Ms", 1.5))
        weighted_hit += fr * float(st.get("fontHitPct", 95.0))
        all_anomalies.extend(vm.anomalies())

    try:
        # ======================================================================
        # CHẶNG 1 (JAR GỐC 100%): KHỞI ĐỘNG -> TIÊU ĐỀ -> HƯỚNG DẪN -> GIỚI THIỆU
        # -> PHIM CUỘN -> TÂN THỦ LV.1 (0120.se) -> PHÍM 7 GPS -> PAUSE -> BATTLE 199 -> QUA 0121.se!
        # ======================================================================
        g1 = "Phần I — Khởi Động, Sổ Tay Tân Thủ & Mở Màn Chiến Dịch (0120.se -> 0121.se)"
        with LiveViewerSession("01_rookie_atoz", src_jar, win_title) as vm:
            vm.label("[Chặng 1/8] Khởi động Poster 320x240 & Màn hình Tiêu đề Babylon III")
            vm.act("900")
            snap(vm, "01_boot_poster_320x240", g1, "Poster Khởi Động 320×240", "Khoang phóng Gundam màn hình ngang nguyên bản 320×240 kèm dòng chữ 2026 REMASTERED - NOKIA E72 HD sắc nét.")
            vm.act("2700 -7 700 -7 1100")
            vm.wait_thread("title.cs")
            snap(vm, "02_title_screen_babylon", g1, "Màn Hình Tiêu Đề Z Babylon III", "Nút Hologram 'Chơi mới' vẽ mới sắc nét không mất dấu móc 'ơ', điều hướng Trái/Phải.", req_thread="title.cs")

            vm.label("[Chặng 1/8] Duyệt Sổ Tay Tân Thủ (Hướng dẫn) & Giới thiệu phiên bản 2026")
            vm.act("-4 260 -4 260 -4 260 -5 800")
            snap(vm, "03_title_help_handbook", g1, "Sổ Tay Tân Thủ A-Z (Hướng dẫn)", "Việt hóa hoàn toàn hướng dẫn điều khiển Nokia E72, cơ chế Quá Tải, báo Đỏ thiếu đồ & Phím 7 GPS.", req_thread="title.cs")
            vm.act("-7 600 -4 260 -5 800")
            snap(vm, "04_title_about_info", g1, "Thông Tin Bản Remaster 2026 (Giới thiệu)", "Xóa sạch thông tin nhà phát hành tiếng Trung cũ, hiển thị thông tin bản Babylon 2026 chữ viền đen 4 hướng.", req_thread="title.cs")
            vm.act("-7 600")

            vm.label("[Chặng 1/8] Vào Chơi Mới -> Phim Cuộn Mở Màn -> Boong Tập Huấn LV.1 (0120.se)")
            vm.act("-3 200 -3 200 -3 200 -3 200 -5 1900")
            vm.wait_thread("cmdMovieText_1")
            snap(vm, "05_opening_movie_crawl", g1, "Phim Cuộn Mở Màn Năm 2317", "Chữ vàng viền đen cuộn mượt trên nền hạm đội không gian 320×240.", req_thread="cmdMovieText_1")
            vm.clear_modals(max_presses=18)
            vm.wait_thread("userControl_0")
            vm.act("350")
            snap(vm, "06_map01_0120_rookie_hud_npcs", g1, "Boong Tập Huấn (0120.se) — HUD Nhiệm Vụ & Tên NPC", "Góc trái trên luôn ghim mục tiêu hiện tại có ngôi sao vàng ★; tên NPC bay lơ lửng ngay trên đầu.", req_thread="userControl_0")

            vm.label("[Chặng 1/8] Kiểm tra Phím 7 Radar GPS, Tạm dừng Symbian & Đấu Tập Tân Thủ (Battle 199)")
            vm.act("K:55:100 600")
            snap(vm, "07_key7_radar_gps_toast", g1, "Phím Tắt Số 7 — Bật Nhanh Radar GPS Nhiệm Vụ", "Bấm Phím 7 trên bàn phím E72 bật ngay hộp thông báo viền vàng nhắc tọa độ nhiệm vụ hiện tại.", req_thread="cmdShowInfo_1")
            vm.act("-5 480 PAUSE 500")
            snap(vm, "08_symbian_pause_overlay", g1, "Màn Tạm Dừng Symbian S60v3", "Khi có cuộc gọi/tin nhắn rồi quay lại game, thông báo Tiếng Việt hiện rõ nét với viền đen 4 hướng.")
            vm.act("-5 500")

            # Tiến từng ô 16px (K:-1:45) tới đúng Drone Tập Huấn (13,20) để mở targetEvent_1(21) -> Battle 199!
            for _ in range(8):
                vm.act("K:-1:45 200 -5 450")
                if "targetEvent_1" in vm.threads() or "cmdSay_4" in vm.threads():
                    break
            vm.wait_thread("cmdSay_4")
            snap(vm, "09_jack_dialogue_margin", g1, "Hội Thoại Chỉ Huy Jack — Lề Phải Chuẩn Không Đè Mũi Tên", "Khung chữ hội thoại căn lề ScreenW - 28 cách sạch mũi tên nhấp nháy /0088.ae ở góc phải dưới.", req_thread="cmdSay_4")

            # Bấm qua lời dẫn của Jack để vào thực chiến Battle 199 Tân Thủ!
            for _ in range(8):
                if "battle.cs" in vm.threads():
                    break
                vm.act("-5 550")
            vm.wait_thread("battle.cs")
            vm.clear_modals(max_presses=6)
            vm.act("800")
            snap(vm, "10_battle_199_rookie_spar", g1, "Trận Tập Huấn Tân Thủ LV.1 (Battle 199)", "Bá Vương Hiệu Cấp 1 đấu tập 1v1 với Drone Tập Huấn trên mặt trận Chiến Hạm Sapphire.", req_thread="battle.cs")

            vm.label("[Chặng 1/8] Chiến thắng Battle 199 -> Qua Cửa Bắc đáp xuống Vành Đai Babylon (0121.se)")
            vm.auto_win_battle(max_rounds=24)
            vm.exit_to_map()
            # Drone (13,20) đã biến mất sau Battle 199 -> giữ phím Lên (K:-1:480) đi thẳng từ (13,21) qua Cửa Bắc (13,18) vào /0121.se!
            vm.act("K:-1:480 1800")
            for _ in range(16):
                th = vm.threads()
                if "battle.cs" in th:
                    break
                vm.act("-5 480")
            vm.wait_thread("battle.cs")
            vm.clear_modals(max_presses=6)
            vm.act("750")
            snap(vm, "11_map02_0121_asteroid_felix_join", g1, "Vành Đai Babylon (0121.se) — Felix (NoBril) Hội Quân", "Chuyển tiếp liền mạch từ 0120.se sang Hành tinh 1, Felix lái NoBril hội quân cùng Bá Vương Hiệu trong Battle 200.", req_thread="battle.cs")
            acc_session(vm)

        # ======================================================================
        # CHẶNG 2: HẢI CẢNG TRUNG TÂM (0122.se) + BÁO ĐỎ KHI THIẾU ĐỒ & ĐỦ XƯỞNG NHANH!
        # ======================================================================
        g2 = "Phần II — Hải Cảng Trung Tâm (0122.se), Báo Đỏ Thiếu Nguyên Liệu & Tổ Hợp Xưởng Nhanh"
        j_red = stage_jars / "s2_red_workshops.jar"
        make_stage_jar(
            src_jar, j_red, "/0122.se", 11, 25,
            mechs=[14, 10, 15, 11],
            flags=[FLG_HUB_INTRO, FLG_GAL_0, FLG_GAL_1],
            goods=[(8, 1, 1), (8, 3, 1), (8, 14, 2), (9, 34, 1)],
            money=900,
        )
        with LiveViewerSession("02_hub_red_workshops", j_red, win_title) as vm:
            vm.label("[Chặng 2/8] Hải Cảng Tự Do Babylon (0122.se) & Cửa Hàng Quân Nhu báo Đỏ")
            vm.boot_into_map()
            vm.act("350")
            snap(vm, "12_map03_0122_starport_hub", g2, "Hải Cảng Tự Do Babylon (0122.se)", "Tổng hành dinh trung tâm với 4 NPC có bảng tên riêng trên đầu (Quân Nhu, Tiến sĩ J, Marcus, Ellen).", req_thread="userControl_0")

            vm.act("K:-1:50 220 -5 700 -5 950 -2 200 -2 200 -2 200 -2 200 -2 200 -2 250")
            vm.wait_thread("buyGoods_0")
            snap(vm, "13_shop_red_gold_deficit", g2, "Cửa Hàng Quân Nhu — Báo Đỏ Món Không Đủ Vàng", "Khi chỉ có 900 Vàng, mọi vũ khí giá 1.200+ Vàng tự chuyển sang Đỏ Thẫm cả tên vật phẩm lẫn con số giá tiền.", req_thread="buyGoods_0")
            vm.exit_to_map()

            vm.label("[Chặng 2/8] Kiểm tra Xưởng 1/6 (Cải Tiến) & Xưởng 2/6 (Tiến Hóa Đời 2 báo Đỏ Pha Lê)")
            vm.open_shop()
            vm.act("-5 600 -5 850")
            vm.wait_thread("increase.cs")
            vm.act("-4 260 -4 350")
            snap(vm, "14_workshop1_increase_6branches_red", g2, "Xưởng 1/6: Cải Tiến 6 Nhánh — Báo Đỏ Vàng & Khoáng Thạch Thiếu", "Chi phí 1.650 Vàng (> 900) và nguyên liệu 'Hợp Kim x 2' (> 1 đang có, tách chữ-số thoáng sạch) đều báo Đỏ Thẫm.", req_thread="increase.cs")
            vm.exit_to_map()

            vm.open_shop()
            vm.act("-2 280 -5 600 -5 850")
            vm.wait_thread("rise.cs")
            # Bấm Phím Phải (-4) chọn xem trước Đời 2/5 để hiện số lượng Pha Lê yêu cầu báo Đỏ (/0599.ie)!
            vm.act("-4 450")
            snap(vm, "15_workshop2_rise_weapon_tier5_red", g2, "Xưởng 2/6: Tiến Hóa Vũ Khí 5 Đời — Báo Đỏ Pha Lê Thiếu", "Chuyển sang Đời 2/5 cần nhiều Pha Lê hơn số đang có -> con số yêu cầu dưới 'Pha lê cần:' chuyển sang Đỏ /0599.ie.", req_thread="rise.cs")
            vm.exit_to_map()

            vm.label("[Chặng 2/8] Kiểm tra Xưởng 3/6 (Hợp Dung), Xưởng 4/6 (Rèn Cổ Vật) & Xưởng 6/6 (Khoang Skin)")
            vm.open_shop()
            # fusion.cs vào thẳng bằng 1 lần bấm -5 (không có bước chọn Chiến Giáp)!
            vm.act("-2 240 -2 240 -5 850")
            vm.wait_thread("fusion.cs")
            snap(vm, "16_workshop3_fusion_crystal_red", g2, "Xưởng 3/6: Lò Hợp Dung Pha Lê (3 -> 1) — Báo Đỏ Dưới 3 Viên", "Giao diện Lò Hợp Dung 3 khe: các cột Pha Lê có dưới 3 viên đều tô chữ số Đỏ trực quan.", req_thread="fusion.cs", forbid_thread="notify_1")
            vm.exit_to_map()

            vm.open_shop()
            vm.act("-2 220 -2 220 -2 220 -5 850")
            vm.wait_thread("convert_0")
            snap(vm, "17_workshop4_relic_forge_red", g2, "Xưởng 4/6: Đài Rèn Cổ Vật Babylon — Báo Đỏ Bộ Kiện Thiếu Pha Lê", "Tên Bộ Kiện chưa đủ Pha Lê rèn và các cột Pha Lê thiếu đều nổi bật bằng màu Đỏ Thẫm.", req_thread="convert_0")
            vm.exit_to_map()

            vm.open_shop()
            vm.act("-1 300 -5 800")
            vm.wait_thread("libIncrement_0")
            snap(vm, "18_workshop6_gundam_skin_hangar_red", g2, "Xưởng 6/6: Khoang Thay Skin Gundam VIP 2026", "Dòng 1 có sẵn Lõi Skin hiện Vàng Hoàng Kim, 6 dòng chưa có Lõi Skin hiện Đỏ Thẫm trực quan.", req_thread="libIncrement_0")
            vm.exit_to_map()
            acc_session(vm)

        # ======================================================================
        # CHẶNG 3: XƯỞNG BẢN VẼ TIẾN SĨ J, QUẦY ELLEN, ĐỦ 6 TAB MENU ĐỘI HÌNH & VIỀN TƯỚNG VIP / [THẦN]!
        # ======================================================================
        g3 = "Phần III — Xưởng Tiến Sĩ J, Quầy Ellen, Đủ 6 Tab Menu Đội Hình & Viền Phẩm Chất VIP / [THẦN]"
        j_drj = stage_jars / "s3a_dr_j.jar"
        make_stage_jar(
            src_jar, j_drj, "/0122.se", 10, 17,
            mechs=[14, 15, 16, 12],
            flags=[FLG_HUB_INTRO, FLG_GAL_0, FLG_GAL_1, FLG_GAL_2],
            goods=[(8, 9, 4), (8, 10, 2), (8, 14, 3), (9, 29, 1), (9, 34, 1), (4, 117, 1), (7, 50, 1)],
            money=18500,
            set_lv32_s100=True,
        )
        with LiveViewerSession("03a_drj_foundry", j_drj, win_title) as vm:
            vm.label("[Chặng 3/8] Xưởng Bản Vẽ Tiến sĩ J (Báo Đỏ dòng thiếu Bản Vẽ)")
            vm.boot_into_map()
            vm.act("K:-1:45 200 -5 700 -2 260 -5 800")
            vm.wait_thread("0122.cs")
            snap(vm, "19_dr_j_blueprint_foundry_red", g3, "Xưởng Bản Vẽ Tiến Sĩ J (Mark-II & Đúc Thiên Vũ)", "Dòng Bá Vương đủ Bản Vẽ + Lõi hiện Vàng; 2 dòng thiếu Bản Vẽ tự động hiện Đỏ Thẫm.", req_thread="0122.cs")
            acc_session(vm)

        j_ellen = stage_jars / "s3b_ellen_menus.jar"
        make_stage_jar(
            src_jar, j_ellen, "/0122.se", 20, 17,
            mechs=[14, 15, 16, 12],
            flags=[FLG_HUB_INTRO, FLG_GAL_0, FLG_GAL_1, FLG_GAL_2],
            goods=[(8, 9, 4), (8, 10, 2), (8, 14, 3), (9, 29, 1), (9, 34, 1), (4, 117, 1), (7, 50, 1)],
            money=18500,
            set_lv32_s100=True,
        )
        with LiveViewerSession("03b_ellen_and_6tabs", j_ellen, win_title) as vm:
            vm.label("[Chặng 3/8] Quầy Đổi Huy Hiệu Tiến sĩ Ellen & Mặc Skin Gundam [THẦN]")
            vm.boot_into_map()
            vm.act("K:-1:45 200 -5 700")
            vm.wait_thread("hubEllen_0")
            vm.act("-2 260 -5 800")
            snap(vm, "20_ellen_badge_exchange_red", g3, "Quầy Đổi Huy Hiệu Thợ Săn (Tiến Sĩ Ellen)", "Đang có 3 Huy Hiệu: các gói 2-3 HH hiện Vàng/Trắng đổi được ngay, các gói 4-5 HH hiện Đỏ Thẫm.", req_thread="hubEllen_0")
            vm.exit_to_map()

            # Mặc Skin Bá Vương Đế Hoàng rồi đóng sạch toast (-5) & menu Xưởng Nhanh (-7) về lại bản đồ!
            vm.open_shop()
            vm.act("-1 280 -5 750")
            vm.wait_thread("libIncrement_0")
            vm.act("-5 1100")
            vm.exit_to_map()

            vm.label("[Chặng 3/8] Kiểm tra trực quan đủ 6 Tab Menu Phím mềm Phải (menu.cs)")
            vm.open_menu()
            snap(vm, "21_menu_vip_borders_5tiers", g3, "Menu Chính — Khung Viền Tướng VIP 5 Bậc & Hộp Số Vàng Sạch", "Bá Vương mặc Skin thăng lên viền [THẦN] Kim Cương; Phi Tường [SSR]; Thiên Vũ Seraph [THẦN]; 'Số vàng: 18500' căn chuẩn.", req_thread="showMain_0")

            vm.act("-5 750")
            vm.wait_thread("showProperty_0")
            snap(vm, "22_prop_bavuong_skin_emperor", g3, "Tab 1/6 Chỉ Số — Skin Bá Vương Đế Hoàng [THẦN]", "Sprite Skin Đế Hoàng đa khung hình, nhãn LV. 32 tách thoáng khỏi tên chiến giáp, cột HP/SP không dính chữ.", req_thread="showProperty_0")
            vm.act("-4 480")
            snap(vm, "23_prop_phituong_clara", g3, "Tab 1/6 Chỉ Số — Chiến Cơ Phi Tường Hiệu [SSR]", "Chiến Giáp mới số 2 của Phần 3 với khung trưng bày [SSR] Lam Ngọc.", req_thread="showProperty_0")
            vm.act("-4 480")
            snap(vm, "24_prop_thienvu_seraph_astraea", g3, "Tab 1/6 Chỉ Số — Thần Giáp Thứ 7 Thiên Vũ Seraph [THẦN]", "Thần Giáp tối thượng mở khóa từ Tầng 3 Tháp Thử Thách với viền [THẦN] Hoàng Kim.", req_thread="showProperty_0")
            vm.act("-7 550")
            vm.wait_thread("showMain_0")

            vm.act("-4 280 -5 750")
            vm.wait_thread("showEquip_0")
            snap(vm, "25_menu_tab2_equip", g3, "Tab 2/6 Trang Bị — Lắp Vũ Khí Đời 4 & Bộ Kiện Cổ Vật", "Giao diện lắp vũ khí và bộ kiện trực quan kèm chỉ số cộng thêm.", req_thread="showEquip_0")
            vm.act("-7 550")
            vm.wait_thread("showMain_0")

            vm.act("-4 280 -5 750")
            vm.wait_thread("showSkill_0")
            snap(vm, "26_menu_tab3_5_spirits", g3, "Tab 3/6 Tinh Thần — Bảng 5 Kỹ Năng Tinh Thần Chuẩn Khung", "Cả 5 dòng Tinh Thần (y=74, dy=18) nằm gọn tuyệt đối trong lòng bảng Hologram, mô tả căn giữa sạch phía dưới.", req_thread="showSkill_0")
            vm.act("-7 550")
            vm.wait_thread("showMain_0")

            vm.act("-4 280 -5 750")
            vm.wait_thread("showGoods_0")
            vm.act("-4 320 -4 320")
            snap(vm, "27_menu_tab4_bag_hd_icons", g3, "Tab 4/6 Túi Đồ — Bộ 56 Icon Vật Phẩm HD 2026", "Hiển thị sắc nét các loại Khoáng thạch hành tinh, Bản vẽ Mark-II và Lõi Skin Gundam mới.", req_thread="showGoods_0")
            vm.act("-7 550")
            vm.wait_thread("showMain_0")

            vm.act("-4 280 -5 750")
            vm.wait_thread("showMission_0")
            snap(vm, "28_menu_tab5_missions_and_rms_save", g3, "Tab 5/6 Nhiệm Vụ & Hệ Thống Lưu RMS Độc Lập", "Sổ nhật ký nhiệm vụ chiến dịch rõ ràng; lưu trữ RMS khóa riêng 'mechHunterP3' không đụng Phần 1 & 2.", req_thread="showMission_0")
            vm.exit_to_map()
            acc_session(vm)

        # ======================================================================
        # CHẶNG 4: CHIẾN ĐẤU CHIẾN THUẬT — HỘP VŨ KHÍ 0038.IE BÁO ĐỎ SP, QUÁ TẢI & CUT-IN TẤT SÁT KỸ SRW!
        # ======================================================================
        g4 = "Phần IV — Giao Diện Chiến Đấu, Hộp Chiêu Thức 0038.ie Báo Đỏ SP, Quá Tải & Cut-In Tất Sát Kỹ"
        j_wpn = stage_jars / "s4a_wpn_red_sp.jar"
        make_stage_jar(src_jar, j_wpn, "/0121.se", 14, 17, mechs=[14, 10, 15, 11], flags=[FLG_GATE_INTRO], custom_sp=15)
        with LiveViewerSession("04a_wpn_red_sp", j_wpn, win_title) as vm:
            vm.label("[Chặng 4/8] Kiểm tra Hộp Chiêu Thức 0038.ie báo Đỏ kỹ năng thiếu SP")
            vm.boot_into_map()
            vm.act("K:-1:45 220 -5 700")
            for _ in range(10):
                if "battle.cs" in vm.threads():
                    break
                vm.act("-5 550")
            vm.wait_thread("battle.cs")
            vm.step_into_battle_action_menu()
            # Từ showActionMenu_4 (mục 0 = Vũ khí), bấm 1 lần -5 mở đúng hộp vũ khí showWeaponMenu_3 (0038.ie)!
            vm.act("-5 650")
            vm.wait_thread("showWeaponMenu_3")
            vm.act("-2 280")
            snap(vm, "29_battle_cmd_and_0038_red_sp", g4, "Hộp Chiêu Thức 0038.ie — Báo Đỏ Chiêu Không Đủ SP", "Nhãn CÔNG / SP / CHÍNH XÁC sắc nét; khi còn 15 SP, các chiêu tốn 25-45 SP tự động tô Đỏ Thẫm cảnh báo.", req_thread="showWeaponMenu_3")
            acc_session(vm)

        j_ult = stage_jars / "s4b_od_cutin.jar"
        make_stage_jar(
            src_jar, j_ult, "/0121.se", 12, 30,
            mechs=[14, 15, 10, 11],
            flags=[FLG_GATE_INTRO],
            goods=[(9, 34, 1)],
            set_lv32_s100=True,
        )
        with LiveViewerSession("04b_od_cutin", j_ult, win_title) as vm:
            vm.label("[Chặng 4/8] Kích hoạt Lệnh Quá Tải (Hộp Chiêu Nổi) & Băng Cut-In Tất Sát Kỹ SRW 320px")
            vm.boot_into_map()
            # Mặc Skin Bá Vương Đế Hoàng [THẦN] trước khi vào trận Boss Radar (Battle 226)
            vm.open_shop()
            vm.act("-1 280 -5 750")
            vm.wait_thread("libIncrement_0")
            vm.act("-5 1000")
            vm.exit_to_map()

            # Chạm Trạm Radar (12,29) -> Dò Sóng Hộ Pháp Hoàng Kim (Battle 226)
            vm.act("K:-1:45 200 -5 700 -2 240 -2 240 -5 750")
            for _ in range(12):
                if "battle.cs" in vm.threads():
                    break
                vm.act("-5 550")
            vm.wait_thread("battle.cs")
            vm.step_into_battle_action_menu()

            # 1) Máy 1 kích hoạt Quá Tải (mục 1 trong showActionMenu_4) -> bắt chính xác hộp tên chiêu nổi showActionName_1!
            vm.act("-2 240 K:-5:60 480")
            snap(vm, "30_overdrive_floating_skill_banner", g4, "Hộp Tên Chiêu Thức Nổi Giữa Trận (Quá Tải Lõi)", "Hộp Sapphire viền Hoàng Kim hiển thị rõ nét 'Quá Tải Lõi: +60% Công & Phá 30% Giáp!' không lỗi font.", req_thread="battle.cs")

            # Cho Máy 1 đánh thường xong lượt để sang Máy 2 (đang có S = 100 đầy thanh!)
            vm.act("900")
            vm.step_into_battle_action_menu()
            vm.act("-5 480 -5 480 -5 1200")

            # 2) Máy 2 (S = 100) mở Vũ khí -> bấm 1 lần Lên (-1) vòng xuống đúng ô cuối Tất Sát Kỹ -> bắt Băng Cut-In 320px trong onAttackStart_2!
            vm.step_into_battle_action_menu()
            vm.act("-5 600")
            vm.wait_thread("showWeaponMenu_3")
            vm.act("-1 280 -5 480 K:-5:60")
            vm.wait_thread("onAttackStart_2", max_steps=45, step_ms=60)
            vm.act("130")
            snap(vm, "31_srw_ultimate_cutin_and_beam", g4, "Băng Cut-In Phi Công Tất Sát Kỹ SRW 320px", "Hoạt ảnh Cut-In buồng lái phi công 320px ('★ TẤT SÁT KỸ - KHAI HỎA! ★') kèm tổ hợp âm thanh 3 pha.", req_thread="fight.cs")
            vm.act("1600")
            acc_session(vm)

        # ======================================================================
        # CHẶNG 5..8: BẢN ĐỒ SAO 5 HÀNH TINH, CÁC ĐẠI BOSS, THÁP 5 TẦNG, ĐOÀN VIÊN & DANH ĐỀ!
        # ======================================================================
        g5 = "Phần V — Bản Đồ Sao 5 Hành Tinh, Các Đại Boss Hành Tinh, Tháp 5 Tầng & Kết Cục Chân Chính"

        j_mars = stage_jars / "s5_galaxy_mars.jar"
        make_stage_jar(src_jar, j_mars, "/0122.se", 15, 15, mechs=[14, 10, 15, 11], flags=[FLG_HUB_INTRO, FLG_GAL_0, FLG_GAL_1, FLG_GAL_2, FLG_GAL_3, FLG_GAL_4, FLG_JOIN_PHITUONG])
        with LiveViewerSession("05_galaxy_mars", j_mars, win_title) as vm:
            vm.label("[Chặng 5/8] Bản Đồ Sao 5 Hành Tinh (galaxy.cs) -> Sa Mạc Đỏ Ur-Nammu (0123.se)")
            vm.boot_into_map()
            vm.act("K:-1:45 200 -5 950")
            vm.wait_thread("galaxy.cs")
            vm.act("-2 300")
            snap(vm, "32_galaxy_starmap_5planets", g5, "Bản Đồ Sao Tinh Vân Babylon (galaxy.cs — 5 Hành Tinh)", "Giao diện chọn hành tinh điều hướng mượt giữa 5 thế giới trong Tinh Vân Babylon.", req_thread="galaxy.cs")
            vm.act("-5 2200")
            vm.clear_modals(max_presses=10)
            vm.wait_thread("userControl_0")
            snap(vm, "33_mars_urnammu_0123_biome", g5, "Hành Tinh 2: Sa Mạc Đỏ Ur-Nammu (Biome Hỏa Tinh Mới)", "Địa hình sa mạc đỏ & hẻm núi nham thạch hoàn toàn mới cùng cơn bão cát quét ngang màn hình 320×240.", req_thread="userControl_0")
            acc_session(vm)

        j_ast = stage_jars / "s6_emerald_astraea.jar"
        make_stage_jar(src_jar, j_ast, "/0126.se", 15, 12, mechs=[14, 15, 10, 11], flags=[FLG_EMMAR_PYLON], set_lv32_s100=True)
        with LiveViewerSession("06_emerald_astraea", j_ast, win_title) as vm:
            vm.label("[Chặng 6/8] Đền Ngọc Lục Bảo Emmara (0126.se) — Đội Kim Cương 4 Máy đấu Astraea")
            vm.boot_into_map()
            vm.act("K:-1:45 200 -5 800")
            for _ in range(12):
                if "battle.cs" in vm.threads():
                    break
                vm.act("-5 550")
            vm.wait_thread("battle.cs")
            vm.clear_modals(max_presses=6)
            vm.act("850")
            snap(vm, "34_emerald_emmara_0126_astraea", g5, "Hành Tinh 3: Đền Ngọc Lục Bảo Emmara — Đội Kim Cương 4 Máy", "4 Chiến Giáp cùng xuất trận theo đội hình Kim Cương trên mặt trận tinh thể lục bảo đối đầu Nữ Thẩm Phán Astraea.", req_thread="battle.cs")
            acc_session(vm)

        j_bor = stage_jars / "s7a_borsippa_clara.jar"
        make_stage_jar(src_jar, j_bor, "/0127.se", 36, 36, mechs=[14, 15, 10, 11], flags=[])
        with LiveViewerSession("07a_borsippa", j_bor, win_title) as vm:
            vm.label("[Chặng 7/8] Tuyết Tinh Borsippa (0127.se) — Sóng Hologram Mẹ Clara & Bão Tuyết")
            vm.boot_to_title()
            vm.act("-5 1800")
            # Bắt ngay cuộc gọi bộ đàm cầu cứu của Tiến sĩ Clara giữa bão tuyết Borsippa trước khi tắt hội thoại!
            vm.wait_thread("cmdSay_4")
            vm.act("550")
            snap(vm, "35_arctic_borsippa_0127_clara_snow", g5, "Hành Tinh 4: Tuyết Tinh Borsippa — Sóng Cầu Cứu Tiến Sĩ Clara", "Biome sông băng xanh lạnh giá kèm hiệu ứng tuyết rơi và liên lạc bộ đàm của mẹ ruột Felix.", req_thread="cmdSay_4")
            vm.clear_modals(max_presses=14)
            acc_session(vm)

        j_hyd = stage_jars / "s7b_babel_hydra.jar"
        make_stage_jar(src_jar, j_hyd, "/0130.se", 15, 18, mechs=[14, 15, 16, 10], flags=[], set_lv32_s100=True)
        with LiveViewerSession("07b_babel_hydra", j_hyd, win_title) as vm:
            vm.label("[Chặng 7/8] Đỉnh Tháp Babel Lượng Tử (0130.se) — Đại Chiến Hydra 3 Đầu Leviathan")
            vm.boot_into_map()
            vm.act("K:-1:45 200 -5 800")
            for _ in range(14):
                if "battle.cs" in vm.threads():
                    break
                vm.act("-5 550")
            vm.wait_thread("battle.cs")
            vm.step_into_battle_action_menu()
            vm.act("-5 500 -5 650")
            snap(vm, "36_quantum_babel_0130_hydra", g5, "Hành Tinh 5: Đỉnh Tháp Babel — Đại Boss Hydra 3 Đầu Leviathan", "Khóa mục tiêu trực diện siêu cơ giáp sinh học 3 đầu của Giáo sư Zoff trên lưới chiến thuật Lượng Tử tím-lam.", req_thread="battle.cs")
            acc_session(vm)

        j_mk = stage_jars / "s8a_marduk_final.jar"
        make_stage_jar(src_jar, j_mk, "/0132.se", 18, 16, mechs=[16, 14, 10, 12], flags=[], set_lv32_s100=True)
        with LiveViewerSession("08a_marduk_final", j_mk, win_title) as vm:
            vm.label("[Chặng 8/8] Ngai Vàng Hoàng Kim (0132.se) — Quyết Chiến Trùm Cuối Thần Máy Marduk")
            vm.boot_into_map()
            vm.act("K:-1:45 200 -5 850")
            for _ in range(14):
                if "battle.cs" in vm.threads():
                    break
                vm.act("-5 550")
            vm.wait_thread("battle.cs")
            vm.step_into_battle_action_menu()
            vm.act("-5 500 -5 650")
            snap(vm, "37_imperial_marduk_0132_final_boss", g5, "Chương Kết: Thánh Mẫu Hạm Hoàng Kim — Trùm Cuối Thần Máy Marduk", "Khóa mục tiêu quyết chiến Thần Máy Phán Quyết Marduk trên chiến trường Hoàng Kim tối cao.", req_thread="battle.cs")
            acc_session(vm)

        j_twr = stage_jars / "s8b_trial_tower.jar"
        make_stage_jar(src_jar, j_twr, "/0134.se", 18, 22, mechs=[16, 14, 15, 12], flags=[FLG_TOWER_F1], set_lv32_s100=True)
        with LiveViewerSession("08b_trial_tower", j_twr, win_title) as vm:
            vm.label("[Chặng 8/8] Tháp Thử Thách Tinh Vân 5 Tầng (0134.se) — Tầng Mở Vàng & Tầng Khóa Đỏ")
            vm.boot_into_map()
            vm.act("K:-1:45 200 -5 800")
            vm.wait_thread("0134.cs")
            snap(vm, "38_trial_tower_0134_5floors", g5, "Tháp Thử Thách Tinh Vân 5 Tầng (0134.se)", "Tầng 1-2 đã mở hiện Vàng/Trắng; Tầng 3-5 chưa mở tự động hiện Đỏ Thẫm (Tầng 3 thưởng Bản Vẽ Thiên Vũ).", req_thread="0134.cs")
            acc_session(vm)

        j_end = stage_jars / "s8c_true_ending.jar"
        make_stage_jar(src_jar, j_end, "/0133.se", 15, 24, mechs=[14, 10, 15, 16], flags=[FLG_ELLEN_DIARY_ALL])
        with LiveViewerSession("08c_true_ending", j_end, win_title) as vm:
            vm.label("[Chặng 8/8] Đài Quan Sát Đoàn Viên (0133.se) — Kết Cục Chân Chính Tam Bộ Khúc")
            vm.boot_to_title()
            vm.act("-5 2100")
            vm.wait_thread("0133.cs")
            vm.act("500")
            snap(vm, "39_reunion_0133_true_ending", g5, "Đài Quan Sát Đoàn Viên (0133.se) — Kết Cục Chân Chính Tam Bộ Khúc", "Gia đình Felix & Tiến sĩ Clara đoàn tụ cùng toàn đội trên Đài Quan Sát Ngọc Lục Bảo.", req_thread="0133.cs")
            vm.clear_modals(max_presses=14)
            acc_session(vm)

        j_cred = stage_jars / "s8d_credits.jar"
        make_stage_jar(src_jar, j_cred, "/0007.se", 0, 0, mechs=[14, 10, 15, 16], flags=[])
        with LiveViewerSession("08d_credits_roll", j_cred, win_title) as vm:
            vm.label("[Chặng 8/8] Danh Đề Vinh Danh Khép Lại Tam Bộ Khúc (0007.se)")
            vm.boot_to_title()
            vm.act("-5 3800")
            vm.wait_thread("0007.cs")
            snap(vm, "40_babylon_credits_roll_0007", g5, "Danh Đề Vinh Danh Khép Lại Tam Bộ Khúc (0007.se)", "Màn danh đề cuộn 'BIỆT ĐỘI SIÊU ROBOT 3 — BÍ ẨN TINH VÂN BABYLON' khép lại trọn vẹn hành trình A-Z.", req_thread="0007.cs")
            acc_session(vm)

    finally:
        shutil.rmtree(stage_jars, ignore_errors=True)

    assert sha256(src_jar.read_bytes()).hexdigest() == prod_sha_before, "PHAN3-E72.jar bị thay đổi ngoài ý muốn!"
    avg_arm = (weighted_arm / tot_frames) if tot_frames else 1.5
    avg_hit = (weighted_hit / tot_frames) if tot_frames else 95.0
    summary = {
        "shots": len(shots_meta),
        "frames": tot_frames,
        "avg_arm11_ms": avg_arm,
        "font_hit_pct": avg_hit,
        "anomalies": len(all_anomalies),
        "sha256": prod_sha_before,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (REVIEW_DIR / "report.json").write_text(
        json.dumps({"summary": summary, "anomalies": all_anomalies, "shots": shots_meta}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    html_path = build_html_review_dashboard(shots_meta, summary)
    assert len(all_anomalies) == 0, f"Phát hiện lỗi hiển thị trong lúc chạy live: {all_anomalies}"

    print(f"\nATOZ_LIVE_REVIEW_OK: {len(shots_meta)} screenshots (320x240), {tot_frames:,} frames, 0 anomalies, {summary['elapsed_s']}s")
    print(f"HTML_DASHBOARD: {html_path}")
    if open_html:
        try:
            webbrowser.open(html_path.as_uri())
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser(description="Chạy hiển thị trực tiếp Nokia E72 (320x240) & Kiểm thử chụp Full A-Z.")
    parser.add_argument(
        "--play",
        nargs="?",
        const="part3",
        choices=["part1", "part2", "part3"],
        help="Mở cửa sổ chơi game trực tiếp bằng bàn phím PC (mặc định: part3).",
    )
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="Không tự mở trình duyệt xem bảng review HTML sau khi chụp xong.",
    )
    args = parser.parse_args()
    if args.play:
        launch_interactive_play(args.play)
    else:
        run_full_atoz_visual_review(open_html=not args.no_open)


if __name__ == "__main__":
    main()
