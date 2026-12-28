# -*- coding: utf-8 -*-
"""
Xây dựng toàn bộ 15 Bản đồ (.se: 0120.se .. 0134.se) và 15 Kịch bản (.cs: 0120.cs .. 0134.cs)
cho PHẦN 3 ĐỘC LẬP: "BIỆT ĐỘI SIÊU ROBOT 3: BÍ ẨN TINH VÂN BABYLON" (Nokia E72 320x240 • 45 FPS).

Nâng cấp toàn diện Trải Nghiệm Tân Thủ A-Z, Đa Dạng 15 Kiến Trúc Bản Đồ & Hệ Sinh Thái Hành Tinh:
- 15/15 Bản đồ sử dụng 15 cấu trúc địa hình .se KHÁC NHAU 100% + biến đổi đồng bộ Tileset/Overlay/Img theo 8 Biome hành tinh.
- Luôn hiển thị Thanh Nhiệm Vụ Hiện Tại (global['curQuest']) góc trên màn hình & Bảng Tên NPC / Công Trình (global['npcLabels']) bay trên đầu!
- Các mục thiếu nguyên liệu / Huy hiệu / Lõi Skin / Bản vẽ tự động gắn cờ '!' hiển thị chữ ĐỎ THẫM ($C23 / color 23) trực quan.
- Nhịp độ Tân Thủ LV.1 -> Đại Sư mượt mà, cân bằng sát thương chuẩn RPG cổ điển:
  * 0120 (Boong Tập Huấn Soái Hạm - starship_sapphire): Khởi đầu LV.1 Vân Phong (Bá Vương Hiệu), đấu tập Drone Tập Huấn (Battle 199).
  * 0121 (Vành Đai Thiên Thạch Babylon - asteroid_belt): Felix (NoBril) hội quân (2 máy), hướng dẫn Quá Tải & Khai khoáng.
  * 0122 (Hải Cảng Tự Do Babylon - starport_citadel): Mở tổ hợp Xưởng Tiến sĩ J, Bản Đồ Sao Marcus, Săn Thưởng Ellen & Quân Nhu.
  * 0123 & 0124 (Sa Mạc Đỏ Ur-Nammu - mars_crimson): Phi Tường Hiệu tiếp viện (3 máy), bão cát, hạ Chiến Xa Khoan thu Bản Vẽ Bá Vương.
  * 0125 & 0126 (Rừng Tinh Thể Emmara - emerald_crystal): Karina (Venus) hội quân đủ Đội Kim Cương 4 máy, tắt Trụ, đấu Nữ Thẩm Phán Astraea.
  * 0127 & 0128 (Tuyết Tinh Borsippa - arctic_glacier): Shinbe (Nodragon) & Jack (Hồng Ưng) tiếp viện (6 máy), hạ Tướng Kael giải cứu mẹ Clara!
  * 0129 & 0130 (Tâm Bão Lượng Tử Tháp Babel - quantum_babel): Phá đội Nhân Bản, hạ Giáo sư Zoff & Đại Boss 3 Đầu Hydra Leviathan.
  * 0131 & 0132 (Thánh Mẫu Hạm Hoàng Kim Marduk - imperial_marduk): Phá Cột Trục Thời Gian, quyết chiến Trùm Cuối Marduk 2 giai đoạn!
  * 0133 (Đài Quan Sát Đoàn Viên - emerald_crystal): Kết cục viên mãn & Kết Cục Chân Chính Tam Bộ Khúc -> Danh đề /0007.se.
  * 0134 (Tháp Thử Thách Tinh Vân 5 Tầng - quantum_babel): Tầng 3 tặng Bản Vẽ Thần Giáp thứ 7 Thiên Vũ Seraph, Tầng 5 tặng Thần Khí!
"""
from collections import deque
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
for p in (HERE, ROOT / "src" / "common"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from mf_codecs import (
    CsFunc,
    CsScriptBuilder,
    parse_se,
    pack_se,
    clear_se_triggers,
    set_se_rect_flag,
    add_se_anim_entity,
)
from p3_ui_typography_and_biomes import apply_biome_to_se_dict

# ==============================================================================
# CỜ SỰ KIỆN TOÀN CỤC PHẦN 3 (EVENT FLAGS 700..755)
# ==============================================================================
FLG_P3_STD_MODE = 700        # Tương thích chuẩn RPG cân bằng thống nhất
FLG_GAL_0 = 701              # Mở Hành tinh 1: Babylon Gate
FLG_GAL_1 = 702              # Mở Hành tinh 2: Sa Mạc Ur-Nammu
FLG_GAL_2 = 703              # Mở Hành tinh 3: Rừng Tinh Thể Emmara
FLG_GAL_3 = 704              # Mở Hành tinh 4: Tuyết Tinh Borsippa
FLG_GAL_4 = 705              # Mở Hành tinh 5: Tâm Bão Tháp Babel

FLG_JOIN_PHITUONG = 706      # Phi Tường Hiệu hội quân tại Sa Mạc Ur-Nammu (đội 3 máy)
FLG_JOIN_VENUS = 707         # Karina (Venus) hội quân tại Rừng Emmara (đội 4 máy)
FLG_TUTORIAL_SPAR = 708      # Đã hoàn thành trận đấu tập Tân Thủ với Drone Tập Huấn (Battle 199)

FLG_GATE_INTRO = 710         # Đã thắng trận phục kích cửa ngõ Babylon (Battle 200)
FLG_DIARY_1 = 711            # Đã lấy Nhật Ký Babylon #1 (Battle 201)
FLG_HUB_INTRO = 712          # Đã họp chiến lược đầu tiên tại Hải Cảng Tự Do Babylon

FLG_URNAM_GUARD = 713        # Đã vượt đội tuần tra bão cát Ur-Nammu (Battle 203)
FLG_DIARY_2 = 714            # Đã lấy Nhật Ký Babylon #2 (Battle 204)
FLG_BOSS_URNAM = 715         # Đã hạ Boss Chiến Xa Khoan Ur-Nammu (Battle 205) -> rơi Bản Vẽ Bá Vương Hiệu

FLG_EMMAR_GUARD = 716        # Đã vượt vệ binh rừng Emmara (Battle 206)
FLG_DIARY_3 = 717            # Đã lấy Nhật Ký Babylon #3 (Battle 207)
FLG_EMMAR_PYLON = 718        # Đã tắt Trụ Cộng Hưởng Tinh Thể trước khi đấu Astraea
FLG_BOSS_ASTRAEA = 719       # Đã hạ Boss Nữ Thẩm Phán Astraea (Battle 208/217)

FLG_BORSIP_INTRO = 720       # Đã nhận sóng Hologram cầu cứu của Mẹ Clara & tiếp viện Jack/Shinbe
FLG_BORSIP_GUARD = 721       # Đã phá tuyến phòng thủ băng Borsippa (Battle 209)
FLG_BOSS_KAEL = 722          # Đã hạ Boss Tướng Kael & cứu Tiến sĩ Clara (Battle 210 + 211) -> nhận Bản Vẽ Phi Tường

FLG_BABEL_GUARD = 723        # Đã phá binh đoàn Cơ Giáp Nhân Bản (Battle 212)
FLG_BOSS_ZOFF = 724          # Đã hạ Giáo sư Zoff & Hydra Leviathan (Battle 213) -> mở Thánh Mẫu Hạm Marduk

FLG_MARDUK_GUARD = 725       # Đã phá Cột Trục Thời Gian tiền điện Marduk (Battle 214)
FLG_BOSS_MARDUK = 726        # Đã hạ Trùm Cuối Thần Máy Marduk 2 giai đoạn (Battle 215 + 216)

FLG_ELLEN_DIARY_ALL = 727    # Đã giải mã đủ 3 Nhật Ký Babylon (mở True Ending + Thánh Kiếm Marduk)

FLG_CRAFT_BAVUONG = 730      # Đã Thức Tỉnh Bá Vương Hiệu Mark-II
FLG_CRAFT_PHITUONG = 731     # Đã Thức Tỉnh Phi Tường Hiệu Mark-II
FLG_CRAFT_THIENVU = 732      # Đã đúc Thần Giáp thứ 7: Thiên Vũ Seraph

FLG_TOWER_F1 = 735           # Đã vượt Tầng 1 Tháp Thử Thách
FLG_TOWER_F2 = 736           # Đã vượt Tầng 2 Tháp Thử Thách
FLG_TOWER_F3 = 737           # Đã vượt Tầng 3 Tháp Thử Thách (nhận Bản Vẽ Thiên Vũ Seraph!)
FLG_TOWER_F4 = 738           # Đã vượt Tầng 4 Tháp Thử Thách
FLG_TOWER_F5 = 739           # Đã vượt Tầng 5 Đỉnh Tháp Thử Thách (nhận 3 Thần Khí!)

# Mã chân dung hội thoại (đăng ký trong start.cs)
SPK_FELIX = 341
SPK_KARINA = 342
SPK_DR_J = 343
SPK_CLARA = 344
SPK_VANPHONG = 345
SPK_SHINBE = 33
SPK_JACK = 34
SPK_REY = 36
SPK_ELLEN = 37
SPK_ZOFF = 295
SPK_MARCUS = 297
SPK_ASTRAEA = 298
SPK_KAEL = 301


def _clean_floor_tile(se: dict, ref_x: int, ref_y: int) -> int:
    val = se["grid"][ref_x][ref_y] & 0xFFE0
    return val - 65536 if val >= 32768 else val


def _carve_floor_rect(se: dict, x0: int, y0: int, w: int, h: int, ref_x: int, ref_y: int):
    ft = _clean_floor_tile(se, ref_x, ref_y)
    for px in range(x0, x0 + w):
        for py in range(y0, y0 + h):
            if 0 <= px < se["cols"] and 0 <= py < se["rows"]:
                se["grid"][px][py] = ft


def verify_se_reachability(map_name: str, se: dict, spawn: tuple, targets: list):
    """Kiểm chứng bằng BFS rằng từ spawn đi bộ tới được 100% NPC, mỏ khoáng, rương & cổng chuyển cảnh."""
    cols, rows = se["cols"], se["rows"]
    sx, sy = spawn
    assert 0 <= sx < cols and 0 <= sy < rows, f"{map_name}: spawn {spawn} ngoài {cols}x{rows}"
    assert (se["grid"][sx][sy] & 31) != 1, f"{map_name}: spawn {spawn} rơi vào ô tường!"

    vis = {(sx, sy)}
    q = deque([(sx, sy)])
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < cols and 0 <= ny < rows and (nx, ny) not in vis:
                if (se["grid"][nx][ny] & 31) != 1:
                    vis.add((nx, ny))
                    q.append((nx, ny))

    for label, (tx, ty) in targets:
        ok = (tx, ty) in vis or any(
            (tx + dx, ty + dy) in vis for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0))
        )
        assert ok, f"BFS_FAIL trên {map_name}: không thể đi từ {spawn} tới {label} {tx, ty}!"


class P3StoryEmitter:
    """Bộ phát bytecode kịch bản Phần 3 hỗ trợ HUD nhiệm vụ, bảng tên NPC trên đầu & đánh dấu đỏ mục thiếu."""
    def __init__(self, fn: CsFunc):
        self.fn = fn

    def bgm(self, mid_path: str):
        self.fn.call("cmdPlayBGM_1", mid_path)

    def sfx(self, wav_path: str):
        self.fn.call("playSE_1", wav_path)

    def weather(self, state: int):
        self.fn.call("cmdSetWeather_1", state)

    def mask(self, level: int = 0):
        self.fn.call("cmdMaskScreen_1", level)

    def fadeout(self, frames: int = 10):
        self.fn.call("fadeout_1", frames)

    def fadein(self, frames: int = 10):
        self.fn.call("fadein_1", frames)

    def flash(self):
        self.sfx("/sfx_overdrive.wav")
        self.fn.call("cmdSahkeScreen_1", 8)

    def shake(self, ticks: int = 12):
        self.fn.call("cmdSahkeScreen_1", ticks)

    def wait(self, ms: int = 300):
        self.fn.call("WaitTime_1", ms)

    def place(self, title: str):
        self.fn.call("cmdShowPlace_1", title)

    def info(self, msg: str):
        self.fn.call("cmdShowInfo_1", msg)

    def text_card(self, msg: str, cols: int = 22, color_idx: int = 22, wait_frames: int = 45):
        """Thẻ chữ chương truyện căn tâm (FontSize=12 -> cols=22 = 264px gọn trong khung 300px, nhịp 45 FPS)."""
        self.fn.call("cmdShowText_4", msg, cols, color_idx, wait_frames)

    def movie_crawl(self, msg: str):
        self.fn.call("cmdShowAnimation_4", "/0290.ae", 0, 160, 285)
        self.fn.call("cmdMovieText_1", msg)
        self.fn.call("cmdHideAnimation_0")
        self.wait(120)

    def set_quest(self, quest_text: str):
        """Gán chuỗi nhiệm vụ hiển thị cố định trên thanh HUD góc trên màn hình bản đồ."""
        self.fn.push_str("curQuest")
        self.fn.push_int(1)
        self.fn.push_str(quest_text)
        self.fn.emit(8, -2)

    def set_npc_labels(self, entries: list):
        """
        Đăng ký danh sách bảng tên bay trên đầu NPC / Công trình trên bản đồ hiện tại:
        entries = [(ent_id, y_offset_px, label_text, color_idx), ...]
        """
        sc_out = self.fn.frame_size - 2
        sc_in = self.fn.frame_size - 1
        self.fn.push_null()
        self.fn.emit(22, sc_out)
        for ent_id, y_off, lbl, col_idx in entries:
            self.fn.push_array([ent_id, y_off, lbl, col_idx], sc_in)
            self.fn.emit(23, sc_out)
        self.fn.push_str("npcLabels")
        self.fn.push_int(1)
        self.fn.push_local(sc_out)
        self.fn.emit(8, -2)

    def prompt_gps(self, goal_text: str, tile_x: int, tile_y: int):
        """Cập nhật đồng thời thanh HUD Nhiệm Vụ cố định góc trên & mũi tên GPS chỉ đường tới (tile_x, tile_y)."""
        hud_txt = goal_text if (not goal_text or goal_text.startswith("★")) else f"★ NV: {goal_text}"
        self.set_quest(hud_txt)
        self.fn.call("cmdSetPrompt_3", goal_text, tile_x * 16 + 8, tile_y * 16 + 8)

    def say(self, speaker, text: str):
        self.fn.call("cmdSay_2", text, speaker)

    def show_hologram(self, face_idx: int):
        self.fn.call("cmdShowConnect_1", face_idx)
        self.wait(360)

    def hide_hologram(self):
        self.fn.call("cmdHideConnect_0")

    def backward(self):
        self.fn.call("cmdBackward_0")

    def change_scene(self, se_path: str, tx: int, ty: int, direction: int = 0):
        self.fn.call("cmdChangeScene_4", se_path, tx, ty, direction)

    def set_flag(self, flag_id: int, val: bool = True):
        self.fn.call("cmdSetEvent_2", flag_id, val)

    def set_func(self, func_idx: int, enabled: bool = True):
        self.fn.call("cmdSetFunction_2", func_idx, enabled)

    def add_mission(self, mid: int, desc: str):
        self.fn.call("cmdAppendMission_2", mid, desc)

    def complete_mission(self, mid: int):
        self.fn.call("cmdSetMissionState_2", mid, 1)

    def give_goods(self, table_id: int, item_id: int, count: int, toast: str = None):
        self.fn.call("cmdSetGoods_3", table_id, item_id, count)
        if toast:
            self.sfx("/sfx_win.wav")
            self.info(toast)

    def give_money(self, delta: int, toast: str = None):
        self.fn.call("cmdSetMoney_1", delta)
        if toast:
            self.sfx("/sfx_win.wav")
            self.info(toast)

    def remove_sprite(self, ent_id: int):
        self.fn.call("cmdRemoveSprite_1", ent_id)

    def append_char(self, mech_id: int):
        self.fn.call("cmdAppendChar_1", mech_id)

    def leave_char(self, mech_name: str):
        self.fn.call("cmdLeaveChar_1", mech_name)

    def join_char(self, mech_name: str):
        self.fn.call("cmdJoinChar_1", mech_name)

    def if_flag(self, flag_id: int, want_true: bool = True) -> str:
        skip = self.fn.new_label("skip_flg")
        self.fn.call_expr("cmdGetEvent_1", flag_id)
        if not want_true:
            self.fn.emit(18, 10)
        self.fn.emit_jmp(15, skip)
        return skip

    def if_param_eq(self, param_local: int, val: int) -> str:
        skip = self.fn.new_label("skip_case")
        self.fn.push_local(param_local)
        self.fn.push_int(val)
        self.fn.emit(19, 4)
        self.fn.emit_jmp(15, skip)
        return skip

    def if_has_qty(self, table_id: int, item_id: int, min_qty: int) -> str:
        skip = self.fn.new_label("lack_qty")
        self.fn.call_expr("cmdGetGoodsNum_2", table_id, item_id)
        self.fn.push_int(min_qty)
        self.fn.emit(19, 3)
        self.fn.emit(18, 10)
        self.fn.emit_jmp(15, skip)
        return skip

    def if_money_at_least(self, min_gold: int) -> str:
        skip = self.fn.new_label("lack_gold")
        self.fn.call_expr("cmdGetMoney_0")
        self.fn.push_int(min_gold)
        self.fn.emit(19, 3)
        self.fn.emit(18, 10)
        self.fn.emit_jmp(15, skip)
        return skip

    def choose_into(self, title: str, options: list, dst_local: int, cancelable: bool = True, scratch_local: int = None):
        sc = scratch_local if scratch_local is not None else (self.fn.frame_size - 1)
        self.fn.push_str(title)
        self.fn.push_array(options, sc)
        self.fn.push_bool(cancelable)
        self.fn.push_int(self.fn.frame_size)
        self.fn.emit(13, self.fn.str_id("cmdChoose_3"))
        self.fn.store_local(dst_local)

    def choose_checked_into(self, title: str, checked_options: list, dst_local: int, cancelable: bool = True, scratch_local: int = None):
        """
        Tạo danh sách lựa chọn kiểm tra tài nguyên thời gian thực:
        checked_options = [(label_str, checks_list, done_flag_or_None), ...]
          - Nếu done_flag_or_None bật True -> hiển thị label_str bình thường (đã hoàn tất).
          - Nếu bất kỳ điều kiện nào trong checks_list ('goods', tb, id, qty) / ('money', gold) / ('flag', flg)
            chưa đạt -> tự động gắn tiền tố '!' để cmdChoose_3 tô ĐỎ THẪM (color 23) dòng đó!
        """
        sc = scratch_local if scratch_local is not None else (self.fn.frame_size - 1)
        self.fn.push_null()
        self.fn.emit(22, sc)
        for item in checked_options:
            label = item[0]
            checks = item[1] if len(item) > 1 else []
            done_flg = item[2] if len(item) > 2 else None
            if not checks:
                self.fn.push_str(label)
                self.fn.emit(23, sc)
                continue
            ok_lbl = self.fn.new_label("opt_ok")
            lack_lbl = self.fn.new_label("opt_lack")
            end_lbl = self.fn.new_label("opt_end")
            if done_flg is not None:
                chk_res_lbl = self.fn.new_label("opt_chk_res")
                self.fn.call_expr("cmdGetEvent_1", done_flg)
                self.fn.emit_jmp(15, chk_res_lbl)
                self.fn.emit_jmp(16, ok_lbl)
                self.fn.mark(chk_res_lbl)
            for ck in checks:
                kind = ck[0]
                if kind == "goods":
                    _, tb, iid, req = ck
                    self.fn.call_expr("cmdGetGoodsNum_2", tb, iid)
                    self.fn.push_int(req)
                    self.fn.emit(19, 3)
                    self.fn.emit(18, 10)
                    self.fn.emit_jmp(15, lack_lbl)
                elif kind == "money":
                    _, req = ck
                    self.fn.call_expr("cmdGetMoney_0")
                    self.fn.push_int(req)
                    self.fn.emit(19, 3)
                    self.fn.emit(18, 10)
                    self.fn.emit_jmp(15, lack_lbl)
                elif kind == "flag":
                    _, flg_id = ck
                    self.fn.call_expr("cmdGetEvent_1", flg_id)
                    self.fn.emit_jmp(15, lack_lbl)
            self.fn.mark(ok_lbl)
            self.fn.push_str(label)
            self.fn.emit(23, sc)
            self.fn.emit_jmp(16, end_lbl)
            self.fn.mark(lack_lbl)
            self.fn.push_str("!" + label)
            self.fn.emit(23, sc)
            self.fn.mark(end_lbl)

        self.fn.push_str(title)
        self.fn.push_local(sc)
        self.fn.push_bool(cancelable)
        self.fn.push_int(self.fn.frame_size)
        self.fn.emit(13, self.fn.str_id("cmdChoose_3"))
        self.fn.store_local(dst_local)

    def battle_if_win(self, battle_id: int, result_local: int, can_escape: bool = False):
        after_win = self.fn.new_label("btl_end")
        lose_lbl = self.fn.new_label("btl_lose")
        self.fadeout(8)
        self.fn.call_expr("cmdEnterBattle_4", battle_id, None, can_escape, True)
        self.fn.store_local(result_local)
        self.fn.push_local(result_local)
        self.fn.push_int(0)
        self.fn.emit(19, 4)
        self.fn.emit_jmp(15, lose_lbl)
        self.fadein(8)
        return lose_lbl, after_win

    def end_battle_branch(self, result_local: int, lose_lbl: str, after_win: str):
        self.fn.emit_jmp(16, after_win)
        self.fn.mark(lose_lbl)
        self.fadein(8)
        esc_lbl = self.fn.new_label("btl_esc")
        self.fn.push_local(result_local)
        self.fn.push_int(1)
        self.fn.emit(19, 4)
        self.fn.emit_jmp(15, esc_lbl)
        self.fn.call("cmdRestartGame_0")
        self.fn.emit_jmp(16, after_win)
        self.fn.mark(esc_lbl)
        self.backward()
        self.fn.mark(after_win)


