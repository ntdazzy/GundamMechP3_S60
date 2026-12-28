# -*- coding: utf-8 -*-
"""
Trình dựng Phần 2 (Nokia E72 • Symbian S60v3 • 320x240):
  1. dist/part2-max/MAX-E72.jar      (Biệt Đội Siêu Robot MAX 320x240 chuẩn V3)
  2. dist/part2-max/MAX-FULL-E72.jar (Bản Mở Rộng Full Chương 7-12: Quyết Chiến Tinh Hệ Linton)
"""
from hashlib import sha256
from pathlib import Path
import re
import struct
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_DIR = HERE.parent / "common"
for p in (HERE, COMMON_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from mf_codecs import (
    load_font_charset,
    sanitize_for_max_font,
    parse_te,
    pack_te,
    parse_se,
    pack_se,
    unpack_bin,
    pack_bin,
    decode_script,
    encode_script,
    enc_ins,
    dec_ins,
    enc_jump,
    CsFunc,
    CsScriptBuilder,
)
from symbolic_patcher import SymbolicPatcher, JUMP_OPS
from v3_remaster_core import build_widescreen_remaster
from max_text import (
    build_max_u_class,
    patch_max_cq_class,
    patch_max_mran_b_class,
    patch_max_javm_system_class,
)
from assets_and_data import build_new_pixel_art_assets, expand_all_te_tables
from linton_campaign import build_linton_maps_and_scripts, FLG_LINTON_STD_MODE

BASE_MAX_JAR = ROOT / "base" / "max-base-320x240.jar"
BASE_MAX_SHA256 = "3db09ebaaa2e01663064fee76d023c5f9a8b7fa91ea2641d8e197d411109256e"

OUT_DIR = ROOT / "dist" / "part2-max"
SRC_MAX_V3 = OUT_DIR / "MAX-E72.jar"
SRC_ZERO_V3 = ROOT / "dist" / "part1-zero" / "ZERO-E72.jar"
OUT_JAR = OUT_DIR / "MAX-FULL-E72.jar"

EXPECTED_SHA256 = {
    "MAX-E72.jar": "6acdafa2cb490ea2dcd70de8a8a418ff3dd1545fbb6d994a01264de64ad53eb4",
    "ZERO-E72.jar": "7ab4159ba35f90ab57fbe77dc9e4376b5719d5803cdd90da0d9fbb212e9403b7",
    "MAX-FULL-E72.jar": "6f4eb4472758c97a7eb8bbe9a0202b997ac7d512984be8c492eda9a83739122d",
}


def build_max_base_e72() -> dict:
    def _max_classes(zf, _src_path):
        return {
            "U.class": build_max_u_class(),
            "cq.class": patch_max_cq_class(zf.read("cq.class")),
            "MrAn/b.class": patch_max_mran_b_class(zf.read("MrAn/b.class")),
            "javm/lang/system.class": patch_max_javm_system_class(zf.read("javm/lang/system.class")),
        }

    return build_widescreen_remaster(
        game="MAX",
        src_jar=BASE_MAX_JAR,
        expected_src_sha256=BASE_MAX_SHA256,
        dest_jar=SRC_MAX_V3,
        vn_patches_path=HERE / "vn_patches.json",
        class_overrides_fn=_max_classes,
        expected_dest_sha256=EXPECTED_SHA256["MAX-E72.jar"],
    )


def patch_start_cs(raw: bytes, fchars: set) -> bytes:
    """Đăng ký tên hiển thị cho chân dung gốc 0302.ae (Đô đốc Enoch) & 0303.ae (Tư lệnh Linton)."""
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "Main_0", fchars)
    op_check, _ = dec_ins(sc["short_arrays"][p.fi][74])
    assert op_check == 4 and p.sa[dec_ins(sc["short_arrays"][p.fi][74])[1]] == "alreadyRun"

    blk = []
    for code_str, speaker_name in [
        ("00302", "Đô đốc Enoch"),
        ("0302", "Đô đốc Enoch"),
        ("00303", "Tư lệnh Linton"),
        ("0303", "Tư lệnh Linton"),
    ]:
        blk.extend([
            p.push_str(code_str),
            p.push_int(1),
            p.push_str(speaker_name),
            p.ins(8, -2),
        ])
    p.insert_before_pc(74, blk, after_label=False)
    p.commit()
    return encode_script(sc)


