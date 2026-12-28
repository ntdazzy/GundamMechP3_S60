# -*- coding: utf-8 -*-
"""
Trình đóng gói hoàn chỉnh PHẦN 3 ĐỘC LẬP cho Nokia E72 (320x240 ngang • 45 FPS tối ưu phần cứng):
  Output: dist/part3-babylon/PHAN3-E72.jar
  MIDlet-Name: Biệt Đội Siêu Robot 3 Babylon
  MIDlet-1   : BĐSR 3 Babylon,/icon.png,game.GameMIDlet
  RMS Store  : mechHunterP3 / mechHunterP3_f (Tách biệt 100%, cài song song cùng ZERO-E72 & MAX-FULL-E72!)

Bảo vệ tuyệt đối 100% các bản JAR trước đó (kiểm chứng SHA-256 trước và sau khi đóng gói!).
Tích hợp toàn diện bản Remaster UX + Hiệu Năng + Đồ Họa + Âm Thanh 2026:
1. Tối ưu Engine J2ME phần cứng Nokia E72 (p3_engine_opt.py + p3_bitmap_font.py):
   - Luồng âm thanh nền bất đồng bộ (async worker thread + 22-slot Player cache trong d.class) -> 0 khựng khi tung chiêu / hạ địch!
   - Triệt tiêu toàn bộ lệnh System.gc() giữa trận/chuyển cảnh trong ao/t/as/ad/j.class -> 0 đơ khi tắt menu chiến đấu!
   - Bộ đệm LRU 128 khe ảnh chữ ARGB trong y.class + kerning chống dính chữ/số trong font.bin + FontSize=12 chuẩn khung 0309.ie!
   - Đưa createImage_2(/0591.ie, /0592.ie, /0599.ie) ra ngoài vòng lặp vẽ 45 FPS trong menu.cs, increase.cs, rise.cs, shop.cs, fusion.cs.
2. Đánh dấu ĐỎ THẪM ($C23 / color 23 & 31 / chữ số ảnh /0599.ie) cho MỌI vật phẩm, Vàng, Pha lê, Khoáng thạch, SP, Bản vẽ, Lõi bị thiếu!
3. Thanh HUD Nhiệm Vụ Hiện Tại luôn hiển thị góc trên màn hình + Bảng Tên NPC / Xưởng / Mỏ / Boss bay trên đầu theo camera!
4. 15 Bản đồ khám phá dùng 15 kiến trúc .se độc nhất + 8 bản đồ chiến thuật biến đổi đồng bộ theo 8 Biome hành tinh (/0601..0702.ie).
5. 20 hiệu ứng âm thanh .wav (hoạt cảnh tung chiêu 3 pha Nạp -> Lao -> Khai hỏa + Né đòn / Trúng đòn / Nổ + UI) & 5 BGM .mid.
6. Nhịp độ Tân Thủ LV.1 -> Đại Sư mượt mà, cân bằng sát thương chuẩn RPG cổ điển (0 buff x3 hay vũ khí +30.000 Công).
"""
from hashlib import sha256
from pathlib import Path
import re
import struct
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
for p in (HERE, ROOT / "src" / "common", ROOT / "src" / "common"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from mf_codecs import (
    CsFunc,
    load_font_charset,
    parse_te,
    parse_se,
    decode_script,
    encode_script,
    enc_ins,
    dec_ins,
)
from symbolic_patcher import SymbolicPatcher, JUMP_OPS
from p3_assets import build_p3_pixel_art, build_p3_tables, build_p3_tactical_battle_maps
from p3_bitmap_font import build_expanded_font_bin, build_p3_bitmap_y_class
from p3_engine_opt import build_p3_optimized_engine_classes
from p3_audio_2026 import build_all_sfx_wavs, build_remastered_midis
from p3_ui_typography_and_biomes import build_crisp_viet_ui_sheets, build_planetary_biome_tilesets
from p3_remaster_2026 import (
    GUNDAM_SKINS_2026,
    build_2026_boot_and_icon,
    build_2026_widescreen_title_assets,
    build_2026_ui_chrome_reskin,
    build_2026_vip_rarity_assets,
    build_2026_gundam_skins,
    build_2026_ultimate_fx,
)
from babylon_campaign import P3StoryEmitter, build_babylon_maps_and_scripts

SRC_ZERO_V3 = ROOT / "dist" / "part1-zero" / "ZERO-E72.jar"
SRC_MAX_V3 = ROOT / "dist" / "part2-max" / "MAX-E72.jar"
SRC_MAX_FULL = ROOT / "dist" / "part2-max" / "MAX-FULL-E72.jar"

OUT_DIR = ROOT / "dist" / "part3-babylon"
OUT_JAR = OUT_DIR / "PHAN3-E72.jar"

PROTECTED_SHA256 = {
    SRC_MAX_V3: "6acdafa2cb490ea2dcd70de8a8a418ff3dd1545fbb6d994a01264de64ad53eb4",
    SRC_ZERO_V3: "7ab4159ba35f90ab57fbe77dc9e4376b5719d5803cdd90da0d9fbb212e9403b7",
    SRC_MAX_FULL: "6f4eb4472758c97a7eb8bbe9a0202b997ac7d512984be8c492eda9a83739122d",
}


def verify_protected_jars():
    for path, exp_hash in PROTECTED_SHA256.items():
        assert path.exists(), f"Thiếu JAR gốc được bảo vệ: {path}"
        cur = sha256(path.read_bytes()).hexdigest()
        assert cur == exp_hash, f"CẢNH BÁO: {path} bị thay đổi SHA-256 ({cur} != {exp_hash})!"


def calibrate_45fps_key_repeat(raw: bytes) -> bytes:
    """
    Hiệu chuẩn độ nhạy phím bấm D-Pad phần cứng Nokia E72 ở 45 FPS (1.5x so với 30 FPS gốc):
    5 frame (167ms @ 30FPS) -> 8 frame (178ms @ 45FPS); 3 frame (100ms @ 30FPS) -> 5 frame (111ms @ 45FPS).
    """
    sc = decode_script(raw)
    changed = False
    for fi, ins in enumerate(sc["short_arrays"]):
        sa = sc["str_arrays"][fi]
        for pc, raw_op in enumerate(ins):
            op, arg = dec_ins(raw_op)
            if op == 13 and pc >= 3 and 0 <= arg < len(sa) and sa[arg] == "getKeyState_3":
                op1, a1 = dec_ins(ins[pc - 3])
                op2, a2 = dec_ins(ins[pc - 2])
                if op1 == 2 and op2 == 2 and a1 == 5 and 1 <= a2 <= 4:
                    ins[pc - 3] = enc_ins(2, (a1 * 3 + 1) // 2)
                    ins[pc - 2] = enc_ins(2, max(2, (a2 * 3 + 1) // 2))
                    changed = True
    return encode_script(sc) if changed else raw


def replace_rms_strings(raw: bytes) -> bytes:
    sc = decode_script(raw)
    rep = {"mechHunter": "mechHunterP3", "mechHunter_f": "mechHunterP3_f"}
    sc["strings"] = [rep.get(s, s) for s in sc["strings"]]
    sc["str_arrays"] = [[rep.get(s, s) for s in sa] for sa in sc["str_arrays"]]
    return encode_script(sc)


def replace_script_func(sc: dict, fn_obj: CsFunc):
    ha = fn_obj.assemble()
    sa = list(fn_obj.strs)
    ia = list(fn_obj.ints)
    for s in sa:
        if s not in sc["strings"]:
            sc["strings"].append(s)
    if fn_obj.name in sc["functions"]:
        fi = sc["functions"].index(fn_obj.name)
        sc["str_arrays"][fi] = sa
        sc["int_arrays"][fi] = ia
        sc["short_arrays"][fi] = ha
        if "str_idx_arrays" in sc:
            sc["str_idx_arrays"][fi] = [sc["strings"].index(s) for s in sa]
    else:
        sc["functions"].append(fn_obj.name)
        sc["str_arrays"].append(sa)
        sc["int_arrays"].append(ia)
        sc["short_arrays"].append(ha)
        if "str_idx_arrays" in sc:
            sc["str_idx_arrays"].append([sc["strings"].index(s) for s in sa])


# ==============================================================================
# CÁC BẢN VÁ SCRIPT HỆ THỐNG CỐT LÕI CHO PHẦN 3 BABYLON (45 FPS • E72 REMASTER)
# ==============================================================================
def patch_config_cs(raw: bytes) -> bytes:
    """
    - PerSecondFrame = 45 (nhịp 22ms mượt mà, 0 quá tải CPU ARM11 Nokia E72!)
    - EffectBuffer = 320 * 240 (hiệu ứng chuyển cảnh phủ trọn màn ngang 320x240)
    - FontSize = 12 (khớp tuyệt đối font.bin 12px -> cols=36 = 216px nằm gọn trong hộp 236px 0309.ie, 0 tràn khung!)
    - Bảng màu Hologram + đăng ký mã màu 23 (0xFF4242 Đỏ Thẫm báo thiếu đồ), 24 (0x4CFF88 Lục Bảo), 31 (0xFF4848 Đỏ thiếu SP/khóa lệnh)!
    """
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "Main_0")
    assert dec_ins(sc["short_arrays"][p.fi][6]) == (2, 30)
    assert dec_ins(sc["short_arrays"][p.fi][10]) == (2, 64)
    assert dec_ins(sc["short_arrays"][p.fi][11]) == (2, 64)
    assert dec_ins(sc["short_arrays"][p.fi][16]) == (2, 250)
    assert dec_ins(sc["short_arrays"][p.fi][24]) == (2, 16)
    p.replace_at_pc(6, [p.push_int(45)])
    p.replace_at_pc(10, [p.push_int(320)])
    p.replace_at_pc(11, [p.push_int(240)])
    p.replace_at_pc(16, [p.push_int(512)])
    p.replace_at_pc(24, [p.push_int(12)])
    p.insert_before_pc(30, [
        p.push_str("MixSE"), p.push_int(1), p.push_bool(True), p.ins(8, -2),
        p.push_str("UseSE"), p.push_int(1), p.push_bool(True), p.ins(8, -2),
    ], after_label=False)
    p.replace_at_pc(51, [p.push_int(0x5CEEFF)])  # color 21: Lam Lượng Tử
    p.replace_at_pc(56, [p.push_int(0xFFE048)])  # color 22: Vàng Hoàng Kim
    p.insert_before_pc(60, [
        p.push_int(23), p.push_int(0xFF4242), p.push_int(0), p.ins(13, p.str_id("setSysColor_2")), p.ins(9, 0),
        p.push_int(24), p.push_int(0x4CFF88), p.push_int(0), p.ins(13, p.str_id("setSysColor_2")), p.ins(9, 0),
    ], after_label=False)
    p.replace_at_pc(66, [p.push_int(0xFF4848)])  # color 31: Đỏ Thẫm báo thiếu SP / lệnh chưa khả dụng
    p.replace_at_pc(71, [p.push_int(0x38F4FF)])  # color 32: Lam Sáng dòng đang chọn
    p.replace_at_pc(81, [p.push_int(0xFFE048)])  # color 36: Vàng phẩm chất cao
    p.replace_at_pc(86, [p.push_int(0x5CEEFF)])  # color 37: Lam phẩm chất quý
    p.commit()
    return encode_script(sc)


def patch_edition_cs(raw: bytes) -> bytes:
    """Bộ nhớ đệm an toàn cho RAM thực của Nokia E72 (4MB Basic + 8MB Image) & khóa FontSize = 12."""
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "Main_0")
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][62])[1]] == "BasicMemory"
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][66])[1]] == "ImageMemory"
    assert dec_ins(sc["short_arrays"][p.fi][84]) == (2, 16)
    assert dec_ins(sc["short_arrays"][p.fi][96]) == (2, 128)
    p.replace_at_pc(64, [p.push_int(4096)])
    p.replace_at_pc(68, [p.push_int(8192)])
    p.replace_at_pc(84, [p.push_int(12)])
    p.replace_at_pc(96, [p.push_int(256)])
    p.commit()
    return encode_script(sc)


def patch_logo_cs(raw: bytes) -> bytes:
    sc = decode_script(raw)
    pb = SymbolicPatcher(sc, "drawBack_2")
    assert dec_ins(sc["short_arrays"][pb.fi][20]) == (2, 1)
    pb.replace_at_pc(20, [pb.push_int(0)])
    pb.commit()

    pl = SymbolicPatcher(sc, "loadResource_0")
    assert dec_ins(sc["short_arrays"][pl.fi][10]) == (2, 3)
    pl.replace_at_pc(10, [pl.push_int(2)])
    pl.commit()

    pm = SymbolicPatcher(sc, "Main_0")
    assert dec_ins(sc["short_arrays"][pm.fi][13]) == (2, 2)
    assert pm.sa[dec_ins(sc["short_arrays"][pm.fi][51])[1]] == "WaitFrame_1"
    pm.replace_pc_range(13, 14, [])
    pm.replace_pc_range(43, 52, [
        pm.push_int(0), pm.ins(22, 4),
        pm.lbl("L_LG_WAIT"),
        pm.ins(5, 4), pm.push_int(54), pm.ins(19, 3),
        pm.jmp(15, "L_LG_DONE"),
        pm.push_str("Act_Confirm"), pm.push_int(5), pm.ins(13, pm.str_id("getKeyState_1")),
        pm.jmp(24, "L_LG_OR"),
        pm.push_str("Act_Fire"), pm.push_int(5), pm.ins(13, pm.str_id("getKeyState_1")),
        pm.ins(19, 8),
        pm.lbl("L_LG_OR"),
        pm.jmp(15, "L_LG_STEP"),
        pm.push_int(5), pm.ins(13, pm.str_id("clearInput_0")), pm.ins(9, 0),
        pm.jmp(16, "L_LG_DONE"),
        pm.lbl("L_LG_STEP"),
        pm.push_int(5), pm.ins(13, pm.str_id("WaitFrame_0")), pm.ins(9, 0),
        pm.push_int(1), pm.push_int(11), pm.ins(11, 4),
        pm.jmp(16, "L_LG_WAIT"),
        pm.lbl("L_LG_DONE"),
    ])
    pm.commit()
    return encode_script(sc)


def patch_title_cs(raw: bytes) -> bytes:
    raw = replace_rms_strings(raw)
    sc = decode_script(raw)

    fn_bg = CsFunc("drawBackground_0", 0, 8, allowed_chars=None)
    fn_bg.call_expr("createImage_2", "/0590.ie", True)
    fn_bg.store_local(0)
    fn_bg.call_expr("createImage_2", "/0489.ie", True)
    fn_bg.store_local(1)
    fn_bg.push_str("finish"); fn_bg.push_int(1); fn_bg.emit(21, -1); fn_bg.store_local(2)
    fn_bg.push_int(0); fn_bg.store_local(3)

    lp = fn_bg.new_label("tbg_lp")
    rdy = fn_bg.new_label("tbg_rdy")
    fn_bg.mark(lp)
    fn_bg.call("setRenderLayer_1", 1)
    fn_bg.call("drawImage_5", ("LOCAL", 0), 0, 0, 0, 0)

    fn_bg.call("setColor_1", 22)
    fn_bg.push_int(36); fn_bg.push_local(3); fn_bg.push_int(3); fn_bg.emit(19, 13); fn_bg.push_int(248); fn_bg.emit(19, 16); fn_bg.emit(19, 11)
    fn_bg.push_int(16); fn_bg.push_local(3); fn_bg.push_int(5); fn_bg.emit(19, 13); fn_bg.push_int(82); fn_bg.emit(19, 16); fn_bg.emit(19, 11)
    fn_bg.push_int(2); fn_bg.push_int(2)
    fn_bg.push_int(8); fn_bg.emit(13, fn_bg.str_id("fillRect_4")); fn_bg.emit(9, 0)

    fn_bg.push_local(1); fn_bg.push_int(0); fn_bg.push_int(163)
    fn_bg.push_int(52); fn_bg.push_local(3); fn_bg.push_int(14); fn_bg.emit(19, 14); fn_bg.push_int(2); fn_bg.emit(19, 16); fn_bg.emit(19, 11)
    fn_bg.push_int(0)
    fn_bg.push_int(8); fn_bg.emit(13, fn_bg.str_id("drawImage_5")); fn_bg.emit(9, 0)

    fn_bg.push_local(3); fn_bg.push_int(5); fn_bg.emit(19, 2)
    fn_bg.emit_jmp(15, rdy)
    fn_bg.push_bool(True); fn_bg.emit(7, 2)
    fn_bg.mark(rdy)
    fn_bg.push_int(1); fn_bg.push_int(11); fn_bg.emit(11, 3)
    fn_bg.call("WaitFrame_0")
    fn_bg.emit_jmp(16, lp)
    replace_script_func(sc, fn_bg)

    pm = SymbolicPatcher(sc, "Main_0")
    assert pm.sa[dec_ins(sc["short_arrays"][pm.fi][219])[1]] == "clearInput_0"
    assert pm.sa[dec_ins(sc["short_arrays"][pm.fi][232])[1]] == "clearInput_0"
    assert pm.sa[dec_ins(sc["short_arrays"][pm.fi][246])[1]] == "clearInput_0"
    pm.insert_before_pc(218, [
        pm.push_str("/sfx_ui.wav"), pm.push_int(6), pm.ins(13, pm.str_id("playSE_1")), pm.ins(9, 0),
    ], after_label=False)
    for pc_cur in (231, 245):
        pm.insert_before_pc(pc_cur, [
            pm.push_str("/sfx_cursor.wav"), pm.push_int(6), pm.ins(13, pm.str_id("playSE_1")), pm.ins(9, 0),
        ], after_label=False)
    pm.commit()
    return encode_script(sc)


def patch_start_cs(raw: bytes) -> bytes:
    """Đăng ký dàn nhân vật Phần 3, mở rộng convertData và đường cong EXP cấp 29..99 cân bằng RPG."""
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "Main_0")

    assert p.sa[dec_ins(sc["short_arrays"][p.fi][645 - 618])[1]] == "0295"
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][519])[1]] == "increaseData"
    assert dec_ins(sc["short_arrays"][p.fi][645]) == (5, 3)
    assert dec_ins(sc["short_arrays"][p.fi][669]) == (5, 3)
    assert dec_ins(sc["short_arrays"][p.fi][731]) == (5, 3)
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][735])[1]] == "alreadyRun"

    lv_blk = [
        p.push_int(29), p.ins(22, 2),
        p.lbl("L_LVDATA_LOOP"),
        p.ins(5, 2), p.push_int(99), p.ins(19, 3),
        p.jmp(15, "L_LVDATA_CAP"),
        p.ins(5, 2), p.push_int(1), p.push_null(), p.ins(22, 1),
        p.push_int(5200), p.ins(5, 2), p.push_int(29), p.ins(19, 12), p.push_int(450), p.ins(19, 13), p.ins(19, 11), p.ins(23, 1),
        p.push_int(8), p.ins(23, 1),
        p.push_int(9), p.ins(23, 1),
        p.push_int(1), p.ins(23, 1),
        p.ins(5, 1), p.ins(8, 0),
        p.push_int(1), p.push_int(11), p.ins(11, 2),
        p.jmp(16, "L_LVDATA_LOOP"),
        p.lbl("L_LVDATA_CAP"),
    ]
    for cap_lv in (99, 100):
        lv_blk.extend([
            p.push_int(cap_lv), p.push_int(1), p.push_null(), p.ins(22, 1),
            p.push_int(999999999), p.ins(23, 1),
            p.push_int(0), p.ins(23, 1),
            p.push_int(0), p.ins(23, 1),
            p.push_int(0), p.ins(23, 1),
            p.ins(5, 1), p.ins(8, 0),
        ])
    p.insert_before_pc(519, lv_blk, after_label=False)

    p.insert_before_pc(645, [p.push_int(50), p.ins(23, 3)], after_label=False)
    p.insert_before_pc(669, [p.push_int(51), p.ins(23, 3)], after_label=False)
    p.insert_before_pc(731, [
        p.push_int(52), p.ins(23, 3),
        p.push_int(53), p.ins(23, 3),
        p.push_int(54), p.ins(23, 3),
    ], after_label=False)

    speakers = [
        ("0341", "Felix"),
        ("0342", "Karina"),
        ("0343", "Tiến sĩ J"),
        ("0344", "Tiến sĩ Clara"),
        ("0345", "Vân Phong"),
        ("0034", "Chỉ huy Jack"),
        ("0037", "Tiến sĩ Ellen"),
        ("0295", "Giáo sư Zoff"),
        ("0297", "Đô trưởng Marcus"),
        ("0298", "Thẩm phán Astraea"),
        ("0301", "Tướng Kael"),
    ]
    blk = []
    for code_s, sp_name in speakers:
        blk.extend([p.push_str(code_s), p.push_int(1), p.push_str(sp_name), p.ins(8, -2)])
    p.insert_before_pc(735, blk, after_label=False)
    p.commit()
    return encode_script(sc)


def patch_common_cs(raw: bytes) -> bytes:
    """
    1. Tách khóa lưu trữ RMS sang 'mechHunterP3' / 'mechHunterP3_f'.
    2. resetGame_0: Trò chơi mới khởi đầu tại Boong Tập Huấn Soái Hạm ('/0120.se', 13, 24, 0).
    3. loadPlayer_1: Gọi computeProperty_1(local1) ngay khi tạo Chiến Giáp.
    4. computeDamage_3: Giữ nguyên 100% công thức sát thương gốc chuẩn RPG (KHÔNG nhân x3 buff dame!).
    """
    raw = replace_rms_strings(raw)
    sc = decode_script(raw)

    p_rst = SymbolicPatcher(sc, "resetGame_0")
    assert p_rst.sa[dec_ins(sc["short_arrays"][p_rst.fi][4])[1]] == "/0015.se"
    p_rst.replace_at_pc(4, [p_rst.push_str("/0120.se")])
    p_rst.replace_at_pc(6, [p_rst.push_int(13)])
    p_rst.replace_at_pc(8, [p_rst.push_int(24)])
    p_rst.commit()

    p_lp = SymbolicPatcher(sc, "loadPlayer_1")
    assert dec_ins(sc["short_arrays"][p_lp.fi][50]) == (5, 1)
    p_lp.insert_before_pc(50, [
        p_lp.ins(5, 1),
        p_lp.push_int(5),
        p_lp.ins(13, p_lp.str_id("computeProperty_1")),
        p_lp.ins(9, 0),
    ], after_label=True)
    p_lp.commit()

    return encode_script(sc)