def make_script_shell(frame_size: int = 10):
    sb = CsScriptBuilder(allowed_chars=None)
    f_pre = sb.add_func("pretreatment_0", 0, frame_size)
    f_aut = sb.add_func("automatic_0", 0, frame_size)
    f_spr = sb.add_func("spriteEvent_2", 2, 4)
    f_scn = sb.add_func("sceneEvent_1", 1, frame_size)
    f_trg = sb.add_func("targetEvent_1", 1, frame_size)
    return sb, f_pre, f_aut, f_spr, f_scn, f_trg


def finalize_script(sb: CsScriptBuilder) -> bytes:
    for fn in sb.funcs:
        fn.ret(None)
    return sb.build_bytes()


def emit_Add_Mech_Or_Reserve(e: P3StoryEmitter, mech_id: int, mech_name: str, tmp_list_local: int):
    """Thêm Chiến Giáp vào đội; nếu vượt quá 4 máy xuất chiến thì tự động chuyển vào Khoang Dự Bị."""
    fn = e.fn
    e.append_char(mech_id)
    fn.push_str("charList")
    fn.push_int(1)
    fn.emit(6, -2)
    fn.store_local(tmp_list_local)
    keep_lbl = fn.new_label("party_le4")
    fn.call_expr("Length_1", ("LOCAL", tmp_list_local))
    fn.push_int(5)
    fn.emit(19, 3)
    fn.emit(18, 10)
    fn.emit_jmp(15, keep_lbl)
    e.leave_char(mech_name)
    e.info(f"{mech_name} đã vào Khoang Dự Bị (gặp Tiến sĩ J tại Hải Cảng để đổi đội hình)!")
    fn.mark(keep_lbl)


def emit_quantum_radar_handler(et: P3StoryEmitter, event_id: int, core_item_id: int, core_name: str):
    """Trạm Radar Lượng Tử trên 5 hành tinh: Hồi phục miễn phí, Dịch chuyển nhanh & Săn Hộ Pháp Hoàng Kim."""
    fn = et.fn
    t_rad = et.if_param_eq(0, event_id)
    et.choose_into(
        "Trạm Radar Lượng Tử Chiến Trường:",
        [
            "Nạp Xung: Hồi 100% HP/SP & Đầy Thanh S",
            "Dịch Chuyển Nhanh Về Hải Cảng Babylon",
            "Dò Sóng: Săn Hộ Pháp Hoàng Kim (LV.12+)",
        ],
        dst_local=2,
        cancelable=True,
    )
    # Nhánh 0: Hồi 100% HP/SP & Thanh S = 100 (đưa lên dòng đầu để Tân Thủ dễ dùng!)
    r_chg = et.if_param_eq(2, 0)
    fn.push_str("charList")
    fn.push_int(1)
    fn.emit(6, -2)
    fn.store_local(4)
    fn.push_int(0)
    fn.store_local(5)
    lp_c = fn.new_label("rad_chg_lp")
    dn_c = fn.new_label("rad_chg_dn")
    fn.mark(lp_c)
    fn.push_local(5)
    fn.call_expr("Length_1", ("LOCAL", 4))
    fn.emit(19, 3)
    fn.emit_jmp(15, dn_c)
    fn.push_local(5)
    fn.push_int(1)
    fn.emit(6, 4)
    fn.store_local(6)
    fn.push_int(1); fn.push_int(3); fn.push_int(2)
    fn.push_int(1); fn.push_int(2); fn.push_int(2); fn.emit(6, 6)
    fn.emit(8, 6)
    fn.push_int(1); fn.push_int(5); fn.push_int(2)
    fn.push_int(1); fn.push_int(4); fn.push_int(2); fn.emit(6, 6)
    fn.emit(8, 6)
    fn.push_int(1); fn.push_int(13); fn.push_int(2)
    fn.push_int(100)
    fn.emit(8, 6)
    fn.push_int(1); fn.push_int(11); fn.emit(11, 5)
    fn.emit_jmp(16, lp_c)
    fn.mark(dn_c)
    et.flash()
    et.info("Đã hồi 100% HP, 100% SP & nạp đầy 100 Thanh S cho toàn đội!")
    fn.mark(r_chg)

    # Nhánh 1: Dịch chuyển nhanh về Hải Cảng Tự Do Babylon (/0122.se)
    r_tp = et.if_param_eq(2, 1)
    et.change_scene("/0122.se", 15, 16, 2)
    fn.mark(r_tp)

    # Nhánh 2: Săn Hộ Pháp Hoàng Kim Ẩn (Battle 226 - thử thách cấp cao thưởng cân bằng)
    r_hunt = et.if_param_eq(2, 2)
    et.flash()
    et.shake(10)
    et.say(SPK_VANPHONG, "Radar khóa được tín hiệu $C22Hộ Pháp Hoàng Kim$C20 từ khe nứt lượng tử! Cẩn thận, địch rất mạnh (có thể Rút lui nếu chưa đủ cấp)!")
    lh, wh = et.battle_if_win(226, 3, can_escape=True)
    et.give_money(3600)
    et.give_goods(8, 14, 2)
    et.give_goods(8, 9, 1, "Hạ Hộ Pháp Hoàng Kim: +3.600 Vàng & Tinh Thạch *1!")
    et.give_goods(8, core_item_id, 1, f"Nhận thêm: Huy Hiệu *2 & {core_name} *1!")
    et.end_battle_branch(3, lh, wh)
    fn.mark(r_hunt)
    fn.mark(t_rad)


def emit_awaken_mech_stats(fn: CsFunc, target_mech_type: int, hp_add: int, atk_add: int, def_add: int, agi_add: int):
    """Đột phá Thức Tỉnh Mark-II cân bằng vĩnh viễn vào role[5] cho Chiến Giáp có role[2][4] == target_mech_type."""
    for list_key in ("charList", "awayList"):
        fn.push_str(list_key)
        fn.push_int(1)
        fn.emit(6, -2)
        fn.store_local(4)
        fn.push_int(0)
        fn.store_local(5)
        lp = fn.new_label("awk_lp")
        dn = fn.new_label("awk_dn")
        nx = fn.new_label("awk_nx")
        fn.mark(lp)
        fn.push_local(5)
        fn.call_expr("Length_1", ("LOCAL", 4))
        fn.emit(19, 3)
        fn.emit_jmp(15, dn)
        fn.push_local(5)
        fn.push_int(1)
        fn.emit(6, 4)
        fn.store_local(6)
        fn.push_int(2); fn.push_int(4); fn.push_int(2); fn.emit(6, 6)
        fn.push_int(target_mech_type)
        fn.emit(19, 4)
        fn.emit_jmp(15, nx)
        for col_i, add_v in ((2, hp_add), (3, hp_add), (6, atk_add), (8, def_add), (9, agi_add)):
            fn.push_int(5); fn.push_int(col_i); fn.push_int(2)
            fn.push_int(5); fn.push_int(col_i); fn.push_int(2); fn.emit(6, 6)
            fn.push_int(add_v); fn.emit(19, 11)
            fn.emit(8, 6)
        fn.call("computeProperty_1", ("LOCAL", 6))
        fn.push_int(1); fn.push_int(3); fn.push_int(2)
        fn.push_int(1); fn.push_int(2); fn.push_int(2); fn.emit(6, 6)
        fn.emit(8, 6)
        fn.mark(nx)
        fn.push_int(1); fn.push_int(11); fn.emit(11, 5)
        fn.emit_jmp(16, lp)
        fn.mark(dn)