def patch_common_cs(raw: bytes, fchars: set) -> bytes:
    """
    1. resetGame_0: Trò chơi mới mở cổng chọn 3 hành trình (/0179.se, 16, 16, 0).
    2. computeDamage_3: Khi bật cờ Chuẩn Chiến Thuật RPG (FLG_LINTON_STD_MODE=610), nhân x3 sát thương đòn đánh của phe ta
       để vũ khí chuẩn ~8500 Công hạ quái & Boss Linton (85k..560k HP) trong 3-6 hiệp đấu trí hấp dẫn, giữ nguyên 100% chế độ Siêu Cấp.
    """
    sc = decode_script(raw)

    # 1. resetGame_0
    p_rst = SymbolicPatcher(sc, "resetGame_0", fchars)
    assert p_rst.sa[dec_ins(sc["short_arrays"][p_rst.fi][4])[1]] == "/0032.se"
    p_rst.replace_at_pc(4, [p_rst.push_str("/0179.se")])
    p_rst.replace_at_pc(6, [p_rst.push_int(16)])
    p_rst.replace_at_pc(8, [p_rst.push_int(16)])
    p_rst.commit()

    # 1b. loadPlayer_1: tự động gọi computeProperty_1(local1) ngay khi khởi tạo Chiến Giáp để mọi Bộ kiện lắp sẵn có hiệu lực tức thì!
    p_lp = SymbolicPatcher(sc, "loadPlayer_1", fchars)
    assert dec_ins(sc["short_arrays"][p_lp.fi][50]) == (5, 1)
    p_lp.insert_before_pc(50, [
        p_lp.ins(5, 1),
        p_lp.push_int(5),
        p_lp.ins(13, p_lp.str_id("computeProperty_1")),
        p_lp.ins(9, 0),
    ], after_label=True)
    p_lp.commit()

    # 2. computeDamage_3
    p_dmg = SymbolicPatcher(sc, "computeDamage_3", fchars)
    assert dec_ins(sc["short_arrays"][p_dmg.fi][59]) == (5, 5)
    word_idx = FLG_LINTON_STD_MODE // 30  # 20
    bit_idx = FLG_LINTON_STD_MODE % 30    # 10
    blk = [
        # if (isPlayer_1(local0))
        p_dmg.ins(5, 0),
        p_dmg.push_int(8),
        p_dmg.ins(13, p_dmg.str_id("isPlayer_1")),
        p_dmg.jmp(15, "L_STD_DONE"),
        # if (global['eventTable'] != null)
        p_dmg.push_str("eventTable"),
        p_dmg.push_int(1),
        p_dmg.ins(6, -2),
        p_dmg.push_null(),
        p_dmg.ins(19, 7),  # !=
        p_dmg.jmp(15, "L_STD_DONE"),
        # if (Length_1(global['eventTable']) > 20)
        p_dmg.push_str("eventTable"),
        p_dmg.push_int(1),
        p_dmg.ins(6, -2),
        p_dmg.push_int(8),
        p_dmg.ins(13, p_dmg.str_id("Length_1")),
        p_dmg.push_int(word_idx),
        p_dmg.ins(19, 2),  # >
        p_dmg.jmp(15, "L_STD_DONE"),
        # if (getBit_2(global['eventTable'][20], 10))
        p_dmg.push_str("eventTable"),
        p_dmg.push_int(word_idx),
        p_dmg.push_int(2),
        p_dmg.ins(6, -2),
        p_dmg.push_int(bit_idx),
        p_dmg.push_int(8),
        p_dmg.ins(13, p_dmg.str_id("getBit_2")),
        p_dmg.jmp(15, "L_STD_DONE"),
        # if (local2[4] < 25000): chỉ nhân x3 cho vũ khí Chuẩn RPG (~8500 Công), không nhân x3 cho Thần Khí cuối game (32767 Công)!
        p_dmg.push_int(4),
        p_dmg.push_int(1),
        p_dmg.ins(6, 2),
        p_dmg.push_int(25000),
        p_dmg.ins(19, 3),
        p_dmg.jmp(15, "L_STD_DONE"),
        # local5 = local5 * 3
        p_dmg.ins(5, 5),
        p_dmg.push_int(3),
        p_dmg.ins(19, 13),
        p_dmg.ins(22, 5),
        p_dmg.lbl("L_STD_DONE"),
    ]
    p_dmg.insert_before_pc(59, blk, after_label=True)
    p_dmg.commit()
    return encode_script(sc)