def build_auto_wrap_toast_func(fn_name: str) -> CsFunc:
    """Hộp thông báo tự động ngắt dòng chuẩn FontSize=12 (cols=45 -> 270px gọn trong khung 296px, 45 FPS)."""
    fn = CsFunc(fn_name, 1, 10, allowed_chars=None)
    fn.push_str("ScreenW"); fn.push_int(1); fn.emit(6, -2); fn.push_int(2); fn.emit(19, 14); fn.store_local(1)
    fn.push_str("ScreenH"); fn.push_int(1); fn.emit(6, -2); fn.push_int(2); fn.emit(19, 14); fn.push_int(8); fn.emit(19, 12); fn.store_local(2)
    fn.push_int(56); fn.store_local(3)
    fn.push_str("$A01"); fn.push_local(0); fn.emit(19, 11)
    fn.push_null()
    fn.push_int(44)
    fn.push_int(22)
    fn.push_int(10)
    fn.emit(13, fn.str_id("createTextArea_4"))
    fn.store_local(4)
    fn.call_expr("getTextLine_1", ("LOCAL", 4))
    fn.store_local(5)

    one_line_lbl = fn.new_label("toast_1line")
    w_done_lbl = fn.new_label("toast_wdone")
    fn.push_local(5); fn.push_int(1); fn.emit(19, 2)
    fn.emit_jmp(15, one_line_lbl)
    fn.push_int(296); fn.store_local(6)
    fn.emit_jmp(16, w_done_lbl)
    fn.mark(one_line_lbl)
    fn.push_int(296)
    fn.push_int(144)
    fn.call_expr("stringWidth_1", ("LOCAL", 0))
    fn.push_int(28); fn.emit(19, 11)
    fn.push_int(10); fn.emit(13, fn.str_id("max_2"))
    fn.push_int(10); fn.emit(13, fn.str_id("min_2"))
    fn.store_local(6)
    fn.mark(w_done_lbl)

    fn.push_local(5); fn.push_int(17); fn.emit(19, 13); fn.push_int(14); fn.emit(19, 11); fn.store_local(7)
    fn.push_local(2); fn.push_local(7); fn.push_int(2); fn.emit(19, 14); fn.emit(19, 12); fn.store_local(8)

    fn.push_int(0); fn.store_local(9)
    lp_lbl = fn.new_label("toast_lp")
    dn_lbl = fn.new_label("toast_dn")
    no_sk_lbl = fn.new_label("toast_noskip")
    or_lbl = fn.new_label("toast_or")
    fn.mark(lp_lbl)
    fn.push_local(9); fn.push_local(3); fn.emit(19, 3)
    fn.emit_jmp(15, dn_lbl)

    # Kiểm tra phím bỏ qua TRƯỚC khi đẩy lệnh vẽ vào hàng đợi frame hiện tại,
    # chống 100% hiện tượng bóng chữ thông báo cũ đè lên thông báo kế tiếp trong cùng 1 tick!
    fn.push_local(9); fn.push_int(6); fn.emit(19, 2)
    fn.emit_jmp(15, no_sk_lbl)
    fn.call_expr("getKeyState_1", "Act_Confirm")
    fn.emit_jmp(24, or_lbl)
    fn.call_expr("getKeyState_1", "Act_Fire")
    fn.emit(19, 8)
    fn.mark(or_lbl)
    fn.emit_jmp(15, no_sk_lbl)
    fn.call("playSE_1", "/sfx_ui.wav")
    fn.call("clearInput_0")
    fn.emit_jmp(16, dn_lbl)
    fn.mark(no_sk_lbl)

    fn.call("setRenderLayer_1", 8)
    fn.push_local(1); fn.push_local(6); fn.push_int(2); fn.emit(19, 14); fn.emit(19, 12)
    fn.push_local(8); fn.push_local(6); fn.push_local(7); fn.push_int(0); fn.push_int(220)
    fn.push_int(10); fn.emit(13, fn.str_id("maskRegion_6")); fn.emit(9, 0)

    fn.call("setColor_1", 22)
    fn.push_local(1); fn.push_local(6); fn.push_int(2); fn.emit(19, 14); fn.emit(19, 12)
    fn.push_local(8); fn.push_local(6); fn.push_int(1)
    fn.push_int(10); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)

    fn.push_local(1); fn.push_local(6); fn.push_int(2); fn.emit(19, 14); fn.emit(19, 12)
    fn.push_local(8); fn.push_local(7); fn.emit(19, 11); fn.push_int(1); fn.emit(19, 12)
    fn.push_local(6); fn.push_int(1)
    fn.push_int(10); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)

    fn.call("pushFontState_3", 22, 0, 2)
    fn.push_local(4); fn.push_int(0); fn.push_local(5); fn.push_int(3)
    fn.push_local(1)
    fn.push_local(8); fn.push_int(8); fn.emit(19, 11)
    fn.push_int(1)
    fn.push_int(10); fn.emit(13, fn.str_id("drawText_7")); fn.emit(9, 0)
    fn.call("popFontState_0")

    fn.call("WaitFrame_0")
    fn.push_int(1); fn.push_int(11); fn.emit(11, 9)
    fn.emit_jmp(16, lp_lbl)
    fn.mark(dn_lbl)
    fn.ret(None)
    return fn


def build_explore_hud_func(fn_name: str = "drawExploreHud_0") -> CsFunc:
    """
    Vẽ trực tiếp trên lớp HUD bản đồ khám phá (layer 5, chỉ chạy trong userControl_0 khi người chơi tự do di chuyển):
    1. Bảng tên bay trên đầu mọi NPC, Xưởng, Trạm Radar, Mỏ khoáng, Rương & Boss (global['npcLabels'])!
    2. Thanh Nhiệm Vụ Hiện Tại luôn hiển thị rõ ràng góc trái trên (global['curQuest'])!
    """
    fn = CsFunc(fn_name, 0, 12, allowed_chars=None)

    # --- PHẦN A: BẢNG TÊN NPC / CÔNG TRÌNH BAY TRÊN ĐẦU THEO CAMERA ---
    fn.push_str("npcLabels"); fn.push_int(1); fn.emit(6, -2); fn.store_local(0)
    skip_npcs = fn.new_label("hud_no_npcs")
    fn.push_local(0); fn.push_null(); fn.emit(19, 7)
    fn.emit_jmp(15, skip_npcs)

    fn.call_expr("Length_1", ("LOCAL", 0)); fn.store_local(1)
    fn.push_int(0); fn.store_local(2)
    lp_n = fn.new_label("hud_npc_lp")
    nx_n = fn.new_label("hud_npc_nx")
    fn.mark(lp_n)
    fn.push_local(2); fn.push_local(1); fn.emit(19, 3)
    fn.emit_jmp(15, skip_npcs)

    # local3 = local0[local2] = [ent_id, y_off, label_str, color_idx]
    fn.push_local(2); fn.push_int(1); fn.emit(6, 0); fn.store_local(3)
    fn.push_int(0); fn.push_int(1); fn.emit(6, 3)
    fn.push_int(12); fn.emit(13, fn.str_id("getSprite_1")); fn.store_local(4)
    fn.push_local(4); fn.push_null(); fn.emit(19, 7)
    fn.emit_jmp(15, nx_n)

    fn.call_expr("computeSpritePos_1", ("LOCAL", 4)); fn.store_local(5)
    fn.push_local(5); fn.push_null(); fn.emit(19, 7)
    fn.emit_jmp(15, nx_n)

    # local6 = sx = pos[0], local7 = sy = pos[1] - ent[1]
    fn.push_int(0); fn.push_int(1); fn.emit(6, 5); fn.store_local(6)
    fn.push_int(1); fn.push_int(1); fn.emit(6, 5)
    fn.push_int(1); fn.push_int(1); fn.emit(6, 3); fn.emit(19, 12); fn.store_local(7)

    # Chỉ vẽ khi sprite NPC nằm trong vùng nhìn thấy của camera (16 < sx < 304 và 22 < sy < 214)
    fn.push_local(6); fn.push_int(16); fn.emit(19, 2); fn.emit_jmp(15, nx_n)
    fn.push_local(6); fn.push_int(304); fn.emit(19, 3); fn.emit_jmp(15, nx_n)
    fn.push_local(7); fn.push_int(22); fn.emit(19, 2); fn.emit_jmp(15, nx_n)
    fn.push_local(7); fn.push_int(214); fn.emit(19, 3); fn.emit_jmp(15, nx_n)

    fn.push_int(2); fn.push_int(1); fn.emit(6, 3); fn.store_local(8)
    fn.call_expr("stringWidth_1", ("LOCAL", 8))
    fn.push_int(8); fn.emit(19, 11); fn.store_local(9)

    # Kẹp tâm bảng tên local6 vào [4 + boxW/2 .. 316 - boxW/2] để chữ không bao giờ bị cắt ngang ở mép màn hình 320x240!
    fn.push_local(9); fn.push_int(2); fn.emit(19, 14); fn.store_local(10)
    fn.push_int(316); fn.push_local(10); fn.emit(19, 12)
    fn.push_int(4); fn.push_local(10); fn.emit(19, 11)
    fn.push_local(6)
    fn.push_int(12); fn.emit(13, fn.str_id("max_2"))
    fn.push_int(12); fn.emit(13, fn.str_id("min_2"))
    fn.store_local(6)

    # Hộp nền bán trong suốt ôm gọn tên NPC
    fn.push_local(6); fn.push_local(9); fn.push_int(2); fn.emit(19, 14); fn.emit(19, 12)
    fn.push_local(7); fn.push_int(1); fn.emit(19, 12)
    fn.push_local(9); fn.push_int(14); fn.push_int(0); fn.push_int(172)
    fn.push_int(12); fn.emit(13, fn.str_id("maskRegion_6")); fn.emit(9, 0)

    # Vẽ tên NPC căn tâm có viền đen 4 hướng sắc nét (style = 2)
    fn.push_int(3); fn.push_int(1); fn.emit(6, 3)
    fn.push_int(0); fn.push_int(2)
    fn.push_int(12); fn.emit(13, fn.str_id("pushFontState_3")); fn.emit(9, 0)
    fn.push_local(8); fn.push_local(6); fn.push_local(7); fn.push_int(1)
    fn.push_int(12); fn.emit(13, fn.str_id("drawString_4")); fn.emit(9, 0)
    fn.call("popFontState_0")

    fn.mark(nx_n)
    fn.push_int(1); fn.push_int(11); fn.emit(11, 2)
    fn.emit_jmp(16, lp_n)
    fn.mark(skip_npcs)

    # --- PHẦN B: THANH NHIỆM VỤ HIỆN TẠI CỐ ĐỊNH GÓC TRÊN TRÁI (global['curQuest']) ---
    fn.push_str("curQuest"); fn.push_int(1); fn.emit(6, -2); fn.store_local(0)
    skip_q = fn.new_label("hud_no_quest")
    fn.push_local(0); fn.push_null(); fn.emit(19, 7)
    fn.emit_jmp(15, skip_q)
    fn.call_expr("Length_1", ("LOCAL", 0))
    fn.push_int(0); fn.emit(19, 2)
    fn.emit_jmp(15, skip_q)

    # local1 = min_2(312, stringWidth_1(curQuest) + 14)
    fn.push_int(312)
    fn.call_expr("stringWidth_1", ("LOCAL", 0))
    fn.push_int(14); fn.emit(19, 11)
    fn.push_int(12); fn.emit(13, fn.str_id("min_2"))
    fn.store_local(1)

    fn.call("maskRegion_6", 4, 2, ("LOCAL", 1), 16, 0, 204)
    fn.call("setColor_1", 22)
    fn.call("fillRect_4", 4, 2, 2, 16)
    fn.call("setColor_1", 21)
    fn.push_int(6); fn.push_int(17); fn.push_local(1); fn.push_int(2); fn.emit(19, 12); fn.push_int(1)
    fn.push_int(12); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)

    fn.call("pushFontState_3", 22, 0, 2)
    fn.call("drawString_4", ("LOCAL", 0), 10, 4, 0)
    fn.call("popFontState_0")

    fn.mark(skip_q)
    fn.ret(None)
    return fn


def build_find_mech_by_type_func(fn_name: str = "findMechByType_1") -> CsFunc:
    fn = CsFunc(fn_name, 1, 6, allowed_chars=None)
    for list_key in ("charList", "awayList"):
        fn.push_str(list_key); fn.push_int(1); fn.emit(6, -2); fn.store_local(1)
        null_lst = fn.new_label(f"fm_nl_{list_key[0]}")
        fn.push_local(1); fn.push_null(); fn.emit(19, 7)
        fn.emit_jmp(15, null_lst)
        fn.push_int(0); fn.store_local(2)
        lp_s = fn.new_label(f"fm_lp_{list_key[0]}")
        dn_s = fn.new_label(f"fm_dn_{list_key[0]}")
        nx_s = fn.new_label(f"fm_nx_{list_key[0]}")
        fn.mark(lp_s)
        fn.push_local(2)
        fn.call_expr("Length_1", ("LOCAL", 1))
        fn.emit(19, 3)
        fn.emit_jmp(15, dn_s)
        fn.push_local(2); fn.push_int(1); fn.emit(6, 1); fn.store_local(3)
        fn.push_int(2); fn.push_int(4); fn.push_int(2); fn.emit(6, 3)
        fn.push_local(0); fn.emit(19, 4)
        fn.emit_jmp(15, nx_s)
        fn.push_local(3)
        fn.emit(14, 0)
        fn.mark(nx_s)
        fn.push_int(1); fn.push_int(11); fn.emit(11, 2)
        fn.emit_jmp(16, lp_s)
        fn.mark(dn_s)
        fn.mark(null_lst)
    fn.ret(None)
    return fn


def build_boost_skin_stats_func(fn_name: str = "boostSkinStats_2") -> CsFunc:
    fn = CsFunc(fn_name, 2, 6, allowed_chars=None)
    e = P3StoryEmitter(fn)
    alr_bon = fn.new_label("bs_alr")
    fn.call_expr("cmdGetEvent_1", ("LOCAL", 1))
    fn.emit(18, 10)
    fn.emit_jmp(15, alr_bon)
    fn.call("cmdSetEvent_2", ("LOCAL", 1), True)
    for col_i in (2, 3, 6, 8, 9):
        fn.push_int(5); fn.push_int(col_i); fn.push_int(2)
        fn.push_int(5); fn.push_int(col_i); fn.push_int(2); fn.emit(6, 0)
        fn.push_int(8)
        fn.push_int(5); fn.push_int(col_i); fn.push_int(2); fn.emit(6, 0)
        fn.push_int(12); fn.emit(19, 13); fn.push_int(100); fn.emit(19, 14)
        fn.push_int(6); fn.emit(13, fn.str_id("max_2"))
        fn.emit(19, 11)
        fn.emit(8, 0)
    fn.mark(alr_bon)
    fn.call("computeProperty_1", ("LOCAL", 0))
    fn.push_int(1); fn.push_int(3); fn.push_int(2)
    fn.push_int(1); fn.push_int(2); fn.push_int(2); fn.emit(6, 0)
    fn.emit(8, 0)
    e.sfx("/sfx_upgrade.wav")
    e.shake(8)
    fn.ret(None)
    return fn


def build_gundam_skin_hangar_func(fn_name: str = "libIncrement_0") -> CsFunc:
    """Khoang Thay Skin Gundam VIP 2026: tự động tô ĐỎ THẪM mọi dòng Skin chưa sở hữu Lõi!"""
    fn = CsFunc(fn_name, 0, 8, allowed_chars=None)
    e = P3StoryEmitter(fn)
    e.sfx("/sfx_ui.wav")
    e.choose_checked_into(
        "Khoang Skin Gundam VIP (+12% Chỉ Số - $C23Đỏ = Chưa có Lõi$C20):",
        [
            (f"{sk['base_name']} -> {sk['skin_name']}", [("goods", 9, sk["core_item_id"], 1)], None)
            for sk in GUNDAM_SKINS_2026
        ],
        dst_local=0,
        cancelable=True,
    )

    for idx, sk in enumerate(GUNDAM_SKINS_2026):
        sk_case = e.if_param_eq(0, idx)
        end_case = fn.new_label(f"sk_end_{idx}")
        lack_core = e.if_has_qty(9, sk["core_item_id"], 1)

        fn.call_expr("findMechByType_1", sk["mech_type"])
        fn.store_local(1)

        has_role = fn.new_label(f"sk_has_role_{idx}")
        fn.push_local(1); fn.push_null(); fn.emit(19, 4)
        fn.emit_jmp(15, has_role)
        e.info(f"$C23Chiến Giáp {sk['base_name']} chưa gia nhập đội!$C20")
        fn.emit_jmp(16, end_case)

        fn.mark(has_role)
        not_wearing = fn.new_label(f"sk_equip_{idx}")
        fn.push_int(1); fn.push_int(1); fn.push_int(2); fn.emit(6, 1)
        fn.push_int(sk["ae_id"]); fn.emit(19, 4)
        fn.emit_jmp(15, not_wearing)

        e.choose_into(
            f"Đang mặc Skin VIP [THẦN]: {sk['skin_name']}",
            ["Giữ Skin Gundam VIP [THẦN]", f"Đổi về Giáp Gốc ({sk['base_name']})"],
            dst_local=2,
            cancelable=True,
        )
        rev_skip = e.if_param_eq(2, 1)
        for arr_i in (5, 1):
            fn.push_int(arr_i); fn.push_int(0); fn.push_int(2); fn.push_int(sk["orig_tok_id"]); fn.emit(8, 1)
            fn.push_int(arr_i); fn.push_int(1); fn.push_int(2); fn.push_int(sk["orig_ae_id"]); fn.emit(8, 1)
        e.sfx("/sfx_ui.wav")
        e.info(f"Đã chuyển {sk['base_name']} về Giáp Gốc (vẫn giữ +12% chỉ số cộng hưởng)!")
        fn.mark(rev_skip)
        fn.emit_jmp(16, end_case)

        fn.mark(not_wearing)
        for arr_i in (5, 1):
            fn.push_int(arr_i); fn.push_int(0); fn.push_int(2); fn.push_int(sk["tok_id"]); fn.emit(8, 1)
            fn.push_int(arr_i); fn.push_int(1); fn.push_int(2); fn.push_int(sk["ae_id"]); fn.emit(8, 1)
        fn.call("boostSkinStats_2", ("LOCAL", 1), 740 + idx)
        e.info(f"KÍCH HOẠT SKIN VIP [THẦN]: {sk['skin_name']}! (+12% Chỉ Số & Khung Viền Hoàng Kim!)")
        fn.emit_jmp(16, end_case)

        fn.mark(lack_core)
        e.info(f"$C23Chưa có [{sk['core_name']}]!$C20 Hạ Đại Boss hành tinh, vượt Tháp Thử Thách hoặc đổi tại Quầy Ellen!")
        fn.mark(end_case)
        fn.mark(sk_case)

    fn.ret(None)
    return fn