def build_babylon_maps_and_scripts(zero_zf):
    # 15/15 BẢN ĐỒ SỬ DỤNG 15 KIẾN TRÚC .SE KHÁC NHAU 100% (KHÔNG TRÙNG BẤT KỲ MAP NÀO!)
    tpl_names = (
        "0003.se", "0043.se", "0085.se", "0017.se", "0052.se",
        "0060.se", "0091.se", "0046.se", "0049.se", "0072.se",
        "0097.se", "0093.se", "0098.se", "0014.se", "0067.se",
    )
    tpl = {m: parse_se(zero_zf.read(m)) for m in tpl_names}
    new_ses = {}
    new_css = {}

    # ==========================================================================
    # 1. MAP 0120: BOONG TẬP HUẤN SOÁI HẠM TIÊN PHONG (TÂN THỦ LV.1 A-Z!)
    #    Template độc nhất #1: 0003.se (30x28, Biome: starship_sapphire, spawn=(13, 24))
    #    - Drone Tập Huấn (21) tại (13, 20) -> targetEvent_1(21) (Battle 199 Tân Thủ 1v1!)
    #    - Chỉ huy Jack (22) tại (16, 21) -> targetEvent_1(22) (Hướng dẫn cơ bản)
    #    - Cửa Khoang Bắc x=11..16, y=17..18 -> sceneEvent_1(1) đáp xuống /0121.se
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0003.se"]), "starship_sapphire")
    clear_se_triggers(se)
    _carve_floor_rect(se, 11, 17, 6, 8, 13, 22)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 21, "/0350.ae", 0, 13, 20, interactable=True)    # Drone Tập Huấn Tân Thủ
    add_se_anim_entity(se, 22, "/0180.ae", 0, 16, 21, interactable=True)    # Chỉ huy Jack
    set_se_rect_flag(se, 11, 17, 6, 2, 6 + 1)                                # Cửa Bắc xuất kích -> /0121.se
    verify_se_reachability("0120.se", se, (13, 24), [
        ("Drone Tập Huấn", (13, 21)),
        ("Chỉ huy Jack", (16, 22)),
        ("Cửa Khoang Bắc", (13, 18)),
    ])
    new_ses["0120.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0007.mid")
    ep.set_npc_labels([
        (21, 38, "Drone Tập Huấn", 24),
        (22, 38, "Chỉ huy Jack", 22),
    ])
    sp_dr = ep.if_flag(FLG_TUTORIAL_SPAR, True)
    ep.remove_sprite(21)
    f_pre.mark(sp_dr)

    ea = P3StoryEmitter(f_aut)
    ea.place("Boong Tập Huấn Soái Hạm - Năm 2317")
    s_init = ea.if_flag(FLG_GAL_0, False)
    ea.set_flag(FLG_GAL_0, True)
    ea.set_flag(FLG_P3_STD_MODE, True)
    ea.movie_crawl(
        "$A01$C22BIỆT ĐỘI SIÊU ROBOT 3$NBÍ ẨN TINH VÂN BABYLON$C20$N$N"
        "Năm 2317 - Một năm sau trận Cơ Thần Odin.$N$N"
        "Sóng cầu cứu 7.42 GHz của $C22Tiến sĩ Clara$C20$N"
        "- mẹ ruột Felix - bất ngờ phát ra từ$N"
        "vùng không gian cấm Tinh Vân Babylon!$N$N"
        "Tân đội trưởng $C22Vân Phong$C20 cùng Chiến Giáp$N"
        "$C22Bá Vương Hiệu$C20 dẫn đầu tàu tiên phong,$N"
        "bắt đầu hành trình giải cứu 5 hành tinh!"
    )
    ea.text_card("$A01MỞ MÀN: KHỞI ĐỘNG CHIẾN GIÁP", 22, 22, 36)

    # Khởi đầu chuẩn Tân Thủ LV.1: chỉ mở Tab Nhiệm Vụ (func 4), 1 Chiến Giáp Bá Vương Hiệu LV.1 & 1.200 Vàng!
    ea.set_func(4, True)
    ea.append_char(14)        # Bá Vương Hiệu LV.1 (HP 640, Công 95, Giáp 62, Vũ khí Đời 1)
    ea.give_money(1200)
    ea.give_goods(8, 1, 4)    # Hợp Kim *4
    ea.give_goods(8, 3, 2)    # Pha Lê Vàng *2
    ea.add_mission(1, "Đấu tập với Drone Tập Huấn trên boong tàu rồi đáp xuống Vành Đai Babylon.")
    ea.say(SPK_JACK, "Chào mừng tân đội trưởng $C22Vân Phong$C20! Ta là Chỉ huy Jack. Trước khi đổ bộ xuống Vành Đai Babylon, cậu hãy tiến lên chạm vào $C24Drone Tập Huấn$C20 ngay trước mặt (bấm Phím Giữa) để làm quen điều khiển $C22Bá Vương Hiệu$C20 nhé!")
    ea.say(SPK_VANPHONG, "Rõ thưa Chỉ huy! Góc trên màn hình đã hiện rõ mục tiêu nhiệm vụ và tên từng người trên bản đồ, rất dễ theo dõi. Để tôi khởi động Chiến Giáp ngay!")
    f_aut.mark(s_init)

    s_q_after = ea.if_flag(FLG_TUTORIAL_SPAR, True)
    ea.prompt_gps("Qua cửa Bắc (13,18) đáp xuống Vành Đai Babylon", 13, 18)
    q0_end = f_aut.new_label("q0_end")
    f_aut.emit_jmp(16, q0_end)
    f_aut.mark(s_q_after)
    ea.prompt_gps("Đấu tập với Drone Tập Huấn (13,20)", 13, 20)
    f_aut.mark(q0_end)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    ok_spar = es.if_flag(FLG_TUTORIAL_SPAR, True)
    es.change_scene("/0121.se", 14, 34, 0)
    end_sc1 = f_scn.new_label("end_0120_sc1")
    f_scn.emit_jmp(16, end_sc1)
    f_scn.mark(ok_spar)
    es.backward()
    es.say(SPK_JACK, "Khoan đã Vân Phong! Hãy bước tới bấm Phím Giữa vào $C24Drone Tập Huấn$C20 ở chính giữa khoang (13,20) để kiểm tra vũ khí trước khi xuất kích!")
    f_scn.mark(end_sc1)
    f_scn.mark(c1)

    et = P3StoryEmitter(f_trg)
    # targetEvent 21: Đấu tập Tân Thủ 1v1 với Drone Tập Huấn (Battle 199)
    t21 = et.if_param_eq(0, 21)
    not_sp = et.if_flag(FLG_TUTORIAL_SPAR, False)
    et.say(SPK_JACK, "Bài tập khởi động rất đơn giản: Di chuyển áp sát $C24Drone Tập Huấn$C20, chọn $C22Vũ khí$C20 và khai hỏa 2 đòn là hạ gọn!")
    l199, w199 = et.battle_if_win(199, 2, can_escape=False)
    et.set_flag(FLG_TUTORIAL_SPAR, True)
    et.remove_sprite(21)
    et.set_func(0, True)  # Mở khóa tính năng đầu tiên ở Phím mềm Trái: Cải tiến Khung Gầm!
    et.give_money(400)
    et.give_goods(8, 1, 2, "Hoàn thành Tập Huấn: +400 Vàng, Hợp Kim *2 & Mở Xưởng Cải Tiến!")
    et.say(SPK_JACK, "Đẹp mắt lắm! Ta vừa mở khóa tính năng $C22Cải Tiến Giáp$C20 ở $C22Phím mềm Trái$C20 (còn $C22Phím mềm Phải$C20 dùng để xem Trang bị & Lưu game). Giờ hãy tiến thẳng qua $C22Cửa Khoang Phía Bắc$C20 để đáp xuống Hành tinh 1!")
    et.prompt_gps("Qua cửa Bắc (13,18) đáp xuống Vành Đai Babylon", 13, 18)
    et.end_battle_branch(2, l199, w199)
    f_trg.mark(not_sp)
    f_trg.mark(t21)

    # targetEvent 22: Chỉ huy Jack hướng dẫn tân thủ ngắn gọn
    t22 = et.if_param_eq(0, 22)
    et.say(SPK_JACK, "Mẹo Tân Thủ: D-Pad để đi bộ, $C22Phím Giữa$C20 để nói chuyện / khai thác mỏ, $C22Phím mềm Trái$C20 mở Xưởng Nhanh, $C22Phím mềm Phải$C20 mở Menu Đội Hình & Lưu Trữ. Những món đồ hay nâng cấp nào $C23chưa đủ nguyên liệu sẽ hiện màu Đỏ$C20 để cậu nhận biết ngay!")
    f_trg.mark(t22)
    new_css["0120.cs"] = finalize_script(sb)

    # ==========================================================================
    # 2. MAP 0121: HÀNH TINH 1 - VÀNH ĐAI THIÊN THẠCH BABYLON GATE
    #    Template độc nhất #2: 0043.se (30x38, Biome: asteroid_belt, spawn=(14, 34))
    #    - Felix (NoBril) hội quân -> Đội hình tăng từ 1 lên 2 Chiến Giáp!
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0043.se"]), "asteroid_belt")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 31, "/0067.ae", 0, 15, 25, interactable=True)    # Rương Nhật Ký #1
    add_se_anim_entity(se, 41, "/0354.ae", 0, 14, 16, interactable=True)    # Mỏ Tinh Thạch Hư Không
    add_se_anim_entity(se, 42, "/0180.ae", 0, 12, 29, interactable=True)    # Trạm Radar Lượng Tử
    set_se_rect_flag(se, 14, 24, 3, 3, 6 + 2)
    set_se_rect_flag(se, 12, 12, 5, 2, 6 + 1)
    set_se_rect_flag(se, 9, 35, 9, 2, 6 + 3)
    verify_se_reachability("0121.se", se, (14, 34), [
        ("Trạm Radar Lượng Tử", (12, 29)),
        ("Rương Nhật Ký 1", (15, 25)),
        ("Mỏ Tinh Thạch", (14, 17)),
        ("Cổng Hải Cảng", (14, 13)),
    ])
    new_ses["0121.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0003.mid")
    ep.set_npc_labels([
        (42, 38, "Trạm Radar [Hồi Phục]", 21),
        (31, 32, "Rương Nhật Ký #1", 22),
        (41, 40, "Mỏ Tinh Thạch", 24),
    ])
    s1 = ep.if_flag(FLG_DIARY_1, True)
    ep.remove_sprite(31)
    f_pre.mark(s1)

    ea = P3StoryEmitter(f_aut)
    ea.place("Hành Tinh 1: Vành Đai Babylon Gate")
    s0 = ea.if_flag(FLG_GATE_INTRO, False)
    ea.shake(12)
    ea.append_char(10)  # Felix (NoBril LV.1) đáp xuống hội quân -> Đội 2 Chiến Giáp!
    ea.say(SPK_FELIX, "Anh Vân Phong! Chiến Giáp $C22NoBril$C20 của em đã đáp xuống hội quân rồi! Phía trước có toán lính trinh sát của Giáo sư Zoff đang khóa đường vào Hải Cảng!")
    ea.say(SPK_VANPHONG, "Tốt lắm Felix! Hai anh em mình phối hợp đột phá nào. Khi thanh năng lượng $C22S >= 35$C20 (hoặc đủ $C2240 SP$C20), em có thể bật lệnh $C22Quá Tải$C20 để tăng 60% Công, phá Giáp địch rồi đánh tiếp ngay trong cùng lượt!")
    lose0, win0 = ea.battle_if_win(200, 1, can_escape=False)
    ea.set_flag(FLG_GATE_INTRO, True)
    ea.set_func(1, True)  # Mở thêm Tiến Hóa Vũ Khí & Hợp Dung Pha Lê sau trận thực chiến đầu tiên!
    ea.set_func(2, True)
    ea.show_hologram(1)
    ea.say(SPK_ELLEN, "Em là Tiến sĩ Ellen gọi từ Hải Cảng đây! Dọc đường đi có $C21Trạm Radar$C20 hồi phục miễn phí, $C22Rương Nhật Ký$C20 và $C24Mỏ Tinh Thạch$C20 để khai thác nguyên liệu nâng cấp vũ khí. Xong xuôi hai anh cứ tiến thẳng lên $C22Cổng Bắc (14,12)$C20 để vào Hải Cảng nhé!")
    ea.hide_hologram()
    ea.end_battle_branch(1, lose0, win0)
    f_aut.mark(s0)
    ea.prompt_gps("Tiến lên cổng Bắc (14,12) vào Hải Cảng Babylon", 14, 12)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    es.change_scene("/0122.se", 14, 30, 0)
    f_scn.mark(c1)

    c2 = es.if_param_eq(0, 2)
    sd1 = es.if_flag(FLG_DIARY_1, False)
    es.say(SPK_FELIX, "Phát hiện hộp ghi âm mang huy hiệu Chim Ưng Đỏ của chú Rey năm 2305! Có hai máy tuần tra đang canh giữ nó!")
    lose1, win1 = es.battle_if_win(201, 2, can_escape=True)
    es.set_flag(FLG_DIARY_1, True)
    es.remove_sprite(31)
    es.give_goods(9, 26, 1, "Thu hồi: Nhật Ký Babylon #1 của chú Rey!")
    es.give_goods(8, 9, 1, "Nhận thêm: Tinh Thạch Hư Không *1 & 500 Vàng!")
    es.give_money(500)
    es.end_battle_branch(2, lose1, win1)
    f_scn.mark(sd1)
    f_scn.mark(c2)

    c3 = es.if_param_eq(0, 3)
    es.backward()
    es.info("Hãy tiến lên Hải Cảng Tự Do ở phía Bắc (14,12) gặp Đô trưởng Marcus để mở Bản Đồ Sao!")
    f_scn.mark(c3)

    et = P3StoryEmitter(f_trg)
    t31 = et.if_param_eq(0, 31)
    sd1b = et.if_flag(FLG_DIARY_1, False)
    lose1b, win1b = et.battle_if_win(201, 2, can_escape=True)
    et.set_flag(FLG_DIARY_1, True)
    et.remove_sprite(31)
    et.give_goods(9, 26, 1, "Thu hồi: Nhật Ký Babylon #1 của chú Rey!")
    et.give_goods(8, 9, 1, "Nhận thêm: Tinh Thạch Hư Không *1 & 500 Vàng!")
    et.give_money(500)
    et.end_battle_branch(2, lose1b, win1b)
    f_trg.mark(sd1b)
    f_trg.mark(t31)

    t41 = et.if_param_eq(0, 41)
    et.choose_into(
        "Mỏ Tinh Thạch Hư Không (Khai thác nguyên liệu & luyện cấp):",
        ["Đào Tinh Thạch & Quét đội tuần tra", "Rời khỏi mỏ"],
        dst_local=2,
        cancelable=True,
    )
    m_go = et.if_param_eq(2, 0)
    lose_m, win_m = et.battle_if_win(202, 3, can_escape=True)
    et.give_goods(8, 9, 1, "Đào được: Tinh Thạch Hư Không *1 & Hợp Kim *3!")
    et.give_goods(8, 1, 3)
    et.give_goods(8, 3, 1, "Nhận thêm: Pha Lê Vàng *1 & 650 Vàng!")
    et.give_money(650)
    et.end_battle_branch(3, lose_m, win_m)
    f_trg.mark(m_go)
    f_trg.mark(t41)
    emit_quantum_radar_handler(et, 42, 9, "Tinh Thạch Hư Không")
    new_css["0121.cs"] = finalize_script(sb)

    # ==========================================================================
    # 3. MAP 0122: HẢI CẢNG TỰ DO BABYLON GATE (TỔNG HÀNH DINH TRUNG TÂM)
    #    Template độc nhất #3: 0085.se (30x34, Biome: starport_citadel, spawn=(14, 30))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0085.se"]), "starport_citadel")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 101, "/0218.ae", 0, 15, 14, interactable=True)   # Đô trưởng Marcus
    add_se_anim_entity(se, 102, "/0180.ae", 0, 10, 16, interactable=True)   # Tiến sĩ J
    add_se_anim_entity(se, 103, "/0211.ae", 0, 20, 16, interactable=True)   # Tiến sĩ Ellen
    add_se_anim_entity(se, 104, "/0267.ae", 0, 11, 24, interactable=True)   # Quân Nhu
    set_se_rect_flag(se, 11, 32, 6, 1, 6 + 1)
    verify_se_reachability("0122.se", se, (14, 30), [
        ("Đô trưởng Marcus", (15, 15)),
        ("Xưởng Tiến sĩ J", (10, 17)),
        ("Tiến sĩ Ellen", (20, 17)),
        ("Quân Nhu Tinh Vân", (11, 25)),
        ("Cổng ra Vành Đai", (13, 32)),
    ])
    new_ses["0122.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(11)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0014.mid")
    ep.set_npc_labels([
        (101, 38, "Marcus [Bản Đồ Sao]", 22),
        (102, 38, "Tiến sĩ J [Xưởng Giáp]", 21),
        (103, 38, "Ellen [Săn Thưởng]", 24),
        (104, 38, "Quân Nhu [Cửa Hàng]", 22),
    ])

    ea = P3StoryEmitter(f_aut)
    ea.place("Hải Cảng Tự Do Babylon Gate")
    sh = ea.if_flag(FLG_HUB_INTRO, False)
    ea.set_flag(FLG_HUB_INTRO, True)
    ea.set_flag(FLG_GAL_1, True)  # Mở Hành tinh 2: Sa Mạc Ur-Nammu!
    for f_idx in range(6):
        ea.set_func(f_idx, True)
    ea.complete_mission(1)
    ea.add_mission(2, "Gặp Marcus bay tới Sa Mạc Ur-Nammu diệt Trạm Khoan Zoff & thu Bản Vẽ Bá Vương.")
    ea.say(SPK_MARCUS, "Chào mừng tới Hải Cảng Tự Do Babylon! Tôi là Đô trưởng Marcus. Hiện $C22Giáo sư Zoff$C20 và $C22Giáo Đoàn Marduk$C20 đang chiếm đóng 4 hành tinh phía sâu trong Tinh Vân.")
    ea.say(SPK_DR_J, "Bên trái đài chỉ huy là $C21Xưởng Chiến Giáp$C20 của ta; bên phải là $C24Bảng Săn Thưởng & Tháp Thử Thách$C20 của Ellen; phía dưới là $C22Quân Nhu$C20. Khi sẵn sàng, hãy gặp $C22Marcus (15,14)$C20 ở chính giữa để bay tới Hành tinh 2: $C22Sa Mạc Ur-Nammu$C20!")
    f_aut.mark(sh)

    # Cập nhật Thanh Nhiệm Vụ Hiện Tại theo đúng tiến độ chương truyện!
    q_done = f_aut.new_label("hub_q_done")
    q_z = ea.if_flag(FLG_BOSS_ZOFF, True)
    ea.prompt_gps("Gặp Marcus (15,14) đột kích Thánh Mẫu Hạm Marduk!", 15, 14)
    f_aut.emit_jmp(16, q_done)
    f_aut.mark(q_z)

    q_k = ea.if_flag(FLG_BOSS_KAEL, True)
    ea.prompt_gps("Gặp Marcus (15,14) bay tới Tâm Bão Tháp Babel", 15, 14)
    f_aut.emit_jmp(16, q_done)
    f_aut.mark(q_k)

    q_a = ea.if_flag(FLG_BOSS_ASTRAEA, True)
    ea.prompt_gps("Gặp Marcus (15,14) tới Tuyết Tinh Borsippa cứu Clara", 15, 14)
    f_aut.emit_jmp(16, q_done)
    f_aut.mark(q_a)

    q_u = ea.if_flag(FLG_BOSS_URNAM, True)
    ea.prompt_gps("Gặp Marcus (15,14) bay tới Rừng Tinh Thể Emmara", 15, 14)
    f_aut.emit_jmp(16, q_done)
    f_aut.mark(q_u)

    ea.prompt_gps("Gặp Marcus (15,14) bay tới Sa Mạc Ur-Nammu", 15, 14)
    f_aut.mark(q_done)

    es = P3StoryEmitter(f_scn)
    c_out = es.if_param_eq(0, 1)
    es.change_scene("/0121.se", 14, 14, 2)
    f_scn.mark(c_out)

    et_disp = P3StoryEmitter(f_trg)
    for npc_id, fn_nm in (
        (101, "hubMarcus_0"),
        (102, "hubWorkshop_0"),
        (103, "hubEllen_0"),
        (104, "hubShop_0"),
    ):
        sk_n = et_disp.if_param_eq(0, npc_id)
        f_trg.call(fn_nm)
        f_trg.mark(sk_n)

    # --- NPC 101: ĐÔ TRƯỞNG MARCUS - BẢN ĐỒ SAO 5 HÀNH TINH BABYLON (galaxy.cs) ---
    gal_destinations = [
        ("/0121.se", 14, 15),
        ("/0123.se", 3, 28),
        ("/0125.se", 21, 33),
        ("/0127.se", 36, 36),
        ("/0129.se", 17, 36),
    ]
    f_trg = sb.add_func("hubMarcus_0", 0, 11)
    et = P3StoryEmitter(f_trg)
    s_marduk_open = et.if_flag(FLG_BOSS_ZOFF, True)
    et.choose_into(
        "Đài Điều Hướng Thiên Hà - Thánh Mẫu Hạm Marduk đã lộ diện!",
        [
            "Đột kích Thánh Mẫu Hạm Marduk!",
            "Mở Bản Đồ Sao 5 Hành Tinh Babylon",
            "Ở lại Hải Cảng",
        ],
        dst_local=2,
        cancelable=True,
    )
    go_mk = et.if_param_eq(2, 0)
    et.change_scene("/0131.se", 21, 36, 0)
    f_trg.mark(go_mk)
    go_gal_after = et.if_param_eq(2, 1)
    f_trg.call("cmdSelectGalaxy_2", [FLG_GAL_0, FLG_GAL_1, FLG_GAL_2, FLG_GAL_3, FLG_GAL_4], 0)
    f_trg.call_expr("cmdGetGalaxy_0")
    f_trg.store_local(3)
    for g_idx, (g_map, gx, gy) in enumerate(gal_destinations):
        sg = et.if_param_eq(3, g_idx)
        et.change_scene(g_map, gx, gy, 0)
        f_trg.mark(sg)
    f_trg.mark(go_gal_after)
    end_101 = f_trg.new_label("end_101")
    f_trg.emit_jmp(16, end_101)
    f_trg.mark(s_marduk_open)

    f_trg.call("cmdSelectGalaxy_2", [FLG_GAL_0, FLG_GAL_1, FLG_GAL_2, FLG_GAL_3, FLG_GAL_4], 0)
    f_trg.call_expr("cmdGetGalaxy_0")
    f_trg.store_local(3)
    for g_idx, (g_map, gx, gy) in enumerate(gal_destinations):
        sg = et.if_param_eq(3, g_idx)
        et.change_scene(g_map, gx, gy, 0)
        f_trg.mark(sg)
    f_trg.mark(end_101)

    # --- NPC 102: TIẾN SĨ J - TỔ HỢP CƠ KHÍ (MỌI MỤC THIẾU ĐỒ TỰ ĐỘNG HIỆN ĐỎ!) ---
    f_trg = sb.add_func("hubWorkshop_0", 0, 11)
    et = P3StoryEmitter(f_trg)
    et.choose_into(
        "Tổ Hợp Cơ Khí Chiến Giáp (Tiến sĩ J):",
        [
            "Cải Tiến / Tiến Hóa / Hợp Dung / Rèn Cổ Vật",
            "Xưởng Thức Tỉnh Mark-II & Đúc Thiên Vũ",
            "Lò Đột Phá Lõi (+HP / Công / Giáp)",
            "Khoang Đổi Đội Hình (7 Chiến Giáp)",
            "Khoang Thay Skin Gundam VIP (+12%)",
        ],
        dst_local=2,
        cancelable=True,
    )

    # [102 - Mục 0]: CẢI TIẾN 6 NHÁNH, TIẾN HÓA VŨ KHÍ, HỢP DUNG PHA LÊ & RÈN CỔ VẬT
    w_up = et.if_param_eq(2, 0)
    et.choose_into(
        "Chọn hệ thống nâng cấp & chế tác Chiến Giáp:",
        [
            "Cải Tiến Khung Gầm 6 Nhánh",
            "Tiến Hóa Vũ Khí Lên Đời 5",
            "Lò Hợp Dung Pha Lê (3 -> 1)",
            "Đài Rèn Bộ Kiện Cổ Vật Babylon",
        ],
        dst_local=3,
        cancelable=True,
    )
    u0 = et.if_param_eq(3, 0)
    f_trg.call("increaseMech_0")
    f_trg.mark(u0)
    u1 = et.if_param_eq(3, 1)
    f_trg.call("riseWeapon_0")
    f_trg.mark(u1)
    u2 = et.if_param_eq(3, 2)
    f_trg.call("fusion_0")
    f_trg.mark(u2)
    u3 = et.if_param_eq(3, 3)
    f_trg.push_str("convertData")
    f_trg.push_int(1)
    f_trg.emit(6, -2)
    f_trg.store_local(4)
    f_trg.call("cmdConvert_1", ("LOCAL", 4))
    f_trg.mark(u3)
    f_trg.mark(w_up)

    # [102 - Mục 1]: XƯỞNG BẢN VẼ MARK-II & ĐÚC THIÊN VŨ SERAPH (TỰ ĐỘNG BÁO ĐỎ KHI THIẾU BẢN VẼ / LÕI!)
    w_craft = et.if_param_eq(2, 1)
    et.choose_checked_into(
        "Xưởng Bản Vẽ Chiến Giáp ($C23Màu Đỏ = Chưa đủ Bản Vẽ / Lõi$C20):",
        [
            (
                "Thức Tỉnh Bá Vương Mark-II (+380 HP, Pháo IV)",
                [("goods", 9, 29, 1), ("goods", 8, 10, 2), ("goods", 8, 9, 2)],
                FLG_CRAFT_BAVUONG,
            ),
            (
                "Thức Tỉnh Phi Tường Mark-II (+340 HP, Cung IV)",
                [("goods", 9, 30, 1), ("goods", 8, 11, 2), ("goods", 8, 9, 2)],
                FLG_CRAFT_PHITUONG,
            ),
            (
                "Đúc Thần Giáp Thứ 7: Thiên Vũ Seraph",
                [("goods", 9, 31, 1), ("goods", 8, 12, 2), ("goods", 8, 9, 3)],
                FLG_CRAFT_THIENVU,
            ),
        ],
        dst_local=3,
        cancelable=True,
    )
    # Craft 0: Bá Vương Mark-II cân bằng RPG (+380 HP, +58 Công, +48 Giáp, +12 Cơ động + Pháo Đời 4)
    cf0 = et.if_param_eq(3, 0)
    alr0 = et.if_flag(FLG_CRAFT_BAVUONG, True)
    et.say(SPK_DR_J, "Trọng Giáp $C22Bá Vương Hiệu$C20 đã hoàn tất Thức Tỉnh Lõi Mark-II rồi!")
    end_cf0 = f_trg.new_label("end_cf0")
    f_trg.emit_jmp(16, end_cf0)
    f_trg.mark(alr0)
    ok_bp0 = et.if_has_qty(9, 29, 1)
    ok_c0 = et.if_has_qty(8, 10, 2)
    ok_v0 = et.if_has_qty(8, 9, 2)
    et.give_goods(9, 29, -1)
    et.give_goods(8, 10, -2)
    et.give_goods(8, 9, -2)
    et.set_flag(FLG_CRAFT_BAVUONG, True)
    et.flash()
    et.shake(12)
    emit_awaken_mech_stats(f_trg, 4, 380, 58, 48, 12)
    et.give_goods(4, 117, 1, "Nhận Vũ Khí Đời 4: Pháo Hủy Diệt Bá Vương IV!")
    et.say(SPK_VANPHONG, "THỨC TỈNH MARK-II HOÀN TẤT! $C22Bá Vương Hiệu$C20 tăng vĩnh viễn +380 HP, +58 Công, +48 Giáp và nhận Pháo Bá Vương Đời 4!")
    f_trg.emit_jmp(16, end_cf0)
    f_trg.mark(ok_v0)
    f_trg.mark(ok_c0)
    f_trg.mark(ok_bp0)
    et.say(SPK_DR_J, "$C23Chưa đủ nguyên liệu!$C20 Cần: $C23Bản Vẽ Bá Vương Hiệu *1$C20 (hạ Boss Ur-Nammu hoặc đổi Huy Hiệu) + $C23Lõi Nham Thạch *2$C20 + $C23Tinh Thạch Hư Không *2$C20.")
    f_trg.mark(end_cf0)
    f_trg.mark(cf0)

    # Craft 1: Phi Tường Mark-II cân bằng RPG (+340 HP, +55 Công, +38 Giáp, +20 Cơ động + Cung Đời 4)
    cf1 = et.if_param_eq(3, 1)
    alr1 = et.if_flag(FLG_CRAFT_PHITUONG, True)
    et.say(SPK_DR_J, "Chiến Cơ $C22Phi Tường Hiệu$C20 đã hoàn tất Thức Tỉnh Cánh Lượng Tử Mark-II rồi!")
    end_cf1 = f_trg.new_label("end_cf1")
    f_trg.emit_jmp(16, end_cf1)
    f_trg.mark(alr1)
    ok_bp1 = et.if_has_qty(9, 30, 1)
    ok_c1 = et.if_has_qty(8, 11, 2)
    ok_v1 = et.if_has_qty(8, 9, 2)
    et.give_goods(9, 30, -1)
    et.give_goods(8, 11, -2)
    et.give_goods(8, 9, -2)
    et.set_flag(FLG_CRAFT_PHITUONG, True)
    et.flash()
    et.shake(12)
    emit_awaken_mech_stats(f_trg, 5, 340, 55, 38, 20)
    et.give_goods(4, 122, 1, "Nhận Vũ Khí Đời 4: Cung Ánh Sáng Phi Tường IV!")
    et.say(SPK_CLARA, "THỨC TỈNH MARK-II HOÀN TẤT! $C22Phi Tường Hiệu$C20 tăng vĩnh viễn +340 HP, +55 Công, +20 Lực máy và nhận Cung Phi Tường Đời 4!")
    f_trg.emit_jmp(16, end_cf1)
    f_trg.mark(ok_v1)
    f_trg.mark(ok_c1)
    f_trg.mark(ok_bp1)
    et.say(SPK_DR_J, "$C23Chưa đủ nguyên liệu!$C20 Cần: $C23Bản Vẽ Phi Tường Hiệu *1$C20 (giải cứu Tiến sĩ Clara tại Borsippa) + $C23Lõi Tinh Thể Emmara *2$C20 + $C23Tinh Thạch Hư Không *2$C20.")
    f_trg.mark(end_cf1)
    f_trg.mark(cf1)

    # Craft 2: Thiên Vũ Seraph (ID 16 cân bằng chuẩn RPG)
    cf2 = et.if_param_eq(3, 2)
    alr2 = et.if_flag(FLG_CRAFT_THIENVU, True)
    et.say(SPK_DR_J, "Thần Giáp $C22Thiên Vũ Seraph$C20 đã gia nhập biên chế đội ta rồi!")
    end_cf2 = f_trg.new_label("end_cf2")
    f_trg.emit_jmp(16, end_cf2)
    f_trg.mark(alr2)
    ok_bp2 = et.if_has_qty(9, 31, 1)
    ok_c2 = et.if_has_qty(8, 12, 2)
    ok_v2 = et.if_has_qty(8, 9, 3)
    et.give_goods(9, 31, -1)
    et.give_goods(8, 12, -2)
    et.give_goods(8, 9, -3)
    et.set_flag(FLG_CRAFT_THIENVU, True)
    et.flash()
    et.shake(14)
    emit_Add_Mech_Or_Reserve(et, 16, "Thiên Vũ", 4)
    et.say(SPK_ASTRAEA, "ĐÚC THÀNH CÔNG CHIẾN GIÁP THỨ 7: $C22THIÊN VŨ SERAPH$C20! Ánh sáng Hộ Pháp Emmara xin sát cánh cùng Biệt Đội!")
    f_trg.emit_jmp(16, end_cf2)
    f_trg.mark(ok_v2)
    f_trg.mark(ok_c2)
    f_trg.mark(ok_bp2)
    et.say(SPK_DR_J, "$C23Chưa đủ nguyên liệu!$C20 Cần: $C23Bản Vẽ Thiên Vũ Seraph *1$C20 (vượt Tầng 3 Tháp Thử Thách) + $C23Lõi Thẩm Phán *2$C20 + $C23Tinh Thạch Hư Không *3$C20.")
    f_trg.mark(end_cf2)
    f_trg.mark(cf2)
    f_trg.mark(w_craft)

    # [102 - Mục 2]: LÒ ĐỘT PHÁ GIỚI HẠN LÕI CÂN BẰNG (TỰ ĐỘNG ĐỎ KHI THIẾU TINH THẠCH / VÀNG!)
    w_lb = et.if_param_eq(2, 2)
    et.choose_checked_into(
        "Lò Đột Phá Lõi Lượng Tử (Tốn 2 Tinh Thạch + 2.500 Vàng):",
        [
            (
                "Đột Phá Toàn Đội (+180 HP, +28 Công, +22 Giáp)",
                [("goods", 8, 9, 2), ("money", 2500)],
                None,
            ),
            ("Để sau", [], None),
        ],
        dst_local=3,
        cancelable=True,
    )
    do_lb = et.if_param_eq(3, 0)
    ok_lb_item = et.if_has_qty(8, 9, 2)
    ok_lb_gold = et.if_money_at_least(2500)
    et.give_goods(8, 9, -2)
    et.give_money(-2500)
    for list_key in ("charList", "awayList"):
        f_trg.push_str(list_key)
        f_trg.push_int(1)
        f_trg.emit(6, -2)
        f_trg.store_local(4)
        f_trg.push_int(0)
        f_trg.store_local(5)
        lb_loop = f_trg.new_label("lb_loop")
        lb_done = f_trg.new_label("lb_done")
        f_trg.mark(lb_loop)
        f_trg.push_local(5)
        f_trg.call_expr("Length_1", ("LOCAL", 4))
        f_trg.emit(19, 3)
        f_trg.emit_jmp(15, lb_done)
        f_trg.push_local(5)
        f_trg.push_int(1)
        f_trg.emit(6, 4)
        f_trg.store_local(6)
        for col_idx, bonus_val in ((2, 180), (3, 180), (6, 28), (8, 22), (9, 10)):
            f_trg.push_int(5); f_trg.push_int(col_idx); f_trg.push_int(2)
            f_trg.push_int(5); f_trg.push_int(col_idx); f_trg.push_int(2); f_trg.emit(6, 6)
            f_trg.push_int(bonus_val); f_trg.emit(19, 11)
            f_trg.emit(8, 6)
        f_trg.call("computeProperty_1", ("LOCAL", 6))
        f_trg.push_int(1); f_trg.push_int(11); f_trg.emit(11, 5)
        f_trg.emit_jmp(16, lb_loop)
        f_trg.mark(lb_done)
    et.flash()
    et.info("ĐỘT PHÁ THÀNH CÔNG! Toàn đội +180 HP, +28 Công, +22 Giáp, +10 Lực máy!")
    end_lb = f_trg.new_label("end_lb")
    f_trg.emit_jmp(16, end_lb)
    f_trg.mark(ok_lb_gold)
    f_trg.mark(ok_lb_item)
    et.say(SPK_DR_J, "$C23Chưa đủ tài nguyên!$C20 Cần $C23Tinh Thạch Hư Không *2$C20 (khai thác tại Mỏ Tinh Thạch hoặc Săn Thưởng) và $C232.500 Vàng$C20.")
    f_trg.mark(end_lb)
    f_trg.mark(do_lb)
    f_trg.mark(w_lb)

    # [102 - Mục 3]: KHOANG ĐIỀU PHỐI ĐỘI HÌNH 7 CHIẾN GIÁP
    w_hangar = et.if_param_eq(2, 3)
    et.choose_into(
        "Khoang Điều Phối Chiến Giáp (Tối đa 4 máy Xuất Chiến):",
        [
            "Đưa Chiến Giáp Dự Bị -> Ra Xuất Chiến",
            "Cất Chiến Giáp -> Vào Khoang Dự Bị",
        ],
        dst_local=3,
        cancelable=True,
    )
    hg_in = et.if_param_eq(3, 0)
    f_trg.push_str("charList"); f_trg.push_int(1); f_trg.emit(6, -2); f_trg.store_local(4)
    not_full_lbl = f_trg.new_label("party_has_slot")
    f_trg.call_expr("Length_1", ("LOCAL", 4))
    f_trg.push_int(4)
    f_trg.emit(19, 3)
    f_trg.emit_jmp(15, not_full_lbl)
    et.choose_into(
        "Chọn Chiến Giáp từ Khoang Dự Bị đưa ra Xuất Chiến:",
        ["Bá Vương", "Phi Tường", "Thiên Vũ", "NoBril", "Venus", "Nodragon", "Hồng Ưng"],
        dst_local=5,
        cancelable=True,
    )
    for m_idx, m_nm in enumerate(["Bá Vương", "Phi Tường", "Thiên Vũ", "NoBril", "Venus", "Nodragon", "Hồng Ưng"]):
        sm = et.if_param_eq(5, m_idx)
        f_trg.call_expr("Length_1", ("LOCAL", 4)); f_trg.store_local(6)
        et.join_char(m_nm)
        f_trg.push_str("charList"); f_trg.push_int(1); f_trg.emit(6, -2); f_trg.store_local(4)
        no_join = f_trg.new_label("no_join")
        done_join = f_trg.new_label("done_join")
        f_trg.call_expr("Length_1", ("LOCAL", 4))
        f_trg.push_local(6); f_trg.emit(19, 7)
        f_trg.emit_jmp(15, no_join)
        et.info(f"Đã điều động {m_nm} ra Đội Xuất Chiến!")
        f_trg.emit_jmp(16, done_join)
        f_trg.mark(no_join)
        et.info(f"{m_nm} hiện không có trong Khoang Dự Bị!")
        f_trg.mark(done_join)
        f_trg.mark(sm)
    end_hgin = f_trg.new_label("end_hgin")
    f_trg.emit_jmp(16, end_hgin)
    f_trg.mark(not_full_lbl)
    et.say(SPK_DR_J, "Đội Xuất Chiến đang đủ 4 Chiến Giáp! Hãy cất bớt 1 máy vào Khoang Dự Bị trước nhé.")
    f_trg.mark(end_hgin)
    f_trg.mark(hg_in)

    hg_out = et.if_param_eq(3, 1)
    f_trg.push_str("charList"); f_trg.push_int(1); f_trg.emit(6, -2); f_trg.store_local(4)
    more_than_1 = f_trg.new_label("party_only_1")
    f_trg.call_expr("Length_1", ("LOCAL", 4))
    f_trg.push_int(2); f_trg.emit(19, 3); f_trg.emit(18, 10)
    f_trg.emit_jmp(15, more_than_1)
    et.choose_into(
        "Chọn Chiến Giáp tạm cất vào Khoang Dự Bị (giữ nguyên cấp & đồ):",
        ["Hồng Ưng", "Nodragon", "Venus", "NoBril", "Bá Vương", "Phi Tường", "Thiên Vũ"],
        dst_local=5,
        cancelable=True,
    )
    for m_idx, m_nm in enumerate(["Hồng Ưng", "Nodragon", "Venus", "NoBril", "Bá Vương", "Phi Tường", "Thiên Vũ"]):
        sm = et.if_param_eq(5, m_idx)
        f_trg.call_expr("Length_1", ("LOCAL", 4)); f_trg.store_local(6)
        et.leave_char(m_nm)
        f_trg.push_str("charList"); f_trg.push_int(1); f_trg.emit(6, -2); f_trg.store_local(4)
        no_leave = f_trg.new_label("no_leave")
        done_leave = f_trg.new_label("done_leave")
        f_trg.call_expr("Length_1", ("LOCAL", 4))
        f_trg.push_local(6); f_trg.emit(19, 7)
        f_trg.emit_jmp(15, no_leave)
        et.info(f"Đã cất {m_nm} vào Khoang Dự Bị!")
        f_trg.emit_jmp(16, done_leave)
        f_trg.mark(no_leave)
        et.info(f"{m_nm} hiện không có trong Đội Xuất Chiến!")
        f_trg.mark(done_leave)
        f_trg.mark(sm)
    end_hgout = f_trg.new_label("end_hgout")
    f_trg.emit_jmp(16, end_hgout)
    f_trg.mark(more_than_1)
    et.say(SPK_DR_J, "Phải giữ ít nhất 1 Chiến Giáp trong Đội Xuất Chiến!")
    f_trg.mark(end_hgout)
    f_trg.mark(hg_out)
    f_trg.mark(w_hangar)

    # [102 - Mục 4]: KHOANG THAY SKIN GUNDAM 2026
    w_skin = et.if_param_eq(2, 4)
    f_trg.call("libIncrement_0")
    f_trg.mark(w_skin)

    # --- NPC 103: TIẾN SĨ ELLEN - SĂN THƯỞNG, ĐỔI HUY HIỆU (BÁO ĐỎ KHI THIẾU!), THÁP 5 TẦNG & NHẬT KÝ ---
    f_trg = sb.add_func("hubEllen_0", 0, 11)
    et = P3StoryEmitter(f_trg)
    et.choose_checked_into(
        "Trung Tâm Tình Báo & Săn Thưởng (Tiến sĩ Ellen):",
        [
            ("Bảng Hợp Đồng Săn Thưởng (Hạng B / A / S)", [], None),
            ("Quầy Đổi Huy Hiệu Thợ Săn", [], None),
            ("Vào Tháp Thử Thách Tinh Vân (5 Tầng)", [], None),
            (
                "Giải mã 3 Nhật Ký Babylon của chú Rey",
                [("flag", FLG_DIARY_1), ("flag", FLG_DIARY_2), ("flag", FLG_DIARY_3)],
                FLG_ELLEN_DIARY_ALL,
            ),
        ],
        dst_local=2,
        cancelable=True,
    )

    e_bounty = et.if_param_eq(2, 0)
    et.choose_into(
        "Chọn Hợp Đồng Săn Thưởng (Cày Vàng, Huy Hiệu & Lõi Hiếm):",
        [
            "Hạng B [LV.3+]: Cướp Mỏ (+1.400V, +1 HH)",
            "Hạng A [LV.8+]: Đội Tinh Thể (+2.800V, +2 HH)",
            "Hạng S [LV.13+]: Quái Thú Băng (+5.200V, +3 HH)",
        ],
        dst_local=3,
        cancelable=True,
    )
    for b_idx, (b_id, b_gold, b_badge, ex_id, ex_msg) in enumerate([
        (218, 1400, 1, 9, "Hoàn thành Săn Thưởng B: +1.400 Vàng, +1 Huy Hiệu, +1 Tinh Thạch!"),
        (219, 2800, 2, 11, "Hoàn thành Săn Thưởng A: +2.800 Vàng, +2 Huy Hiệu, +1 Lõi Tinh Thể!"),
        (220, 5200, 3, 13, "Hoàn thành Săn Thưởng S: +5.200 Vàng, +3 Huy Hiệu, +1 Mạch Thần Kinh!"),
    ]):
        sb_i = et.if_param_eq(3, b_idx)
        lb_l, lb_w = et.battle_if_win(b_id, 4, can_escape=True)
        et.give_money(b_gold)
        et.give_goods(8, 14, b_badge)
        et.give_goods(8, ex_id, 1, ex_msg)
        et.end_battle_branch(4, lb_l, lb_w)
        f_trg.mark(sb_i)
    f_trg.mark(e_bounty)

    e_exch = et.if_param_eq(2, 1)
    et.choose_checked_into(
        "Quầy Đổi Huy Hiệu Thợ Săn ($C23Màu Đỏ = Chưa đủ Huy Hiệu$C20):",
        [
            ("2 HH -> Tinh Thạch Hư Không *2", [("goods", 8, 14, 2)], None),
            ("3 HH -> Lõi Nham Thạch *2", [("goods", 8, 14, 3)], None),
            ("3 HH -> Lõi Tinh Thể Emmara *2", [("goods", 8, 14, 3)], None),
            ("4 HH -> Lõi Thẩm Phán *2", [("goods", 8, 14, 4)], None),
            ("5 HH -> Bản Vẽ Bá Vương Hiệu", [("goods", 8, 14, 5)], FLG_CRAFT_BAVUONG),
            ("4 HH -> Trọn Bộ 7 Lõi Skin Gundam!", [("goods", 8, 14, 4)], None),
        ],
        dst_local=3,
        cancelable=True,
    )
    for ex_i, (cost_b, dst_tb, dst_id, dst_qty, dst_nm) in enumerate([
        (2, 8, 9, 2, "Tinh Thạch Hư Không *2"),
        (3, 8, 10, 2, "Lõi Nham Thạch *2"),
        (3, 8, 11, 2, "Lõi Tinh Thể Emmara *2"),
        (4, 8, 12, 2, "Lõi Thẩm Phán *2"),
        (5, 9, 29, 1, "Bản Vẽ Bá Vương Hiệu"),
    ]):
        sx = et.if_param_eq(3, ex_i)
        end_sx = f_trg.new_label("end_sx")
        if ex_i == 4:
            alr_bv = et.if_flag(FLG_CRAFT_BAVUONG, True)
            et.say(SPK_ELLEN, "Đội ta đã Thức Tỉnh xong $C22Bá Vương Hiệu$C20 rồi!")
            f_trg.emit_jmp(16, end_sx)
            f_trg.mark(alr_bv)
            has_bp = et.if_has_qty(9, 29, 1)
            et.say(SPK_ELLEN, "Trong hành trang đã có sẵn $C22Bản Vẽ Bá Vương Hiệu$C20 rồi! Hãy gặp Tiến sĩ J bên trái nhé!")
            f_trg.emit_jmp(16, end_sx)
            f_trg.mark(has_bp)
        ok_b = et.if_has_qty(8, 14, cost_b)
        et.give_goods(8, 14, -cost_b)
        et.give_goods(dst_tb, dst_id, dst_qty, f"Đã đổi thành công: {dst_nm}!")
        f_trg.emit_jmp(16, end_sx)
        f_trg.mark(ok_b)
        et.say(SPK_ELLEN, f"$C23Chưa đủ Huy Hiệu Thợ Săn *{cost_b}!$C20 Hãy nhận Hợp Đồng Săn Thưởng B/A/S ở dòng đầu tiên nhé.")
        f_trg.mark(end_sx)
        f_trg.mark(sx)

    sx_sk = et.if_param_eq(3, 5)
    end_sx_sk = f_trg.new_label("end_sx_sk")
    ok_bsk = et.if_has_qty(8, 14, 4)
    et.give_goods(8, 14, -4)
    for sk_id in range(34, 41):
        et.give_goods(9, sk_id, 1)
    et.sfx("/sfx_upgrade.wav")
    et.info("Đã mở khóa TRỌN BỘ 7 LÕI SKIN GUNDAM VIP 2026! Mở Phím mềm Trái -> SKIN để trang bị!")
    f_trg.emit_jmp(16, end_sx_sk)
    f_trg.mark(ok_bsk)
    et.say(SPK_ELLEN, "$C23Chưa đủ Huy Hiệu Thợ Săn *4!$C20 Hãy hoàn thành Hợp Đồng Săn Thưởng để tích lũy Huy Hiệu nhé.")
    f_trg.mark(end_sx_sk)
    f_trg.mark(sx_sk)
    f_trg.mark(e_exch)

    e_twr = et.if_param_eq(2, 2)
    et.change_scene("/0134.se", 18, 34, 0)
    f_trg.mark(e_twr)

    e_diary = et.if_param_eq(2, 3)
    alr_d = et.if_flag(FLG_ELLEN_DIARY_ALL, True)
    et.say(SPK_ELLEN, "Ba cuốn Nhật Ký Babylon của chú Rey đã tích hợp vào máy tính lượng tử rồi! Mật mã của chú ấy sẽ mở ra Kết Cục Chân Chính khi quyết chiến Marduk!")
    end_dr = f_trg.new_label("end_dr")
    f_trg.emit_jmp(16, end_dr)
    f_trg.mark(alr_d)
    d1_ok = et.if_flag(FLG_DIARY_1, True)
    d2_ok = et.if_flag(FLG_DIARY_2, True)
    d3_ok = et.if_flag(FLG_DIARY_3, True)
    et.set_flag(FLG_ELLEN_DIARY_ALL, True)
    et.flash()
    et.say(SPK_ELLEN, "Giải mã hoàn tất cả 3 cuốn Nhật Ký năm 2305! Năm xưa chú Rey và Tiến sĩ Clara đã bí mật cài $C22Khóa Ngắt Mạch Từ Bi$C20 vào hạch tâm Thần Máy Marduk!")
    et.give_goods(4, 2, 1, "Nhận Thần Khí Tối Thượng: Thánh Kiếm Marduk!")
    et.say(SPK_FELIX, "Cảm ơn chú Rey... Chúng cháu nhất định sẽ khép lại trọn vẹn hành trình này!")
    f_trg.emit_jmp(16, end_dr)
    f_trg.mark(d3_ok)
    f_trg.mark(d2_ok)
    f_trg.mark(d1_ok)
    et.say(SPK_ELLEN, "$C23Chưa đủ 3 cuốn Nhật Ký Babylon!$C20 Hãy tìm đủ 3 rương Nhật Ký tại $C22Vành Đai Babylon$C20, $C22Sa Mạc Ur-Nammu$C20 và $C22Rừng Tinh Thể Emmara$C20 nhé!")
    f_trg.mark(end_dr)
    f_trg.mark(e_diary)

    # --- NPC 104: QUÂN NHU TINH VÂN (VŨ KHÍ ĐỜI 1 & ĐỜI 2 CỦA CẢ 7 CHIẾN GIÁP + KHOÁNG THẠCH / PHA LÊ) ---
    f_trg = sb.add_func("hubShop_0", 0, 11)
    et = P3StoryEmitter(f_trg)
    et.choose_into(
        "Quân Nhu Tinh Vân Babylon ($C23Giá màu Đỏ = Không đủ Vàng$C20):",
        [
            "Mua Vũ Khí Đời 1-2 & Pha Lê / Khoáng Thạch",
            "Bán chiến lợi phẩm đổi Vàng",
        ],
        dst_local=2,
        cancelable=True,
    )
    sh_buy = et.if_param_eq(2, 0)
    f_trg.call(
        "cmdBuyGoods_1",
        [
            [4, 114], [4, 94], [4, 119], [4, 99], [4, 104], [4, 109], [4, 124],
            [4, 115], [4, 95], [4, 120], [4, 100], [4, 105], [4, 110], [4, 125],
            [8, 1], [8, 2], [8, 3], [8, 4], [8, 5], [8, 6], [8, 7],
        ],
    )
    f_trg.mark(sh_buy)
    sh_sell = et.if_param_eq(2, 1)
    f_trg.call("cmdSaleGoods_0")
    f_trg.mark(sh_sell)
    new_css["0122.cs"] = finalize_script(sb)

    # ==========================================================================
    # 4. MAP 0123: HÀNH TINH 2.1 - THUNG LŨNG SA MẠC ĐỎ UR-NAMMU
    #    Template độc nhất #4: 0017.se (35x45, Biome: mars_crimson, spawn=(3, 28))
    #    - Phi Tường Hiệu hội quân khi đặt chân lên Ur-Nammu -> Đội hình 3 Chiến Giáp!
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0017.se"]), "mars_crimson")
    clear_se_triggers(se)
    _carve_floor_rect(se, 14, 23, 2, 3, 10, 27)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 31, "/0067.ae", 0, 18, 21, interactable=True)    # Rương Nhật Ký #2
    add_se_anim_entity(se, 41, "/0354.ae", 0, 11, 27, interactable=True)    # Mỏ Lõi Nham Thạch
    add_se_anim_entity(se, 42, "/0180.ae", 0, 7, 28, interactable=True)     # Trạm Radar
    add_se_anim_entity(se, 40, "/0350.ae", 0, 31, 12, interactable=True)    # Đội Thiết Giáp Canh Cổng
    set_se_rect_flag(se, 33, 10, 1, 5, 6 + 1)
    set_se_rect_flag(se, 1, 26, 1, 5, 6 + 2)
    verify_se_reachability("0123.se", se, (3, 28), [
        ("Trạm Radar", (7, 28)),
        ("Mỏ Nham Thạch", (11, 28)),
        ("Rương Nhật Ký 2", (18, 22)),
        ("Đội Thiết Giáp", (31, 12)),
        ("Cổng Trạm Khoan", (33, 12)),
    ])
    new_ses["0123.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0003.mid")
    ep.weather(1)
    ep.set_npc_labels([
        (42, 38, "Trạm Radar [Hồi Phục]", 21),
        (41, 40, "Mỏ Nham Thạch", 24),
        (31, 32, "Rương Nhật Ký #2", 22),
        (40, 38, "Đội Gác Trạm Khoan", 23),
    ])
    s_d2 = ep.if_flag(FLG_DIARY_2, True)
    ep.remove_sprite(31)
    f_pre.mark(s_d2)
    s_g2 = ep.if_flag(FLG_URNAM_GUARD, True)
    ep.remove_sprite(40)
    f_pre.mark(s_g2)

    ea = P3StoryEmitter(f_aut)
    ea.place("Hành Tinh 2: Sa Mạc Đỏ Ur-Nammu")
    sj_pt = ea.if_flag(FLG_JOIN_PHITUONG, False)
    ea.set_flag(FLG_JOIN_PHITUONG, True)
    emit_Add_Mech_Or_Reserve(ea, 15, "Phi Tường", 4)  # Phi Tường Hiệu gia nhập -> Đội 3 máy!
    ea.show_hologram(0)
    ea.say(SPK_JACK, "Vân Phong, Felix! Soái hạm vừa thả khoang tiếp viện mang Chiến Cơ tầm xa $C22Phi Tường Hiệu$C20 xuống tọa độ của các cậu! Bão cát Ur-Nammu rất dày, có Phi Tường Hiệu bắn tỉa từ tuyến hai thì đội hình 3 máy sẽ vững chắc hơn nhiều!")
    ea.hide_hologram()
    ea.sfx("/sfx_win.wav")
    ea.info("Chiến Cơ mới [Phi Tường Hiệu] đã gia nhập Đội Xuất Chiến (3 Chiến Giáp)!")
    f_aut.mark(sj_pt)

    qu_g = ea.if_flag(FLG_URNAM_GUARD, True)
    ea.prompt_gps("Qua cổng Đông (33,12) tiến vào Trạm Khoan", 33, 12)
    qu_end = f_aut.new_label("qu_end")
    f_aut.emit_jmp(16, qu_end)
    f_aut.mark(qu_g)
    ea.prompt_gps("Hạ Đội Gác (31,12) mở cổng Đông Trạm Khoan", 31, 12)
    f_aut.mark(qu_end)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    g_done = es.if_flag(FLG_URNAM_GUARD, True)
    es.change_scene("/0124.se", 35, 27, 0)
    end_c1 = f_scn.new_label("end_c1")
    f_scn.emit_jmp(16, end_c1)
    f_scn.mark(g_done)
    es.backward()
    es.say(SPK_FELIX, "Đội Thiết Giáp Sa Mạc đang khóa cổng Đông! Hãy tiêu diệt chúng tại (31,12) trước đã!")
    f_scn.mark(end_c1)
    f_scn.mark(c1)

    c2 = es.if_param_eq(0, 2)
    es.change_scene("/0122.se", 15, 16, 2)
    f_scn.mark(c2)

    et = P3StoryEmitter(f_trg)
    t31 = et.if_param_eq(0, 31)
    d2_chk = et.if_flag(FLG_DIARY_2, False)
    et.say(SPK_VANPHONG, "Dưới hẻm đá đỏ này là trạm dừng chân cũ năm 2305 cùng hộp ghi âm Nhật Ký thứ 2 của chú Rey!")
    l204, w204 = et.battle_if_win(204, 2, can_escape=True)
    et.set_flag(FLG_DIARY_2, True)
    et.remove_sprite(31)
    et.give_goods(9, 27, 1, "Thu hồi: Nhật Ký Babylon #2 của chú Rey!")
    et.give_goods(8, 10, 1, "Nhận thêm: Lõi Nham Thạch *1 & 800 Vàng!")
    et.give_money(800)
    et.end_battle_branch(2, l204, w204)
    f_trg.mark(d2_chk)
    f_trg.mark(t31)

    t40 = et.if_param_eq(0, 40)
    g2_chk = et.if_flag(FLG_URNAM_GUARD, False)
    et.say(SPK_FELIX, "Phá tan hàng rào Thiết Giáp Sa Mạc của Giáo sư Zoff nào!")
    l203, w203 = et.battle_if_win(203, 2, can_escape=False)
    et.set_flag(FLG_URNAM_GUARD, True)
    et.remove_sprite(40)
    et.info("Đã mở khóa Cổng Đông (33,12) tiến vào Lò Khoan Địa Nhiệt!")
    et.prompt_gps("Qua cổng Đông (33,12) tiến vào Trạm Khoan", 33, 12)
    et.end_battle_branch(2, l203, w203)
    f_trg.mark(g2_chk)
    f_trg.mark(t40)

    t41 = et.if_param_eq(0, 41)
    et.choose_into(
        "Mỏ Nham Thạch Ur-Nammu (Cày Lõi Nham Thạch & Siêu Vonfram):",
        ["Khai thác Lõi Nham Thạch & Đánh tuần tra", "Rời mỏ"],
        dst_local=2,
        cancelable=True,
    )
    m0 = et.if_param_eq(2, 0)
    lm, wm = et.battle_if_win(203, 3, can_escape=True)
    et.give_goods(8, 10, 1, "Khai thác được: Lõi Nham Thạch *1 & Siêu Vonfram *3!")
    et.give_goods(8, 2, 3)
    et.give_goods(8, 4, 1, "Thu thêm: Pha Lê Lục *1 & 950 Vàng!")
    et.give_money(950)
    et.end_battle_branch(3, lm, wm)
    f_trg.mark(m0)
    f_trg.mark(t41)
    emit_quantum_radar_handler(et, 42, 10, "Lõi Nham Thạch")
    new_css["0123.cs"] = finalize_script(sb)

    # ==========================================================================
    # 5. MAP 0124: HÀNH TINH 2.2 - ĐẠI SẢNH LÒ KHOAN ĐỊA NHIỆT UR-NAMMU
    #    Template độc nhất #5: 0052.se (51x32, Biome: mars_crimson, spawn=(35, 27))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0052.se"]), "mars_crimson")
    clear_se_triggers(se)
    _carve_floor_rect(se, 33, 21, 5, 9, 35, 19)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 50, "/0183.ae", 5, 35, 11, interactable=True)    # Boss Chiến Xa Khoan
    set_se_rect_flag(se, 33, 29, 5, 1, 6 + 1)
    verify_se_reachability("0124.se", se, (35, 27), [
        ("Boss Chiến Xa Khoan", (35, 12)),
        ("Cổng rút lui", (35, 29)),
    ])
    new_ses["0124.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0006.mid")
    ep.set_npc_labels([
        (50, 44, "BOSS: Chiến Xa Khoan", 23),
    ])
    sb1 = ep.if_flag(FLG_BOSS_URNAM, True)
    ep.remove_sprite(50)
    f_pre.mark(sb1)

    ea = P3StoryEmitter(f_aut)
    ea.place("Lò Khoan Lõi Địa Nhiệt Ur-Nammu")
    ea.prompt_gps("Tiêu diệt Boss Chiến Xa Khoan (35,11)", 35, 11)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    es.change_scene("/0123.se", 31, 12, 1)
    f_scn.mark(c1)

    et = P3StoryEmitter(f_trg)
    t50 = et.if_param_eq(0, 50)
    chk_b = et.if_flag(FLG_BOSS_URNAM, False)
    et.show_hologram(0)
    et.say(SPK_ZOFF, "Hahaha! Thằng nhóc con của Jack và Clara dám dẫn xác tới trạm hút địa nhiệt của ta ư? Hãy làm mồi cho Chiến Xa Khoan Khổng Lồ đi!")
    et.hide_hologram()
    et.say(SPK_VANPHONG, "Đừng hòng dọa chúng tôi! Phá hủy lõi khoan của hắn và thu hồi dữ liệu tọa độ hành tinh tiếp theo nào Felix!")
    l205, w205 = et.battle_if_win(205, 2, can_escape=False)
    et.set_flag(FLG_BOSS_URNAM, True)
    et.set_flag(FLG_GAL_2, True)  # Mở khóa Hành tinh 3: Rừng Tinh Thể Emmara!
    et.remove_sprite(50)
    et.complete_mission(2)
    et.add_mission(3, "Về Hải Cảng nâng cấp Bá Vương rồi bay tới Rừng Tinh Thể Emmara.")
    et.give_goods(9, 29, 1, "Chiến lợi phẩm Boss: BẢN VẼ BÁ VƯƠNG HIỆU!")
    et.give_goods(9, 34, 1, "Nhận Lõi Skin VIP đầu tiên: Lõi Đế Hoàng Bá Vương!")
    et.give_goods(8, 10, 2, "Nhận thêm: Lõi Nham Thạch *2 & 2.400 Vàng!")
    et.give_money(2400)
    et.say(SPK_DR_J, "Tuyệt vời! Các cậu vừa thu được $C22Bản Vẽ Bá Vương Hiệu$C20, $C22Lõi Skin Đế Hoàng$C20 và mở khóa tọa độ Hành tinh 3: $C22Rừng Tinh Thể Emmara$C20!")
    et.change_scene("/0122.se", 15, 16, 2)
    et.end_battle_branch(2, l205, w205)
    f_trg.mark(chk_b)
    f_trg.mark(t50)
    new_css["0124.cs"] = finalize_script(sb)

    # ==========================================================================
    # 6. MAP 0125: HÀNH TINH 3.1 - THUNG LŨNG RỪNG TINH THỂ EMMARA
    #    Template độc nhất #6: 0060.se (42x37, Biome: emerald_crystal, spawn=(21, 33))
    #    - Karina (Venus) đáp xuống hội quân -> Đủ Đội Hình Kim Cương 4 Chiến Giáp!
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0060.se"]), "emerald_crystal")
    clear_se_triggers(se)
    _carve_floor_rect(se, 16, 6, 5, 5, 20, 11)
    _carve_floor_rect(se, 19, 33, 5, 3, 21, 32)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 31, "/0067.ae", 0, 30, 21, interactable=True)    # Rương Nhật Ký #3
    add_se_anim_entity(se, 41, "/0354.ae", 0, 8, 15, interactable=True)     # Mỏ Tinh Thể Emmara
    add_se_anim_entity(se, 42, "/0180.ae", 0, 17, 32, interactable=True)    # Trạm Radar
    add_se_anim_entity(se, 40, "/0348.ae", 0, 18, 9, interactable=True)     # Vệ Binh Emmara
    set_se_rect_flag(se, 16, 6, 5, 2, 6 + 1)
    set_se_rect_flag(se, 19, 35, 5, 1, 6 + 2)
    verify_se_reachability("0125.se", se, (21, 33), [
        ("Trạm Radar", (17, 32)),
        ("Rương Nhật Ký 3", (30, 21)),
        ("Mỏ Tinh Thể Emmara", (8, 15)),
        ("Vệ Binh Emmara", (18, 10)),
        ("Cổng Đền Emmara", (18, 7)),
    ])
    new_ses["0125.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0003.mid")
    ep.set_npc_labels([
        (42, 38, "Trạm Radar [Hồi Phục]", 21),
        (31, 32, "Rương Nhật Ký #3", 22),
        (41, 40, "Mỏ Tinh Thể Emmara", 24),
        (40, 38, "Vệ Binh Đền Emmara", 23),
    ])
    sd3 = ep.if_flag(FLG_DIARY_3, True)
    ep.remove_sprite(31)
    f_pre.mark(sd3)
    sg3 = ep.if_flag(FLG_EMMAR_GUARD, True)
    ep.remove_sprite(40)
    f_pre.mark(sg3)

    ea = P3StoryEmitter(f_aut)
    ea.place("Hành Tinh 3: Rừng Tinh Thể Emmara")
    sj_vn = ea.if_flag(FLG_JOIN_VENUS, False)
    ea.set_flag(FLG_JOIN_VENUS, True)
    emit_Add_Mech_Or_Reserve(ea, 11, "Venus", 4)  # Karina (Venus) hội quân -> Đủ 4 Chiến Giáp!
    ea.say(SPK_KARINA, "Felix, anh Vân Phong! Em điều khiển Chiến Giáp $C22Venus$C20 tới tiếp ứng đây! Có em mang Tinh Thần $C24Sửa Chữa$C20 hồi máu tuyến sau, đội hình Kim Cương 4 Chiến Giáp của chúng ta đã hoàn chỉnh rồi!")
    ea.sfx("/sfx_win.wav")
    ea.info("Karina [Chiến Giáp Venus] gia nhập -> Đủ Đội Hình Kim Cương 4 Máy!")
    f_aut.mark(sj_vn)

    qe_g = ea.if_flag(FLG_EMMAR_GUARD, True)
    ea.prompt_gps("Qua cổng Bắc (18,7) vào Thánh Điện Emmara", 18, 7)
    qe_end = f_aut.new_label("qe_end")
    f_aut.emit_jmp(16, qe_end)
    f_aut.mark(qe_g)
    ea.prompt_gps("Hạ Vệ Binh (18,9) mở đường lên Đền Emmara", 18, 9)
    f_aut.mark(qe_end)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    eg_ok = es.if_flag(FLG_EMMAR_GUARD, True)
    es.change_scene("/0126.se", 15, 26, 0)
    end_ec1 = f_scn.new_label("end_ec1")
    f_scn.emit_jmp(16, end_ec1)
    f_scn.mark(eg_ok)
    es.backward()
    es.say(SPK_KARINA, "Đội Vệ Binh Thẩm Phán đang chặn cổng Bắc (18,9)! Hãy vượt qua chúng trước đã!")
    f_scn.mark(end_ec1)
    f_scn.mark(c1)

    c2 = es.if_param_eq(0, 2)
    es.change_scene("/0122.se", 15, 16, 2)
    f_scn.mark(c2)

    et = P3StoryEmitter(f_trg)
    t31 = et.if_param_eq(0, 31)
    chk_d3 = et.if_flag(FLG_DIARY_3, False)
    et.say(SPK_FELIX, "Cạnh vách tinh thể ngọc lục bảo là cuốn Nhật Ký thứ 3 - nơi ghi lại lần cuối chú Rey gặp mẹ tôi năm 2305!")
    l207, w207 = et.battle_if_win(207, 2, can_escape=True)
    et.set_flag(FLG_DIARY_3, True)
    et.remove_sprite(31)
    et.give_goods(9, 28, 1, "Thu hồi: Nhật Ký Babylon #3 (Đủ bộ 3 cuốn)!")
    et.give_goods(8, 11, 1, "Nhận thêm: Lõi Tinh Thể Emmara *1 & 1.100 Vàng!")
    et.give_money(1100)
    et.end_battle_branch(2, l207, w207)
    f_trg.mark(chk_d3)
    f_trg.mark(t31)

    t40 = et.if_param_eq(0, 40)
    chk_g3 = et.if_flag(FLG_EMMAR_GUARD, False)
    l206, w206 = et.battle_if_win(206, 2, can_escape=False)
    et.set_flag(FLG_EMMAR_GUARD, True)
    et.remove_sprite(40)
    et.info("Lối lên Thánh Điện Emmara ở cổng Bắc (18,7) đã mở!")
    et.prompt_gps("Qua cổng Bắc (18,7) vào Thánh Điện Emmara", 18, 7)
    et.end_battle_branch(2, l206, w206)
    f_trg.mark(chk_g3)
    f_trg.mark(t40)

    t41 = et.if_param_eq(0, 41)
    et.choose_into(
        "Mỏ Tinh Thể Emmara (Cày Lõi Tinh Thể & Pha Lê Lam):",
        ["Khai thác Lõi Tinh Thể & Quét vệ binh", "Rời mỏ"],
        dst_local=2,
        cancelable=True,
    )
    m0 = et.if_param_eq(2, 0)
    lm, wm = et.battle_if_win(206, 3, can_escape=True)
    et.give_goods(8, 11, 1, "Khai thác được: Lõi Tinh Thể Emmara *1!")
    et.give_goods(8, 5, 1, "Thu thêm: Pha Lê Lam *1 & 1.250 Vàng!")
    et.give_money(1250)
    et.end_battle_branch(3, lm, wm)
    f_trg.mark(m0)
    f_trg.mark(t41)
    emit_quantum_radar_handler(et, 42, 11, "Lõi Tinh Thể Emmara")
    new_css["0125.cs"] = finalize_script(sb)

    # ==========================================================================
    # 7. MAP 0126: HÀNH TINH 3.2 - THÁNH ĐIỆN NGỌC LỤC BẢO EMMARA (BOSS ASTRAEA)
    #    Template độc nhất #7: 0091.se (31x30, Biome: emerald_crystal, spawn=(15, 26))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0091.se"]), "emerald_crystal")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 45, "/0354.ae", 0, 7, 12, interactable=True)     # Trụ Cộng Hưởng phụ
    add_se_anim_entity(se, 50, "/0200.ae", 5, 15, 11, interactable=True)    # Nữ Thẩm Phán Astraea
    set_se_rect_flag(se, 13, 28, 5, 1, 6 + 1)
    verify_se_reachability("0126.se", se, (15, 26), [
        ("Trụ Cộng Hưởng", (7, 12)),
        ("Nữ Thẩm Phán Astraea", (15, 12)),
        ("Cổng rút lui", (15, 28)),
    ])
    new_ses["0126.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0006.mid")
    ep.set_npc_labels([
        (45, 40, "Trụ Khiên Tinh Thể", 21),
        (50, 44, "BOSS: Thẩm Phán Astraea", 23),
    ])
    sp_py = ep.if_flag(FLG_EMMAR_PYLON, True)
    ep.remove_sprite(45)
    f_pre.mark(sp_py)
    sp_ba = ep.if_flag(FLG_BOSS_ASTRAEA, True)
    ep.remove_sprite(50)
    f_pre.mark(sp_ba)

    ea = P3StoryEmitter(f_aut)
    ea.place("Thánh Điện Tinh Thể Emmara")
    qa_py = ea.if_flag(FLG_EMMAR_PYLON, True)
    ea.prompt_gps("Vượt phán quyết của Boss Astraea (15,11)", 15, 11)
    qa_end = f_aut.new_label("qa_end")
    f_aut.emit_jmp(16, qa_end)
    f_aut.mark(qa_py)
    ea.prompt_gps("Tắt Trụ Khiên (7,12) rồi đấu Boss Astraea (15,11)", 7, 12)
    f_aut.mark(qa_end)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    es.change_scene("/0125.se", 18, 9, 2)
    f_scn.mark(c1)

    et = P3StoryEmitter(f_trg)
    t45 = et.if_param_eq(0, 45)
    py_chk = et.if_flag(FLG_EMMAR_PYLON, False)
    et.flash()
    et.shake(10)
    et.set_flag(FLG_EMMAR_PYLON, True)
    et.remove_sprite(45)
    et.info("Đã ngắt mạch Trụ Khiên Tinh Thể! Hai trụ hộ vệ của Astraea đã bị vô hiệu hóa!")
    et.prompt_gps("Vượt phán quyết của Boss Astraea (15,11)", 15, 11)
    f_trg.mark(py_chk)
    f_trg.mark(t45)

    t50 = et.if_param_eq(0, 50)
    ba_chk = et.if_flag(FLG_BOSS_ASTRAEA, False)
    et.say(SPK_ASTRAEA, "Dừng bước! Ta là $C22Nữ Thẩm Phán Astraea$C20, hộ pháp Thánh Điện Emmara. Muốn biết tung tích Tiến sĩ Clara, hãy chứng minh thực lực của các ngươi trước lưỡi kiếm của ta!")
    done_ast_btl = f_trg.new_label("done_ast_btl")
    has_py = et.if_flag(FLG_EMMAR_PYLON, True)
    l217, w217 = et.battle_if_win(217, 2, can_escape=False)
    et.set_flag(FLG_BOSS_ASTRAEA, True)
    et.end_battle_branch(2, l217, w217)
    f_trg.emit_jmp(16, done_ast_btl)
    f_trg.mark(has_py)

    no_py = et.if_flag(FLG_BOSS_ASTRAEA, False)
    l208, w208 = et.battle_if_win(208, 2, can_escape=False)
    et.set_flag(FLG_BOSS_ASTRAEA, True)
    et.end_battle_branch(2, l208, w208)
    f_trg.mark(no_py)

    f_trg.mark(done_ast_btl)
    win_ast = et.if_flag(FLG_BOSS_ASTRAEA, True)
    conv_ast = et.if_flag(FLG_GAL_3, False)
    et.set_flag(FLG_GAL_3, True)
    et.remove_sprite(50)
    et.complete_mission(3)
    et.add_mission(4, "Bay tới Pháo Đài Tuyết Tinh Borsippa giải cứu Tiến sĩ Clara khỏi Tướng Kael.")
    et.say(SPK_ASTRAEA, "Tần số Lam Hạch trên kiếm của Felix... Đúng là con trai của $C22Tiến sĩ Clara$C20 rồi! Nền văn minh $C22Ars Tila$C20 ở Phần 2 vốn là nhánh lưu vong của Hoàng Tộc $C22Emmara$C20 tại đây!")
    et.say(SPK_ASTRAEA, "Kẻ phản bội $C22Tướng Kael$C20 đã bắt tay với Zoff giam mẹ cậu tại $C22Tuyết Tinh Borsippa$C20 để ép mở khóa Thần Máy Marduk. Hãy nhận Lõi Tinh Thể của ta và tới Borsippa cứu bà ấy ngay!")
    et.give_goods(8, 11, 2, "Astraea trao tặng: Lõi Tinh Thể Emmara *2 & 3.200 Vàng!")
    et.give_goods(9, 38, 1, "Nhận Lõi Skin VIP: Venus Hồng Liên Valkyrie!")
    et.give_money(3200)
    et.change_scene("/0122.se", 15, 16, 2)
    f_trg.mark(conv_ast)
    f_trg.mark(win_ast)
    f_trg.mark(ba_chk)
    f_trg.mark(t50)
    new_css["0126.cs"] = finalize_script(sb)

    # ==========================================================================
    # 8. MAP 0127: HÀNH TINH 4.1 - CÁNH ĐỒNG SÔNG BĂNG TUYẾT TINH BORSIPPA
    #    Template độc nhất #8: 0046.se (40x45, Biome: arctic_glacier, spawn=(36, 36))
    #    - Shinbe (Nodragon) & Chỉ huy Jack (Hồng Ưng) đáp xuống tiếp viện -> 6 Chiến Giáp!
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0046.se"]), "arctic_glacier")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 41, "/0354.ae", 0, 28, 30, interactable=True)    # Mỏ Băng Tinh
    add_se_anim_entity(se, 42, "/0180.ae", 0, 34, 34, interactable=True)    # Trạm Radar
    add_se_anim_entity(se, 40, "/0350.ae", 0, 16, 4, interactable=True)     # Vệ Binh Pháo Đài Băng
    set_se_rect_flag(se, 15, 1, 4, 1, 6 + 1)
    set_se_rect_flag(se, 38, 35, 1, 4, 6 + 2)
    verify_se_reachability("0127.se", se, (36, 36), [
        ("Trạm Radar", (34, 34)),
        ("Mỏ Băng Tinh", (28, 30)),
        ("Vệ Binh Borsippa", (16, 5)),
        ("Cổng Ngục Băng", (16, 1)),
    ])
    new_ses["0127.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0003.mid")
    ep.weather(2)
    ep.set_npc_labels([
        (42, 38, "Trạm Radar [Hồi Phục]", 21),
        (41, 40, "Mỏ Băng Tinh", 24),
        (40, 38, "Đội Gác Ngục Băng", 23),
    ])
    sg4 = ep.if_flag(FLG_BORSIP_GUARD, True)
    ep.remove_sprite(40)
    f_pre.mark(sg4)

    ea = P3StoryEmitter(f_aut)
    ea.place("Hành Tinh 4: Tuyết Tinh Borsippa")
    sb_in = ea.if_flag(FLG_BORSIP_INTRO, False)
    ea.set_flag(FLG_BORSIP_INTRO, True)
    emit_Add_Mech_Or_Reserve(ea, 12, "Nodragon", 4)
    emit_Add_Mech_Or_Reserve(ea, 13, "Hồng Ưng", 4)
    ea.show_hologram(2)
    ea.say(SPK_CLARA, "Rè... Jack? Felix con trai của mẹ... Tướng Kael đang giăng lưới trọng lực quanh Ngục Băng phía Bắc, hãy cẩn thận!")
    ea.hide_hologram()
    ea.say(SPK_JACK, "Clara! Ta và Shinbe vừa đích thân lái $C22Hồng Ưng$C20 & $C22Nodragon$C20 đáp xuống chi viện (đã sẵn sàng trong Khoang Đội Hình)! Toàn quân mở đường máu lên Ngục Băng phía Bắc cứu Clara ngay!")
    f_aut.mark(sb_in)

    qb_g = ea.if_flag(FLG_BORSIP_GUARD, True)
    ea.prompt_gps("Vào cổng Bắc (16,1) xuống Ngục Băng cứu Clara", 16, 1)
    qb_end = f_aut.new_label("qb_end")
    f_aut.emit_jmp(16, qb_end)
    f_aut.mark(qb_g)
    ea.prompt_gps("Phá Đội Gác Băng ở cổng Bắc (16,4)", 16, 4)
    f_aut.mark(qb_end)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    bg_ok = es.if_flag(FLG_BORSIP_GUARD, True)
    es.change_scene("/0128.se", 16, 30, 0)
    end_bc1 = f_scn.new_label("end_bc1")
    f_scn.emit_jmp(16, end_bc1)
    f_scn.mark(bg_ok)
    es.backward()
    es.say(SPK_JACK, "Phải phá đội Trọng Giáp Băng chắn trước cổng Bắc (16,4) đã!")
    f_scn.mark(end_bc1)
    f_scn.mark(c1)

    c2 = es.if_param_eq(0, 2)
    es.change_scene("/0122.se", 15, 16, 2)
    f_scn.mark(c2)

    et = P3StoryEmitter(f_trg)
    t40 = et.if_param_eq(0, 40)
    chk_g4 = et.if_flag(FLG_BORSIP_GUARD, False)
    l209, w209 = et.battle_if_win(209, 2, can_escape=False)
    et.set_flag(FLG_BORSIP_GUARD, True)
    et.remove_sprite(40)
    et.info("Cổng vào Ngục Băng Ngầm Borsippa (16,1) đã mở!")
    et.prompt_gps("Vào cổng Bắc (16,1) xuống Ngục Băng cứu Clara", 16, 1)
    et.end_battle_branch(2, l209, w209)
    f_trg.mark(chk_g4)
    f_trg.mark(t40)

    t41 = et.if_param_eq(0, 41)
    et.choose_into(
        "Mỏ Băng Tinh Borsippa (Cày Lõi Thẩm Phán & Pha Lê Đỏ):",
        ["Khai thác Mỏ Băng Tinh & Đánh tuần tra", "Rời mỏ"],
        dst_local=2,
        cancelable=True,
    )
    m0 = et.if_param_eq(2, 0)
    lm, wm = et.battle_if_win(209, 3, can_escape=True)
    et.give_goods(8, 12, 1, "Khai thác được: Lõi Thẩm Phán *1!")
    et.give_goods(8, 6, 1, "Thu thêm: Pha Lê Đỏ *1 & 1.600 Vàng!")
    et.give_money(1600)
    et.end_battle_branch(3, lm, wm)
    f_trg.mark(m0)
    f_trg.mark(t41)
    emit_quantum_radar_handler(et, 42, 12, "Lõi Thẩm Phán")
    new_css["0127.cs"] = finalize_script(sb)

    # ==========================================================================
    # 9. MAP 0128: HÀNH TINH 4.2 - NGỤC BĂNG NGẦM BORSIPPA (KAEL & CỨU MẸ CLARA!)
    #    Template độc nhất #9: 0049.se (37x34, Biome: arctic_glacier, spawn=(16, 30))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0049.se"]), "arctic_glacier")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 50, "/0199.ae", 5, 22, 13, interactable=True)    # Tướng Kael
    add_se_anim_entity(se, 51, "/0211.ae", 0, 22, 10, interactable=True)    # Tiến sĩ Clara
    set_se_rect_flag(se, 15, 32, 3, 1, 6 + 1)
    verify_se_reachability("0128.se", se, (16, 30), [
        ("Tướng Quân Kael", (22, 14)),
        ("Cổng rút lui", (16, 32)),
    ])
    new_ses["0128.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0006.mid")
    ep.set_npc_labels([
        (50, 44, "BOSS: Tướng Quân Kael", 23),
        (51, 38, "Tiến sĩ Clara", 22),
    ])
    sk = ep.if_flag(FLG_BOSS_KAEL, True)
    ep.remove_sprite(50)
    ep.remove_sprite(51)
    f_pre.mark(sk)

    ea = P3StoryEmitter(f_aut)
    ea.place("Ngục Băng Lượng Tử Borsippa")
    ea.prompt_gps("Đánh bại Tướng Kael (22,13) giải cứu mẹ Clara!", 22, 13)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    es.change_scene("/0127.se", 16, 3, 2)
    f_scn.mark(c1)

    et = P3StoryEmitter(f_trg)
    for trig_id in (50, 51):
        tk = et.if_param_eq(0, trig_id)
        chk_k = et.if_flag(FLG_BOSS_KAEL, False)
        et.say(SPK_KAEL, "Jack 'Hồng Ưng' và thằng con trai đấy ư? Tiếc quá, Giáo sư Zoff vừa truyền xong dữ liệu khóa não lượng tử của Clara về Tháp Babel rồi!")
        et.say(SPK_JACK, "Kael! Hôm nay ta sẽ bắt ngươi trả giá cho 11 năm chia cắt gia đình ta!")
        l210, w210 = et.battle_if_win(210, 2, can_escape=False)
        et.shake(12)
        et.say(SPK_KAEL, "Khốn kiếp... Kích hoạt đội Cơ Giáp Nhân Bản khóa chặt buồng giam lại!")
        et.say(SPK_FELIX, "Phá nát khóa lượng tử cứu mẹ ra nào!!")
        l211, w211 = et.battle_if_win(211, 3, can_escape=False)
        et.set_flag(FLG_BOSS_KAEL, True)
        et.set_flag(FLG_GAL_4, True)
        et.remove_sprite(50)
        et.remove_sprite(51)
        et.complete_mission(4)
        et.add_mission(5, "Thức tỉnh Phi Tường Mark-II rồi bay tới Tâm Bão Tháp Babel hạ Giáo sư Zoff.")
        et.bgm("/0007.mid")
        et.say(SPK_CLARA, "Felix... Jack... Gia đình mình thực sự được đoàn tụ sau 11 năm rồi! Nhưng Zoff đã rút về $C22Tâm Bão Tháp Babel$C20 cùng quái thú 3 đầu $C22Hydra Leviathan$C20 để đánh thức Thánh Mẫu Hạm Marduk!")
        et.say(SPK_CLARA, "Mẹ trao lại cho con $C22Bản Vẽ Phi Tường Hiệu Mark-II$C20 mẹ cất giấu bấy lâu - hãy về Hải Cảng nâng cấp rồi ngăn chặn Zoff ngay!")
        et.give_goods(9, 30, 1, "Nhận được: BẢN VẼ PHI TƯỜNG HIỆU!")
        et.give_goods(9, 40, 1, "Nhận Lõi Skin VIP: Hồng Ưng Phượng Hoàng Lửa!")
        et.give_goods(9, 32, 1, "Nhận kỷ vật: Khóa Lượng Tử Clara!")
        et.give_goods(8, 11, 2, "Nhận thêm: Lõi Tinh Thể *2 & 4.200 Vàng!")
        et.give_money(4200)
        et.change_scene("/0122.se", 15, 16, 2)
        et.end_battle_branch(3, l211, w211)
        et.end_battle_branch(2, l210, w210)
        f_trg.mark(chk_k)
        f_trg.mark(tk)
    new_css["0128.cs"] = finalize_script(sb)

    # ==========================================================================
    # 10. MAP 0129: HÀNH TINH 5.1 - HÀNH LANG TÂM BÃO LƯỢNG TỬ THÁP BABEL
    #     Template độc nhất #10: 0072.se (38x40, Biome: quantum_babel, spawn=(17, 36))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0072.se"]), "quantum_babel")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 41, "/0354.ae", 0, 11, 20, interactable=True)    # Trạm Mạch Thần Kinh
    add_se_anim_entity(se, 42, "/0180.ae", 0, 15, 30, interactable=True)    # Trạm Radar
    add_se_anim_entity(se, 40, "/0350.ae", 0, 18, 13, interactable=True)    # Binh đoàn Nhân Bản
    set_se_rect_flag(se, 16, 11, 5, 1, 6 + 1)
    set_se_rect_flag(se, 15, 38, 5, 1, 6 + 2)
    verify_se_reachability("0129.se", se, (17, 36), [
        ("Trạm Radar", (15, 30)),
        ("Mỏ Vi Mạch", (11, 20)),
        ("Binh đoàn Nhân Bản", (18, 14)),
        ("Cổng Đỉnh Tháp Babel", (18, 11)),
    ])
    new_ses["0129.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0003.mid")
    ep.set_npc_labels([
        (42, 38, "Trạm Radar [Hồi Phục]", 21),
        (41, 40, "Trạm Vi Mạch Zoff", 24),
        (40, 38, "Binh Đoàn Nhân Bản", 23),
    ])
    sg5 = ep.if_flag(FLG_BABEL_GUARD, True)
    ep.remove_sprite(40)
    f_pre.mark(sg5)

    ea = P3StoryEmitter(f_aut)
    ea.place("Hành Tinh 5: Tâm Bão Lượng Tử Tháp Babel")
    q5_g = ea.if_flag(FLG_BABEL_GUARD, True)
    ea.prompt_gps("Qua cổng Bắc (18,11) lên Đỉnh Tháp Babel", 18, 11)
    q5_end = f_aut.new_label("q5_end")
    f_aut.emit_jmp(16, q5_end)
    f_aut.mark(q5_g)
    ea.prompt_gps("Hạ Binh Đoàn Nhân Bản (18,13) mở thang máy", 18, 13)
    f_aut.mark(q5_end)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    bg5_ok = es.if_flag(FLG_BABEL_GUARD, True)
    es.change_scene("/0130.se", 15, 33, 0)
    end_b5c1 = f_scn.new_label("end_b5c1")
    f_scn.emit_jmp(16, end_b5c1)
    f_scn.mark(bg5_ok)
    es.backward()
    es.say(SPK_SHINBE, "Đội Cơ Giáp Nhân Bản của Zoff đang khóa cổng Bắc (18,13)! Hạ chúng trước đã!")
    f_scn.mark(end_b5c1)
    f_scn.mark(c1)

    c2 = es.if_param_eq(0, 2)
    es.change_scene("/0122.se", 15, 16, 2)
    f_scn.mark(c2)

    et = P3StoryEmitter(f_trg)
    t40 = et.if_param_eq(0, 40)
    chk_g5 = et.if_flag(FLG_BABEL_GUARD, False)
    l212, w212 = et.battle_if_win(212, 2, can_escape=False)
    et.set_flag(FLG_BABEL_GUARD, True)
    et.remove_sprite(40)
    et.info("Thang máy lượng tử lên Đỉnh Tháp Babel (18,11) đã mở khóa!")
    et.prompt_gps("Qua cổng Bắc (18,11) lên Đỉnh Tháp Babel", 18, 11)
    et.end_battle_branch(2, l212, w212)
    f_trg.mark(chk_g5)
    f_trg.mark(t40)

    t41 = et.if_param_eq(0, 41)
    et.choose_into(
        "Trạm Vi Mạch Tháp Babel (Cày Mạch Thần Kinh & Pha Lê Tím):",
        ["Đột kích trạm Vi Mạch Nhân Bản", "Rời trạm"],
        dst_local=2,
        cancelable=True,
    )
    m0 = et.if_param_eq(2, 0)
    lm, wm = et.battle_if_win(212, 3, can_escape=True)
    et.give_goods(8, 13, 1, "Thu được: Mạch Thần Kinh Zoff *1!")
    et.give_goods(8, 7, 1, "Thu thêm: Pha Lê Tím *1 & 2.100 Vàng!")
    et.give_money(2100)
    et.end_battle_branch(3, lm, wm)
    f_trg.mark(m0)
    f_trg.mark(t41)
    emit_quantum_radar_handler(et, 42, 13, "Mạch Thần Kinh Zoff")
    new_css["0129.cs"] = finalize_script(sb)

    # ==========================================================================
    # 11. MAP 0130: HÀNH TINH 5.2 - ĐỈNH THÁP BABEL (BOSS HYDRA LEVIATHAN - ZOFF)
    #     Template độc nhất #11: 0097.se (31x37, Biome: quantum_babel, spawn=(15, 33))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0097.se"]), "quantum_babel")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 50, "/0353.ae", 5, 15, 17, interactable=True)    # Hydra Leviathan
    set_se_rect_flag(se, 13, 35, 5, 1, 6 + 1)
    verify_se_reachability("0130.se", se, (15, 33), [
        ("Hydra Leviathan - Zoff", (15, 18)),
        ("Cổng rút lui", (15, 35)),
    ])
    new_ses["0130.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0006.mid")
    ep.set_npc_labels([
        (50, 46, "BOSS: Hydra Leviathan (Zoff)", 23),
    ])
    sz = ep.if_flag(FLG_BOSS_ZOFF, True)
    ep.remove_sprite(50)
    f_pre.mark(sz)

    ea = P3StoryEmitter(f_aut)
    ea.place("Đỉnh Tháp Babel - Lõi Trục Thời Gian")
    ea.prompt_gps("Tiêu diệt Zoff & Hydra Leviathan (15,17)!", 15, 17)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    es.change_scene("/0129.se", 18, 14, 2)
    f_scn.mark(c1)

    et = P3StoryEmitter(f_trg)
    t50 = et.if_param_eq(0, 50)
    chk_z = et.if_flag(FLG_BOSS_ZOFF, False)
    et.show_hologram(0)
    et.say(SPK_ZOFF, "Chiêm ngưỡng tuyệt tác sinh cơ học tối thượng của ta đi: $C22HỦY DIỆT GIẢ 3 ĐẦU HYDRA LEVIATHAN$C20!")
    et.hide_hologram()
    et.say(SPK_SHINBE, "Zoff! Món nợ từ thời Chiến tranh Deche 12 năm trước chấm dứt tại đây! Toàn đội khai hỏa!")
    l213, w213 = et.battle_if_win(213, 2, can_escape=False)
    et.set_flag(FLG_BOSS_ZOFF, True)
    et.remove_sprite(50)
    et.complete_mission(5)
    et.add_mission(6, "Gặp Đô trưởng Marcus tại Hải Cảng để đột kích Chương Kết: Thánh Mẫu Hạm Marduk!")
    et.flash()
    et.shake(16)
    et.say(SPK_ZOFF, "Khặc... Quá muộn rồi!! Xung lượng va chạm vừa truyền thẳng lên quỹ đạo tối cao - $C22THÁNH MẪU HẠM MARDUK$C20 ĐÃ THỨC TỈNH RỒI!!")
    et.say(SPK_JACK, "Quay về Hải Cảng chỉnh trang vũ khí mạnh nhất! Đô trưởng Marcus sẽ mở cổng dịch chuyển thẳng lên Thánh Mẫu Hạm Marduk!")
    et.give_goods(8, 13, 2, "Chiến lợi phẩm: Mạch Thần Kinh Zoff *2, Tinh Thạch *2 & 5.500 Vàng!")
    et.give_goods(9, 39, 1, "Nhận Lõi Skin VIP: Nodragon Hắc Long Bạo Chúa!")
    et.give_goods(8, 9, 2)
    et.give_money(5500)
    et.change_scene("/0122.se", 15, 16, 2)
    et.end_battle_branch(2, l213, w213)
    f_trg.mark(chk_z)
    f_trg.mark(t50)
    new_css["0130.cs"] = finalize_script(sb)

    # ==========================================================================
    # 12. MAP 0131: CHƯƠNG KẾT 1 - ĐẠI HÀNH LANG THÁNH MẪU HẠM MARDUK
    #     Template độc nhất #12: 0093.se (38x57, Biome: imperial_marduk, spawn=(21, 36))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0093.se"]), "imperial_marduk")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 40, "/0354.ae", 0, 21, 17, interactable=True)
    set_se_rect_flag(se, 18, 11, 7, 2, 6 + 1)
    set_se_rect_flag(se, 19, 38, 5, 1, 6 + 2)
    verify_se_reachability("0131.se", se, (21, 36), [
        ("Cột Trục Thời Gian", (21, 18)),
        ("Cổng Ngai Vàng Marduk", (21, 12)),
        ("Cổng về Hải Cảng", (21, 38)),
    ])
    new_ses["0131.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0016.mid")
    ep.set_npc_labels([
        (40, 42, "Cột Trục Thời Gian", 23),
    ])
    smg = ep.if_flag(FLG_MARDUK_GUARD, True)
    ep.remove_sprite(40)
    f_pre.mark(smg)

    ea = P3StoryEmitter(f_aut)
    ea.place("Chương Kết: Tiền Điện Thánh Mẫu Hạm Marduk")
    qm_g = ea.if_flag(FLG_MARDUK_GUARD, True)
    ea.prompt_gps("Qua cổng Bắc (21,12) tiến vào Ngai Vàng Marduk", 21, 12)
    qm_end = f_aut.new_label("qm_end")
    f_aut.emit_jmp(16, qm_end)
    f_aut.mark(qm_g)
    ea.prompt_gps("Phá Cột Trục Thời Gian (21,17) mở cổng Ngai Vàng", 21, 17)
    f_aut.mark(qm_end)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    mg_ok = es.if_flag(FLG_MARDUK_GUARD, True)
    es.change_scene("/0132.se", 18, 38, 0)
    end_mc1 = f_scn.new_label("end_mc1")
    f_scn.emit_jmp(16, end_mc1)
    f_scn.mark(mg_ok)
    es.backward()
    es.say(SPK_KARINA, "Trường lực của Cột Trục Thời Gian (21,17) đang khóa đại sảnh! Phải đánh sập nó trước!")
    f_scn.mark(end_mc1)
    f_scn.mark(c1)

    c2 = es.if_param_eq(0, 2)
    es.change_scene("/0122.se", 15, 16, 2)
    f_scn.mark(c2)

    et = P3StoryEmitter(f_trg)
    t40 = et.if_param_eq(0, 40)
    chk_mg = et.if_flag(FLG_MARDUK_GUARD, False)
    l214, w214 = et.battle_if_win(214, 2, can_escape=False)
    et.set_flag(FLG_MARDUK_GUARD, True)
    et.remove_sprite(40)
    et.info("Đại sảnh Hoàng Kim đã mở! Tiến lên cổng Bắc (21,12) đối mặt Thần Máy Marduk!")
    et.prompt_gps("Qua cổng Bắc (21,12) tiến vào Ngai Vàng Marduk", 21, 12)
    et.end_battle_branch(2, l214, w214)
    f_trg.mark(chk_mg)
    f_trg.mark(t40)
    new_css["0131.cs"] = finalize_script(sb)

    # ==========================================================================
    # 13. MAP 0132: CHƯƠNG KẾT 2 - NGAI VÀNG THẦN MÁY MARDUK (TRÙM CUỐI 2 GIAI ĐOẠN!)
    #     Template độc nhất #13: 0098.se (37x42, Biome: imperial_marduk, spawn=(18, 38))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0098.se"]), "imperial_marduk")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 50, "/0351.ae", 5, 18, 14, interactable=True)    # Thần Máy Marduk
    set_se_rect_flag(se, 15, 40, 6, 1, 6 + 1)
    verify_se_reachability("0132.se", se, (18, 38), [
        ("Thần Máy Marduk", (18, 15)),
        ("Cổng rút lui", (18, 40)),
    ])
    new_ses["0132.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0016.mid")
    ep.set_npc_labels([
        (50, 48, "TRÙM CUỐI: Thần Máy Marduk", 23),
    ])

    ea = P3StoryEmitter(f_aut)
    ea.place("Lõi Tối Cao - Ngai Vàng Thần Máy Marduk")
    ea.prompt_gps("Quyết chiến Trùm Cuối Thần Máy Marduk (18,14)!", 18, 14)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    es.change_scene("/0131.se", 21, 14, 2)
    f_scn.mark(c1)

    et = P3StoryEmitter(f_trg)
    t50 = et.if_param_eq(0, 50)
    et.shake(16)
    et.say("Thần Máy Marduk", "PHÁN QUYẾT KHỞI ĐỘNG. MỌI NỀN VĂN MINH MANG MẦM MỐNG CHIẾN TRANH TRONG NGÂN HÀ ĐỀU PHẢI BỊ XÓA SỔ.")
    et.say(SPK_FELIX, "Tương lai của con người không do một cỗ máy cổ đại định đoạt! Biệt Đội Siêu Robot - DỐC TOÀN LỰC LÊN NÀO!!")

    l215, w215 = et.battle_if_win(215, 2, can_escape=False)
    et.flash()
    et.shake(20)
    et.say("Thần Máy Marduk", "CẢNH BÁO... GIÁP HOÀNG KIM VỠ VỤN! KÍCH HOẠT HẠCH TÂM CHÚA TỂ TINH VÂN THỨC TỈNH!!")

    has_rey = et.if_flag(FLG_ELLEN_DIARY_ALL, True)
    et.flash()
    et.say(SPK_REY, "(Tiếng vọng Hộp Ghi Âm 2305) Jack, Shinbe, Clara... và cậu nhóc Felix! Phát đoạn mã này ở tần số Lam Hạch nhé - tôi đã mở sẵn vết nứt ngay giữa trái tim của Marduk rồi!")
    et.say(SPK_JACK, "Cảm ơn cậu, Rey! Toàn đội, nhắm thẳng vào hạch tâm của Marduk khai hỏa!!")
    f_trg.mark(has_rey)

    l216, w216 = et.battle_if_win(216, 3, can_escape=False)
    et.set_flag(FLG_BOSS_MARDUK, True)
    et.complete_mission(6)
    et.give_goods(9, 33, 1, "Nhận vinh dự tối cao: Huân Chương Tinh Vân Babylon!")
    et.flash()
    et.shake(18)
    et.say("Thần Máy Marduk", "Ý CHÍ... CỦA NHÂN LOẠI... ĐÃ VƯỢT QUA PHÁN QUYẾT... GIAO THỨC HỦY DIỆT NGỪNG HOẠT ĐỘNG...")
    et.change_scene("/0133.se", 15, 24, 0)
    et.end_battle_branch(3, l216, w216)
    et.end_battle_branch(2, l215, w215)
    f_trg.mark(t50)
    new_css["0132.cs"] = finalize_script(sb)

    # ==========================================================================
    # 14. MAP 0133: ĐÀI QUAN SÁT ĐOÀN VIÊN & TRUE ENDING -> /0007.se
    #     Template độc nhất #14: 0014.se (32x28, Biome: emerald_crystal, spawn=(15, 24))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0014.se"]), "emerald_crystal")
    clear_se_triggers(se)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 61, "/0180.ae", 0, 13, 18, interactable=False)
    add_se_anim_entity(se, 62, "/0211.ae", 0, 15, 18, interactable=False)
    add_se_anim_entity(se, 63, "/0218.ae", 0, 17, 18, interactable=False)
    verify_se_reachability("0133.se", se, (15, 24), [("Đài Đoàn Viên", (15, 18))])
    new_ses["0133.se"] = pack_se(se)

    sb, f_pre, f_aut, _, _, _ = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0007.mid")
    ep.set_npc_labels([])
    ep.set_quest("")

    ea = P3StoryEmitter(f_aut)
    ea.place("Bầu Trời Tự Do Tinh Vân Babylon")
    ea.say(SPK_ASTRAEA, "Bầu trời Tinh Vân Babylon đã quang đãng trở lại. Từ hôm nay, tộc Emmara và Liên Minh Trái Đất mãi mãi là đồng minh anh em!")
    ea.say(SPK_SHINBE, "Haha! Về Trái Đất mở tiệc ăn mừng lớn thôi Karina, Ellen!")
    ea.say(SPK_CLARA, "Jack, Felix, Vân Phong... Chúng ta cùng về nhà thôi!")
    ea.say(SPK_FELIX, "Vâng ạ! Cả đội mình cùng về Trái Đất thôi!!")

    s_true = ea.if_flag(FLG_ELLEN_DIARY_ALL, True)
    ea.flash()
    ea.text_card(
        "$A01[ KẾT CỤC CHÂN CHÍNH - TAM BỘ KHÚC ]$N$N"
        "Trên đài quan sát nhìn ra biển sao ngọc lục bảo,$N"
        "Vân Phong, Jack, Clara và Felix đặt Huân Chương$N"
        "cạnh thanh kiếm cũ của người đồng đội Rey.$N$N"
        "Từ ZERO (2305) -> MAX (2316) -> BABYLON (2317),$N"
        "huyền thoại Biệt Đội Siêu Robot khép lại viên mãn!",
        22, 22, 48,
    )
    end_ed = f_aut.new_label("end_ed")
    f_aut.emit_jmp(16, end_ed)
    f_aut.mark(s_true)
    ea.text_card(
        "$A01HOÀN THÀNH CHIẾN DỊCH BABYLON!$N$N"
        "(Gợi ý: Thu thập đủ 3 Nhật Ký Babylon của chú Rey$N"
        "và giải mã chỗ Tiến sĩ Ellen để mở khóa$N"
        "Thánh Kiếm Marduk & Kết Cục Chân Chính!)",
        22, 22, 42,
    )
    f_aut.mark(end_ed)
    ea.change_scene("/0007.se", 0, 0, 0)
    new_css["0133.cs"] = finalize_script(sb)

    # ==========================================================================
    # 15. MAP 0134: ĐẤU TRƯỜNG THÁP THỬ THÁCH TINH VÂN 5 TẦNG
    #     Template độc nhất #15: 0067.se (40x37, Biome: quantum_babel, spawn=(18, 34))
    # ==========================================================================
    se = apply_biome_to_se_dict(copy.deepcopy(tpl["0067.se"]), "quantum_babel")
    clear_se_triggers(se)
    _carve_floor_rect(se, 17, 20, 4, 15, 18, 34)
    se["ents"] = []
    se["anims"] = []
    add_se_anim_entity(se, 55, "/0354.ae", 0, 18, 21, interactable=True)
    set_se_rect_flag(se, 15, 35, 7, 1, 6 + 1)
    verify_se_reachability("0134.se", se, (18, 34), [
        ("Lõi Tháp Thử Thách 5 Tầng", (18, 22)),
        ("Cổng về Hải Cảng", (18, 35)),
    ])
    new_ses["0134.se"] = pack_se(se)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(10)
    ep = P3StoryEmitter(f_pre)
    ep.bgm("/0016.mid")
    ep.set_npc_labels([
        (55, 42, "Lõi Tháp Thử Thách [5 Tầng]", 22),
    ])

    ea = P3StoryEmitter(f_aut)
    ea.place("Tháp Thử Thách Tinh Vân (5 Tầng)")
    ea.prompt_gps("Chạm Lõi Tháp (18,21) khiêu chiến Tầng 1-5", 18, 21)

    es = P3StoryEmitter(f_scn)
    c1 = es.if_param_eq(0, 1)
    es.change_scene("/0122.se", 20, 18, 2)
    f_scn.mark(c1)

    et = P3StoryEmitter(f_trg)
    t55 = et.if_param_eq(0, 55)
    et.choose_checked_into(
        "Tháp Thử Thách ($C23Màu Đỏ = Chưa mở tầng$C20 - Tầng 3 tặng Bản Vẽ Thiên Vũ!):",
        [
            ("Tầng 1 [LV.4+]: Lính Gác Cổng (+1.500V, Tinh Thạch)", [], None),
            ("Tầng 2 [LV.8+]: Song Thiết Xa (+2.600V, Lõi Nham)", [("flag", FLG_TOWER_F1)], None),
            ("Tầng 3 [LV.12+]: Astraea & Kael (+Bản Vẽ Thiên Vũ!)", [("flag", FLG_TOWER_F2)], None),
            ("Tầng 4 [LV.15+]: Song Đầu Hydra (+4.800V, Lõi TP)", [("flag", FLG_TOWER_F3)], None),
            ("Tầng 5 Đỉnh [LV.18+]: Marduk (+7.500V, Thần Khí!)", [("flag", FLG_TOWER_F4)], None),
        ],
        dst_local=2,
        cancelable=True,
    )

    tf1 = et.if_param_eq(2, 0)
    l221, w221 = et.battle_if_win(221, 3, can_escape=True)
    et.set_flag(FLG_TOWER_F1, True)
    et.give_money(1500)
    et.give_goods(8, 9, 1, "Thắng Tầng 1: +1.500 Vàng & Tinh Thạch Hư Không *1!")
    et.end_battle_branch(3, l221, w221)
    f_trg.mark(tf1)

    tf2 = et.if_param_eq(2, 1)
    ok_f1 = et.if_flag(FLG_TOWER_F1, True)
    l222, w222 = et.battle_if_win(222, 3, can_escape=True)
    et.set_flag(FLG_TOWER_F2, True)
    et.give_money(2600)
    et.give_goods(8, 10, 2, "Thắng Tầng 2: +2.600 Vàng & Lõi Nham Thạch *2!")
    end_f2 = f_trg.new_label("end_f2")
    f_trg.emit_jmp(16, end_f2)
    et.end_battle_branch(3, l222, w222)
    f_trg.mark(ok_f1)
    no_f1 = et.if_flag(FLG_TOWER_F1, False)
    et.info("$C23Chưa mở khóa!$C20 Hãy vượt qua Tầng 1 trước để mở Tầng 2!")
    f_trg.mark(no_f1)
    f_trg.mark(end_f2)
    f_trg.mark(tf2)

    tf3 = et.if_param_eq(2, 2)
    ok_f2 = et.if_flag(FLG_TOWER_F2, True)
    l223, w223 = et.battle_if_win(223, 3, can_escape=True)
    first_f3 = et.if_flag(FLG_TOWER_F3, False)
    et.set_flag(FLG_TOWER_F3, True)
    et.flash()
    et.give_goods(9, 31, 1, "PHẦN THƯỞNG TẦNG 3: BẢN VẼ THIÊN VŨ SERAPH!")
    et.give_goods(9, 36, 1, "Nhận Lõi Skin VIP: Thiên Vũ Thái Dương Thần!")
    et.say(SPK_ELLEN, "Chúc mừng đội trưởng! Đã nhận được $C22Bản Vẽ Thiên Vũ Seraph$C20! Đem thêm 2 Lõi Thẩm Phán về gặp Tiến sĩ J là đúc được Thần Giáp thứ 7!")
    f_trg.mark(first_f3)
    et.give_money(3800)
    et.give_goods(8, 12, 1, "Thắng Tầng 3: +3.800 Vàng & Lõi Thẩm Phán *1!")
    end_f3 = f_trg.new_label("end_f3")
    f_trg.emit_jmp(16, end_f3)
    et.end_battle_branch(3, l223, w223)
    f_trg.mark(ok_f2)
    no_f2 = et.if_flag(FLG_TOWER_F2, False)
    et.info("$C23Chưa mở khóa!$C20 Hãy vượt qua Tầng 2 trước để mở Tầng 3!")
    f_trg.mark(no_f2)
    f_trg.mark(end_f3)
    f_trg.mark(tf3)

    tf4 = et.if_param_eq(2, 3)
    ok_f3 = et.if_flag(FLG_TOWER_F3, True)
    l224, w224 = et.battle_if_win(224, 3, can_escape=True)
    et.set_flag(FLG_TOWER_F4, True)
    et.give_money(4800)
    et.give_goods(8, 12, 2)
    et.give_goods(8, 7, 1, "Thắng Tầng 4: +4.800 Vàng, Lõi Thẩm Phán *2 & Pha Lê Tím *1!")
    end_f4 = f_trg.new_label("end_f4")
    f_trg.emit_jmp(16, end_f4)
    et.end_battle_branch(3, l224, w224)
    f_trg.mark(ok_f3)
    no_f3 = et.if_flag(FLG_TOWER_F3, False)
    et.info("$C23Chưa mở khóa!$C20 Hãy vượt qua Tầng 3 trước để mở Tầng 4!")
    f_trg.mark(no_f3)
    f_trg.mark(end_f4)
    f_trg.mark(tf4)

    tf5 = et.if_param_eq(2, 4)
    ok_f4 = et.if_flag(FLG_TOWER_F4, True)
    l225, w225 = et.battle_if_win(225, 3, can_escape=True)
    first_f5 = et.if_flag(FLG_TOWER_F5, False)
    et.set_flag(FLG_TOWER_F5, True)
    et.flash()
    et.give_goods(4, 3, 1)
    et.give_goods(4, 4, 1)
    et.give_goods(4, 5, 1, "CHINH PHỤC ĐỈNH THÁP: Nhận 3 Thần Khí Tối Thượng (Venus / Nodragon / Hồng Ưng)!")
    f_trg.mark(first_f5)
    et.give_money(7500)
    et.give_goods(8, 9, 2)
    et.give_goods(8, 12, 2, "Thắng Đỉnh Tháp Tầng 5: +7.500 Vàng, Tinh Thạch *2 & Lõi Thẩm Phán *2!")
    end_f5 = f_trg.new_label("end_f5")
    f_trg.emit_jmp(16, end_f5)
    et.end_battle_branch(3, l225, w225)
    f_trg.mark(ok_f4)
    no_f4 = et.if_flag(FLG_TOWER_F4, False)
    et.info("$C23Chưa mở khóa!$C20 Hãy vượt qua Tầng 4 trước để mở Đỉnh Tháp Tầng 5!")
    f_trg.mark(no_f4)
    f_trg.mark(end_f5)
    f_trg.mark(tf5)
    f_trg.mark(t55)
    new_css["0134.cs"] = finalize_script(sb)

    return new_ses, new_css


if __name__ == "__main__":
    import zipfile
    zz = zipfile.ZipFile(ROOT / "dist/part1-zero/ZERO-E72.jar")
    ses, css = build_babylon_maps_and_scripts(zz)
    print(f"BABYLON_CAMPAIGN_OK: {len(ses)} distinct biome .se maps (100% BFS verified) & {len(css)} .cs scripts built cleanly!")