def patch_0150_cs(raw: bytes, fchars: set) -> bytes:
    """
    Nối tiếp liền mạch từ cuối Chương 6 (0150.cs::automatic_0) thẳng sang Chương 7 (/0180.se):
    - Giữ nguyên 100% Vàng, vật phẩm, cấp độ, nhánh cường hóa trong file Save của người chơi!
    - Nâng cấp 3 Chiến Giáp hiện tại trong charList lên Lõi Lam Hạch: mở khóa Ô Tinh Thần Cấp 20 thứ 5 (10, 11, 12),
      tặng & trang bị Vũ khí Lam Hạch (47, 48, 49) + Cổ vật (50, 51), hồi đầy HP/SP nâng cấp để sẵn sàng đánh trận Kratos 100!
    """
    sc = decode_script(raw)
    p = SymbolicPatcher(sc, "automatic_0", fchars)
    assert p.sa[dec_ins(sc["short_arrays"][p.fi][399])[1]] == "/0172.se"

    # Thay thẻ chữ "Cảm ơn bạn đã ủng hộ..." ở PC_388 bằng thẻ mở màn Phần Mở Rộng Linton
    p.replace_at_pc(388, [p.push_str("$A01PHẦN MỞ RỘNG TIẾP NỐI:$NQUYẾT CHIẾN TINH HỆ LINTON")])

    # Nâng cấp liền mạch đội hình charList hiện có trước khi bay tới Kratos (/0180.se)
    blk = [
        # Đảm bảo cờ chế độ tiếp nối Save Mod: FLG_LINTON_STD_MODE = False
        p.push_int(FLG_LINTON_STD_MODE),
        p.push_bool(False),
        p.push_int(3),
        p.ins(13, p.str_id("cmdSetEvent_2")),
        p.ins(9, 0),
        # Tặng Cổ vật Ars Tila vào túi đồ để người chơi lắp thêm vào ô Bộ kiện (Vũ khí Lam Hạch 47..49 được lắp thẳng cho 3 máy bên dưới!)
        p.push_int(7), p.push_int(50), p.push_int(1), p.push_int(3), p.ins(13, p.str_id("cmdSetGoods_3")), p.ins(9, 0),
        p.push_int(7), p.push_int(51), p.push_int(2), p.push_int(3), p.ins(13, p.str_id("cmdSetGoods_3")), p.ins(9, 0),
        # local1 = &global['charList']; local2 = Length_1(local1)
        p.push_str("charList"),
        p.push_int(1),
        p.ins(21, -2),
        p.ins(22, 1),
        p.ins(5, 1),
        p.push_int(3),
        p.ins(13, p.str_id("Length_1")),
        p.ins(22, 2),
    ]

    # Nâng cấp từng máy i = 0, 1, 2 (nếu i < Length_1(charList))
    upgrades = [
        (0, 10, 47, 30000),  # Felix  (NoBril)   -> Tinh thần thứ 5: Thần Vũ (10), Kiếm Thần Vũ Lam Hạch (47)
        (1, 11, 48, 26000),  # Karina (Venus)    -> Tinh thần thứ 5: Nữ Thần (11), Pháo Nữ Thần Lam Hạch (48)
        (2, 12, 49, 34000),  # Shinbe (NoDargon) -> Tinh thần thứ 5: Hàng Long (12), Pháo Hàng Long Lôi Hạch (49)
    ]
    for idx, sp5_id, wep_id, new_hp in upgrades:
        skip_lbl = f"L_UPG_SKIP_{idx}"
        keep_wep1 = f"L_KEEP_W1_{idx}"
        blk.extend([
            p.push_int(idx),
            p.ins(5, 2),
            p.ins(19, 3),  # idx < len
            p.jmp(15, skip_lbl),
            # Mở khóa ô Tinh Thần Cấp 20 thứ 5: charList[idx][3][4] = sp5_id
            p.push_int(idx), p.push_int(3), p.push_int(4), p.push_int(3),
            p.push_int(sp5_id),
            p.ins(8, 1),
            # Cất vũ khí Chương 6 đang cầm ở slot 0 vào túi đồ goodsList để người chơi tùy ý đổi lại, rồi lắp Vũ khí Lam Hạch vào slot 0
            p.push_int(idx), p.push_int(4), p.push_int(0), p.push_int(3), p.ins(6, 1),
            p.push_int(0), p.ins(19, 2),  # charList[idx][4][0] > 0
            p.jmp(15, keep_wep1),
            p.push_int(4),
            p.push_int(idx), p.push_int(4), p.push_int(0), p.push_int(3), p.ins(6, 1),
            p.push_int(1),
            p.push_int(3), p.ins(13, p.str_id("cmdSetGoods_3")), p.ins(9, 0),
            p.lbl(keep_wep1),
            p.push_int(idx), p.push_int(4), p.push_int(0), p.push_int(3),
            p.push_int(wep_id),
            p.ins(8, 1),
            p.push_int(idx), p.push_int(4), p.push_int(1), p.push_int(3),
            p.push_int(0),
            p.ins(8, 1),
            # Cộng hưởng Lõi Lam Hạch: chỉ nâng Max HP nếu thấp hơn ngưỡng Lam Hạch (bảo toàn 100% chỉ số nếu người chơi đã đập Hợp kim cao hơn!)
            p.push_int(idx), p.push_int(5), p.push_int(2), p.push_int(3), p.ins(6, 1),
            p.push_int(new_hp), p.ins(19, 3),  # charList[idx][5][2] < new_hp
            p.jmp(15, f"L_KEEP_BHP_{idx}"),
            p.push_int(idx), p.push_int(5), p.push_int(2), p.push_int(3), p.push_int(new_hp), p.ins(8, 1),
            p.push_int(idx), p.push_int(5), p.push_int(3), p.push_int(3), p.push_int(new_hp), p.ins(8, 1),
            p.lbl(f"L_KEEP_BHP_{idx}"),
            p.push_int(idx), p.push_int(1), p.push_int(2), p.push_int(3), p.ins(6, 1),
            p.push_int(new_hp), p.ins(19, 3),  # charList[idx][1][2] < new_hp
            p.jmp(15, f"L_KEEP_CHP_{idx}"),
            p.push_int(idx), p.push_int(1), p.push_int(2), p.push_int(3), p.push_int(new_hp), p.ins(8, 1),
            p.lbl(f"L_KEEP_CHP_{idx}"),
            # Hồi đầy 100% HP & SP hiện tại theo Max HP / Max SP để sẵn sàng đáp xuống Kratos
            p.push_int(idx), p.push_int(1), p.push_int(3), p.push_int(3),
            p.push_int(idx), p.push_int(1), p.push_int(2), p.push_int(3), p.ins(6, 1),
            p.ins(8, 1),
            p.push_int(idx), p.push_int(1), p.push_int(5), p.push_int(3),
            p.push_int(idx), p.push_int(1), p.push_int(4), p.push_int(3), p.ins(6, 1),
            p.ins(8, 1),
            p.lbl(skip_lbl),
        ])

    p.insert_before_pc(399, blk, after_label=True)
    # Đổi đích chuyển cảnh từ '/0172.se' (13, 11, 0) sang '/0180.se' (11, 22, 0)!
    p.replace_at_pc(399, [p.push_str("/0180.se")])
    p.replace_at_pc(400, [p.push_int(11)])
    p.replace_at_pc(401, [p.push_int(22)])
    p.commit()
    return encode_script(sc)