def patch_story_cs(raw: bytes) -> bytes:
    """
    1. cmdJoinChar_1: sửa lỗi gốc (5,1) -> (20,1).
    2. userControl_0: thay thanh chữ chạy cũ bị trôi khuất bằng drawExploreHud_0() hiển thị cố định Nhiệm Vụ Hiện Tại + Tên NPC trên đầu!
    3. cmdSay_4, cmdMovieText_1, cmdShowText_5: bọc viền đen 4 hướng sắc nét (style=2) cho 100% lời thoại & phụ đề!
    4. cmdChoose_3: cuộn 4 dòng, hỗ trợ tiền tố '!' tự động tô ĐỎ THẪM (color 23) các mục thiếu đồ + âm thanh cursor/cancel/confirm!
    5. cmdShowConnect_1 & showShop_0: tích hợp âm thanh bộ đàm /sfx_radio.wav & điều hướng menu Xưởng Nhanh!
    """
    sc = decode_script(raw)

    # 1. cmdJoinChar_1
    p = SymbolicPatcher(sc, "cmdJoinChar_1")
    assert dec_ins(sc["short_arrays"][p.fi][24]) == (5, 1)
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][27])[1]] == "Remove_2"
    p.replace_at_pc(24, [p.ins(20, 1)])
    p.commit()

    # 2. userControl_0: gắn drawExploreHud_0() thay thế dải chữ chạy cũ PC_429..490 + phát SFX mở menu
    puc = SymbolicPatcher(sc, "userControl_0")
    assert puc.sa[dec_ins(sc["short_arrays"][puc.fi][427])[1]] == "setRenderLayer_1"
    assert puc.sa[dec_ins(sc["short_arrays"][puc.fi][492])[1]] == "hasIncrement_0"
    assert puc.sa[dec_ins(sc["short_arrays"][puc.fi][92])[1]] == "showShop_0"
    assert puc.sa[dec_ins(sc["short_arrays"][puc.fi][148])[1]] == "enterScript_1"
    puc.insert_before_pc(91, [
        puc.push_str("/sfx_ui.wav"), puc.push_int(23), puc.ins(13, puc.str_id("playSE_1")), puc.ins(9, 0),
    ], after_label=False)
    puc.insert_before_pc(142, [
        puc.push_str("/sfx_ui.wav"), puc.push_int(23), puc.ins(13, puc.str_id("playSE_1")), puc.ins(9, 0),
    ], after_label=False)
    # Phím 7 (Key_Num7): trên các bản đồ Phần 3 (MainMap == null), bật nhanh hộp Radar Định Vị Nhiệm Vụ Hiện Tại!
    assert dec_ins(sc["short_arrays"][puc.fi][252])[0] == 15
    puc.replace_at_pc(252, [
        puc.jmp(15, "L_NUM7_RADAR"),
    ])
    puc.insert_before_pc(257, [
        puc.jmp(16, "L_NUM7_DONE"),
        puc.lbl("L_NUM7_RADAR"),
        puc.push_str("/sfx_ui.wav"), puc.push_int(23), puc.ins(13, puc.str_id("playSE_1")), puc.ins(9, 0),
        puc.push_str("curQuest"), puc.push_int(1), puc.ins(6, -2),
        puc.push_int(23), puc.ins(13, puc.str_id("cmdShowInfo_1")), puc.ins(9, 0),
        puc.lbl("L_NUM7_DONE"),
    ], after_label=False)
    puc.replace_pc_range(429, 490, [
        puc.push_int(24), puc.ins(13, puc.str_id("drawExploreHud_0")), puc.ins(9, 0),
    ])
    puc.commit()

    # 3. cmdSay_4: lề phải 28px (cols=48 -> 288px, không bao giờ đè mũi tên xanh /0088.ae tại x=306..318!) + viền đen 4 hướng sắc nét
    psay = SymbolicPatcher(sc, "cmdSay_4")
    assert psay.sa[dec_ins(sc["short_arrays"][psay.fi][46])[1]] == "FontSize"
    assert dec_ins(sc["short_arrays"][psay.fi][48]) == (6, -2)
    assert dec_ins(sc["short_arrays"][psay.fi][106]) == (2, -1)
    assert dec_ins(sc["short_arrays"][psay.fi][107]) == (2, -1)
    assert psay.sa[dec_ins(sc["short_arrays"][psay.fi][154])[1]] == "drawText_7"
    psay.replace_pc_range(46, 48, [psay.push_int(28)])
    psay.replace_at_pc(106, [psay.push_int(0)])
    psay.replace_at_pc(107, [psay.push_int(2)])
    psay.insert_before_pc(144, [
        psay.push_int(20), psay.push_int(0), psay.push_int(2),
        psay.push_int(13), psay.ins(13, psay.str_id("pushFontState_3")), psay.ins(9, 0),
    ], after_label=False)
    psay.insert_before_pc(156, [
        psay.push_int(13), psay.ins(13, psay.str_id("popFontState_0")), psay.ins(9, 0),
    ], after_label=False)
    psay.commit()

    # 3b. drawPlace_4: nâng lên Layer 7 (tách khỏi bảng tên NPC trên Layer 5) + bọc viền đen 4 hướng sắc nét
    ppl = SymbolicPatcher(sc, "drawPlace_4")
    assert dec_ins(sc["short_arrays"][ppl.fi][4]) == (2, 5)
    assert dec_ins(sc["short_arrays"][ppl.fi][18]) == (2, -1)
    assert dec_ins(sc["short_arrays"][ppl.fi][19]) == (2, -1)
    ppl.replace_at_pc(4, [ppl.push_int(7)])
    ppl.replace_at_pc(18, [ppl.push_int(0)])
    ppl.replace_at_pc(19, [ppl.push_int(2)])
    ppl.commit()

    # 4. cmdShowConnect_1: âm thanh bộ đàm liên lạc Hologram (/sfx_radio.wav)
    pcon = SymbolicPatcher(sc, "cmdShowConnect_1")
    assert pcon.sa[dec_ins(sc["short_arrays"][pcon.fi][20])[1]] == "DaemonThread_2"
    pcon.insert_before_pc(13, [
        pcon.push_str("/sfx_radio.wav"), pcon.push_int(3), pcon.ins(13, pcon.str_id("playSE_1")), pcon.ins(9, 0),
    ], after_label=True)
    pcon.commit()

    # 5. cmdMovieText_1
    pmv = SymbolicPatcher(sc, "cmdMovieText_1")
    assert pmv.sa[dec_ins(sc["short_arrays"][pmv.fi][34])[1]] == "setRenderLayer_1"
    assert pmv.sa[dec_ins(sc["short_arrays"][pmv.fi][46])[1]] == "drawText_7"
    pmv.insert_before_pc(32, [
        pmv.push_int(5), pmv.push_int(9), pmv.ins(13, pmv.str_id("setRenderLayer_1")), pmv.ins(9, 0),
        pmv.push_int(0), pmv.push_int(9), pmv.ins(13, pmv.str_id("setColor_1")), pmv.ins(9, 0),
        pmv.push_int(0), pmv.push_int(0), pmv.ins(5, 1), pmv.ins(5, 2),
        pmv.push_int(9), pmv.ins(13, pmv.str_id("fillRect_4")), pmv.ins(9, 0),
    ], after_label=True)
    pmv.insert_before_pc(36, [
        pmv.push_int(20), pmv.push_int(0), pmv.push_int(2),
        pmv.push_int(10), pmv.ins(13, pmv.str_id("pushFontState_3")), pmv.ins(9, 0),
    ], after_label=False)
    pmv.insert_before_pc(48, [
        pmv.push_int(10), pmv.ins(13, pmv.str_id("popFontState_0")), pmv.ins(9, 0),
        pmv.push_str("Act_Confirm"), pmv.push_int(10), pmv.ins(13, pmv.str_id("getKeyState_1")),
        pmv.jmp(24, "L_MV_OR"),
        pmv.push_str("Act_Fire"), pmv.push_int(10), pmv.ins(13, pmv.str_id("getKeyState_1")),
        pmv.ins(19, 8),
        pmv.lbl("L_MV_OR"),
        pmv.jmp(15, "L_MV_CONT"),
        pmv.push_int(10), pmv.ins(13, pmv.str_id("clearInput_0")), pmv.ins(9, 0),
        pmv.jmp(16, "PC_70"),
        pmv.lbl("L_MV_CONT"),
    ], after_label=False)
    pmv.commit()

    # 6. cmdShowText_5
    ptx = SymbolicPatcher(sc, "cmdShowText_5")
    assert ptx.sa[dec_ins(sc["short_arrays"][ptx.fi][64])[1]] == "drawText_7"
    ptx.insert_before_pc(56, [
        ptx.push_int(10),
        ptx.ins(5, 10), ptx.push_int(8), ptx.ins(19, 12),
        ptx.ins(5, 9), ptx.push_int(2), ptx.ins(19, 13), ptx.push_int(20), ptx.ins(19, 12),
        ptx.ins(5, 6), ptx.push_int(20), ptx.ins(19, 13), ptx.push_int(14), ptx.ins(19, 11),
        ptx.push_int(0), ptx.push_int(210),
        ptx.push_int(12), ptx.ins(13, ptx.str_id("maskRegion_6")), ptx.ins(9, 0),
        ptx.push_int(22), ptx.push_int(0), ptx.push_int(2),
        ptx.push_int(12), ptx.ins(13, ptx.str_id("pushFontState_3")), ptx.ins(9, 0),
    ], after_label=False)
    ptx.insert_before_pc(66, [
        ptx.push_int(12), ptx.ins(13, ptx.str_id("popFontState_0")), ptx.ins(9, 0),
        ptx.push_str("Act_Confirm"), ptx.push_int(12), ptx.ins(13, ptx.str_id("getKeyState_1")),
        ptx.jmp(24, "L_TX_OR"),
        ptx.push_str("Act_Fire"), ptx.push_int(12), ptx.ins(13, ptx.str_id("getKeyState_1")),
        ptx.ins(19, 8),
        ptx.lbl("L_TX_OR"),
        ptx.jmp(15, "L_TX_CONT"),
        ptx.push_int(12), ptx.ins(13, ptx.str_id("clearInput_0")), ptx.ins(9, 0),
        ptx.jmp(16, "PC_87"),
        ptx.lbl("L_TX_CONT"),
    ], after_label=False)
    ptx.commit()

    # 7. cmdChoose_3: cuộn 4 dòng + tiền tố '!' tô ĐỎ THẪM (color 23) + viền đen 4 hướng + SFX điều hướng!
    pch = SymbolicPatcher(sc, "cmdChoose_3")
    assert dec_ins(sc["short_arrays"][pch.fi][122]) == (2, -1)
    assert dec_ins(sc["short_arrays"][pch.fi][123]) == (2, -1)
    assert dec_ins(sc["short_arrays"][pch.fi][134]) == (5, 10)
    assert dec_ins(sc["short_arrays"][pch.fi][137]) == (5, 16)
    assert dec_ins(sc["short_arrays"][pch.fi][146]) == (2, 17)
    assert dec_ins(sc["short_arrays"][pch.fi][149]) == (5, 16)
    assert pch.sa[dec_ins(sc["short_arrays"][pch.fi][158])[1]] == "drawString_4"
    assert pch.sa[dec_ins(sc["short_arrays"][pch.fi][168])[1]] == "popFontState_0"

    # Tiêu đề hộp chọn cũng bọc viền đen 4 hướng sắc nét
    pch.insert_before_pc(101, [
        pch.push_int(20), pch.push_int(0), pch.push_int(2),
        pch.push_int(17), pch.ins(13, pch.str_id("pushFontState_3")), pch.ins(9, 0),
    ], after_label=False)
    pch.insert_before_pc(113, [
        pch.push_int(17), pch.ins(13, pch.str_id("popFontState_0")), pch.ins(9, 0),
    ], after_label=False)
    pch.replace_at_pc(122, [pch.push_int(0)])
    pch.replace_at_pc(123, [pch.push_int(2)])

    pch.insert_before_pc(131, [
        pch.push_int(0), pch.ins(22, 17),
        pch.ins(5, 14), pch.push_int(3), pch.ins(19, 2),
        pch.jmp(15, "L_CH_NO_OFF"),
        pch.ins(5, 14), pch.push_int(3), pch.ins(19, 12), pch.ins(7, 17),
        pch.lbl("L_CH_NO_OFF"),
        pch.push_int(4), pch.ins(5, 10), pch.push_int(18), pch.ins(13, pch.str_id("min_2")), pch.ins(22, 18),
    ], after_label=False)
    pch.replace_at_pc(134, [pch.ins(5, 18)])
    pch.insert_before_pc(137, [
        pch.ins(5, 17), pch.ins(5, 16), pch.ins(19, 11), pch.ins(22, 19),
    ], after_label=True)
    pch.replace_at_pc(137, [pch.ins(5, 19)])
    pch.replace_at_pc(146, [pch.push_int(22)])

    # Thay đoạn vẽ chuỗi lựa chọn PC_149..159: nếu chuỗi bắt đầu bằng '!' -> cắt '!' & vẽ ĐỎ THẪM (color 23)!
    pch.replace_pc_range(149, 159, [
        pch.ins(5, 19), pch.push_int(1), pch.ins(6, 1), pch.ins(22, 20),
        pch.ins(5, 20), pch.push_int(22), pch.ins(13, pch.str_id("Length_1")),
        pch.push_int(0), pch.ins(19, 2),
        pch.jmp(15, "L_CH_NORMAL_OPT"),
        pch.ins(5, 20), pch.push_int(0), pch.push_int(1),
        pch.push_int(22), pch.ins(13, pch.str_id("substr_3")),
        pch.push_str("!"), pch.ins(19, 4),
        pch.jmp(15, "L_CH_NORMAL_OPT"),
        # Dòng thiếu tài nguyên: cắt ký tự '!' & vẽ màu 23 (Đỏ Thẫm) viền đen!
        pch.ins(5, 20), pch.push_int(1),
        pch.ins(5, 20), pch.push_int(22), pch.ins(13, pch.str_id("Length_1")),
        pch.push_int(22), pch.ins(13, pch.str_id("substr_3")),
        pch.ins(7, 20),
        pch.push_int(23), pch.push_int(0), pch.push_int(2),
        pch.push_int(22), pch.ins(13, pch.str_id("pushFontState_3")), pch.ins(9, 0),
        pch.jmp(16, "L_CH_DRAW_OPT"),
        pch.lbl("L_CH_NORMAL_OPT"),
        pch.ins(5, 19), pch.ins(5, 14), pch.ins(19, 4),
        pch.jmp(15, "L_CH_WHITE_OPT"),
        pch.push_int(22), pch.jmp(16, "L_CH_PUSH_COL"),
        pch.lbl("L_CH_WHITE_OPT"),
        pch.push_int(20),
        pch.lbl("L_CH_PUSH_COL"),
        pch.push_int(0), pch.push_int(2),
        pch.push_int(22), pch.ins(13, pch.str_id("pushFontState_3")), pch.ins(9, 0),
        pch.lbl("L_CH_DRAW_OPT"),
        pch.ins(5, 20),
        pch.ins(5, 5), pch.push_int(112), pch.ins(19, 12),
        pch.ins(5, 15), pch.push_int(7),
        pch.push_int(22), pch.ins(13, pch.str_id("drawString_4")), pch.ins(9, 0),
        pch.push_int(22), pch.ins(13, pch.str_id("popFontState_0")), pch.ins(9, 0),
    ])

    pch.insert_before_pc(167, [
        pch.ins(5, 10), pch.push_int(4), pch.ins(19, 2),
        pch.jmp(15, "L_CH_NO_PG"),
        pch.push_int(22), pch.push_int(0), pch.push_int(2),
        pch.push_int(18), pch.ins(13, pch.str_id("pushFontState_3")), pch.ins(9, 0),
        pch.ins(5, 14), pch.push_int(1), pch.ins(19, 11),
        pch.push_str("/"), pch.ins(19, 11),
        pch.ins(5, 10), pch.ins(19, 11),
        pch.ins(5, 5),
        pch.ins(5, 6), pch.push_int(134), pch.ins(19, 11),
        pch.push_int(1),
        pch.push_int(18), pch.ins(13, pch.str_id("drawString_4")), pch.ins(9, 0),
        pch.push_int(18), pch.ins(13, pch.str_id("popFontState_0")), pch.ins(9, 0),
        pch.lbl("L_CH_NO_PG"),
    ], after_label=True)

    # SFX phản hồi phím bấm trong cmdChoose_3
    pch.insert_before_pc(200, [
        pch.push_str("/sfx_ui.wav"), pch.push_int(18), pch.ins(13, pch.str_id("playSE_1")), pch.ins(9, 0),
    ], after_label=False)
    pch.insert_before_pc(212, [
        pch.push_str("/sfx_cancel.wav"), pch.push_int(18), pch.ins(13, pch.str_id("playSE_1")), pch.ins(9, 0),
    ], after_label=False)
    for pc_mv in (224, 241):
        pch.insert_before_pc(pc_mv, [
            pch.push_str("/sfx_cursor.wav"), pch.push_int(18), pch.ins(13, pch.str_id("playSE_1")), pch.ins(9, 0),
        ], after_label=False)
    pch.commit()

    # 8. showShop_0 (Xưởng Nhanh Phím mềm Trái): thêm SFX điều hướng mượt mà
    psh = SymbolicPatcher(sc, "showShop_0")
    assert psh.sa[dec_ins(sc["short_arrays"][psh.fi][71])[1]] == "clearInput_0"
    assert dec_ins(sc["short_arrays"][psh.fi][146]) == (10, 0)
    psh.insert_before_pc(70, [
        psh.push_str("/sfx_ui.wav"), psh.push_int(8), psh.ins(13, psh.str_id("playSE_1")), psh.ins(9, 0),
    ], after_label=False)
    psh.insert_before_pc(146, [
        psh.push_str("/sfx_cancel.wav"), psh.push_int(8), psh.ins(13, psh.str_id("playSE_1")), psh.ins(9, 0),
    ], after_label=False)
    for pc_lr in (154, 169):
        psh.insert_before_pc(pc_lr, [
            psh.push_str("/sfx_cursor.wav"), psh.push_int(8), psh.ins(13, psh.str_id("playSE_1")), psh.ins(9, 0),
        ], after_label=False)
    psh.commit()

    replace_script_func(sc, build_explore_hud_func("drawExploreHud_0"))
    replace_script_func(sc, build_auto_wrap_toast_func("cmdShowInfo_1"))
    replace_script_func(sc, build_find_mech_by_type_func("findMechByType_1"))
    replace_script_func(sc, build_boost_skin_stats_func("boostSkinStats_2"))
    replace_script_func(sc, build_gundam_skin_hangar_func("libIncrement_0"))
    return encode_script(sc)


def build_get_vip_tier_func(fn_name: str = "getVipTier_1") -> CsFunc:
    """Tính bậc Khung Phẩm Chất VIP 5 Bậc [R]..[THẦN] khớp thang chỉ số cân bằng RPG."""
    fn = CsFunc(fn_name, 1, 4, allowed_chars=None)
    chk_m6 = fn.new_label("vip_chk_m6")
    fn.push_int(1); fn.push_int(1); fn.push_int(2); fn.emit(6, 0)
    fn.push_int(371); fn.emit(19, 3)
    fn.emit(18, 10)
    fn.emit_jmp(15, chk_m6)
    fn.ret(4)

    fn.mark(chk_m6)
    fn.push_int(2); fn.push_int(4); fn.push_int(2); fn.emit(6, 0)
    fn.store_local(1)

    chk_hp = fn.new_label("vip_chk_hp")
    fn.push_local(1); fn.push_int(6); fn.emit(19, 4)
    fn.emit_jmp(15, chk_hp)
    fn.ret(4)

    fn.mark(chk_hp)
    chk_m4 = fn.new_label("vip_chk_m4")
    fn.push_int(1); fn.push_int(2); fn.push_int(2); fn.emit(6, 0)
    fn.push_int(3200); fn.emit(19, 3)
    fn.emit(18, 10)
    fn.emit_jmp(15, chk_m4)
    fn.ret(4)

    fn.mark(chk_m4)
    chk_ssr = fn.new_label("vip_chk_ssr")
    fn.push_local(1); fn.push_int(4); fn.emit(19, 4)
    fn.emit_jmp(15, chk_ssr)
    fn.ret(3)

    fn.mark(chk_ssr)
    for mt, tier_v in ((5, 2), (3, 2), (1, 1), (0, 1)):
        nx_l = fn.new_label(f"vip_nx_{mt}")
        fn.push_local(1); fn.push_int(mt); fn.emit(19, 4)
        fn.emit_jmp(15, nx_l)
        fn.ret(tier_v)
        fn.mark(nx_l)

    fn.ret(0)
    return fn


def patch_increase_cs(raw: bytes) -> bytes:
    """
    1. Tra bảng cải tiến chuẩn theo mech_type (local1[2][4] + 1).
    2. Tối ưu 0 tạo ảnh lặp: nạp sẵn /0592.ie vào biến script 'vip592' trước vòng lặp while(true)!
    3. Tô ĐỎ THẪM (color 23) cho Vàng không đủ, Khoáng thạch/Pha lê yêu cầu không đủ & nguyên liệu đang có = 0!
    4. Tách khoảng cách 'x' -> ' x' & dịch số lượng +80 -> +84 chống dính chữ-số 100%!
    """
    sc = decode_script(raw)
    replace_script_func(sc, build_get_vip_tier_func("getVipTier_1"))

    p = SymbolicPatcher(sc, "Main_0")
    assert dec_ins(sc["short_arrays"][p.fi][27]) == (2, 10)
    assert dec_ins(sc["short_arrays"][p.fi][28]) == (5, 0)
    p.replace_at_pc(28, [
        p.push_int(2), p.push_int(4), p.push_int(2), p.ins(6, 1),
        p.push_int(1), p.ins(19, 11),
    ])
    p.commit()

    pm = SymbolicPatcher(sc, "showMenu_1")
    assert dec_ins(sc["short_arrays"][pm.fi][219]) == (1, 1)
    assert dec_ins(sc["short_arrays"][pm.fi][246]) == (2, -1)
    assert dec_ins(sc["short_arrays"][pm.fi][247]) == (2, -1)
    assert pm.sa[dec_ins(sc["short_arrays"][pm.fi][317])[1]] == "x"
    assert dec_ins(sc["short_arrays"][pm.fi][333]) == (2, 80)
    assert pm.sa[dec_ins(sc["short_arrays"][pm.fi][358])[1]] == "drawPlayer_5"
    assert dec_ins(sc["short_arrays"][pm.fi][547]) == (2, -1)
    assert dec_ins(sc["short_arrays"][pm.fi][548]) == (2, -1)
    assert dec_ins(sc["short_arrays"][pm.fi][559]) == (2, 21)
    assert dec_ins(sc["short_arrays"][pm.fi][586]) == (2, 21)
    assert dec_ins(sc["short_arrays"][pm.fi][613]) == (2, 21)
    assert pm.sa[dec_ins(sc["short_arrays"][pm.fi][950])[1]] == "Cải tiến thành công"

    # Nạp /0592.ie MỘT LẦN DUY NHẤT trước vòng lặp render PC_219!
    pm.insert_before_pc(219, [
        pm.push_str("vip592"), pm.push_int(1),
        pm.push_str("/0592.ie"), pm.push_bool(True), pm.push_int(36), pm.ins(13, pm.str_id("createImage_2")),
        pm.ins(8, -1),
    ], after_label=False)

    # Viền đen 4 hướng sắc nét cho bảng chi phí Vàng & nguyên liệu
    pm.replace_at_pc(246, [pm.push_int(0)])
    pm.replace_at_pc(247, [pm.push_int(2)])

    # Vàng cần (local33[4]): nếu global['money'] < local33[4] -> tô ĐỎ THẪM (23), đủ -> Vàng Hoàng Kim (22)
    pm.insert_before_pc(257, [
        pm.push_str("money"), pm.push_int(1), pm.ins(6, -2),
        pm.push_int(4), pm.push_int(1), pm.ins(6, 33),
        pm.ins(19, 3),
        pm.jmp(15, "L_INC_GOLD_OK"),
        pm.push_int(23), pm.jmp(16, "L_INC_GOLD_SET"),
        pm.lbl("L_INC_GOLD_OK"),
        pm.push_int(22),
        pm.lbl("L_INC_GOLD_SET"),
        pm.push_int(0), pm.push_int(2), pm.push_int(35), pm.ins(13, pm.str_id("setFontState_3")), pm.ins(9, 0),
    ], after_label=False)

    # Từng dòng nguyên liệu yêu cầu (id = local33[local35], req = local33[local35 + 1]): thiếu -> ĐỎ THẪM (23)!
    pm.insert_before_pc(305, [
        pm.push_int(8),
        pm.ins(5, 35), pm.push_int(1), pm.ins(6, 33),
        pm.push_int(38), pm.ins(13, pm.str_id("getGoodsNum_2")),
        pm.ins(5, 35), pm.push_int(1), pm.ins(19, 11), pm.push_int(1), pm.ins(6, 33),
        pm.ins(19, 3),
        pm.jmp(15, "L_INC_MAT_OK"),
        pm.push_int(23), pm.jmp(16, "L_INC_MAT_SET"),
        pm.lbl("L_INC_MAT_OK"),
        pm.push_int(30),
        pm.lbl("L_INC_MAT_SET"),
        pm.push_int(0), pm.push_int(2), pm.push_int(38), pm.ins(13, pm.str_id("setFontState_3")), pm.ins(9, 0),
    ], after_label=True)

    # Chống dính chữ 'x' với số lượng: 'x' -> ' x' & dịch X từ +80 sang +84
    pm.replace_at_pc(317, [pm.push_str(" x")])
    pm.replace_at_pc(333, [pm.push_int(84)])

    # Vẽ khung VIP /0592.ie đã cache sẵn trong 'vip592' (y = local23 + 41 -> cách thanh H.K/T.T/P.L.V 2px sạch đẹp!)
    pm.insert_before_pc(350, [
        pm.push_str("vip592"), pm.push_int(1), pm.ins(6, -1),
        pm.ins(5, 0), pm.push_int(38), pm.ins(13, pm.str_id("getVipTier_1")),
        pm.push_int(104),
        pm.ins(5, 23), pm.push_int(41), pm.ins(19, 11),
        pm.push_int(0), pm.push_int(38), pm.ins(13, pm.str_id("drawImage_5")), pm.ins(9, 0),
    ], after_label=False)

    # Thanh tài nguyên đang sở hữu dưới đáy (local29, local30, local31): viền đen + nếu == 0 thì tô ĐỎ (23)!
    pm.replace_at_pc(547, [pm.push_int(0)])
    pm.replace_at_pc(548, [pm.push_int(2)])
    for pc_col, loc_qty, tag in ((559, 29, "HK"), (586, 30, "TT"), (613, 31, "PLV")):
        pm.replace_at_pc(pc_col, [
            pm.ins(5, loc_qty), pm.push_int(0), pm.ins(19, 2),
            pm.jmp(15, f"L_INC_Z_{tag}"),
            pm.push_int(21), pm.jmp(16, f"L_INC_D_{tag}"),
            pm.lbl(f"L_INC_Z_{tag}"),
            pm.push_int(23),
            pm.lbl(f"L_INC_D_{tag}"),
        ])

    pm.insert_before_pc(950, [
        pm.push_str("/sfx_upgrade.wav"), pm.push_int(38), pm.ins(13, pm.str_id("playSE_1")), pm.ins(9, 0),
    ], after_label=False)
    pm.commit()
    return encode_script(sc)


def patch_rise_cs(raw: bytes) -> bytes:
    """
    Tiến Hóa Vũ Khí (rise.cs):
    - Nạp bảng chữ số Đỏ Thẫm /0599.ie một lần vào 'redNum' trước vòng lặp.
    - Bất kỳ loại Pha Lê nào người chơi đang thiếu (owned < required) sẽ hiện số ĐỎ THẪM ở cả hàng yêu cầu lẫn hàng đang có!
    - Bọc viền đen 4 hướng cho tên Vũ khí & dòng 'Pha lê cần:' + âm thanh cursor/cancel/upgrade.
    """
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "showMenu_1")
    assert dec_ins(sc["short_arrays"][p.fi][195]) == (1, 1)
    assert dec_ins(sc["short_arrays"][p.fi][225]) == (5, 10)
    assert dec_ins(sc["short_arrays"][p.fi][347]) == (5, 10)
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][504])[1]] == "Nâng cấp thành công"
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][523])[1]] == "clearInput_0"

    p.insert_before_pc(195, [
        p.push_str("redNum"), p.push_int(1),
        p.push_str("/0599.ie"), p.push_bool(True), p.push_int(21), p.ins(13, p.str_id("createImage_2")),
        p.ins(8, -1),
    ], after_label=False)

    # Hàng Pha Lê đang có phía trên: nếu owned == 0 hoặc owned < required -> vẽ chữ số Đỏ /0599.ie!
    p.replace_at_pc(225, [
        p.ins(5, 22), p.push_int(1), p.ins(6, 18),
        p.push_int(0), p.ins(19, 2),
        p.jmp(15, "L_RS_TOP_RED"),
        p.ins(5, 22), p.push_int(1), p.ins(6, 18),
        p.ins(5, 22), p.push_int(1), p.ins(6, 19),
        p.ins(19, 3),
        p.jmp(15, "L_RS_TOP_OK"),
        p.lbl("L_RS_TOP_RED"),
        p.push_str("redNum"), p.push_int(1), p.ins(6, -1),
        p.jmp(16, "L_RS_TOP_DN"),
        p.lbl("L_RS_TOP_OK"),
        p.ins(5, 10),
        p.lbl("L_RS_TOP_DN"),
    ])

    # Bọc viền đen 4 hướng cho tên Vũ khí & nhãn 'Pha lê cần:' (PC_257..310)
    p.insert_before_pc(257, [
        p.push_int(22), p.push_int(0), p.push_int(2),
        p.push_int(23), p.ins(13, p.str_id("pushFontState_3")), p.ins(9, 0),
    ], after_label=False)
    p.insert_before_pc(311, [
        p.push_int(23), p.ins(13, p.str_id("popFontState_0")), p.ins(9, 0),
    ], after_label=False)

    # Hàng Pha Lê yêu cầu (local23 = local19[local22]): nếu owned < local23 -> vẽ chữ số Đỏ /0599.ie!
    p.replace_at_pc(347, [
        p.ins(5, 22), p.push_int(1), p.ins(6, 18),
        p.ins(5, 23), p.ins(19, 3),
        p.jmp(15, "L_RS_REQ_OK"),
        p.push_str("redNum"), p.push_int(1), p.ins(6, -1),
        p.jmp(16, "L_RS_REQ_DN"),
        p.lbl("L_RS_REQ_OK"),
        p.ins(5, 10),
        p.lbl("L_RS_REQ_DN"),
    ])

    p.insert_before_pc(504, [
        p.push_str("/sfx_upgrade.wav"), p.push_int(25), p.ins(13, p.str_id("playSE_1")), p.ins(9, 0),
    ], after_label=False)
    p.insert_before_pc(522, [
        p.push_str("/sfx_cancel.wav"), p.push_int(25), p.ins(13, p.str_id("playSE_1")), p.ins(9, 0),
    ], after_label=False)
    p.insert_before_pc(534, [
        p.push_str("/sfx_cursor.wav"), p.push_int(25), p.ins(13, p.str_id("playSE_1")), p.ins(9, 0),
    ], after_label=False)
    p.commit()
    return encode_script(sc)


def build_can_afford_cvt_func(fn_name: str = "canAffordCvt_2") -> CsFunc:
    """Kiểm tra người chơi có đủ cả 5 loại Pha Lê (local0[k] >= local1[k]) cho món Bộ Kiện trong convert_0 không."""
    fn = CsFunc(fn_name, 2, 5, allowed_chars=None)
    fn.push_int(0); fn.store_local(2)
    lp = fn.new_label("cvt_aff_lp")
    dn = fn.new_label("cvt_aff_dn")
    nx = fn.new_label("cvt_aff_nx")
    fn.mark(lp)
    fn.push_local(2); fn.push_int(5); fn.emit(19, 3)
    fn.emit_jmp(15, dn)
    fn.push_local(2); fn.push_int(1); fn.emit(6, 0)
    fn.push_local(2); fn.push_int(1); fn.emit(6, 1)
    fn.emit(19, 3)  # owned[k] < req[k]
    fn.emit_jmp(15, nx)
    fn.ret(False)
    fn.mark(nx)
    fn.push_int(1); fn.push_int(11); fn.emit(11, 2)
    fn.emit_jmp(16, lp)
    fn.mark(dn)
    fn.ret(True)
    return fn


def patch_shop_cs(raw: bytes) -> bytes:
    """
    Cửa Hàng Quân Nhu (buyGoods_0) & Đài Rèn Cổ Vật (convert_0) trong shop.cs:
    - Trong buyGoods_0: Món nào giá cao hơn Vàng hiện có -> CẢ TÊN MÓN ĐỒ LẪN GIÁ TIỀN đều chuyển sang ĐỎ THẪM (color 23 + /0599.ie)!
    - Trong convert_0: Món Bộ Kiện nào thiếu Pha Lê -> TÊN BỘ KIỆN chuyển sang ĐỎ THẪM (color 23) và đúng cột Pha Lê bị thiếu hiện số ĐỎ THẪM (/0599.ie)!
    - Bọc viền đen 4 hướng cho toàn bộ chữ trong cửa hàng + SFX mua đồ/rèn đồ/cuộn danh sách.
    """
    raw = replace_rms_strings(raw)
    sc = decode_script(raw)
    replace_script_func(sc, build_can_afford_cvt_func("canAffordCvt_2"))

    # 1. buyGoods_0
    pb = SymbolicPatcher(sc, "buyGoods_0")
    assert dec_ins(sc["short_arrays"][pb.fi][153]) == (1, 1)
    assert dec_ins(sc["short_arrays"][pb.fi][172]) == (2, -1)
    assert dec_ins(sc["short_arrays"][pb.fi][225]) == (2, 35)
    assert dec_ins(sc["short_arrays"][pb.fi][248]) == (5, 9)
    assert pb.sa[dec_ins(sc["short_arrays"][pb.fi][435])[1]] == "setGoods_3"
    assert pb.sa[dec_ins(sc["short_arrays"][pb.fi][447])[1]] == "clearInput_0"

    pb.insert_before_pc(153, [
        pb.push_str("redNum"), pb.push_int(1),
        pb.push_str("/0599.ie"), pb.push_bool(True), pb.push_int(26), pb.ins(13, pb.str_id("createImage_2")),
        pb.ins(8, -1),
    ], after_label=False)

    pb.replace_at_pc(172, [pb.push_int(35)])
    pb.replace_at_pc(173, [pb.push_int(0)])
    pb.replace_at_pc(174, [pb.push_int(2)])

    # Đổi màu tên món hàng PC_225..235: nếu money < local28[1][2] -> color 23 (Đỏ Thẫm), ngược lại -> 35 + rarity
    pb.replace_pc_range(225, 235, [
        pb.push_str("money"), pb.push_int(1), pb.ins(6, -2),
        pb.push_int(1), pb.push_int(2), pb.push_int(2), pb.ins(6, 28),
        pb.ins(19, 3),
        pb.jmp(15, "L_BUY_NAME_OK"),
        pb.push_int(23),
        pb.jmp(16, "L_BUY_NAME_SET"),
        pb.lbl("L_BUY_NAME_OK"),
        pb.push_int(35), pb.push_int(1), pb.push_int(1), pb.push_int(2), pb.ins(6, 28), pb.ins(19, 11),
        pb.lbl("L_BUY_NAME_SET"),
        pb.push_int(0), pb.push_int(2), pb.push_int(29), pb.ins(13, pb.str_id("setFontState_3")), pb.ins(9, 0),
    ])

    # Đổi màu chữ số giá tiền PC_248: nếu money < local28[1][2] -> dùng bảng chữ số Đỏ /0599.ie!
    pb.replace_at_pc(248, [
        pb.push_str("money"), pb.push_int(1), pb.ins(6, -2),
        pb.push_int(1), pb.push_int(2), pb.push_int(2), pb.ins(6, 28),
        pb.ins(19, 3),
        pb.jmp(15, "L_BUY_PRC_OK"),
        pb.push_str("redNum"), pb.push_int(1), pb.ins(6, -1),
        pb.jmp(16, "L_BUY_PRC_DN"),
        pb.lbl("L_BUY_PRC_OK"),
        pb.ins(5, 9),
        pb.lbl("L_BUY_PRC_DN"),
    ])

    pb.insert_before_pc(436, [
        pb.push_str("/sfx_upgrade.wav"), pb.push_int(28), pb.ins(13, pb.str_id("playSE_1")), pb.ins(9, 0),
    ], after_label=False)
    pb.insert_before_pc(446, [
        pb.push_str("/sfx_cancel.wav"), pb.push_int(28), pb.ins(13, pb.str_id("playSE_1")), pb.ins(9, 0),
    ], after_label=False)
    for pc_sc in (458, 474):
        pb.insert_before_pc(pc_sc, [
            pb.push_str("/sfx_cursor.wav"), pb.push_int(28), pb.ins(13, pb.str_id("playSE_1")), pb.ins(9, 0),
        ], after_label=False)
    pb.commit()

    # 2. convert_0 (Đài Rèn Bộ Kiện Cổ Vật)
    pc = SymbolicPatcher(sc, "convert_0")
    assert dec_ins(sc["short_arrays"][pc.fi][198]) == (1, 1)
    assert dec_ins(sc["short_arrays"][pc.fi][272]) == (2, -1)
    assert dec_ins(sc["short_arrays"][pc.fi][310]) == (2, 35)
    assert dec_ins(sc["short_arrays"][pc.fi][356]) == (5, 10)
    assert dec_ins(sc["short_arrays"][pc.fi][396]) == (2, 35)
    assert dec_ins(sc["short_arrays"][pc.fi][519]) == (5, 10)
    assert pc.sa[dec_ins(sc["short_arrays"][pc.fi][669])[1]] == "Quy đổi thành công"

    pc.insert_before_pc(198, [
        pc.push_str("redNum"), pc.push_int(1),
        pc.push_str("/0599.ie"), pc.push_bool(True), pc.push_int(30), pc.ins(13, pc.str_id("createImage_2")),
        pc.ins(8, -1),
    ], after_label=False)

    pc.replace_at_pc(272, [pc.push_int(35)])
    pc.replace_at_pc(273, [pc.push_int(0)])
    pc.replace_at_pc(274, [pc.push_int(2)])

    # Màu chữ dòng đang chọn (PC_310..315) -> nếu thiếu pha lê thì tô Đỏ Thẫm (23) cho dòng tên!
    pc.replace_pc_range(310, 315, [
        pc.push_int(30), pc.push_int(0), pc.push_int(2),
        pc.push_int(35), pc.ins(13, pc.str_id("setFontState_3")), pc.ins(9, 0),
    ])

    # Chữ số Pha Lê yêu cầu (PC_356): nếu local13[local36] < local33[2][local36] -> vẽ Đỏ /0599.ie!
    pc.replace_at_pc(356, [
        pc.ins(5, 36), pc.push_int(1), pc.ins(6, 13),
        pc.push_int(2), pc.ins(5, 36), pc.push_int(2), pc.ins(6, 33),
        pc.ins(19, 3),
        pc.jmp(15, "L_CVT_REQ_OK"),
        pc.push_str("redNum"), pc.push_int(1), pc.ins(6, -1),
        pc.jmp(16, "L_CVT_REQ_DN"),
        pc.lbl("L_CVT_REQ_OK"),
        pc.ins(5, 10),
        pc.lbl("L_CVT_REQ_DN"),
    ])

    # Màu tên Bộ Kiện (PC_396..406): nếu !canAffordCvt_2(local13, local33[2]) -> Đỏ Thẫm (color 23)!
    pc.replace_pc_range(396, 406, [
        pc.ins(5, 13),
        pc.push_int(2), pc.push_int(1), pc.ins(6, 33),
        pc.push_int(36), pc.ins(13, pc.str_id("canAffordCvt_2")),
        pc.jmp(15, "L_CVT_NM_RED"),
        pb_col := pc.push_int(35),
        pc.push_int(1), pc.push_int(1), pc.push_int(2), pc.ins(6, 33), pc.ins(19, 11),
        pc.jmp(16, "L_CVT_NM_SET"),
        pc.lbl("L_CVT_NM_RED"),
        pc.push_int(23),
        pc.lbl("L_CVT_NM_SET"),
        pc.push_int(0), pc.push_int(2), pc.push_int(36), pc.ins(13, pc.str_id("setFontState_3")), pc.ins(9, 0),
    ])

    # Chữ số Pha Lê đang có dưới đáy (PC_519): nếu == 0 -> vẽ Đỏ /0599.ie!
    pc.replace_at_pc(519, [
        pc.ins(5, 33), pc.push_int(1), pc.ins(6, 13),
        pc.push_int(0), pc.ins(19, 2),
        pc.jmp(15, "L_CVT_OWN_RED"),
        pc.ins(5, 10),
        pc.jmp(16, "L_CVT_OWN_DN"),
        pc.lbl("L_CVT_OWN_RED"),
        pc.push_str("redNum"), pc.push_int(1), pc.ins(6, -1),
        pc.lbl("L_CVT_OWN_DN"),
    ])

    pc.insert_before_pc(669, [
        pc.push_str("/sfx_upgrade.wav"), pc.push_int(37), pc.ins(13, pc.str_id("playSE_1")), pc.ins(9, 0),
    ], after_label=False)
    pc.commit()
    return encode_script(sc)


def patch_fusion_cs(raw: bytes) -> bytes:
    """
    Lò Hợp Dung Pha Lê 3 -> 1 (fusion.cs):
    - Loại Pha Lê nguồn nào chưa đủ 3 viên (< 3) để hợp dung sẽ hiện chữ số ĐỎ THẪM (/0599.ie)!
    - Loại Pha Lê thành phẩm nào đang có 0 viên cũng hiện chữ số ĐỎ THẪM (/0599.ie)!
    """
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "showMenu_0")
    assert dec_ins(sc["short_arrays"][p.fi][107]) == (1, 1)
    assert dec_ins(sc["short_arrays"][p.fi][141]) == (5, 9)
    assert dec_ins(sc["short_arrays"][p.fi][199]) == (5, 9)
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][348])[1]] == "fusion_1"

    p.insert_before_pc(107, [
        p.push_str("redNum"), p.push_int(1),
        p.push_str("/0599.ie"), p.push_bool(True), p.push_int(16), p.ins(13, p.str_id("createImage_2")),
        p.ins(8, -1),
    ], after_label=False)

    # Hàng nguồn hợp dung (cần >= 3 viên): nếu < 3 -> hiện số Đỏ /0599.ie!
    p.replace_at_pc(141, [
        p.ins(5, 16), p.push_int(1), p.ins(6, 11),
        p.push_int(3), p.ins(19, 3),
        p.jmp(15, "L_FS_SRC_OK"),
        p.push_str("redNum"), p.push_int(1), p.ins(6, -1),
        p.jmp(16, "L_FS_SRC_DN"),
        p.lbl("L_FS_SRC_OK"),
        p.ins(5, 9),
        p.lbl("L_FS_SRC_DN"),
    ])

    # Hàng thành phẩm bên dưới: nếu == 0 -> hiện số Đỏ /0599.ie!
    p.replace_at_pc(199, [
        p.ins(5, 16), p.push_int(1), p.ins(6, 13),
        p.push_int(0), p.ins(19, 2),
        p.jmp(15, "L_FS_DST_RED"),
        p.ins(5, 9),
        p.jmp(16, "L_FS_DST_DN"),
        p.lbl("L_FS_DST_RED"),
        p.push_str("redNum"), p.push_int(1), p.ins(6, -1),
        p.lbl("L_FS_DST_DN"),
    ])

    p.insert_before_pc(350, [
        p.push_str("/sfx_upgrade.wav"), p.push_int(21), p.ins(13, p.str_id("playSE_1")), p.ins(9, 0),
    ], after_label=False)
    p.commit()
    return encode_script(sc)


def build_fight_attack_start_func(fn_name: str = "onAttackStart_2") -> CsFunc:
    """
    Pha 1 Hoạt Cảnh Tung Chiêu (Nạp Năng Lượng & Băng Cut-In Tất Sát Kỹ SRW 22 frame @ 45 FPS):
    - Nếu là Tất Sát Kỹ của phe ta -> phát /sfx_ult.wav & chạy Cut-In Buồng Lái 320px sắc nét!
    - Nếu là đòn thường / kỹ năng tầm xa -> phát tiếng tụ năng lượng buồng phản ứng /sfx_charge.wav!
    """
    fn = CsFunc(fn_name, 2, 10, allowed_chars=None)
    skip_cutin = fn.new_label("atk_no_cutin")
    do_cutin = fn.new_label("atk_do_cutin")
    end_fn = fn.new_label("atk_start_end")

    fn.call_expr("isPlayer_1", ("LOCAL", 0))
    fn.emit_jmp(15, skip_cutin)

    chk_w8 = fn.new_label("atk_chk_w8")
    fn.call_expr("isSpecial_0")
    fn.emit_jmp(15, chk_w8)
    fn.emit_jmp(16, do_cutin)

    fn.mark(chk_w8)
    fn.call_expr("Length_1", ("LOCAL", 1))
    fn.push_int(8); fn.emit(19, 4)
    fn.emit_jmp(15, skip_cutin)
    # Kích hoạt Cut-In cho các chiêu Tất Sát Kỹ có mã hiệu ứng 380..383 hoặc SP >= 60 & aoe == 0
    fn.push_int(1); fn.push_int(1); fn.emit(6, 1); fn.store_local(5)
    for u_fx in (380, 381, 382, 383):
        nx_u = fn.new_label(f"nx_ufx_{u_fx}")
        fn.push_local(5); fn.push_int(u_fx); fn.emit(19, 4)
        fn.emit_jmp(15, nx_u)
        fn.emit_jmp(16, do_cutin)
        fn.mark(nx_u)
    fn.push_int(3); fn.push_int(1); fn.emit(6, 1)
    fn.push_int(60); fn.emit(19, 3); fn.emit(18, 10)
    fn.emit_jmp(15, skip_cutin)
    fn.push_int(7); fn.push_int(1); fn.emit(6, 1)
    fn.push_int(0); fn.emit(19, 4)
    fn.emit_jmp(15, skip_cutin)

    fn.mark(do_cutin)
    fn.call("playSE_1", "/sfx_ult.wav")
    fn.push_int(2); fn.push_int(0); fn.push_int(2); fn.emit(6, 0)
    fn.push_str(".ie")
    fn.push_int(10); fn.emit(13, fn.str_id("transName_2"))
    fn.push_bool(True)
    fn.push_int(10); fn.emit(13, fn.str_id("createImage_2"))
    fn.store_local(2)

    fn.push_int(0); fn.store_local(3)
    ci_lp = fn.new_label("ci_lp")
    ci_dn = fn.new_label("ci_dn")
    fn.mark(ci_lp)
    fn.push_local(3); fn.push_int(22); fn.emit(19, 3)
    fn.emit_jmp(15, ci_dn)

    fn.call("setRenderLayer_1", 8)
    fn.call("maskRegion_6", 0, 76, 320, 70, 0, 218)

    fn.call("setColor_1", 22)
    fn.call("fillRect_4", 0, 76, 320, 2)
    fn.call("fillRect_4", 0, 144, 320, 2)
    fn.call("setColor_1", 32)
    fn.call("fillRect_4", 0, 78, 320, 1)
    fn.call("fillRect_4", 0, 143, 320, 1)

    for y_st, mult_v, off_v in ((88, 18, 10), (112, 24, 90), (134, 20, 160)):
        fn.push_int(off_v); fn.push_local(3); fn.push_int(mult_v); fn.emit(19, 13); fn.emit(19, 11)
        fn.push_int(250); fn.emit(19, 16)
        fn.push_int(y_st); fn.push_int(58); fn.push_int(1)
        fn.push_int(10); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)

    fn.push_int(20)
    fn.push_local(3); fn.push_int(5); fn.emit(19, 13)
    fn.push_int(10); fn.emit(13, fn.str_id("min_2"))
    fn.store_local(4)
    fn.call("setColor_1", 22)
    fn.push_local(4); fn.push_int(1); fn.emit(19, 12)
    fn.push_int(83); fn.push_int(55); fn.push_int(57)
    fn.push_int(10); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)
    fn.push_local(2); fn.push_int(0); fn.push_local(4); fn.push_int(139); fn.push_int(0)
    fn.push_int(10); fn.emit(13, fn.str_id("drawImage_5")); fn.emit(9, 0)

    fn.call("pushFontState_3", 22, 0, 2)
    fn.call("drawString_4", "★ TẤT SÁT KỸ - KHAI HỎA! ★", 196, 92, 1)
    fn.call("popFontState_0")
    fn.call("pushFontState_3", 32, 0, 2)
    fn.push_int(0); fn.push_int(1); fn.emit(6, 1)
    fn.push_int(196); fn.push_int(116); fn.push_int(1)
    fn.push_int(10); fn.emit(13, fn.str_id("drawString_4")); fn.emit(9, 0)
    fn.call("popFontState_0")

    fn.call("WaitFrame_0")
    fn.push_int(1); fn.push_int(11); fn.emit(11, 3)
    fn.emit_jmp(16, ci_lp)
    fn.mark(ci_dn)
    fn.emit_jmp(16, end_fn)

    fn.mark(skip_cutin)
    fn.call("playSE_1", "/sfx_charge.wav")

    fn.mark(end_fn)
    fn.ret(None)
    return fn