def patch_battle_cs(raw: bytes, fchars: set) -> bytes:
    """
    1. appendBattleRole_0: Mở rộng mảng tọa độ xuất trận thành Đội Hình Kim Cương 4 Chiến Giáp [6,13, 4,15, 8,15, 6,17].
    2. playerControl_0   : Bổ sung xử lý 2 Tinh Thần Thức Tỉnh Toàn Đội Cấp 20:
       - effect_id = 98 (Nữ Thần - Karina) : Hồi phục 65% Max HP cho toàn bộ đồng đội đang tham chiến!
       - effect_id = 99 (Lam Hạch - Jack)  : Hồi phục 50% Max HP + gắn trạng thái Cộng Hưởng Lam (+60% Công, 3 lượt) cho toàn đội!
    """
    sc = decode_script(raw)

    # 1. appendBattleRole_0: thêm tọa độ (6, 17) cho Chiến Giáp thứ 4 trước PC_26
    p_app = SymbolicPatcher(sc, "appendBattleRole_0", fchars)
    assert dec_ins(sc["short_arrays"][p_app.fi][26]) == (5, 6)
    p_app.insert_before_pc(26, [
        p_app.push_int(6),
        p_app.ins(23, 6),
        p_app.push_int(17),
        p_app.ins(23, 6),
    ], after_label=False)
    p_app.commit()

    # 2. playerControl_0: thêm case 98 & case 99 vào switch effect_id tại PC_123
    p_ctl = SymbolicPatcher(sc, "playerControl_0", fchars)
    assert dec_ins(sc["short_arrays"][p_ctl.fi][121]) == (2, 12)
    assert dec_ins(sc["short_arrays"][p_ctl.fi][123]) == (9, 0)

    p_ctl.insert_before_pc(123, [
        p_ctl.push_int(98),
        p_ctl.jmp(17, "L_SPIRIT_98"),
        p_ctl.push_int(99),
        p_ctl.jmp(17, "L_SPIRIT_99"),
    ], after_label=False)

    # Đặt 2 nhánh xử lý toàn đội ngay trước PC_195 (sử dụng local6=playerRole, local7=k, local8=ally, local9=buff13; frame_size=10)
    party_blk = [
        # --- CASE 98: HÀO QUANG NỮ THẦN (HỒI 65% MAX HP TOÀN ĐỘI) ---
        p_ctl.lbl("L_SPIRIT_98"),
        p_ctl.push_str("playerRole"), p_ctl.push_int(1), p_ctl.ins(6, -1), p_ctl.ins(22, 6),
        p_ctl.push_int(0), p_ctl.ins(22, 7),
        p_ctl.lbl("L_S98_LOOP"),
        p_ctl.ins(5, 7),
        p_ctl.ins(5, 6), p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("Length_1")),
        p_ctl.ins(19, 3),  # k < Length_1(playerRole)
        p_ctl.jmp(15, "PC_200"),
        p_ctl.ins(5, 7), p_ctl.push_int(1), p_ctl.ins(6, 6), p_ctl.ins(22, 8),  # local8 = playerRole[k]
        # local8[1][3] = min_2(local8[1][2], local8[1][3] + local8[1][2] * 65 / 100)
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(65), p_ctl.ins(19, 13), p_ctl.push_int(100), p_ctl.ins(19, 14),
        p_ctl.ins(19, 11),
        p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("min_2")),
        p_ctl.ins(8, 8),
        p_ctl.push_int(1), p_ctl.push_int(11), p_ctl.ins(11, 7),  # k += 1
        p_ctl.jmp(16, "L_S98_LOOP"),

        # --- CASE 99: CỘNG HƯỞNG LAM HẠCH (HỒI 50% MAX HP + BUFF +60% CÔNG 3 LƯỢT TOÀN ĐỘI) ---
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
        p_ctl.ins(5, 7), p_ctl.push_int(1), p_ctl.ins(6, 6), p_ctl.ins(22, 8),  # local8 = playerRole[k]
        # local8[1][3] = min_2(local8[1][2], local8[1][3] + local8[1][2] * 50 / 100)
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(1), p_ctl.push_int(3), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(1), p_ctl.push_int(2), p_ctl.push_int(2), p_ctl.ins(6, 8),
        p_ctl.push_int(50), p_ctl.ins(19, 13), p_ctl.push_int(100), p_ctl.ins(19, 14),
        p_ctl.ins(19, 11),
        p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("min_2")),
        p_ctl.ins(8, 8),
        # appendState_2(local8, local9) -> +60% Công kích trong 3 lượt!
        p_ctl.ins(5, 8), p_ctl.ins(5, 9), p_ctl.push_int(10), p_ctl.ins(13, p_ctl.str_id("appendState_2")), p_ctl.ins(9, 0),
        p_ctl.push_int(1), p_ctl.push_int(11), p_ctl.ins(11, 7),
        p_ctl.jmp(16, "L_S99_LOOP"),
    ]
    p_ctl.insert_before_pc(195, party_blk, after_label=False)
    p_ctl.commit()

    # 3. showSkillMenu_2: căn tâm dọc danh sách 5 nút Tinh Thần trong khung giữa y=44..184 (không chạm thanh mô tả trên y=0..43!)
    p_sm = SymbolicPatcher(sc, "showSkillMenu_2", fchars)
    assert dec_ins(sc["short_arrays"][p_sm.fi][38]) == (2, 27)
    assert dec_ins(sc["short_arrays"][p_sm.fi][47]) == (5, 1)
    p_sm.replace_at_pc(38, [p_sm.push_int(25)])
    p_sm.insert_before_pc(47, [
        p_sm.push_int(16),
        p_sm.push_int(11),
        p_sm.ins(11, 6),  # local6 += 16 -> 5 nút nằm tại y=74..174 (top=52 > 43, bottom=176 < 185!)
    ], after_label=False)
    p_sm.commit()
    return encode_script(sc)