def build_fight_weapon_fire_func(fn_name: str = "onWeaponFire_1") -> CsFunc:
    """
    Pha 3 Hoạt Cảnh Tung Chiêu (Khai Hỏa Đúng Thời Điểm Vũ Khí Phát Đòn!):
    Phân loại chính xác âm thanh theo mã hoạt ảnh hiệu ứng weapon[1]:
      - Quang Pháo Hủy Diệt (380..383, 173, 249) -> /sfx_beam_heavy.wav
      - Đại Pháo Trọng Lực (163, 165, 168, 170)  -> /sfx_cannon.wav
      - Mưa Tên Lửa / Pháo Bầy (147..151)        -> /sfx_missile.wav
      - Liên Thanh Gatling (160, 161, 164)       -> /sfx_gatling.wav
      - Kiếm Quang / Thương Chém (144..146, 153, 167, 169, 174, 272) -> /sfx_slash.wav
      - Tia Laser / Cung Ánh Sáng (còn lại)      -> /sfx_laser.wav
    """
    fn = CsFunc(fn_name, 1, 4, allowed_chars=None)
    fn.push_int(1); fn.push_int(1); fn.emit(6, 0)
    fn.store_local(1)
    sfx_done = fn.new_label("wfire_dn")

    groups = [
        ("/sfx_beam_heavy.wav", (380, 381, 382, 383, 109, 110, 143, 173, 247, 249)),
        ("/sfx_cannon.wav", (138, 139, 140, 163, 165, 168, 170, 248)),
        ("/sfx_missile.wav", (108, 111, 112, 113, 114, 147, 148, 149, 150, 151)),
        ("/sfx_gatling.wav", (107, 117, 160, 161, 164)),
        ("/sfx_slash.wav", (144, 146, 153, 167, 169, 174, 272)),
    ]
    for wav_path, fx_ids in groups:
        for fx_id in fx_ids:
            nx = fn.new_label(f"wf_{fx_id}")
            fn.push_local(1); fn.push_int(fx_id); fn.emit(19, 4)
            fn.emit_jmp(15, nx)
            fn.call("playSE_1", wav_path)
            fn.emit_jmp(16, sfx_done)
            fn.mark(nx)

    fn.call("playSE_1", "/sfx_laser.wav")
    fn.mark(sfx_done)
    fn.ret(None)
    return fn


def patch_fight_cs(raw: bytes) -> bytes:
    """
    Nâng cấp toàn diện Hoạt Cảnh & Âm Thanh Chiến Đấu 3 Pha (fight.cs):
    - Pha 1 (PC_82): Tụ năng lượng (/sfx_charge.wav) hoặc Cut-In Tất Sát Kỹ (/sfx_ult.wav).
    - Pha 2 (PC_146): Phản lực bứt tốc tiếp cận (/sfx_boost.wav).
    - Pha 3 (PC_110 / PC_187): Khai hỏa vũ khí theo đúng hệ Kiếm / Gatling / Tên Lửa / Laser / Đại Pháo / Quang Pháo!
    - Pha Va Chạm (drawBeatMovie_0): Né đòn (/sfx_dodge.wav khi damage == 0), Trúng đòn (/sfx_hit.wav), Nổ tung (/sfx_boom.wav)!
    """
    sc = decode_script(raw)
    replace_script_func(sc, build_fight_attack_start_func("onAttackStart_2"))
    replace_script_func(sc, build_fight_weapon_fire_func("onWeaponFire_1"))

    pbg = SymbolicPatcher(sc, "drawBackground_0")
    assert dec_ins(sc["short_arrays"][pbg.fi][105]) == (2, 30)
    assert pbg.sa[dec_ins(sc["short_arrays"][pbg.fi][109])[1]] == "setFontState_3"
    pbg.insert_before_pc(102, [
        pbg.push_int(32), pbg.push_int(15), pbg.ins(13, pbg.str_id("setColor_1")), pbg.ins(9, 0),
        pbg.push_int(0), pbg.ins(5, 6), pbg.push_int(1), pbg.ins(19, 12), pbg.ins(5, 3), pbg.push_int(1),
        pbg.push_int(15), pbg.ins(13, pbg.str_id("fillRect_4")), pbg.ins(9, 0),
        pbg.push_int(22), pbg.push_int(15), pbg.ins(13, pbg.str_id("setColor_1")), pbg.ins(9, 0),
        pbg.push_int(0), pbg.ins(5, 4), pbg.ins(5, 6), pbg.ins(19, 12), pbg.ins(5, 3), pbg.push_int(1),
        pbg.push_int(15), pbg.ins(13, pbg.str_id("fillRect_4")), pbg.ins(9, 0),
    ], after_label=False)
    pbg.replace_at_pc(105, [pbg.push_int(22)])
    pbg.replace_at_pc(106, [pbg.push_int(0)])
    pbg.replace_at_pc(107, [pbg.push_int(2)])
    pbg.commit()

    prp = SymbolicPatcher(sc, "drawRolePanel_1")
    assert dec_ins(sc["short_arrays"][prp.fi][303]) == (2, 1)
    assert prp.sa[dec_ins(sc["short_arrays"][prp.fi][307])[1]] == "pushFontState_3"
    prp.replace_at_pc(303, [prp.push_int(22)])
    prp.replace_at_pc(305, [prp.push_int(2)])
    prp.commit()

    pam = SymbolicPatcher(sc, "drawAttackMovie_0")
    assert dec_ins(sc["short_arrays"][pam.fi][82]) == (2, 0)
    assert pam.sa[dec_ins(sc["short_arrays"][pam.fi][108])[1]] == "isSpecial_0"
    assert dec_ins(sc["short_arrays"][pam.fi][110]) == (1, 1)
    assert dec_ins(sc["short_arrays"][pam.fi][146])[0] == 4
    assert dec_ins(sc["short_arrays"][pam.fi][187])[0] == 4

    # Pha 1: Tụ năng lượng / Cut-In ngay trước vòng chờ mở đòn PC_82
    pam.insert_before_pc(82, [
        pam.ins(5, 1), pam.ins(5, 0), pam.push_int(10), pam.ins(13, pam.str_id("onAttackStart_2")), pam.ins(9, 0),
    ], after_label=False)
    # Pha 3a (Special): Khai hỏa ngay khi vào nhánh Special trước vòng lặp PC_110
    pam.insert_before_pc(110, [
        pam.ins(5, 0), pam.push_int(10), pam.ins(13, pam.str_id("onWeaponFire_1")), pam.ins(9, 0),
    ], after_label=False)
    # Pha 2 (Normal/Multiplex): Phản lực lao tới trước PC_146
    pam.insert_before_pc(146, [
        pam.push_str("/sfx_boost.wav"), pam.push_int(10), pam.ins(13, pam.str_id("playSE_1")), pam.ins(9, 0),
    ], after_label=False)
    # Pha 3b (Normal/Multiplex): Khai hỏa vũ khí ngay khi chuyển sang state xả đòn trước PC_187!
    pam.insert_before_pc(187, [
        pam.ins(5, 0), pam.push_int(10), pam.ins(13, pam.str_id("onWeaponFire_1")), pam.ins(9, 0),
    ], after_label=False)
    pam.commit()

    pbm = SymbolicPatcher(sc, "drawBeatMovie_0")
    assert pbm.sa[dec_ins(sc["short_arrays"][pbm.fi][148])[1]] == "over"
    assert dec_ins(sc["short_arrays"][pbm.fi][243]) == (5, 2)
    pbm.insert_before_pc(148, [
        pbm.ins(5, 1), pbm.push_int(0), pbm.ins(19, 4),
        pbm.jmp(15, "L_BM_HIT_SFX"),
        pbm.push_str("/sfx_dodge.wav"),
        pbm.jmp(16, "L_BM_PLAY_SFX"),
        pbm.lbl("L_BM_HIT_SFX"),
        pbm.push_str("/sfx_hit.wav"),
        pbm.lbl("L_BM_PLAY_SFX"),
        pbm.push_int(12), pbm.ins(13, pbm.str_id("playSE_1")), pbm.ins(9, 0),
    ], after_label=True)
    pbm.insert_before_pc(243, [
        pbm.push_str("/sfx_boom.wav"), pbm.push_int(12), pbm.ins(13, pbm.str_id("playSE_1")), pbm.ins(9, 0),
    ], after_label=False)
    pbm.commit()
    return encode_script(sc)


def build_sleek_action_name_func(fn_name: str = "drawActionName_0") -> CsFunc:
    """
    Hộp hiển thị tên Chiêu thức / Tinh thần / Sự kiện nổi giữa chiến trường (thay thế hoàn toàn hộp xám mờ không viền chữ cũ!):
    - Nền Sapphire Đậm (alpha 222) + Viền Vàng Hoàng Kim 1px trên/dưới + Cạnh Lam Lượng Tử 2px trái/phải.
    - Đệm ngang rộng rãi (+24px, giới hạn <= 308px) + Chữ Vàng viền đen 4 hướng sắc nét tuyệt đối (style = 2)!
    """
    fn = CsFunc(fn_name, 0, 8, allowed_chars=None)
    fn.push_str("ScreenW"); fn.push_int(1); fn.emit(6, -2); fn.push_int(2); fn.emit(19, 14); fn.store_local(0)
    fn.push_str("ScreenH"); fn.push_int(1); fn.emit(6, -2); fn.push_int(2); fn.emit(19, 14); fn.push_int(10); fn.emit(19, 12); fn.store_local(1)
    fn.push_str("PerSecondFrame"); fn.push_int(1); fn.emit(6, -2); fn.store_local(2)
    fn.push_str("actionName"); fn.push_int(1); fn.emit(21, -1); fn.store_local(3)

    outer_lp = fn.new_label("dan_outer")
    has_item = fn.new_label("dan_pop")
    inner_lp = fn.new_label("dan_inner")
    fn.mark(outer_lp)
    fn.call_expr("Length_1", ("LOCAL", 3))
    fn.push_int(1); fn.emit(19, 3)
    fn.emit_jmp(15, has_item)
    fn.call("WaitFrame_0")
    fn.emit_jmp(16, outer_lp)

    fn.mark(has_item)
    fn.emit(20, 3)
    fn.push_int(8)
    fn.emit(13, fn.str_id("RemoveFirst_1"))
    fn.store_local(4)

    # local5 = min_2(308, max_2(104, stringWidth_1(local4) + 24))
    fn.push_int(308)
    fn.push_int(104)
    fn.call_expr("stringWidth_1", ("LOCAL", 4))
    fn.push_int(24); fn.emit(19, 11)
    fn.push_int(8); fn.emit(13, fn.str_id("max_2"))
    fn.push_int(8); fn.emit(13, fn.str_id("min_2"))
    fn.store_local(5)

    # local7 = boxLeft = local0 - local5 / 2
    fn.push_local(0); fn.push_local(5); fn.push_int(2); fn.emit(19, 14); fn.emit(19, 12); fn.store_local(7)
    fn.push_int(0); fn.store_local(6)

    fn.mark(inner_lp)
    fn.push_local(6); fn.push_local(2); fn.emit(19, 3)
    fn.emit_jmp(15, outer_lp)

    fn.call("setRenderLayer_1", 8)
    fn.push_local(7)
    fn.push_local(1); fn.push_int(12); fn.emit(19, 12)
    fn.push_local(5); fn.push_int(24); fn.push_int(0); fn.push_int(224)
    fn.push_int(8); fn.emit(13, fn.str_id("maskRegion_6")); fn.emit(9, 0)

    # Viền Vàng Hoàng Kim 1px trên/dưới + vạch Lam Lượng Tử 2px hai đầu
    fn.call("setColor_1", 22)
    fn.push_local(7); fn.push_local(1); fn.push_int(12); fn.emit(19, 12); fn.push_local(5); fn.push_int(1)
    fn.push_int(8); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)
    fn.push_local(7); fn.push_local(1); fn.push_int(11); fn.emit(19, 11); fn.push_local(5); fn.push_int(1)
    fn.push_int(8); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)

    fn.call("setColor_1", 32)
    fn.push_local(7); fn.push_local(1); fn.push_int(11); fn.emit(19, 12); fn.push_int(2); fn.push_int(22)
    fn.push_int(8); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)
    fn.push_local(7); fn.push_local(5); fn.emit(19, 11); fn.push_int(2); fn.emit(19, 12)
    fn.push_local(1); fn.push_int(11); fn.emit(19, 12); fn.push_int(2); fn.push_int(22)
    fn.push_int(8); fn.emit(13, fn.str_id("fillRect_4")); fn.emit(9, 0)

    fn.call("pushFontState_3", 22, 0, 2)
    fn.call("drawString_4", ("LOCAL", 4), ("LOCAL", 0), ("LOCAL", 1), 8)
    fn.call("popFontState_0")

    fn.call("WaitFrame_0")
    fn.push_int(1); fn.push_int(11); fn.emit(11, 6)
    fn.emit_jmp(16, inner_lp)
    return fn