def patch_menu_cs(raw: bytes, fchars: set) -> bytes:
    """
    1. showSkill_0:
       - Căn lại y_start = 79 (từ 80) và bước dòng dy = 21 (từ 23) để cả 5 dòng Tinh Thần (y=79..163) nằm gọn đẹp trong bảng /0309.ie!
       - Thêm cửa sổ trượt 3 cột theo local15 (local22 = local18 + (local15 > 2 ? local15 - 2 : 0)) để xem đầy đủ 4 Chiến Giáp!
    2. showMain_0:
       - Hỗ trợ bấm Lên / Xuống (Act_Up / Act_Down) trượt danh sách thẻ Chiến Giáp [0..2] <-> [1..3] khi đội hình có 4 Chiến Giáp!
    """
    sc = decode_script(raw)

    # 1. Vá showSkill_0
    ps = SymbolicPatcher(sc, "showSkill_0", fchars)
    assert dec_ins(sc["short_arrays"][ps.fi][229]) == (2, 80)
    assert dec_ins(sc["short_arrays"][ps.fi][271]) == (2, 23)
    ps.replace_at_pc(229, [ps.push_int(79)])
    ps.replace_at_pc(271, [ps.push_int(21)])

    # Cửa sổ trượt 3 cột tại PC_207: local22 = local18 + (local15 > 2 ? local15 - 2 : 0); if (local22 >= local14) break -> PC_285
    slide_blk = [
        ps.ins(5, 18),
        ps.ins(5, 15),
        ps.push_int(2),
        ps.ins(19, 2),  # local15 > 2
        ps.jmp(15, "L_SK_NO_OFF"),
        ps.ins(5, 15),
        ps.push_int(2),
        ps.ins(19, 12),  # local15 - 2
        ps.ins(19, 11),  # local18 + (local15 - 2)
        ps.lbl("L_SK_NO_OFF"),
        ps.ins(22, 22),
        ps.ins(5, 22),
        ps.ins(5, 14),
        ps.ins(19, 3),  # local22 < local14
        ps.jmp(15, "PC_285"),
    ]
    ps.insert_before_pc(207, slide_blk, after_label=True)
    for pc_col in (207, 213, 225, 239):
        assert dec_ins(sc["short_arrays"][ps.fi][pc_col]) == (5, 18)
        ps.replace_at_pc(pc_col, [ps.ins(5, 22)])
    # Tăng frame_size lên 23 cho cả 4 lời gọi trong vòng lặp (PC_222 từ 19 -> 23, PC_235/253/268 từ 22 -> 23) để bảo vệ tuyệt đối local22
    assert dec_ins(sc["short_arrays"][ps.fi][222]) == (2, 19)
    ps.replace_at_pc(222, [ps.push_int(23)])
    for pc_fs in (235, 253, 268):
        assert dec_ins(sc["short_arrays"][ps.fi][pc_fs]) == (2, 22)
        ps.replace_at_pc(pc_fs, [ps.push_int(23)])
    ps.commit()

    # 2. Vá Main_0 & showMain_0 cho Chiến Giáp thứ 4 (Hồng Ưng - Jack):
    # Trong Main_0: thêm 'Hồng Ưng' vào vị trí số 4 của mảng ['NoBril','Venus','NoDargon','Hercules','Hồng Ưng'] khớp frame 4 của /0300.ie!
    pm0 = SymbolicPatcher(sc, "Main_0", fchars)
    assert dec_ins(sc["short_arrays"][pm0.fi][26]) == (5, 2)
    pm0.insert_before_pc(26, [
        pm0.push_str("Hồng Ưng"),
        pm0.ins(23, 2),
    ], after_label=False)
    pm0.commit()

    pm = SymbolicPatcher(sc, "showMain_0", fchars)
    assert dec_ins(sc["short_arrays"][pm.fi][138]) == (1, 1)
    assert dec_ins(sc["short_arrays"][pm.fi][297]) == (5, 26)
    assert dec_ins(sc["short_arrays"][pm.fi][562])[0] == 16

    # Khởi tạo biến cuộn thẻ 'cardOff' = 0 ở scope -1 trước vòng lặp while(true) tại PC_138
    pm.insert_before_pc(138, [
        pm.push_str("cardOff"),
        pm.push_int(1),
        pm.push_int(0),
        pm.ins(8, -1),
    ], after_label=False)

    # Trong vòng lặp 3 thẻ (PC_297): dùng local29 = local26 + cardOff (tránh đè local27 = charList[local29] ở PC_332!)
    for pc_card in (297, 301, 316, 329):
        assert dec_ins(sc["short_arrays"][pm.fi][pc_card]) == (5, 26)
        pm.replace_at_pc(pc_card, [pm.ins(5, 29)])
    for pc_fs27 in (312, 326):
        assert dec_ins(sc["short_arrays"][pm.fi][pc_fs27]) == (2, 27)
        pm.replace_at_pc(pc_fs27, [pm.push_int(30)])
    pm.insert_before_pc(297, [
        pm.ins(5, 26),
        pm.push_str("cardOff"),
        pm.push_int(1),
        pm.ins(6, -1),
        pm.ins(19, 11),
        pm.ins(22, 29),
    ], after_label=True)

    # Sửa lỗi 15 năm của bản gốc ở PC_334..338 (vẽ nhầm cấp độ charList[0][2][1] cho mọi thẻ -> sửa thành local27[2][1]!)
    pm.replace_pc_range(334, 338, [
        pm.push_int(2),
        pm.push_int(1),
        pm.push_int(2),
        pm.ins(6, 27),
    ])

    # Phím Act_Down / Act_Up (after_label=True để đích nhảy PC_562 từ PC_554 rơi trúng khối kiểm tra phím này!)
    pm.insert_before_pc(562, [
        pm.push_str("Act_Down"), pm.push_int(26),
        pm.ins(13, pm.str_id("getKeyState_1")),
        pm.jmp(15, "L_MAIN_CHK_UP"),
        pm.push_int(26), pm.ins(13, pm.str_id("clearInput_0")), pm.ins(9, 0),
        pm.ins(5, 19), pm.push_int(3), pm.ins(19, 2),  # local19 (Length_1(charList)) > 3
        pm.jmp(15, "L_MAIN_CHK_UP"),
        pm.push_str("cardOff"), pm.push_int(1),
        pm.ins(5, 19), pm.push_int(3), pm.ins(19, 12),  # cardOff = local19 - 3 (= 1)
        pm.ins(8, -1),
        pm.lbl("L_MAIN_CHK_UP"),
        pm.push_str("Act_Up"), pm.push_int(26),
        pm.ins(13, pm.str_id("getKeyState_1")),
        pm.jmp(15, "L_MAIN_KEY_END"),
        pm.push_int(26), pm.ins(13, pm.str_id("clearInput_0")), pm.ins(9, 0),
        pm.push_str("cardOff"), pm.push_int(1), pm.push_int(0), pm.ins(8, -1),
        pm.lbl("L_MAIN_KEY_END"),
    ], after_label=True)
    pm.commit()
    return encode_script(sc)


# ==============================================================================
# KIỂM ĐỊNH TOÀN VẸN NHỊ PHÂN & THAM CHIẾU TÀI NGUYÊN (ZERO BROKEN REFS)
# ==============================================================================
def verify_built_jar(jar_path: Path):
    with zipfile.ZipFile(jar_path, "r") as zf:
        assert zf.testzip() is None, "JAR bị lỗi CRC!"
        jar_files = set(zf.namelist())
        fchars = load_font_charset(zf.read("font.bin"))

        bins = {}
        for bname in ("ae.bin", "te.bin", "se.bin", "cs.bin"):
            raw_b = zf.read(bname)
            # Kiểm tra giới hạn signed-short 32,767 byte của header & từng entry trong .bin!
            hs = struct.unpack_from(">h", raw_b, 0)[0]
            assert 0 < hs < 32767, f"{bname}: header vượt 32767B ({hs})"
            entries, mp = unpack_bin(raw_b)
            for ename, esize in entries:
                assert 0 <= esize < 32767, f"{bname}::{ename} vượt 32767B ({esize})"
            bins[bname] = mp

        # Kiểm tra mọi chuỗi trong te.bin & cs.bin hợp lệ 100% với font.bin & mọi đích nhảy hợp lệ
        ref_pat = re.compile(r"^/([0-9a-zA-Z_]+\.(?:ie|ae|se|cs|mid))$")

        def check_ref(s: str, ctx: str):
            m = ref_pat.match(s)
            if not m:
                return
            fname = m.group(1)
            ext = fname.rsplit(".", 1)[1]
            if ext in ("ie", "mid"):
                assert fname in jar_files, f"Thiếu file /{fname} trong JAR (tham chiếu bởi {ctx})"
            elif ext == "ae":
                assert fname in bins["ae.bin"] or fname in jar_files, f"Thiếu /{fname} (tham chiếu bởi {ctx})"
            elif ext == "se":
                assert fname in bins["se.bin"], f"Thiếu /{fname} trong se.bin (tham chiếu bởi {ctx})"
            elif ext == "cs":
                assert fname in bins["cs.bin"], f"Thiếu /{fname} trong cs.bin (tham chiếu bởi {ctx})"

        # Kiểm tra các bảng .te
        for tname, traw in bins["te.bin"].items():
            ver, sch, rows = parse_te(traw)
            for rid, sub in rows:
                for entries in sub:
                    for ent in entries:
                        vals = ent if isinstance(ent, list) else [ent]
                        for val in vals:
                            if isinstance(val, str):
                                bad = [c for c in val if c not in fchars and c not in "\r\n"]
                                assert not bad, f"{tname} row {rid} chứa ký tự ngoài font.bin {bad}: {val!r}"

        # Kiểm tra toàn bộ bản đồ mới 0179..0193.se đều có 0179..0193.cs tương ứng & đủ tileset/anim
        for sname, sraw in bins["se.bin"].items():
            se = parse_se(sraw)
            for ts in se["tilesets"] + se["overlays"]:
                check_ref(ts, sname)
            for an in se["anims"]:
                check_ref(an, sname)
            for im in se["imgs"]:
                check_ref(im, sname)
            if sname >= "0179.se":
                cname = sname.replace(".se", ".cs")
                assert cname in bins["cs.bin"], f"Bản đồ {sname} thiếu kịch bản {cname}!"

        # Kiểm tra toàn bộ script .cs
        for cname, craw in bins["cs.bin"].items():
            sc = decode_script(craw)
            for s in sc["strings"]:
                check_ref(s, cname)
            for fn, sa, h in zip(sc["functions"], sc["str_arrays"], sc["short_arrays"]):
                assert len(h) < 2048, f"{cname}::{fn} quá 2048 lệnh ({len(h)})"
                for pc, ins in enumerate(h):
                    op, arg = dec_ins(ins)
                    if op == 4 and "0179.cs" <= cname <= "0193.cs":
                        lit = sa[arg]
                        if not ref_pat.match(lit):
                            bad = [c for c in lit if c not in fchars and c not in "\r\n"]
                            assert not bad, f"{cname}::{fn} chứa ký tự ngoài font.bin {bad}: {lit!r}"
                    if op in JUMP_OPS:
                        tgt = (ins & 0xFFFF) >> 5
                        assert 0 <= tgt <= len(h), f"{cname}::{fn} pc={pc} nhảy ra ngoài {tgt}/{len(h)}"

    return {
        "jar_bytes": jar_path.stat().st_size,
        "sha256": sha256(jar_path.read_bytes()).hexdigest(),
        "ae_count": len(bins["ae.bin"]),
        "te_count": len(bins["te.bin"]),
        "se_count": len(bins["se.bin"]),
        "cs_count": len(bins["cs.bin"]),
    }