def patch_battle_cs(raw: bytes) -> bytes:
    """
    1. Bọc viền đen 4 hướng (style=2) cho toàn bộ hộp lệnh chiến đấu, hộp Vũ khí/Chiêu thức (0038.ie), hộp Tinh thần & hộp tên chiêu nổi (drawActionName_0)!
       Khi thiếu SP hoặc lệnh bị khóa, color 31 = 0xFF4848 tô ĐỎ THẪM rõ nét ngay trong hộp chọn chiêu!
    2. Cân bằng Quá Tải Lõi Lượng Tử chuẩn RPG (35 Thanh S hoặc 40 SP, giật EMP tối đa 650 HP) + tăng trưởng lên cấp chuẩn RPG (+55 HP, +8 SP, +12 Công, +9 Giáp, +4 Lực máy).
    3. Tách khoảng cách số lượng vật phẩm rơi trong showBonus_1 (+105 -> +124) chống dính chữ-số + âm thanh điều hướng menu chiến đấu!
    """
    sc = decode_script(raw)

    replace_script_func(sc, build_auto_wrap_toast_func("showInfo_1"))
    replace_script_func(sc, build_sleek_action_name_func("drawActionName_0"))

    # 0. guideSay_1: lề phải 28px chống đè mũi tên /0088.ae + bọc viền đen 4 hướng sắc nét (style=2)!
    p_gs = SymbolicPatcher(sc, "guideSay_1")
    assert p_gs.sa[dec_ins(sc["short_arrays"][p_gs.fi][28])[1]] == "FontSize"
    assert dec_ins(sc["short_arrays"][p_gs.fi][30]) == (6, -2)
    assert p_gs.sa[dec_ins(sc["short_arrays"][p_gs.fi][80])[1]] == "drawText_7"
    p_gs.replace_pc_range(28, 30, [p_gs.push_int(28)])
    p_gs.insert_before_pc(68, [
        p_gs.push_int(22), p_gs.push_int(0), p_gs.push_int(2),
        p_gs.push_int(10), p_gs.ins(13, p_gs.str_id("pushFontState_3")), p_gs.ins(9, 0),
    ], after_label=False)
    p_gs.insert_before_pc(82, [
        p_gs.push_int(10), p_gs.ins(13, p_gs.str_id("popFontState_0")), p_gs.ins(9, 0),
    ], after_label=False)
    p_gs.commit()

    # 1. appendBattleRole_0: Đội hình Kim Cương 4 máy
    p_app = SymbolicPatcher(sc, "appendBattleRole_0")
    assert dec_ins(sc["short_arrays"][p_app.fi][26]) == (5, 6)
    p_app.insert_before_pc(26, [
        p_app.push_int(6), p_app.ins(23, 6),
        p_app.push_int(17), p_app.ins(23, 6),
    ], after_label=False)
    p_app.commit()

    # 2. selectAction_1: Quá Tải tốn 35 Thanh S hoặc 40 SP (phù hợp từ Tân Thủ LV.1 trở đi!)
    p_sa = SymbolicPatcher(sc, "selectAction_1")
    assert p_sa.sa[dec_ins(sc["short_arrays"][p_sa.fi][7])[1]] == "Vũ khí"
    assert p_sa.sa[dec_ins(sc["short_arrays"][p_sa.fi][9])[1]] == "Tinh thần"
    assert dec_ins(sc["short_arrays"][p_sa.fi][48]) == (2, 1)
    assert dec_ins(sc["short_arrays"][p_sa.fi][99]) == (2, 1)
    assert dec_ins(sc["short_arrays"][p_sa.fi][112]) == (2, 1)

    p_sa.insert_before_pc(9, [p_sa.push_str("Quá Tải"), p_sa.ins(23, 3)], after_label=False)
    p_sa.insert_before_pc(21, [
        p_sa.push_str("Quá Tải - Tốn 35 Thanh S (hoặc 40 SP): +60% Công, hồi 15% HP, phá 30% Giáp địch quanh 3 ô & đánh tiếp!"),
        p_sa.ins(23, 4),
    ], after_label=False)
    p_sa.replace_at_pc(23, [p_sa.push_str("Tiếp tế - Hồi phục 15% HP và 25% SP")])
    p_sa.insert_before_pc(39, [p_sa.push_bool(True), p_sa.ins(23, 5)], after_label=False)

    p_sa.insert_before_pc(41, [
        p_sa.push_str("odUsed"), p_sa.push_int(1), p_sa.ins(6, -1),
        p_sa.push_int(0), p_sa.ins(19, 4),
        p_sa.jmp(15, "L_OD_DISABLE"),
        p_sa.push_int(1), p_sa.push_int(13), p_sa.push_int(2), p_sa.ins(6, 1),
        p_sa.push_int(35), p_sa.ins(19, 3),
        p_sa.jmp(15, "L_OD_READY"),
        p_sa.push_int(1), p_sa.push_int(5), p_sa.push_int(2), p_sa.ins(6, 1),
        p_sa.push_int(40), p_sa.ins(19, 3),
        p_sa.jmp(15, "L_OD_READY"),
        p_sa.lbl("L_OD_DISABLE"),
        p_sa.push_int(1), p_sa.push_int(1), p_sa.push_bool(False), p_sa.ins(8, 4),
        p_sa.lbl("L_OD_READY"),
    ], after_label=False)
    p_sa.replace_at_pc(48, [p_sa.push_int(2)])
    p_sa.replace_at_pc(112, [p_sa.push_int(2)])

    p_sa.replace_pc_range(99, 104, [
        p_sa.push_int(1), p_sa.jmp(17, "L_SA_OD"),
        p_sa.push_int(2), p_sa.jmp(17, "PC_112"),
        p_sa.push_int(3), p_sa.jmp(17, "PC_126"),
        p_sa.push_int(4), p_sa.jmp(17, "PC_131"),
    ])
    p_sa.insert_before_pc(107, [
        p_sa.lbl("L_SA_OD"),
        p_sa.push_int(1), p_sa.push_int(1), p_sa.ins(6, 4),
        p_sa.jmp(15, "L_SA_OD_FAIL"),
        p_sa.push_str("done"), p_sa.push_int(1), p_sa.push_bool(True), p_sa.ins(8, -1),
        p_sa.jmp(16, "PC_146"),
        p_sa.lbl("L_SA_OD_FAIL"),
        p_sa.push_str("odUsed"), p_sa.push_int(1), p_sa.ins(6, -1),
        p_sa.push_int(0), p_sa.ins(19, 7),
        p_sa.jmp(15, "L_SA_OD_NO_EN"),
        p_sa.push_str("Chiến Giáp đã kích hoạt Quá Tải trong lượt này!"),
        p_sa.push_int(6), p_sa.ins(13, p_sa.str_id("showInfo_1")), p_sa.ins(9, 0),
        p_sa.jmp(16, "PC_146"),
        p_sa.lbl("L_SA_OD_NO_EN"),
        p_sa.push_str("$C23Chưa đủ năng lượng!$C20 Cần 35 Thanh S hoặc 40 SP để kích hoạt Quá Tải!"),
        p_sa.push_int(6), p_sa.ins(13, p_sa.str_id("showInfo_1")), p_sa.ins(9, 0),
        p_sa.jmp(16, "PC_146"),
    ], after_label=False)
    p_sa.commit()

    # 2b. showActionMenu_4: Căn tâm 5 nút + viền chữ đen 4 hướng (PC_68: 0 -> 2) + âm thanh di chuyển/chọn!
    p_am = SymbolicPatcher(sc, "showActionMenu_4")
    assert dec_ins(sc["short_arrays"][p_am.fi][40]) == (2, 27)
    assert dec_ins(sc["short_arrays"][p_am.fi][49]) == (2, 9)
    assert dec_ins(sc["short_arrays"][p_am.fi][68]) == (2, 0)
    p_am.replace_at_pc(40, [p_am.push_int(24)])
    p_am.replace_at_pc(49, [p_am.push_int(21)])
    p_am.replace_at_pc(68, [p_am.push_int(2)])
    p_am.insert_before_pc(162, [
        p_am.push_str("/sfx_ui.wav"), p_am.push_int(13), p_am.ins(13, p_am.str_id("playSE_1")), p_am.ins(9, 0),
    ], after_label=False)
    for pc_mv in (180, 200):
        p_am.insert_before_pc(pc_mv, [
            p_am.push_str("/sfx_cursor.wav"), p_am.push_int(13), p_am.ins(13, p_am.str_id("playSE_1")), p_am.ins(9, 0),
        ], after_label=False)
    p_am.commit()

    # 2c. showWeaponMenu_3 (Hộp chọn Chiêu thức / Vũ khí 0038.ie): chữ viền đen 4 hướng sắc nét (PC_66: 0 -> 2) + SFX!
    p_wm = SymbolicPatcher(sc, "showWeaponMenu_3")
    assert dec_ins(sc["short_arrays"][p_wm.fi][66]) == (2, 0)
    p_wm.replace_at_pc(66, [p_wm.push_int(2)])
    p_wm.insert_before_pc(246, [
        p_wm.push_str("/sfx_ui.wav"), p_wm.push_int(14), p_wm.ins(13, p_wm.str_id("playSE_1")), p_wm.ins(9, 0),
    ], after_label=False)
    p_wm.insert_before_pc(258, [
        p_wm.push_str("/sfx_cancel.wav"), p_wm.push_int(14), p_wm.ins(13, p_wm.str_id("playSE_1")), p_wm.ins(9, 0),
    ], after_label=False)
    for pc_mv in (272, 288):
        p_wm.insert_before_pc(pc_mv, [
            p_wm.push_str("/sfx_cursor.wav"), p_wm.push_int(14), p_wm.ins(13, p_wm.str_id("playSE_1")), p_wm.ins(9, 0),
        ], after_label=False)
    p_wm.commit()

    # 3. playerControl_0: Quá Tải cân bằng (40 SP, trần EMP 650 HP) + âm thanh Tinh Thần (/sfx_spirit.wav)
    p_ctl = SymbolicPatcher(sc, "playerControl_0")
    assert dec_ins(sc["short_arrays"][p_ctl.fi][26]) == (1, 0)
    assert dec_ins(sc["short_arrays"][p_ctl.fi][67]) == (2, 1)
    assert dec_ins(sc["short_arrays"][p_ctl.fi][106]) == (2, 3)
    assert dec_ins(sc["short_arrays"][p_ctl.fi][121]) == (2, 12)
    assert dec_ins(sc["short_arrays"][p_ctl.fi][123]) == (9, 0)
    assert dec_ins(sc["short_arrays"][p_ctl.fi][257]) == (2, 10)
    assert dec_ins(sc["short_arrays"][p_ctl.fi][280]) == (2, 20)

    p_ctl.insert_before_pc(26, [
        p_ctl.push_str("odUsed"), p_ctl.push_int(1), p_ctl.push_int(0), p_ctl.ins(8, -1),
        p_ctl.lbl("L_OD_REOPEN"),
    ], after_label=False)

    p_ctl.replace_pc_range(67, 72, [
        p_ctl.push_int(1), p_ctl.jmp(17, "L_EXEC_OVERDRIVE"),
        p_ctl.push_int(2), p_ctl.jmp(17, "PC_106"),
        p_ctl.push_int(3), p_ctl.jmp(17, "PC_242"),
        p_ctl.push_int(4), p_ctl.jmp(17, "PC_322"),
    ])

    p_ctl.insert_before_pc(106, [
        p_ctl.push_str("/sfx_spirit.wav"), p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("playSE_1")), p_ctl.ins(9, 0),
    ], after_label=True)

    p_ctl.replace_at_pc(257, [p_ctl.push_int(15)])
    p_ctl.replace_at_pc(280, [p_ctl.push_int(25)])

    p_ctl.insert_before_pc(123, [
        p_ctl.push_int(98), p_ctl.jmp(17, "L_SPIRIT_98"),
        p_ctl.push_int(99), p_ctl.jmp(17, "L_SPIRIT_99"),
    ], after_label=False)

    party_blk = [
        p_ctl.lbl("L_SPIRIT_98"),
        p_ctl.push_str("playerRole"), p_ctl.push_int(1), p_ctl.ins(6, -1), p_ctl.ins(22, 6),
        p_ctl.push_int(0), p_ctl.ins(22, 7),
        p_ctl.lbl("L_S98_LOOP"),
        p_ctl.ins(5, 7),
        p_ctl.ins(5, 6), p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("Length_1")),
        p_ctl.ins(19, 3),
        p_ctl.jmp(15, "PC_200"),
        p_ctl.ins(5, 7), p_ctl.push_int(1), p_ctl.ins(6, 6), p_ctl.ins(22, 8),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(65), p_ctl.ins(19, 13), p_ctl.push_int(100), p_ctl.ins(19, 14),
        p_ctl.ins(19, 11),
        p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("min_2")),
        p_ctl.ins(8, 8),
        p_ctl.push_int(1), p_ctl.push_int(11), p_ctl.ins(11, 7),
        p_ctl.jmp(16, "L_S98_LOOP"),

        p_ctl.lbl("L_SPIRIT_99"),
        p_ctl.push_null(), p_ctl.ins(22, 9),
        p_ctl.push_int(6), p_ctl.push_int(13), p_ctl.ins(20, 9), p_ctl.push_bool(True),
        p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("getItem_4")), p_ctl.ins(9, 0),
        p_ctl.push_str("playerRole"), p_ctl.push_int(1), p_ctl.ins(6, -1), p_ctl.ins(22, 6),
        p_ctl.push_int(0), p_ctl.ins(22, 7),
        p_ctl.lbl("L_S99_LOOP"),
        p_ctl.ins(5, 7),
        p_ctl.ins(5, 6), p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("Length_1")),
        p_ctl.ins(19, 3),
        p_ctl.jmp(15, "PC_200"),
        p_ctl.ins(5, 7), p_ctl.push_int(1), p_ctl.ins(6, 6), p_ctl.ins(22, 8),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(50), p_ctl.ins(19, 13), p_ctl.push_int(100), p_ctl.ins(19, 14),
        p_ctl.ins(19, 11),
        p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("min_2")),
        p_ctl.ins(8, 8),
        p_ctl.ins(5, 8), p_ctl.ins(5, 9), p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("appendState_2")), p_ctl.ins(9, 0),
        p_ctl.push_int(1), p_ctl.push_int(11), p_ctl.ins(11, 7),
        p_ctl.jmp(16, "L_S99_LOOP"),
    ]
    p_ctl.insert_before_pc(195, party_blk, after_label=False)

    overdrive_blk = [
        p_ctl.lbl("L_EXEC_OVERDRIVE"),
        p_ctl.push_str("odUsed"), p_ctl.push_int(1), p_ctl.push_int(1), p_ctl.ins(8, -1),
        p_ctl.push_int(1), p_ctl.push_int(13), p_ctl.push_int(2), p_ctl.ins(6, 1),
        p_ctl.push_int(35), p_ctl.ins(19, 3),
        p_ctl.ins(18, 10),
        p_ctl.jmp(15, "L_OD_PAY_SP"),
        p_ctl.push_int(1), p_ctl.push_int(13), p_ctl.push_int(2),
        p_ctl.push_int(35), p_ctl.push_int(12), p_ctl.ins(12, 1),
        p_ctl.jmp(16, "L_OD_PAID"),
        p_ctl.lbl("L_OD_PAY_SP"),
        p_ctl.push_int(1), p_ctl.push_int(5), p_ctl.push_int(2),
        p_ctl.push_int(40), p_ctl.push_int(12), p_ctl.ins(12, 1),
        p_ctl.lbl("L_OD_PAID"),

        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 1),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2), p_ctl.ins(6, 1),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 1),
        p_ctl.push_int(15), p_ctl.ins(19, 13), p_ctl.push_int(100), p_ctl.ins(19, 14),
        p_ctl.ins(19, 11),
        p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("min_2")),
        p_ctl.ins(8, 1),

        p_ctl.push_null(), p_ctl.ins(22, 10),
        p_ctl.push_int(6), p_ctl.push_int(13), p_ctl.ins(20, 10), p_ctl.push_bool(True),
        p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("getItem_4")), p_ctl.ins(9, 0),
        p_ctl.ins(5, 1), p_ctl.ins(5, 10),
        p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("appendState_2")), p_ctl.ins(9, 0),

        p_ctl.push_str("/sfx_overdrive.wav"), p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("playSE_1")), p_ctl.ins(9, 0),
        p_ctl.ins(5, 1), p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("getRoleSprite_1")),
        p_ctl.ins(22, 10),
        p_ctl.ins(5, 10), p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("computeSpritePos_1")),
        p_ctl.ins(22, 11),
        p_ctl.push_str("/0171.ae"), p_ctl.push_bool(True),
        p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("createPlayer_2")),
        p_ctl.push_int(0), p_ctl.push_int(6),
        p_ctl.push_int(0), p_ctl.push_int(1), p_ctl.ins(6, 11),
        p_ctl.push_int(1), p_ctl.push_int(1), p_ctl.ins(6, 11),
        p_ctl.push_int(0), p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("waitPlayerFinish_6")), p_ctl.ins(9, 0),

        p_ctl.ins(5, 10), p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("getSpritePos_1")),
        p_ctl.ins(22, 11),
        p_ctl.push_null(), p_ctl.ins(22, 12),
        p_ctl.push_int(4),
        p_ctl.push_int(0), p_ctl.push_int(1), p_ctl.ins(6, 11),
        p_ctl.push_int(1), p_ctl.push_int(1), p_ctl.ins(6, 11),
        p_ctl.ins(20, 12),
        p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("affectM_4")), p_ctl.ins(9, 0),

        p_ctl.ins(5, 12), p_ctl.push_null(), p_ctl.ins(19, 7),
        p_ctl.jmp(15, "L_OD_EMP_DONE"),
        p_ctl.push_int(0), p_ctl.ins(22, 13),
        p_ctl.lbl("L_OD_EMP_LP"),
        p_ctl.ins(5, 13),
        p_ctl.ins(5, 12), p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("Length_1")),
        p_ctl.ins(19, 3),
        p_ctl.jmp(15, "L_OD_EMP_DONE"),
        p_ctl.ins(5, 13), p_ctl.push_int(1), p_ctl.ins(6, 12), p_ctl.ins(22, 10),
        p_ctl.push_int(1), p_ctl.push_int(8), p_ctl.push_int(2),
        p_ctl.push_int(1), p_ctl.push_int(8), p_ctl.push_int(2), p_ctl.ins(6, 10),
        p_ctl.push_int(70), p_ctl.ins(19, 13), p_ctl.push_int(100), p_ctl.ins(19, 14),
        p_ctl.ins(8, 10),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2),
        p_ctl.push_int(1),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2), p_ctl.ins(6, 10),
        p_ctl.push_int(650),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 10),
        p_ctl.push_int(10), p_ctl.ins(19, 13), p_ctl.push_int(100), p_ctl.ins(19, 14),
        p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("min_2")),
        p_ctl.ins(19, 12),
        p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("max_2")),
        p_ctl.ins(8, 10),
        p_ctl.push_int(1), p_ctl.push_int(11), p_ctl.ins(11, 13),
        p_ctl.jmp(16, "L_OD_EMP_LP"),
        p_ctl.lbl("L_OD_EMP_DONE"),

        p_ctl.push_str("Quá Tải Lõi: +60% Công & Phá 30% Giáp!"),
        p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("showActionName_1")), p_ctl.ins(9, 0),
        p_ctl.push_int(1050), p_ctl.push_int(15), p_ctl.ins(13, p_ctl.str_id("WaitTime_1")), p_ctl.ins(9, 0),
        p_ctl.jmp(16, "L_OD_REOPEN"),
    ]
    p_ctl.insert_before_pc(337, overdrive_blk, after_label=False)
    p_ctl.commit()

    # 3b. roundEvent_0: Bão Từ Tinh Vân mỗi 3 hiệp
    p_re = SymbolicPatcher(sc, "roundEvent_0")
    assert dec_ins(sc["short_arrays"][p_re.fi][50]) == (10, 0)
    p_re.insert_before_pc(50, [
        p_re.ins(5, 1), p_re.push_int(0), p_re.ins(19, 2),
        p_re.jmp(15, "L_RE_STORM_END"),
        p_re.ins(5, 1), p_re.push_int(6), p_re.ins(19, 16),
        p_re.push_int(0), p_re.ins(19, 4),
        p_re.jmp(15, "L_RE_STORM_END"),
        p_re.push_str("playerRole"), p_re.push_int(1), p_re.ins(6, -1), p_re.ins(22, 4),
        p_re.push_int(0), p_re.ins(22, 5),
        p_re.lbl("L_RE_STORM_LP"),
        p_re.ins(5, 5),
        p_re.ins(5, 4), p_re.push_int(8), p_re.ins(13, p_re.str_id("Length_1")),
        p_re.ins(19, 3),
        p_re.jmp(15, "L_RE_STORM_MSG"),
        p_re.ins(5, 5), p_re.push_int(1), p_re.ins(6, 4), p_re.ins(22, 6),
        p_re.push_int(1), p_re.push_int(13), p_re.push_int(2),
        p_re.push_int(100),
        p_re.push_int(1), p_re.push_int(13), p_re.push_int(2), p_re.ins(6, 6),
        p_re.push_int(25), p_re.ins(19, 11),
        p_re.push_int(8), p_re.ins(13, p_re.str_id("min_2")),
        p_re.ins(8, 6),
        p_re.push_int(1), p_re.push_int(5), p_re.push_int(2),
        p_re.push_int(1), p_re.push_int(4), p_re.push_int(2), p_re.ins(6, 6),
        p_re.push_int(1), p_re.push_int(5), p_re.push_int(2), p_re.ins(6, 6),
        p_re.push_int(1), p_re.push_int(4), p_re.push_int(2), p_re.ins(6, 6),
        p_re.push_int(15), p_re.ins(19, 13), p_re.push_int(100), p_re.ins(19, 14),
        p_re.ins(19, 11),
        p_re.push_int(8), p_re.ins(13, p_re.str_id("min_2")),
        p_re.ins(8, 6),
        p_re.push_int(1), p_re.push_int(11), p_re.ins(11, 5),
        p_re.jmp(16, "L_RE_STORM_LP"),
        p_re.lbl("L_RE_STORM_MSG"),
        p_re.push_str("Bão Từ Tinh Vân: Toàn đội +25 Thanh S & +15% SP!"),
        p_re.push_int(8), p_re.ins(13, p_re.str_id("showActionName_1")), p_re.ins(9, 0),
        p_re.push_int(1050), p_re.push_int(8), p_re.ins(13, p_re.str_id("WaitTime_1")), p_re.ins(9, 0),
        p_re.lbl("L_RE_STORM_END"),
    ], after_label=False)
    p_re.commit()

    # 3c. showSkillMenu_2: căn tâm 5 Tinh Thần + chữ có viền đen 4 hướng (PC_63: 1->30, PC_65: 0->2) + SFX!
    p_sm = SymbolicPatcher(sc, "showSkillMenu_2")
    assert dec_ins(sc["short_arrays"][p_sm.fi][38]) == (2, 27)
    assert dec_ins(sc["short_arrays"][p_sm.fi][47]) == (5, 1)
    assert dec_ins(sc["short_arrays"][p_sm.fi][63]) == (2, 1)
    assert dec_ins(sc["short_arrays"][p_sm.fi][65]) == (2, 0)
    p_sm.replace_at_pc(38, [p_sm.push_int(25)])
    p_sm.insert_before_pc(47, [
        p_sm.push_int(16), p_sm.push_int(11), p_sm.ins(11, 6),
    ], after_label=False)
    p_sm.replace_at_pc(63, [p_sm.push_int(30)])
    p_sm.replace_at_pc(65, [p_sm.push_int(2)])
    p_sm.insert_before_pc(150, [
        p_sm.push_str("/sfx_ui.wav"), p_sm.push_int(12), p_sm.ins(13, p_sm.str_id("playSE_1")), p_sm.ins(9, 0),
    ], after_label=False)
    p_sm.insert_before_pc(166, [
        p_sm.push_str("/sfx_cancel.wav"), p_sm.push_int(12), p_sm.ins(13, p_sm.str_id("playSE_1")), p_sm.ins(9, 0),
    ], after_label=False)
    for pc_mv in (184, 206):
        p_sm.insert_before_pc(pc_mv, [
            p_sm.push_str("/sfx_cursor.wav"), p_sm.push_int(12), p_sm.ins(13, p_sm.str_id("playSE_1")), p_sm.ins(9, 0),
        ], after_label=False)
    p_sm.commit()

    # 4. showBonus_1: Tăng trưởng lên cấp cân bằng RPG (+55 HP, +8 SP, +12 Công, +9 Giáp, +4 Lực máy)
    #    & dịch cột số lượng vật phẩm rơi +105 -> +124 chống dính chữ-số!
    p_bn = SymbolicPatcher(sc, "showBonus_1")
    assert dec_ins(sc["short_arrays"][p_bn.fi][175]) == (12, 4)
    assert p_bn.sa[dec_ins(sc["short_arrays"][p_bn.fi][176])[1]] == "money"
    assert dec_ins(sc["short_arrays"][p_bn.fi][245]) == (8, 4)
    assert p_bn.sa[dec_ins(sc["short_arrays"][p_bn.fi][288])[1]] == "x"
    assert dec_ins(sc["short_arrays"][p_bn.fi][491]) == (2, 105)
    p_bn.replace_at_pc(288, [p_bn.push_str(" x")])
    p_bn.replace_at_pc(491, [p_bn.push_int(124)])

    def emit_role_lv_growth(patcher: SymbolicPatcher, role_loc: int, fs: int = 23) -> list:
        g_ins = []
        for col_i, inc_v in ((2, 55), (4, 8), (6, 12), (8, 9), (9, 4)):
            g_ins.extend([
                patcher.push_int(5), patcher.push_int(col_i), patcher.push_int(2),
                patcher.push_int(5), patcher.push_int(col_i), patcher.push_int(2),
                patcher.ins(6, role_loc),
                patcher.push_int(inc_v), patcher.ins(19, 11),
                patcher.ins(8, role_loc),
            ])
        g_ins.extend([
            patcher.ins(5, role_loc),
            patcher.push_int(fs),
            patcher.ins(13, patcher.str_id("computeProperty_1")),
            patcher.ins(9, 0),
        ])
        return g_ins

    ally_exp_blk = [
        p_bn.push_str("/sfx_win.wav"), p_bn.push_int(23), p_bn.ins(13, p_bn.str_id("playSE_1")), p_bn.ins(9, 0),
        p_bn.push_str("charList"), p_bn.push_int(1), p_bn.ins(21, -2), p_bn.ins(22, 20),
        p_bn.push_int(1), p_bn.ins(22, 21),
        p_bn.lbl("L_ALLY_EXP_FOR"),
        p_bn.ins(5, 21),
        p_bn.ins(5, 20), p_bn.push_int(23), p_bn.ins(13, p_bn.str_id("Length_1")),
        p_bn.ins(19, 3),
        p_bn.jmp(15, "L_ALLY_EXP_END"),
        p_bn.ins(5, 21), p_bn.push_int(1), p_bn.ins(21, 20), p_bn.ins(22, 22),
        p_bn.push_int(2), p_bn.push_int(2), p_bn.push_int(2),
        p_bn.push_int(0), p_bn.push_int(1), p_bn.ins(6, 0),
        p_bn.push_int(11), p_bn.ins(12, 22),
        p_bn.lbl("L_ALLY_LV_WHILE"),
        p_bn.push_int(2), p_bn.push_int(1), p_bn.push_int(2), p_bn.ins(6, 22),
        p_bn.push_int(99), p_bn.ins(19, 3),
        p_bn.jmp(15, "L_ALLY_NEXT"),
        p_bn.push_int(2), p_bn.push_int(2), p_bn.push_int(2), p_bn.ins(6, 22),
        p_bn.push_int(2), p_bn.push_int(3), p_bn.push_int(2), p_bn.ins(6, 22),
        p_bn.ins(19, 6),
        p_bn.jmp(15, "L_ALLY_NEXT"),
        p_bn.push_int(2), p_bn.push_int(2), p_bn.push_int(2),
        p_bn.push_int(2), p_bn.push_int(3), p_bn.push_int(2), p_bn.ins(6, 22),
        p_bn.push_int(12), p_bn.ins(12, 22),
        p_bn.push_int(2), p_bn.push_int(1), p_bn.push_int(2),
        p_bn.push_int(1), p_bn.push_int(11), p_bn.ins(12, 22),
        p_bn.push_int(2), p_bn.push_int(3), p_bn.push_int(2),
        p_bn.push_int(2), p_bn.push_int(1), p_bn.push_int(2), p_bn.ins(6, 22),
        p_bn.push_int(23), p_bn.ins(13, p_bn.str_id("computeExp_1")),
        p_bn.ins(8, 22),
    ] + emit_role_lv_growth(p_bn, 22, 23) + [
        p_bn.jmp(16, "L_ALLY_LV_WHILE"),
        p_bn.lbl("L_ALLY_NEXT"),
        p_bn.push_int(1), p_bn.push_int(11), p_bn.ins(11, 21),
        p_bn.jmp(16, "L_ALLY_EXP_FOR"),
        p_bn.lbl("L_ALLY_EXP_END"),
    ]
    p_bn.insert_before_pc(176, ally_exp_blk, after_label=False)
    p_bn.insert_before_pc(246, emit_role_lv_growth(p_bn, 4, 23), after_label=False)
    p_bn.commit()

    # 5. machSay_2 (lề phải 28px chống đè mũi tên /0088.ae + viền đen 4 hướng)
    p_ms = SymbolicPatcher(sc, "machSay_2")
    assert p_ms.sa[dec_ins(sc["short_arrays"][p_ms.fi][70])[1]] == "say"
    assert p_ms.sa[dec_ins(sc["short_arrays"][p_ms.fi][99])[1]] == "FontSize"
    assert dec_ins(sc["short_arrays"][p_ms.fi][101]) == (6, -2)
    assert p_ms.sa[dec_ins(sc["short_arrays"][p_ms.fi][163])[1]] == "drawText_7"
    p_ms.replace_pc_range(99, 101, [p_ms.push_int(28)])
    p_ms.insert_before_pc(70, [
        p_ms.ins(5, 4), p_ms.push_null(), p_ms.ins(19, 4),
        p_ms.jmp(15, "L_MS_OK"),
        p_ms.ins(5, 2), p_ms.push_int(12), p_ms.ins(13, p_ms.str_id("Length_1")),
        p_ms.push_int(0), p_ms.ins(19, 2),
        p_ms.jmp(15, "L_MS_ABORT"),
        p_ms.push_int(0), p_ms.push_int(1), p_ms.ins(6, 2), p_ms.ins(7, 4),
        p_ms.jmp(16, "L_MS_OK"),
        p_ms.lbl("L_MS_ABORT"),
        p_ms.push_null(), p_ms.ins(14, 0),
        p_ms.lbl("L_MS_OK"),
    ], after_label=True)
    p_ms.insert_before_pc(151, [
        p_ms.push_int(20), p_ms.push_int(0), p_ms.push_int(2),
        p_ms.push_int(12), p_ms.ins(13, p_ms.str_id("pushFontState_3")), p_ms.ins(9, 0),
    ], after_label=False)
    p_ms.insert_before_pc(165, [
        p_ms.push_int(12), p_ms.ins(13, p_ms.str_id("popFontState_0")), p_ms.ins(9, 0),
    ], after_label=False)
    p_ms.commit()
    return encode_script(sc)


def patch_galaxy_cs(raw: bytes) -> bytes:
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "showMap_3")
    assert dec_ins(sc["short_arrays"][p.fi][276]) == (5, 2)
    assert dec_ins(sc["short_arrays"][p.fi][277]) == (5, 13)
    assert dec_ins(sc["short_arrays"][p.fi][278]) == (19, 7)
    p.replace_pc_range(276, 279, [])
    p.commit()
    return encode_script(sc)


def patch_menu_cs(raw: bytes) -> bytes:
    """
    1. Tối ưu 0 tạo ảnh lặp: đưa toàn bộ createImage_2('/0591.ie') & createImage_2('/0592.ie') ra khỏi vòng lặp 45 FPS!
    2. Dịch tọa độ X của dãy chữ số HP / SP (+122 -> +136, +132 -> +144) trong showMain_0, showProperty_0, showEquip_0 chống dính nhãn HP/SP!
    3. Thu gọn khoảng cách 5 dòng Tinh Thần trong showSkill_0 (y=74, dy=18) + chữ viền đen 4 hướng không bao giờ chạm viền dưới!
    4. Tích hợp SFX điều hướng menu!
    """
    sc = decode_script(raw)
    replace_script_func(sc, build_get_vip_tier_func("getVipTier_1"))

    # 1. showSkill_0 (y=74, dy=18 -> 5 dòng Tinh Thần nằm gọn 100% trong khung trên!)
    ps = SymbolicPatcher(sc, "showSkill_0")
    assert dec_ins(sc["short_arrays"][ps.fi][203]) == (5, 18)
    assert dec_ins(sc["short_arrays"][ps.fi][229]) == (2, 80)
    assert dec_ins(sc["short_arrays"][ps.fi][271]) == (2, 23)
    assert dec_ins(sc["short_arrays"][ps.fi][285]) == (5, 15)
    ps.replace_at_pc(229, [ps.push_int(74)])
    ps.replace_at_pc(271, [ps.push_int(18)])

    ps.insert_before_pc(203, [
        ps.push_int(20), ps.push_int(0), ps.push_int(2),
        ps.push_int(23), ps.ins(13, ps.str_id("pushFontState_3")), ps.ins(9, 0),
    ], after_label=False)
    ps.insert_before_pc(285, [
        ps.push_int(23), ps.ins(13, ps.str_id("popFontState_0")), ps.ins(9, 0),
    ], after_label=True)

    slide_blk = [
        ps.ins(5, 18),
        ps.ins(5, 15), ps.push_int(2), ps.ins(19, 2),
        ps.jmp(15, "L_SK_NO_OFF"),
        ps.ins(5, 15), ps.push_int(2), ps.ins(19, 12), ps.ins(19, 11),
        ps.lbl("L_SK_NO_OFF"),
        ps.ins(22, 22),
        ps.ins(5, 22), ps.ins(5, 14), ps.ins(19, 3),
        ps.jmp(15, "PC_285"),
    ]
    ps.insert_before_pc(207, slide_blk, after_label=True)
    for pc_col in (207, 213, 225, 239):
        assert dec_ins(sc["short_arrays"][ps.fi][pc_col]) == (5, 18)
        ps.replace_at_pc(pc_col, [ps.ins(5, 22)])
    assert dec_ins(sc["short_arrays"][ps.fi][222]) == (2, 19)
    ps.replace_at_pc(222, [ps.push_int(23)])
    for pc_fs in (235, 253, 268):
        assert dec_ins(sc["short_arrays"][ps.fi][pc_fs]) == (2, 22)
        ps.replace_at_pc(pc_fs, [ps.push_int(23)])
    ps.insert_before_pc(327, [
        ps.push_str("/sfx_cancel.wav"), ps.push_int(23), ps.ins(13, ps.str_id("playSE_1")), ps.ins(9, 0),
    ], after_label=False)
    ps.commit()

    # 2. Main_0
    pm0 = SymbolicPatcher(sc, "Main_0")
    assert dec_ins(sc["short_arrays"][pm0.fi][26]) == (5, 2)
    extra_names = []
    for nm in ("Hồng Ưng", "Bá Vương", "Phi Tường", "Thiên Vũ"):
        extra_names.extend([pm0.push_str(nm), pm0.ins(23, 2)])
    pm0.insert_before_pc(26, extra_names, after_label=False)
    pm0.commit()

    # 3. showMain_0 (cache /0591.ie + dịch HP/SP +136/+144 + SFX)
    pm = SymbolicPatcher(sc, "showMain_0")
    assert dec_ins(sc["short_arrays"][pm.fi][138]) == (1, 1)
    assert dec_ins(sc["short_arrays"][pm.fi][297]) == (5, 26)
    assert dec_ins(sc["short_arrays"][pm.fi][562])[0] == 16

    pm.insert_before_pc(138, [
        pm.push_str("cardOff"), pm.push_int(1), pm.push_int(0), pm.ins(8, -1),
        pm.push_str("vip591"), pm.push_int(1),
        pm.push_str("/0591.ie"), pm.push_bool(True), pm.push_int(26), pm.ins(13, pm.str_id("createImage_2")),
        pm.ins(8, -1),
    ], after_label=False)

    for pc_card in (297, 301, 316, 329):
        assert dec_ins(sc["short_arrays"][pm.fi][pc_card]) == (5, 26)
        pm.replace_at_pc(pc_card, [pm.ins(5, 29)])
    for pc_fs27 in (312, 326):
        assert dec_ins(sc["short_arrays"][pm.fi][pc_fs27]) == (2, 27)
        pm.replace_at_pc(pc_fs27, [pm.push_int(30)])
    pm.insert_before_pc(297, [
        pm.ins(5, 26),
        pm.push_str("cardOff"), pm.push_int(1), pm.ins(6, -1),
        pm.ins(19, 11),
        pm.ins(22, 29),
    ], after_label=True)

    pm.replace_pc_range(334, 338, [
        pm.push_int(2), pm.push_int(1), pm.push_int(2), pm.ins(6, 27),
    ])

    pm.insert_before_pc(333, [
        pm.push_str("vip591"), pm.push_int(1), pm.ins(6, -1),
        pm.ins(5, 27), pm.push_int(31), pm.ins(13, pm.str_id("getVipTier_1")),
        pm.ins(5, 7), pm.ins(5, 25), pm.push_int(0),
        pm.push_int(31), pm.ins(13, pm.str_id("drawImage_5")), pm.ins(9, 0),
    ], after_label=False)

    for pc_122 in (363, 373, 419, 429):
        assert dec_ins(sc["short_arrays"][pm.fi][pc_122]) == (2, 122)
        pm.replace_at_pc(pc_122, [pm.push_int(136)])
    for pc_132 in (388, 444):
        assert dec_ins(sc["short_arrays"][pm.fi][pc_132]) == (2, 132)
        pm.replace_at_pc(pc_132, [pm.push_int(144)])

    pm.insert_before_pc(484, [
        pm.push_str("/sfx_ui.wav"), pm.push_int(27), pm.ins(13, pm.str_id("playSE_1")), pm.ins(9, 0),
    ], after_label=False)

    pm.insert_before_pc(562, [
        pm.push_str("Act_Down"), pm.push_int(26), pm.ins(13, pm.str_id("getKeyState_1")),
        pm.jmp(15, "L_MAIN_CHK_UP"),
        pm.push_str("/sfx_cursor.wav"), pm.push_int(26), pm.ins(13, pm.str_id("playSE_1")), pm.ins(9, 0),
        pm.push_int(26), pm.ins(13, pm.str_id("clearInput_0")), pm.ins(9, 0),
        pm.push_str("cardOff"), pm.push_int(1), pm.ins(6, -1),
        pm.push_int(3), pm.ins(19, 11),
        pm.ins(5, 19), pm.ins(19, 3),
        pm.jmp(15, "L_MAIN_CHK_UP"),
        pm.push_str("cardOff"), pm.push_int(1),
        pm.push_str("cardOff"), pm.push_int(1), pm.ins(6, -1),
        pm.push_int(1), pm.ins(19, 11),
        pm.ins(8, -1),
        pm.lbl("L_MAIN_CHK_UP"),
        pm.push_str("Act_Up"), pm.push_int(26), pm.ins(13, pm.str_id("getKeyState_1")),
        pm.jmp(15, "L_MAIN_KEY_END"),
        pm.push_str("/sfx_cursor.wav"), pm.push_int(26), pm.ins(13, pm.str_id("playSE_1")), pm.ins(9, 0),
        pm.push_int(26), pm.ins(13, pm.str_id("clearInput_0")), pm.ins(9, 0),
        pm.push_str("cardOff"), pm.push_int(1), pm.ins(6, -1),
        pm.push_int(0), pm.ins(19, 2),
        pm.jmp(15, "L_MAIN_KEY_END"),
        pm.push_str("cardOff"), pm.push_int(1),
        pm.push_str("cardOff"), pm.push_int(1), pm.ins(6, -1),
        pm.push_int(1), pm.ins(19, 12),
        pm.ins(8, -1),
        pm.lbl("L_MAIN_KEY_END"),
    ], after_label=True)
    pm.commit()

    # 4. showProperty_0 (cache /0592.ie ở đầu hàm + dịch LV. +10px chống dính tên máy + dịch HP/SP +136/+144)
    pp = SymbolicPatcher(sc, "showProperty_0")
    assert dec_ins(sc["short_arrays"][pp.fi][212]) == (2, 45)
    assert dec_ins(sc["short_arrays"][pp.fi][230]) == (2, 69)
    assert pp.sa[dec_ins(sc["short_arrays"][pp.fi][245])[1]] == "drawPlayer_5"
    pp.insert_before_pc(0, [
        pp.push_str("vip592"), pp.push_int(1),
        pp.push_str("/0592.ie"), pp.push_bool(True), pp.push_int(2), pp.ins(13, pp.str_id("createImage_2")),
        pp.ins(8, -1),
    ], after_label=False)
    pp.replace_at_pc(212, [pp.push_int(55)])
    pp.replace_at_pc(230, [pp.push_int(79)])
    pp.insert_before_pc(239, [
        pp.push_str("vip592"), pp.push_int(1), pp.ins(6, -1),
        pp.ins(5, 27), pp.push_int(35), pp.ins(13, pp.str_id("getVipTier_1")),
        pp.push_int(104), pp.push_int(45), pp.push_int(0),
        pp.push_int(35), pp.ins(13, pp.str_id("drawImage_5")), pp.ins(9, 0),
    ], after_label=False)
    for pc_122 in (279, 289, 335, 345):
        assert dec_ins(sc["short_arrays"][pp.fi][pc_122]) == (2, 122)
        pp.replace_at_pc(pc_122, [pp.push_int(136)])
    for pc_132 in (304, 360):
        assert dec_ins(sc["short_arrays"][pp.fi][pc_132]) == (2, 132)
        pp.replace_at_pc(pc_132, [pp.push_int(144)])
    pp.commit()

    # 5. showEquip_0 (cache /0592.ie ở đầu hàm + dịch LV. +10px chống dính tên máy + dịch HP/SP +136/+144)
    pe = SymbolicPatcher(sc, "showEquip_0")
    assert dec_ins(sc["short_arrays"][pe.fi][273]) == (2, 45)
    assert dec_ins(sc["short_arrays"][pe.fi][291]) == (2, 69)
    assert pe.sa[dec_ins(sc["short_arrays"][pe.fi][306])[1]] == "drawPlayer_5"
    pe.insert_before_pc(0, [
        pe.push_str("vip592"), pe.push_int(1),
        pe.push_str("/0592.ie"), pe.push_bool(True), pe.push_int(2), pe.ins(13, pe.str_id("createImage_2")),
        pe.ins(8, -1),
    ], after_label=False)
    pe.replace_at_pc(273, [pe.push_int(55)])
    pe.replace_at_pc(291, [pe.push_int(79)])
    pe.insert_before_pc(300, [
        pe.push_str("vip592"), pe.push_int(1), pe.ins(6, -1),
        pe.ins(5, 33), pe.push_int(41), pe.ins(13, pe.str_id("getVipTier_1")),
        pe.push_int(104), pp_y := pe.push_int(41), pe.push_int(0),
        pe.push_int(41), pe.ins(13, pe.str_id("drawImage_5")), pe.ins(9, 0),
    ], after_label=False)
    for pc_122 in (342, 352, 398, 408):
        assert dec_ins(sc["short_arrays"][pe.fi][pc_122]) == (2, 122)
        pe.replace_at_pc(pc_122, [pe.push_int(136)])
    for pc_132 in (367, 423):
        assert dec_ins(sc["short_arrays"][pe.fi][pc_132]) == (2, 132)
        pe.replace_at_pc(pc_132, [pe.push_int(144)])
    pe.commit()
    return encode_script(sc)


def patch_credits_0007_cs(raw: bytes) -> bytes:
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "automatic_0")
    p.insert_before_pc(0, [
        p.push_str("$A01BIỆT ĐỘI SIÊU ROBOT 3$NBÍ ẨN TINH VÂN BABYLON$N$NPhiên Bản 2026 Remastered (320x240 • Nokia E72)"),
        p.push_int(22),
        p.push_int(22),
        p.push_int(48),
        p.push_int(0),
        p.ins(13, p.str_id("cmdShowText_4")),
        p.ins(9, 0),
    ], after_label=True)
    p.commit()
    return encode_script(sc)


def patch_text_cs(raw: bytes) -> bytes:
    """Cập nhật toàn bộ Sổ Tay Hướng Dẫn Tân Thủ A-Z & Thông Tin Bản Phần 3 Babylon cho Nokia E72."""
    sc = decode_script(raw)
    help_txt = (
        "$C22SỔ TAY TÂN THỦ A-Z (NOKIA E72)$C20$N$N"
        "• $C21Di chuyển & Chọn mục:$C20 Phím 5 chiều (D-Pad) hoặc 2, 4, 6, 8.$N"
        "• $C21Tương tác & Khai hỏa:$C20 Phím Giữa (OK) hoặc phím 5.$N"
        "• $C21Định vị Nhiệm vụ:$C20 Thanh $C22★ NV$C20 luôn hiện góc trên; bấm $C22Phím 7$C20 để xem nhanh.$N"
        "• $C21Xưởng Nhanh (Phím chọn trái):$C20 Cải tiến 6 nhánh, Tiến hóa Vũ khí 5 Đời, Hợp dung Pha lê, Rèn Cổ vật, Radar & Thay Skin Gundam VIP.$N"
        "• $C21Menu Đội Hình (Phím chọn phải):$C20 Xem Chỉ số, Trang bị, 5 Tinh thần, Túi đồ, Nhiệm vụ & Lưu game.$N"
        "• $C23Chữ / Số Màu Đỏ:$C20 Báo hiệu món đồ, Vàng, Pha lê, SP hoặc Bản vẽ đang thiếu.$N"
        "• $C22Lệnh Quá Tải Chiến Đấu:$C20 Tốn 35 Thanh S (hoặc 40 SP) tăng 60% Công, hồi 15% HP, phá 30% Giáp địch quanh 3 ô và được đánh tiếp!"
    )
    about_txt = (
        "$A01$C22BIỆT ĐỘI SIÊU ROBOT 3$N"
        "BÍ ẨN TINH VÂN BABYLON$C20$N$N"
        "Phiên bản Độc Lập 2026 Remastered$N"
        "Thiết kế tối ưu riêng cho Nokia E72$N"
        "Màn hình ngang 320x240 • 45 FPS$N$N"
        "7 Chiến Giáp • 7 Skin Gundam [THẦN]$N"
        "15 Bản đồ 8 Hành tinh • 28 Trận đánh$N"
        "Âm thanh Chiến đấu 3 Pha Bất đồng bộ"
    )
    new_strs = []
    for s in sc["strings"]:
        if s.startswith("Hướng dẫn điều khiển:"):
            new_strs.append(help_txt)
        elif "Jianle" in s or "3gnpc" in s:
            new_strs.append(about_txt)
        else:
            new_strs.append(s)
    sc["strings"] = new_strs
    new_sa = []
    for sa in sc["str_arrays"]:
        row = []
        for s in sa:
            if s.startswith("Hướng dẫn điều khiển:"):
                row.append(help_txt)
            elif "Jianle" in s or "3gnpc" in s:
                row.append(about_txt)
            else:
                row.append(s)
        new_sa.append(row)
    sc["str_arrays"] = new_sa
    return encode_script(sc)


def patch_scrollable_doc_cs(raw: bytes, fn_name: str) -> bytes:
    """Bọc viền đen 4 hướng sắc nét (style=2) cho màn hình Hướng dẫn (help.cs) & Giới thiệu (about.cs)."""
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, fn_name)
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][86])[1]] == "drawText_7"
    p.insert_before_pc(76, [
        p.push_int(20), p.push_int(0), p.push_int(2),
        p.push_int(13), p.ins(13, p.str_id("pushFontState_3")), p.ins(9, 0),
    ], after_label=False)
    p.insert_before_pc(88, [
        p.push_int(13), p.ins(13, p.str_id("popFontState_0")), p.ins(9, 0),
    ], after_label=False)
    p.commit()
    return encode_script(sc)


def patch_system_cs(raw: bytes) -> bytes:
    """Màn hình Tạm dừng (showPause_1): chữ Vàng Hoàng Kim viền đen 4 hướng rõ nét thay cho chữ không viền cũ."""
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "showPause_1")
    assert dec_ins(sc["short_arrays"][p.fi][13]) == (2, 1)
    assert dec_ins(sc["short_arrays"][p.fi][14]) == (2, 1)
    assert dec_ins(sc["short_arrays"][p.fi][15]) == (2, -1)
    p.replace_at_pc(13, [p.push_int(22)])
    p.replace_at_pc(14, [p.push_int(0)])
    p.replace_at_pc(15, [p.push_int(2)])
    p.commit()
    return encode_script(sc)


# ==============================================================================
# KIỂM TOÁN LIVENESS CFG & THAM CHIẾU NHỊ PHÂN TOÀN DIỆN (0 CLOBBER / 0 BROKEN REF)
# ==============================================================================
def run_cfg_liveness_audit(cs_blobs: dict, target_scripts: list) -> int:
    checked_funcs = 0
    clobbers = []
    for cname in target_scripts:
        sc = decode_script(cs_blobs[cname])
        for fn, sa, ha in zip(sc["functions"], sc["str_arrays"], sc["short_arrays"]):
            checked_funcs += 1
            n = len(ha)
            succ = [set() for _ in range(n)]
            use = [set() for _ in range(n)]
            defs = [set() for _ in range(n)]
            for pc, raw_ins in enumerate(ha):
                op, arg = dec_ins(raw_ins)
                if op == 14:
                    pass
                elif op == 16:
                    tgt = (raw_ins & 0xFFFF) >> 5
                    if tgt < n:
                        succ[pc].add(tgt)
                elif op in (15, 17, 24, 25):
                    tgt = (raw_ins & 0xFFFF) >> 5
                    if tgt < n:
                        succ[pc].add(tgt)
                    if pc + 1 < n:
                        succ[pc].add(pc + 1)
                else:
                    if pc + 1 < n:
                        succ[pc].add(pc + 1)

                if op in (5, 20, 21) and arg >= 0:
                    use[pc].add(arg)
                elif op in (6, 8) and arg >= 0:
                    use[pc].add(arg)
                elif op in (11, 23) and arg >= 0:
                    use[pc].add(arg)
                    defs[pc].add(arg)
                elif op in (7, 22) and arg >= 0:
                    defs[pc].add(arg)

            live_in = [set() for _ in range(n)]
            live_out = [set() for _ in range(n)]
            changed = True
            while changed:
                changed = False
                for pc in range(n - 1, -1, -1):
                    out_s = set()
                    for s_pc in succ[pc]:
                        out_s |= live_in[s_pc]
                    in_s = use[pc] | (out_s - defs[pc])
                    if out_s != live_out[pc] or in_s != live_in[pc]:
                        live_out[pc] = out_s
                        live_in[pc] = in_s
                        changed = True

            for pc, raw_ins in enumerate(ha):
                op, arg = dec_ins(raw_ins)
                if op == 13 and pc >= 1:
                    prev_op, fs_val = dec_ins(ha[pc - 1])
                    if prev_op == 2:
                        bad_locals = [lv for lv in live_out[pc] if lv >= fs_val]
                        if bad_locals:
                            clobbers.append(
                                f"{cname}::{fn}@PC_{pc} call {sa[arg]} frame_size={fs_val} đè local đang sống {bad_locals}!"
                            )
    assert not clobbers, "PHÁT HIỆN LỖI ĐÈ THANH GHI FRAME_SIZE:\n" + "\n".join(clobbers)
    return checked_funcs