def build_max_full_jar() -> dict:
    assert SRC_MAX_V3.exists() and SRC_ZERO_V3.exists(), "Thiếu JAR nguồn trong dist/part2-max/"
    assert sha256(SRC_MAX_V3.read_bytes()).hexdigest() == EXPECTED_SHA256["MAX-E72.jar"], "Sai SHA-256 MAX-E72.jar!"
    assert sha256(SRC_ZERO_V3.read_bytes()).hexdigest() == EXPECTED_SHA256["ZERO-E72.jar"], "Sai SHA-256 ZERO-E72.jar!"

    with zipfile.ZipFile(SRC_MAX_V3, "r") as max_zf, zipfile.ZipFile(SRC_ZERO_V3, "r") as zero_zf:
        fchars = load_font_charset(max_zf.read("font.bin"))
        ae_order, ae_map = unpack_bin(max_zf.read("ae.bin"))
        te_order, te_map = unpack_bin(max_zf.read("te.bin"))
        se_order, se_map = unpack_bin(max_zf.read("se.bin"))
        cs_order, cs_map = unpack_bin(max_zf.read("cs.bin"))

        # 1. Xây dựng bộ Pixel Art mới & bảng dữ liệu .te mở rộng
        new_jar_ies, new_bin_aes = build_new_pixel_art_assets(max_zf, zero_zf, ae_map)
        expanded_tes = expand_all_te_tables(te_map, fchars)

        # 2. Xây dựng 15 bản đồ (.se) & 15 kịch bản (.cs) Chiến dịch Tinh hệ Linton
        new_ses, new_css = build_linton_maps_and_scripts(se_map, fchars)

        # 3. Vá 5 script hệ thống
        cs_map["start.cs"] = patch_start_cs(cs_map["start.cs"], fchars)
        cs_map["common.cs"] = patch_common_cs(cs_map["common.cs"], fchars)
        cs_map["0150.cs"] = patch_0150_cs(cs_map["0150.cs"], fchars)
        cs_map["battle.cs"] = patch_battle_cs(cs_map["battle.cs"], fchars)
        cs_map["menu.cs"] = patch_menu_cs(cs_map["menu.cs"], fchars)

        ae_names = [n for n, _ in ae_order]
        te_names = [n for n, _ in te_order]
        se_names = [n for n, _ in se_order]
        cs_names = [n for n, _ in cs_order]

        # 4. Gộp các mục mới vào ae.bin, te.bin, se.bin, cs.bin theo thứ tự định sẵn
        for k, v in sorted(new_bin_aes.items()):
            if k not in ae_map:
                ae_names.append(k)
            ae_map[k] = v

        for k, v in sorted(expanded_tes.items()):
            te_map[k] = v

        for k, v in sorted(new_ses.items()):
            if k not in se_map:
                se_names.append(k)
            se_map[k] = v

        for k, v in sorted(new_css.items()):
            if k not in cs_map:
                cs_names.append(k)
            cs_map[k] = v

        packed_bins = {
            "ae.bin": pack_bin([(k, ae_map[k]) for k in ae_names]),
            "te.bin": pack_bin([(k, te_map[k]) for k in te_names]),
            "se.bin": pack_bin([(k, se_map[k]) for k in se_names]),
            "cs.bin": pack_bin([(k, cs_map[k]) for k in cs_names]),
        }

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(OUT_JAR, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as out_zf:
            for info in max_zf.infolist():
                name = info.filename
                if name in packed_bins:
                    data = packed_bins[name]
                elif name in new_jar_ies:
                    data = new_jar_ies[name]
                elif name == "META-INF/MANIFEST.MF":
                    mf_txt = max_zf.read(name).decode("utf-8")
                    mf_txt = re.sub(
                        r"^MIDlet-Name:\s*.*$",
                        "MIDlet-Name: Biệt Đội Siêu Robot MAX Full",
                        mf_txt,
                        flags=re.MULTILINE,
                    )
                    mf_txt = re.sub(
                        r"^MIDlet-1:\s*.*$",
                        "MIDlet-1: BĐSR 2 MAX Full,/icon.png,game.GameMIDlet",
                        mf_txt,
                        flags=re.MULTILINE,
                    )
                    mf_txt = re.sub(
                        r"^MIDlet-2:\s*.*$",
                        "MIDlet-2: Sao Lưu MAX Full,/icon.png,RMSBackup",
                        mf_txt,
                        flags=re.MULTILINE,
                    )
                    data = mf_txt.encode("utf-8")
                else:
                    data = max_zf.read(name)

                zi = zipfile.ZipInfo(filename=name, date_time=info.date_time)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = info.external_attr
                out_zf.writestr(zi, data)

            for ie_name, ie_bytes in sorted(new_jar_ies.items()):
                if ie_name not in max_zf.namelist():
                    zi = zipfile.ZipInfo(filename=ie_name, date_time=(2026, 12, 27, 12, 0, 0))
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    out_zf.writestr(zi, ie_bytes)

    stats = verify_built_jar(OUT_JAR)
    return stats


def build_part2_all() -> dict:
    s_base = build_max_base_e72()
    build_max_full_jar()
    full_sha = sha256(OUT_JAR.read_bytes()).hexdigest()
    assert full_sha == EXPECTED_SHA256["MAX-FULL-E72.jar"], f"SHA-256 MAX-FULL-E72.jar lệch: {full_sha}"
    return {
        "max_e72_bytes": SRC_MAX_V3.stat().st_size,
        "max_e72_sha256": s_base["sha256"],
        "max_full_bytes": OUT_JAR.stat().st_size,
        "max_full_sha256": full_sha,
    }


if __name__ == "__main__":
    res = build_part2_all()
    print("BUILD_PART2_OK:", res)