def verify_phan3_jar(jar_path: Path) -> dict:
    with zipfile.ZipFile(jar_path, "r") as zf:
        assert zf.testzip() is None, "PHAN3-E72.jar lỗi CRC!"
        names = set(zf.namelist())
        ref_pat = re.compile(r"^/([0-9a-zA-Z_]+\.(?:ie|ae|se|cs|mid|wav))$")

        def chk_ref(s: str, ctx: str):
            m = ref_pat.match(s)
            if m:
                fn = m.group(1)
                assert fn in names, f"Thiếu tài nguyên /{fn} trong PHAN3-E72.jar (tham chiếu bởi {ctx})!"

        te_rows = {i: dict(parse_te(zf.read(f"{i:04d}.te"))[2]) for i in range(1, 11)}
        for iname in names:
            if iname.endswith(".ie"):
                ib = zf.read(iname)
                if len(ib) >= 4:
                    iver = struct.unpack_from(">i", ib, 0)[0]
                    assert iver == 100, f"{iname} sai .ie version ({iver} != 100)!"
        na370 = struct.unpack_from(">3H", zf.read("0370.ie"), 13)[1]

        assert "font.bin" in names, "Thiếu tài nguyên font Pixel-Art tiếng Việt /font.bin!"
        assert "0599.ie" in names, "Thiếu bảng chữ số Đỏ Thẫm /0599.ie!"
        assert "0002.png" not in names, "Chưa xóa ảnh splash dọc cũ 0002.png (202x130)!"
        for sfx_n in (
            "sfx_ui.wav", "sfx_laser.wav", "sfx_cannon.wav", "sfx_slash.wav", "sfx_hit.wav",
            "sfx_boom.wav", "sfx_ult.wav", "sfx_overdrive.wav", "sfx_upgrade.wav", "sfx_win.wav",
            "sfx_cursor.wav", "sfx_cancel.wav", "sfx_charge.wav", "sfx_boost.wav", "sfx_gatling.wav",
            "sfx_missile.wav", "sfx_beam_heavy.wav", "sfx_dodge.wav", "sfx_spirit.wav", "sfx_radio.wav",
            "0001.mid", "0012.mid", "0014.mid", "0015.mid", "0016.mid",
        ):
            assert sfx_n in names and len(zf.read(sfx_n)) > 80, f"Thiếu hoặc rỗng âm thanh 2026 /{sfx_n}!"
        font_chars = load_font_charset(zf.read("font.bin"))
        assert "★" in font_chars and "•" in font_chars, "font.bin chưa có glyph ★ và •!"
        valid_role_names = {sub[0][0] for sub in te_rows[2].values()} | {sub[0][0] for sub in te_rows[3].values()}
        for rid, sub in te_rows[1].items():
            tac_se, fight_ae = sub[1][0]
            assert f"{tac_se:04d}.se" in names, f"0001.te[{rid}] thiếu bản đồ chiến thuật /{tac_se:04d}.se!"
            assert f"{tac_se:04d}.cs" in names, f"0001.te[{rid}] thiếu script chiến trường /{tac_se:04d}.cs!"
            assert f"{fight_ae:04d}.ae" in names, f"0001.te[{rid}] thiếu nền chiến đấu /{fight_ae:04d}.ae!"
            for eid in sub[2]:
                assert eid == 0 or eid in te_rows[2], f"0001.te[{rid}] thiếu enemy {eid} trong 0002.te!"
            if len(sub) > 3 and sub[3]:
                for r_ev in sub[3]:
                    assert len(r_ev) == 3 and r_ev[1] in valid_role_names, f"0001.te[{rid}] machSay sai tên máy: {r_ev}!"
        def _ae_num_states(aname: str) -> int:
            b = zf.read(aname)
            pos = 4
            nc = struct.unpack_from(">H", b, pos)[0]; pos += 2
            for _ in range(nc):
                ln = struct.unpack_from(">H", b, pos)[0]; pos += 2 + ln
            ni = struct.unpack_from(">H", b, pos)[0]; pos += 2
            for _ in range(ni):
                ln = struct.unpack_from(">H", b, pos)[0]; pos += 2 + ln
            return struct.unpack_from(">H", b, pos)[0]

        for rid, sub in te_rows[2].items():
            st = sub[1][0]
            assert f"{st[0]:04d}.ie" in names, f"0002.te[{rid}] thiếu token /{st[0]:04d}.ie!"
            assert f"{st[1]:04d}.ae" in names, f"0002.te[{rid}] thiếu rig /{st[1]:04d}.ae!"
            assert _ae_num_states(f"{st[1]:04d}.ae") >= 4, f"0002.te[{rid}] rig /{st[1]:04d}.ae không đủ >=4 state!"
            for act_t, act_id in sub[4]:
                if act_t == 1 and act_id > 0:
                    assert act_id in te_rows[5], f"0002.te[{rid}] thiếu chiêu {act_id} trong 0005.te!"
                elif act_t == 2 and act_id > 0:
                    assert act_id in te_rows[6], f"0002.te[{rid}] thiếu tinh thần {act_id} trong 0006.te!"
        for rid, sub in te_rows[3].items():
            st = sub[1][0]
            p_ie, _, _, _, m_type = sub[2][0]
            assert f"{st[0]:04d}.ie" in names, f"0003.te[{rid}] thiếu token /{st[0]:04d}.ie!"
            assert f"{st[1]:04d}.ae" in names, f"0003.te[{rid}] thiếu rig /{st[1]:04d}.ae!"
            assert _ae_num_states(f"{st[1]:04d}.ae") >= 5, f"0003.te[{rid}] rig /{st[1]:04d}.ae không đủ >=5 state!"
            assert f"{p_ie:04d}.ie" in names, f"0003.te[{rid}] thiếu portrait /{p_ie:04d}.ie!"
            assert (m_type + 1) in te_rows[10], f"0003.te[{rid}] thiếu nhánh cải tiến {m_type + 1} trong 0010.te!"
            for sp_id in sub[3][0]:
                if sp_id > 0:
                    assert sp_id in te_rows[6], f"0003.te[{rid}] thiếu tinh thần {sp_id} trong 0006.te!"
            eq = sub[4][0]
            if eq[0] > 0:
                assert eq[0] in te_rows[4], f"0003.te[{rid}] thiếu vũ khí {eq[0]} trong 0004.te!"
            for pid in eq[2:5]:
                if pid > 0:
                    assert pid in te_rows[7], f"0003.te[{rid}] thiếu bộ kiện {pid} trong 0007.te!"
        for rid, sub in te_rows[4].items():
            if not sub[1]:
                continue
            ic, _, _, _, _, nxt_id, cid, _ = sub[1][0]
            assert 0 <= ic < na370, f"0004.te[{rid}] icon {ic} vượt {na370}!"
            assert nxt_id == 0 or nxt_id in te_rows[4], f"0004.te[{rid}] nxt {nxt_id} không tồn tại!"
            assert cid == 0 or cid in te_rows[8], f"0004.te[{rid}] nguyên liệu {cid} không tồn tại!"
            for sidx in (2, 3, 4):
                if sub[sidx]:
                    fx = sub[sidx][0][1]
                    assert fx == 0 or f"{fx:04d}.ae" in names, f"0004.te[{rid}] sub[{sidx}] thiếu /{fx:04d}.ae!"
                    if fx > 0:
                        req_st = 5 if sub[sidx][0][7] > 0 else 2
                        assert _ae_num_states(f"{fx:04d}.ae") >= req_st, f"0004.te[{rid}] sub[{sidx}] /{fx:04d}.ae thiếu state (<{req_st})!"
        for rid, sub in te_rows[5].items():
            if sub[1]:
                fx = sub[1][0][1]
                assert fx == 0 or f"{fx:04d}.ae" in names, f"0005.te[{rid}] thiếu /{fx:04d}.ae!"
                if fx > 0:
                    req_st = 5 if sub[1][0][6] > 0 else 2
                    assert _ae_num_states(f"{fx:04d}.ae") >= req_st, f"0005.te[{rid}] /{fx:04d}.ae thiếu state (<{req_st})!"
        for rid, sub in te_rows[6].items():
            if sub[1]:
                fx = sub[1][0][4]
                assert fx == 0 or f"{fx:04d}.ae" in names, f"0006.te[{rid}] thiếu /{fx:04d}.ae!"
        for tid in (7, 8, 9):
            for rid, sub in te_rows[tid].items():
                if sub[1]:
                    ic = sub[1][0][0]
                    assert 0 <= ic < na370, f"000{tid}.te[{rid}] icon {ic} vượt {na370}!"

        ae_files = [n for n in names if n.endswith(".ae")]
        for aname in ae_files:
            araw = zf.read(aname)
            if len(araw) >= 8 and (aname in ("0023.ae",) or aname >= "0341.ae"):
                pos = 4
                nc = struct.unpack_from(">H", araw, pos)[0]; pos += 2
                for _ in range(nc):
                    ln = struct.unpack_from(">H", araw, pos)[0]; pos += 2
                    dep = araw[pos : pos + ln].decode("utf-8"); pos += ln
                    assert len(dep) >= 5 and dep[1:] in names, f"{aname} lỗi child ref {dep!r}!"
                ni = struct.unpack_from(">H", araw, pos)[0]; pos += 2
                for _ in range(ni):
                    ln = struct.unpack_from(">H", araw, pos)[0]; pos += 2
                    dep = araw[pos : pos + ln].decode("utf-8"); pos += ln
                    assert len(dep) >= 5 and dep[1:] in names, f"{aname} lỗi ie ref {dep!r}!"
            for m in re.finditer(rb"/([0-9]{4}\.(?:ie|ae))", araw):
                dep = m.group(1).decode("ascii")
                assert dep in names, f"{aname} thiếu phụ thuộc /{dep}!"

        # Kiểm chứng 100% hoạt ảnh chiến đấu (fight.cs::drawAttackMovie_0 / drawEffect_1 / drawBeatMovie_0)
        # cho MỌI Chiến Giáp phe ta (0003.te + 7 Skin Gundam VIP), phe địch (0002.te) và 100% đòn đánh vũ khí (0004.te)!
        def _parse_ae_meta(aname_chk: str):
            rb = zf.read(aname_chk)
            p = 4
            nc = struct.unpack_from(">H", rb, p)[0]; p += 2
            for _ in range(nc):
                ln = struct.unpack_from(">H", rb, p)[0]; p += 2 + ln
            ni = struct.unpack_from(">H", rb, p)[0]; p += 2
            for _ in range(ni):
                ln = struct.unpack_from(">H", rb, p)[0]; p += 2 + ln
            nst = struct.unpack_from(">H", rb, p)[0]; p += 2
            sts = []
            for _ in range(nst):
                nl = struct.unpack_from(">H", rb, p)[0]; p += 2
                for _ in range(nl):
                    nt = struct.unpack_from(">H", rb, p)[0]; p += 2
                    for _ in range(nt):
                        _, nk = struct.unpack_from(">2H", rb, p); p += 4 + 18 * nk
                lf, sd = struct.unpack_from(">Bh", rb, p + 8); p += 11
                nev = struct.unpack_from(">H", rb, p)[0]; p += 2
                ev = struct.unpack_from(f">{nev}h", rb, p) if nev else (); p += 2 * nev
                ncl = struct.unpack_from(">H", rb, p)[0]; p += 2 + 8 * ncl
                sts.append((lf, sd, ev))
            assert p == len(rb), f"{aname_chk} lệch kích thước ({p} != {len(rb)})"
            return sts

        combat_mech_aes = set()
        for tid_m in (2, 3):
            for rid_m, sub_m in te_rows[tid_m].items():
                combat_mech_aes.add(f"{sub_m[1][0][1]:04d}.ae")
        for sk_m in GUNDAM_SKINS_2026:
            combat_mech_aes.add(sk_m["rig_ae"])
        for an_m in sorted(combat_mech_aes):
            assert an_m in names, f"Thiếu rig chiến đấu {an_m}!"
            sts_m = _parse_ae_meta(an_m)
            assert len(sts_m) >= 5, f"{an_m} chỉ có {len(sts_m)} states (<5)!"
            for st_i, exp_arg in ((1, 0), (2, 1), (3, 0), (4, 1)):
                _, sd_m, ev_m = sts_m[st_i]
                assert len(ev_m) >= 4 and (ev_m[0] & 0x3F) == 3 and ev_m[1] == exp_arg and (ev_m[0] >> 6) < max(1, sd_m), (
                    f"{an_m} st[{st_i}] thiếu sự kiện drawEffect({exp_arg}): dur={sd_m}, ev={ev_m}"
                )

        # Kiểm định 100% token SD chiến thuật (.ie gắn vào 0009.ae dx=-11, dy=-26) khớp khít thanh máu (y-31), bóng chân (/0012.ie) và tâm ngắm mục tiêu (/0074.ae)!
        tactical_tok_ies = set()
        for tid_t in (2, 3):
            for rid_t, sub_t in te_rows[tid_t].items():
                tactical_tok_ies.add(f"{sub_t[1][0][0]:04d}.ie")
        for sk_t in GUNDAM_SKINS_2026:
            tactical_tok_ies.add(sk_t["tok_ie"])
        for tok_nm in sorted(tactical_tok_ies):
            assert tok_nm in names, f"Thiếu token SD chiến thuật {tok_nm}!"
            tb = zf.read(tok_nm)
            t_ver, _, _, _, t_nf, t_na, t_np = struct.unpack_from(">iiiB3H", tb, 0)
            assert t_ver == 100 and t_na >= 4 and t_np >= 4, f"{tok_nm} sai cấu trúc 4-state SD token!"
            for s_idx in range(4):
                _, s_ox, s_oy, _, _, _ = struct.unpack_from(">6h", tb, 19 + 8 * t_nf + 12 * s_idx)
                _, p_ox, p_oy, _ = struct.unpack_from(">4h", tb, 19 + 8 * t_nf + 12 * t_na + 8 * s_idx)
                assert -8 <= s_ox <= 2 and -5 <= s_oy <= 2 and -8 <= p_ox <= 2 and -5 <= p_oy <= 2, (
                    f"{tok_nm} state/part[{s_idx}] lệch tâm neo 0009.ae (st=({s_ox},{s_oy}), pt=({p_ox},{p_oy})) gây lệch tâm ngắm & thanh máu!"
                )

        for rid_w, sub_w in te_rows[4].items():
            for sl_w in range(2, len(sub_w)):
                if not sub_w[sl_w]:
                    continue
                atk_w = sub_w[sl_w][0]
                fx_w = atk_w[1]
                if fx_w == 0:
                    assert atk_w[4] == 0, f"0004.te[{rid_w}] slot {sl_w-2} có Công>0 nhưng fx=0!"
                    continue
                fx_nm = f"{fx_w:04d}.ae"
                assert fx_nm in names, f"0004.te[{rid_w}] thiếu /{fx_nm}!"
                fsts = _parse_ae_meta(fx_nm)
                is_sp = atk_w[2] != 0
                is_mp = (atk_w[7] if len(atk_w) == 8 else atk_w[6]) != 0
                req_nonloop = ([0] if is_sp else ([4, 5] if is_mp else [0, 1])) + ([1, 2] if is_sp else [2, 3])
                for r_st in req_nonloop:
                    assert r_st < len(fsts) and fsts[r_st][0] == 0, (
                        f"0004.te[{rid_w}] /{fx_nm} st[{r_st}] thiếu hoặc loop=1 gây treo fight.cs!"
                    )

        se_files = sorted(n for n in names if n.endswith(".se"))
        for sname in se_files:
            se = parse_se(zf.read(sname))
            for r in se["tilesets"] + se["overlays"] + se["anims"] + se["imgs"]:
                chk_ref(r, sname)
            if re.match(r"^01[1-9][0-9]\.se$", sname):
                assert sname.replace(".se", ".cs") in names, f"Thiếu script cho {sname}!"

        zero_base_names = set(zipfile.ZipFile(SRC_ZERO_V3, "r").namelist())
        cs_files = sorted(n for n in names if n.endswith(".cs"))
        cs_blobs = {n: zf.read(n) for n in cs_files}
        for cname, craw in cs_blobs.items():
            sc = decode_script(craw)
            if re.match(r"^01[2-9][0-9]\.cs$", cname):
                for s in sc["strings"]:
                    chk_ref(s, cname)
            else:
                for s in sc["strings"]:
                    m = ref_pat.match(s)
                    if m and m.group(1) not in names:
                        assert m.group(1) not in zero_base_names, f"Mất tài nguyên /{m.group(1)} ở {cname}!"
            for fn, h in zip(sc["functions"], sc["short_arrays"]):
                assert len(h) < 2048, f"{cname}::{fn} vượt 2048 lệnh ({len(h)})"
                for pc, ins in enumerate(h):
                    if (ins & 0x1F) in JUMP_OPS:
                        tgt = (ins & 0xFFFF) >> 5
                        assert 0 <= tgt <= len(h), f"{cname}::{fn}@PC_{pc} nhảy ra ngoài {tgt}/{len(h)}"

        audit_targets = [
            "config.cs", "edition.cs", "logo.cs", "title.cs", "start.cs",
            "common.cs", "story.cs", "fight.cs", "increase.cs", "rise.cs",
            "shop.cs", "fusion.cs", "battle.cs", "menu.cs", "galaxy.cs", "0007.cs",
            "text.cs", "help.cs", "about.cs", "system.cs",
        ] + [f"{i:04d}.cs" for i in range(120, 135)]
        checked_fns = run_cfg_liveness_audit(cs_blobs, audit_targets)

    verify_protected_jars()
    return {
        "jar_bytes": jar_path.stat().st_size,
        "sha256": sha256(jar_path.read_bytes()).hexdigest(),
        "ie_count": len([n for n in names if n.endswith(".ie")]),
        "ae_count": len(ae_files),
        "se_count": len(se_files),
        "cs_count": len(cs_files),
        "audited_funcs": checked_fns,
    }


def build_phan3_jar() -> dict:
    verify_protected_jars()

    with zipfile.ZipFile(SRC_ZERO_V3, "r") as zero_zf, zipfile.ZipFile(SRC_MAX_FULL, "r") as mf_zf:
        # 1. Bộ tài nguyên Pixel Art Nano Banana + Crossover, 6 Nền Chiến Đấu 320x240, 10 bảng .te cân bằng RPG & 8 lưới chiến thuật Biome
        new_ies, new_aes = build_p3_pixel_art(zero_zf, mf_zf)
        new_tes = build_p3_tables(zero_zf)
        tac_ses = build_p3_tactical_battle_maps(zero_zf)

        # 1a. Giao diện, Khung VIP 5 Bậc, 7 Bộ Skin Gundam, 4 Tất Sát Kỹ, 18 Bảng Chữ Tiếng Việt Sắc Nét + /0599.ie Đỏ + 8 Biome Hành Tinh
        boot_pngs = build_2026_boot_and_icon()
        title_2026_ies = build_2026_widescreen_title_assets(zero_zf, new_ies["0489.ie"])
        ui_2026_ies = build_2026_ui_chrome_reskin(zero_zf)
        vip_2026_ies = build_2026_vip_rarity_assets(new_ies)
        skin_2026_ies, skin_2026_aes = build_2026_gundam_skins()
        ult_2026_ies, ult_2026_aes = build_2026_ultimate_fx(zero_zf)
        sfx_2026_wavs = build_all_sfx_wavs()
        bgm_2026_mids = build_remastered_midis()

        # 1b. Engine Java CLDC 1.1 tối ưu phần cứng Nokia E72 (font.bin chống dính + y.class LRU 128 + d.class async audio + 0 mid-game GC)!
        p3_font_bin = build_expanded_font_bin(mf_zf.read("font.bin"))
        p3_y_class = build_p3_bitmap_y_class(SRC_ZERO_V3)
        p3_opt_classes = build_p3_optimized_engine_classes(SRC_ZERO_V3)

        new_ies.update(ui_2026_ies)
        new_ies.update(title_2026_ies)
        new_ies.update(vip_2026_ies)
        new_ies.update(skin_2026_ies)
        new_ies.update(ult_2026_ies)
        # Ghi đè 18 tấm nhãn UI Tiếng Việt vẽ pixel sắc nét (0038.ie, 0057.ie, 0303.ie, 0500.ie...) + 0599.ie chữ số Đỏ + Tileset 8 Biome!
        crisp_ui_ies = build_crisp_viet_ui_sheets(zero_zf, new_ies, p3_font_bin)
        biome_ies = build_planetary_biome_tilesets(zero_zf)
        new_ies.update(crisp_ui_ies)
        new_ies.update(biome_ies)

        new_aes.update(skin_2026_aes)
        new_aes.update(ult_2026_aes)

        # 2. Biên dịch 15 bản đồ .se độc nhất & 15 kịch bản .cs Tinh Vân Babylon
        new_ses, new_css = build_babylon_maps_and_scripts(zero_zf)

        def _rebind_battle_bgm(raw_cs: bytes, target_mid: str) -> bytes:
            sc_b = decode_script(raw_cs)
            sc_b["strings"] = [target_mid if s.endswith(".mid") else s for s in sc_b["strings"]]
            sc_b["str_arrays"] = [[target_mid if s.endswith(".mid") else s for s in sa] for sa in sc_b["str_arrays"]]
            return encode_script(sc_b)

        tac_css = {}
        for tac_id in range(109, 115):
            cname_t = f"{tac_id:04d}.cs"
            if cname_t in zero_zf.namelist():
                tac_css[cname_t] = _rebind_battle_bgm(zero_zf.read(cname_t), "/0015.mid")
        tac_css["0115.cs"] = _rebind_battle_bgm(zero_zf.read("0114.cs"), "/0015.mid")
        tac_css["0116.cs"] = _rebind_battle_bgm(zero_zf.read("0114.cs"), "/0016.mid")

        # 3. Vá 20 script hệ thống cốt lõi
        patched_cs = {
            "config.cs": patch_config_cs(zero_zf.read("config.cs")),
            "edition.cs": patch_edition_cs(zero_zf.read("edition.cs")),
            "logo.cs": patch_logo_cs(zero_zf.read("logo.cs")),
            "title.cs": patch_title_cs(zero_zf.read("title.cs")),
            "start.cs": patch_start_cs(zero_zf.read("start.cs")),
            "common.cs": patch_common_cs(zero_zf.read("common.cs")),
            "story.cs": patch_story_cs(zero_zf.read("story.cs")),
            "fight.cs": patch_fight_cs(zero_zf.read("fight.cs")),
            "increase.cs": patch_increase_cs(zero_zf.read("increase.cs")),
            "rise.cs": patch_rise_cs(zero_zf.read("rise.cs")),
            "shop.cs": patch_shop_cs(zero_zf.read("shop.cs")),
            "fusion.cs": patch_fusion_cs(zero_zf.read("fusion.cs")),
            "battle.cs": patch_battle_cs(zero_zf.read("battle.cs")),
            "menu.cs": patch_menu_cs(zero_zf.read("menu.cs")),
            "galaxy.cs": patch_galaxy_cs(zero_zf.read("galaxy.cs")),
            "0007.cs": patch_credits_0007_cs(zero_zf.read("0007.cs")),
            "text.cs": patch_text_cs(zero_zf.read("text.cs")),
            "help.cs": patch_scrollable_doc_cs(zero_zf.read("help.cs"), "showHelp_1"),
            "about.cs": patch_scrollable_doc_cs(zero_zf.read("about.cs"), "showAbout_1"),
            "system.cs": patch_system_cs(zero_zf.read("system.cs")),
        }

        # 3b. Hiệu chuẩn độ nhạy lặp phím D-Pad ở 45 FPS (5,3 -> 8,5) trên MỌI script .cs trong JAR
        for k_cs in list(patched_cs.keys()):
            patched_cs[k_cs] = calibrate_45fps_key_repeat(patched_cs[k_cs])
        for info_cs in zero_zf.infolist():
            nm_cs = info_cs.filename
            if nm_cs.endswith(".cs") and nm_cs not in patched_cs and nm_cs not in new_css and nm_cs not in tac_css:
                cal_raw = calibrate_45fps_key_repeat(zero_zf.read(nm_cs))
                if cal_raw != zero_zf.read(nm_cs):
                    patched_cs[nm_cs] = cal_raw

        overrides = {
            "font.bin": p3_font_bin,
            "y.class": p3_y_class,
        }
        overrides.update(p3_opt_classes)
        overrides.update(boot_pngs)
        overrides.update(sfx_2026_wavs)
        overrides.update(bgm_2026_mids)
        overrides.update(new_ies)
        overrides.update(new_aes)
        overrides.update(new_tes)
        overrides.update(tac_ses)
        overrides.update(tac_css)
        overrides.update(new_ses)
        overrides.update(new_css)
        overrides.update(patched_cs)

        removed_legacy = {"0002.png"}
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        written = set()
        with zipfile.ZipFile(OUT_JAR, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as out_zf:
            for info in zero_zf.infolist():
                name = info.filename
                if name in removed_legacy:
                    continue
                if name in overrides:
                    data = overrides[name]
                elif name == "META-INF/MANIFEST.MF":
                    mf_txt = zero_zf.read(name).decode("utf-8")
                    mf_txt = re.sub(
                        r"^MIDlet-Name:\s*.*$",
                        "MIDlet-Name: Biệt Đội Siêu Robot 3 Babylon",
                        mf_txt,
                        flags=re.MULTILINE,
                    )
                    mf_txt = re.sub(
                        r"^MIDlet-1:\s*.*$",
                        "MIDlet-1: BĐSR 3 Babylon,/icon.png,game.GameMIDlet",
                        mf_txt,
                        flags=re.MULTILINE,
                    )
                    data = mf_txt.encode("utf-8")
                else:
                    data = zero_zf.read(name)

                zi = zipfile.ZipInfo(filename=name, date_time=info.date_time)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = info.external_attr
                out_zf.writestr(zi, data)
                written.add(name)

            for extra_name, extra_bytes in sorted(overrides.items()):
                if extra_name not in written:
                    zi = zipfile.ZipInfo(filename=extra_name, date_time=(2026, 12, 28, 3, 30, 0))
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    out_zf.writestr(zi, extra_bytes)

    return verify_phan3_jar(OUT_JAR)


if __name__ == "__main__":
    stats = build_phan3_jar()
    print("BUILD_PHAN3_OK:", stats)
