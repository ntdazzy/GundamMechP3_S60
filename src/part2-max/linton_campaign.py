# -*- coding: utf-8 -*-
"""
Xây dựng toàn bộ 15 Bản đồ (.se: /0179.se .. /0193.se) và 15 Kịch bản Cốt truyện & Gameplay (.cs: 0179.cs .. 0193.cs)
cho phần mở rộng nối tiếp trực tiếp Bản 2:
  "BIỆT ĐỘI SIÊU ROBOT MAX - HỒI KẾT MỞ RỘNG: QUYẾT CHIẾN TINH HỆ LINTON"

Cấu trúc bản đồ & chương:
- 0179 (.se/.cs): Cổng khởi động Trò Chơi Mới (Chọn: Từ đầu Chương 1->Linton / Vào ngay Linton Chuẩn RPG / Vào ngay Linton Siêu Cấp)
- 0180 (.se/.cs): Chương 7.1 - Bãi đáp Phế tích Kratos (Phá vòng vây tuần tra, thu hồi Hộp Đen Ký Ức 1)
- 0181 (.se/.cs): Trung Tâm Chỉ Huy Ngầm Kháng Chiến Linton (Hub chính: Bàn Chiến Dịch 6 Hành Tinh, Quân Nhu Vũ Khí, Xưởng Rèn Cổ Vật Ars Tila, Xưởng Cường Hóa 4 Chiến Giáp, Tiến sĩ Ellen giải mã 3 Hộp Đen & mở Đấu Trường Huyền Thoại)
- 0182 (.se/.cs): Chương 7.2 - Pháo Đài Từ Trường Kratos (Trận tiền đồn + Đại Boss Chương 7: Tướng Gerrard Lam Hạch)
- 0183 (.se/.cs): Chương 8.1 - Thung Lũng Nham Thạch Vulcan (Đột kích dây chuyền Chip Khống Chế Não, thu hồi Hộp Đen Ký Ức 2)
- 0184 (.se/.cs): Chương 8.2 - Lò Phản Ứng Trung Tâm Vulcan (Đại Boss Chương 8: Tướng Normand - Báo thù cho chú Rey & thu hồi xác máy Hồng Ưng Hiệu!)
- 0185 (.se/.cs): Chương 9.1 - Hành Lang Trạm Quỹ Đạo Aegis (Mở khóa trạm không gian)
- 0186 (.se/.cs): Chương 9.2 - Đài Chỉ Huy Aegis (Đại Boss Chương 9: Guillian Ám Ảnh - Cú Twist Số 1 vạch trần Đô đốc Enoch!)
- 0187 (.se/.cs): Chương 10.1 - Cánh Đồng Băng Niflheim (Tileset Băng Tuyết mới + Thời tiết Sương Băng, thu hồi Hộp Đen Ký Ức 3 & Lõi Động Cơ Phi Tường)
- 0188 (.se/.cs): Chương 10.2 - Ngục Băng Ngầm Niflheim (Giải cứu Cha Jack -> Jack khôi phục Hồng Ưng Lam Hạch, gia nhập làm CHIẾN GIÁP THỨ 4 -> Trận Kim Cương 4 Chiến Giáp đầu tiên!)
- 0189 (.se/.cs): Chương 11.1 - Tuyến Phòng Thủ Quỹ Đạo Plinton Prime (Đánh tan Hạm Đội Đen Liên Bang)
- 0190 (.se/.cs): Chương 11.2 - Soái Hạm Hạm Đội Đen (Đại Boss Chương 11: Đô Đốc Enoch - Khép lại ân oán Kế hoạch U 20 năm!)
- 0191 (.se/.cs): Chương 12.1 - Tiền Điện Cổ Đại Ars Tila (Tileset Hoàng Kim Lam Hạch mới, phá trận địa Thần Binh)
- 0192 (.se/.cs): Chương 12.2 - Thánh Điện Cơ Thần Odin (Đại Chiến Trùm Cuối 2 Giai Đoạn Liên Tiếp: Cơ Thần Odin + 2 Trụ Khiên -> Cắt cảnh lột xác + Tiếng vọng Hộp Đen chú Rey -> Thần Hủy Diệt Odin Bạo Phát!)
- 0193 (.se/.cs): Đài Tưởng Niệm Hồi Kết & True Ending (Kết cục thường + Phân cảnh Chân Chính khi đủ 3 Hộp Đen -> Chuyển sang Danh đề /0172.se!)
"""
from collections import deque
import copy

from pathlib import Path
import sys
COMMON_DIR = Path(__file__).resolve().parents[1] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))
from mf_codecs import (
    CsFunc,
    CsScriptBuilder,
    parse_se,
    pack_se,
    clear_se_triggers,
    set_se_rect_flag,
    add_se_anim_entity,
)

# ==============================================================================
# CỜ SỰ KIỆN TOÀN CỤC (EVENT FLAGS 600..645 - TÁCH BIỆT HOÀN TOÀN VỚI FLAG 1..520 CỦA GỐC)
# ==============================================================================
FLG_LINTON_STD_MODE = 610      # 1 = Chế độ Chuẩn Chiến Thuật RPG, 0 = Siêu Cấp / Tiếp nối Mod
FLG_KRATOS_INTRO = 611         # Đã xem cắt cảnh đáp xuống Kratos & thắng trận mở màn 100
FLG_BLACKBOX_1 = 612           # Đã lấy Hộp Đen Ký Ức 1 (Kratos - Battle 102)
FLG_HUB_INTRO = 613            # Đã nghe Tư lệnh Linton & Tiến sĩ J họp chiến lược đầu tiên
FLG_KRATOS_GUARD = 614         # Đã hạ đội vệ binh Pháo Đài Từ Trường (Battle 101)
FLG_BOSS_GERRARD = 615         # Đã hạ Đại Boss Chương 7 Gerrard (Battle 103) -> Mở Vulcan
FLG_VULCAN_GUARD = 616         # Đã phá trạm ngoài Vulcan (Battle 104)
FLG_BLACKBOX_2 = 617           # Đã lấy Hộp Đen Ký Ức 2 (Vulcan - Battle 105)
FLG_BOSS_NORMAND = 618         # Đã hạ Đại Boss Chương 8 Normand & thu hồi Hồng Ưng Hiệu (Battle 106) -> Mở Aegis
FLG_AEGIS_GUARD = 619          # Đã mở cửa hành lang Aegis (Battle 107)
FLG_BOSS_GUILLIAN = 620        # Đã hạ Đại Boss Chương 9 Guillian (Battle 108) -> Mở Niflheim
FLG_NIFL_GUARD = 621           # Đã vượt bão tuyết Niflheim (Battle 109)
FLG_BLACKBOX_3 = 622           # Đã lấy Hộp Đen Ký Ức 3 & Lõi Phi Tường (Niflheim - Battle 110)
FLG_JACK_JOINED = 623          # Đã cứu Cha Jack, mở khóa Chiến Giáp thứ 4 & thắng trận 111 -> Mở Plinton Prime
FLG_PLINTON_GUARD = 624        # Đã phá tiền tuyến Hạm Đội Đen (Battle 112)
FLG_BOSS_ENOCH = 625           # Đã hạ Đại Boss Chương 11 Đô đốc Enoch (Battle 113) -> Mở Thánh Điện Ars Tila
FLG_ARSTILA_GUARD = 626        # Đã phá trận địa Thần Binh Ars Tila (Battle 114)
FLG_BOSS_ODIN = 627            # Đã hạ Trùm Cuối Cơ Thần Odin 2 giai đoạn (Battle 115 + 116)
FLG_ELLEN_DECODED_3 = 628      # Tiến sĩ Ellen đã giải mã đủ 3 Hộp Đen Ký Ức (mở True Ending & Thánh Kiếm Ars Tila)
FLG_TRUE_ARENA_WON = 629       # Đã chiến thắng Đấu Trường Huyền Thoại 4v2 (Battle 117)
FLG_KRATOS_SABOTAGE = 630      # Đã phá hủy Tụ Điện Từ Trường phụ trên Kratos trước khi đấu Gerrard


# ==============================================================================
# HELPER KIỂM CHỨNG ĐƯỜNG ĐI BFS TRÊN MỌI BẢN ĐỒ .SE
# ==============================================================================
def verify_se_reachability(map_name: str, se: dict, spawn: tuple, targets: list):
    """Kiểm chứng bằng thuật toán loang BFS rằng từ ô spawn đi bộ tới được 100% mục tiêu & cổng ra."""
    cols, rows = se["cols"], se["rows"]
    sx, sy = spawn
    assert 0 <= sx < cols and 0 <= sy < rows, f"{map_name}: spawn {spawn} ngoài bản đồ {cols}x{rows}"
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
        # Cho phép đứng ngay tại (tx, ty) hoặc kề cạnh 1 ô (với NPC/rương tương tác 32x32)
        ok = (tx, ty) in vis or any((tx + dx, ty + dy) in vis for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)))
        assert ok, f"BFS_FAIL trên {map_name}: không thể đi từ {spawn} tới {label} {tx, ty}!"


# ==============================================================================
# DSL PHÁT LỆNH HỘI THOẠI & SỰ KIỆN GỌN SẠCH TRÊN CsFunc
# ==============================================================================
class StoryEmitter:
    def __init__(self, fn: CsFunc):
        self.fn = fn

    def bgm(self, mid_path: str):
        self.fn.call("cmdPlayBGM_1", mid_path)

    def weather(self, state: int):
        self.fn.call("cmdSetWeather_1", state)

    def mask(self, level: int = 0):
        self.fn.call("cmdMaskScreen_1", level)

    def fadeout(self, frames: int = 10):
        self.fn.call("fadeout_1", frames)

    def fadein(self, frames: int = 10):
        self.fn.call("fadein_1", frames)

    def flash(self):
        self.fn.call("cmdFlashScreen_0")

    def shake(self, ticks: int = 16):
        self.fn.call("cmdSahkeScreen_1", ticks)

    def wait(self, ms: int = 350):
        self.fn.call("WaitTime_1", ms)

    def place(self, title: str):
        self.fn.call("cmdShowPlace_1", title)

    def info(self, msg: str):
        self.fn.call("cmdShowInfo_1", msg)

    def text_card(self, msg: str, speed: int = 10, y: int = 22, wait_frames: int = 32):
        self.fn.call("cmdShowText_4", msg, speed, y, wait_frames)

    def prompt(self, goal_text: str):
        self.fn.call("cmdSetPrompt_1", goal_text)

    def say(self, speaker, text: str):
        """speaker: int (31=Felix, 32=Karina, 33=Shinbe, 34=Jack, 35=Gerrard, 36=Rey, 37=Ellen, 38=Tiến Sĩ J, 39=Norman, 40=Simon, 41=Guillian, 302=Đô đốc Enoch, 303=Tư lệnh Linton) hoặc str."""
        self.fn.call("cmdSay_2", text, speaker)

    def backward(self):
        self.fn.call("cmdBackward_0")

    def change_scene(self, se_path: str, tx: int, ty: int, direction: int = 0):
        self.fn.call("cmdChangeScene_4", se_path, tx, ty, direction)

    def set_flag(self, flag_id: int, val: bool = True):
        self.fn.call("cmdSetEvent_2", flag_id, val)

    def give_goods(self, table_id: int, item_id: int, count: int, toast: str = None):
        self.fn.call("cmdSetGoods_3", table_id, item_id, count)
        if toast:
            self.info(toast)

    def give_money(self, delta: int, toast: str = None):
        self.fn.call("cmdSetMoney_1", delta)
        if toast:
            self.info(toast)

    def remove_sprite(self, ent_id: int):
        self.fn.call("cmdRemoveSprite_1", ent_id)

    def append_char(self, mech_id: int):
        self.fn.call("cmdAppendChar_1", mech_id)

    def if_flag(self, flag_id: int, want_true: bool = True):
        """Trả về nhãn skip_lbl: nhảy tới skip_lbl nếu cmdGetEvent_1(flag_id) != want_true."""
        skip = self.fn.new_label("skip_flg")
        self.fn.call_expr("cmdGetEvent_1", flag_id)
        if not want_true:
            self.fn.emit(18, 10)  # unary '!'
        self.fn.emit_jmp(15, skip)
        return skip

    def if_param_eq(self, param_local: int, val: int):
        skip = self.fn.new_label("skip_case")
        self.fn.push_local(param_local)
        self.fn.push_int(val)
        self.fn.emit(19, 4)  # '=='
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

    def battle_if_win(self, battle_id: int, result_local: int, can_escape: bool = False):
        """Chạy trận đánh battle_id: nếu thắng (result == 0) đi tiếp, nếu thua/chạy nhảy tới nhãn lose_lbl (tự xử lý Game Over nếu thua)."""
        after_win = self.fn.new_label("btl_end")
        lose_lbl = self.fn.new_label("btl_lose")
        self.fadeout(10)
        self.fn.call_expr("cmdEnterBattle_3", battle_id, None, can_escape)
        self.fn.store_local(result_local)
        self.fn.push_local(result_local)
        self.fn.push_int(0)
        self.fn.emit(19, 4)  # result == 0 (Victory!)
        self.fn.emit_jmp(15, lose_lbl)
        self.fadein(10)
        return lose_lbl, after_win

    def end_battle_branch(self, result_local: int, lose_lbl: str, after_win: str):
        self.fn.emit_jmp(16, after_win)
        self.fn.mark(lose_lbl)
        self.fadein(10)
        # Nếu result == 1 (toàn quân bị hạ) -> gọi cmdRestartGame_0; nếu rút chạy (2) -> lùi 1 bước an toàn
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


def make_script_shell(fchars: set, frame_size: int = 7):
    sb = CsScriptBuilder(allowed_chars=fchars)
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


# ==============================================================================
# XÂY DỰNG 15 BẢN ĐỒ (.SE) & 15 KỊCH BẢN (.CS) CHO CHIẾN DỊCH LINTON
# ==============================================================================
def build_linton_maps_and_scripts(se_entries: dict, fchars: set):
    new_ses = {}
    new_css = {}

    def clone_clean_map(src_name: str, tileset_override: list = None, keep_props: bool = True) -> dict:
        se = parse_se(se_entries[src_name])
        clear_se_triggers(se)
        se["ents"] = [e for e in se["ents"] if e["kind"] == 0]  # giữ lại vật cảnh tĩnh, xóa NPC/quái cũ
        for e in se["ents"]:
            e["extra"] = []
        if not keep_props:
            se["props"] = []
        if tileset_override is not None:
            se["tilesets"] = list(tileset_override)
        return se

    # --------------------------------------------------------------------------
    # 0. MAP 0179: CỔNG CHỌN CHẾ ĐỘ KHI BẤM "TRÒ CHƠI MỚI"
    # --------------------------------------------------------------------------
    se_179 = clone_clean_map("0108.se")
    set_se_rect_flag(se_179, 14, 14, 5, 5, 0)
    verify_se_reachability("0179.se", se_179, (16, 16), [])
    new_ses["0179.se"] = pack_se(se_179)

    sb, f_pre, f_aut, _, _, _ = make_script_shell(fchars, frame_size=6)
    e_pre, e_aut = StoryEmitter(f_pre), StoryEmitter(f_aut)
    e_pre.bgm("/0001.mid")
    e_pre.mask(10)

    e_aut.choose_into(
        "Chọn hành trình bắt đầu:",
        [
            "Từ Đầu (Chương 1 -> Linton)",
            "Phần Mới Linton (Siêu Cấp)",
            "Phần Mới Linton (Chuẩn RPG)",
        ],
        dst_local=0,
        cancelable=False,
    )
    # Nhánh 0: Chơi từ đầu Chương 1 (0032.se) và nối thẳng sang Linton khi hết Chương 6!
    sk0 = e_aut.if_param_eq(0, 0)
    e_aut.change_scene("/0032.se", 25, 8, 0)
    f_aut.ret(None)
    f_aut.mark(sk0)

    # Nhánh 2: Phần Mới Linton - Chế Độ Chuẩn Chiến Thuật RPG (ID 14, 15, 16)
    sk2 = e_aut.if_param_eq(0, 2)
    e_aut.set_flag(FLG_LINTON_STD_MODE, True)
    e_aut.append_char(14)  # Felix - NoBril Chuẩn Lv.20 (mở sẵn Tinh thần thứ 5: Thần Vũ!)
    e_aut.append_char(15)  # Karina - Venus Chuẩn Lv.20 (mở sẵn Tinh thần thứ 5: Nữ Thần!)
    e_aut.append_char(16)  # Shinbe - NoDargon Chuẩn Lv.20 (mở sẵn Tinh thần thứ 5: Hàng Long!)
    e_aut.give_money(65000)
    e_aut.give_goods(8, 1, 15)
    e_aut.give_goods(8, 2, 10)
    for cid in range(3, 8):
        e_aut.give_goods(8, cid, 8)
    e_aut.text_card("$A01PHẦN MỞ RỘNG:$NQUYẾT CHIẾN TINH HỆ LINTON$N(Chế độ Chuẩn Chiến Thuật)", 10, 20, 35)
    e_aut.change_scene("/0180.se", 11, 22, 0)
    f_aut.ret(None)
    f_aut.mark(sk2)

    # Mặc định / Nhánh 1: Phần Mới Linton - Chế Độ Siêu Cấp (ID 11, 12, 13)
    e_aut.set_flag(FLG_LINTON_STD_MODE, False)
    e_aut.append_char(11)  # Felix - NoBril Lam Hạch
    e_aut.append_char(12)  # Karina - Venus Lam Hạch
    e_aut.append_char(13)  # Shinbe - NoDargon Lam Hạch
    e_aut.give_money(300000)
    e_aut.give_goods(4, 44, 1)
    e_aut.give_goods(4, 45, 1)
    e_aut.give_goods(4, 46, 1)
    e_aut.give_goods(8, 1, 60)
    e_aut.give_goods(8, 2, 60)
    for cid in range(3, 8):
        e_aut.give_goods(8, cid, 25)
    e_aut.text_card("$A01PHẦN MỞ RỘNG:$NQUYẾT CHIẾN TINH HỆ LINTON$N(Chế độ Siêu Cấp Lam Hạch)", 10, 20, 35)
    e_aut.change_scene("/0180.se", 11, 22, 0)
    new_css["0179.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 1. MAP 0180: CHƯƠNG 7.1 - BÃI ĐÁP PHẾ TÍCH HÀNH TINH KRATOS
    # --------------------------------------------------------------------------
    se_180 = clone_clean_map("0157.se")
    set_se_rect_flag(se_180, 9, 22, 6, 2, 0)
    # Trigger 1 (flag=7): Cổng bắc dẫn vào Căn Cứ Ngầm Kháng Chiến Linton (/0181.se)
    set_se_rect_flag(se_180, 10, 7, 5, 2, 7)
    # Hòm Hộp Đen Ký Ức Số 1 tại (17, 17) - id=50
    add_se_anim_entity(se_180, 50, "/0052.ae", 0, 17, 17, interactable=True)
    # Cổng sáng dẫn tới Căn cứ tại (12, 8) - id=60
    add_se_anim_entity(se_180, 60, "/0077.ae", 2, 12, 8, interactable=False)
    verify_se_reachability("0180.se", se_180, (11, 22), [("chest_bb1", (17, 17)), ("to_hub", (12, 8))])
    new_ses["0180.se"] = pack_se(se_180)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0010.mid")
    ep.mask(0)
    ep.weather(3)  # Gió bão cát tiền đồn Kratos
    sk_bb1 = ep.if_flag(FLG_BLACKBOX_1, True)
    ep.remove_sprite(50)
    f_pre.mark(sk_bb1)

    ea.place("Tinh hệ Linton - Phế tích Kratos")
    sk_intro = ea.if_flag(FLG_KRATOS_INTRO, False)
    ea.shake(20)
    ea.flash()
    ea.say(31, "Khói lửa mù mịt quá... Mọi người không sao chứ?! Phi thuyền của tiến sĩ vừa tiến vào vành đai Linton đã bị pháo từ trường bắn ép hạ cánh!")
    ea.say(32, "Venus vẫn hoạt động tốt! Nhờ lớp giáp Lam Hạch của cô Ellen và Tiến sĩ J cải tiến nên cả ba máy đều mở khóa được Ô Tinh Thần thứ 5 rồi!")
    ea.say(33, "Coi chừng! Đội tuần tra tiên phong của Chiến Quốc Ma Thần đã bao vây bãi đáp rồi kìa! Khởi động giáp chiến ngay!")
    lose_l, end_l = ea.battle_if_win(100, result_local=1)
    ea.set_flag(FLG_KRATOS_INTRO, True)
    ea.say(303, "Xin khoan nổ súng! Tôi là Tư lệnh Quân Kháng Chiến Linton! Nhìn huy hiệu Thần Vũ kia... chẳng lẽ cậu là con trai của Chỉ huy Jack?!")
    ea.say(31, "Ông biết cha tôi sao?! Cha tôi đang bị Simon giam ở đâu tại Linton?!")
    ea.say(303, "Lưới pháo từ trường trên đỉnh Kratos đang khóa chặt bầu trời. Hãy tiến lên cửa hầm phía Bắc vào Căn Cứ Ngầm của chúng tôi, Tiến sĩ J và cô Ellen cũng vừa bắt được liên lạc tới đó!")
    ea.prompt("Tiến lên cửa hầm phía Bắc vào Căn Cứ Ngầm Linton (khám phá hòm tiếp tế bên phải)")
    ea.end_battle_branch(1, lose_l, end_l)
    f_aut.mark(sk_intro)

    # Cổng 1 -> Căn cứ ngầm 0181.se
    sk_s1 = es.if_param_eq(0, 1)
    es.change_scene("/0181.se", 27, 20, 0)
    f_scn.mark(sk_s1)

    # Tương tác Hòm 50: Hộp Đen Ký Ức Số 1
    sk_t50 = et.if_param_eq(0, 50)
    sk_alr = et.if_flag(FLG_BLACKBOX_1, False)
    et.say(32, "Khoan đã! Trong xác chiếc phi thuyền trinh sát bị bắn rơi này có tín hiệu định vị quen lắm... Là hộp đen phụ từ tàu của chú Rey!")
    et.say(33, "Chốt tuần tra của địch đang canh giữ mảnh xác tàu! Dọn sạch chúng để thu hồi hộp đen!")
    l1, e1 = et.battle_if_win(102, result_local=2)
    et.set_flag(FLG_BLACKBOX_1, True)
    et.remove_sprite(50)
    et.give_goods(9, 26, 1, "Thu hồi được Hộp Đen Ký Ức 1 của chú Rey!")
    et.give_goods(8, 2, 3, "Nhận được Siêu hợp kim *3")
    et.say(32, "Cháu sẽ mang về nhờ cô Ellen giải mã... Chú Rey, nhất định chú vẫn còn điều muốn nhắn lại cho chúng cháu!")
    et.end_battle_branch(2, l1, e1)
    f_trg.mark(sk_alr)
    f_trg.mark(sk_t50)
    new_css["0180.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 2. MAP 0181: CĂN CỨ NGẦM QUÂN KHÁNG CHIẾN LINTON (TRUNG TÂM CHỈ HUY 6 HÀNH TINH)
    # --------------------------------------------------------------------------
    se_181 = clone_clean_map("0131.se")
    set_se_rect_flag(se_181, 24, 18, 6, 4, 0)
    # Trigger 1 (flag=7) ở cửa dưới (26..28, 22..23) quay ra Phế tích Kratos (/0180.se)
    set_se_rect_flag(se_181, 26, 22, 3, 2, 7)
    # 5 NPC chức năng trong Căn Cứ Chỉ Huy (100% đặt trên hành lang đi bộ trung tâm y=12..16, đúng state gốc):
    add_se_anim_entity(se_181, 10, "/0048.ae", 1, 18, 12, interactable=True)  # Tư lệnh & Bàn Chiến Dịch Thiên Hà Linton
    add_se_anim_entity(se_181, 11, "/0267.ae", 2, 12, 14, interactable=True)  # Tiến sĩ Ellen (Giải mã 3 Hộp Đen, Hồ sơ mật & Đấu trường)
    add_se_anim_entity(se_181, 12, "/0048.ae", 0, 24, 14, interactable=True)  # Tiến sĩ J (Xưởng Cường Hóa 4 Chiến Giáp)
    add_se_anim_entity(se_181, 13, "/0267.ae", 1, 31, 14, interactable=True)  # Quân Nhu Vũ Khí Lam Hạch (Mua / Bán)
    add_se_anim_entity(se_181, 14, "/0267.ae", 2, 36, 14, interactable=True)  # Nghệ Nhân Rèn Cổ Vật Ars Tila (Đổi Pha Lê)
    verify_se_reachability(
        "0181.se", se_181, (27, 20),
        [("cmd_table", (18, 12)), ("ellen", (12, 14)), ("dr_j", (24, 14)), ("weapon_shop", (31, 14)), ("relic_forge", (36, 14)), ("exit", (27, 22))],
    )
    new_ses["0181.se"] = pack_se(se_181)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=8)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0004.mid")
    ep.mask(0)
    ep.weather(0)

    ea.place("Linton - Căn Cứ Ngầm Kháng Chiến")
    sk_h = ea.if_flag(FLG_HUB_INTRO, False)
    ea.set_flag(FLG_HUB_INTRO, True)
    ea.say(303, "Chào mừng tới Sở Chỉ Huy Ngầm Linton! Tiến sĩ J và Tiến sĩ Ellen đã kết nối thành công hệ thống hậu cần từ phi thuyền xuống đây.")
    ea.say(38, "Felix, Karina, Shinbe! Muốn tiến sâu vào đại bản doanh của Simon trên Plinton, trước hết các cháu phải đánh sập Pháo Đài Từ Trường của tên Gerrard trên hành tinh Kratos này!")
    ea.say(37, "Nếu trên đường chiến đấu các cháu tìm thấy các $C21Hộp Đen Ký Ức$C20 từ phi thuyền của Rey, hãy mang về đây cho cô giải mã nhé.")
    ea.prompt("Gặp Tư lệnh (giữa phòng) để chọn Chiến Khu xuất kích; bên trái là Ellen, bên phải là Tiến sĩ J & Quân nhu")
    f_aut.mark(sk_h)

    # Cửa dưới -> quay ra Bãi đáp Kratos 0180.se
    sk_s1 = es.if_param_eq(0, 1)
    es.change_scene("/0180.se", 12, 10, 2)
    f_scn.mark(sk_s1)

    # --- NPC 10: BÀN ĐIỀU HÀNH CHIẾN DỊCH TINH HỆ LINTON (6 CHIẾN KHU + HỒI KẾT / ĐẤU TRƯỜNG) ---
    sk_t10 = et.if_param_eq(0, 10)
    et.say(303, "Bản đồ Chiến Dịch Tinh Hệ Linton đã sẵn sàng. Hãy chọn mục tiêu xuất kích tiếp theo của Biệt Đội!")
    et.choose_into(
        "Chọn Chiến Khu Tinh Hệ Linton:",
        [
            "1. Pháo Đài Từ Trường Kratos",
            "2. Xưởng Đúc Lò Lửa Vulcan",
            "3. Pháo Đài Quỹ Đạo Aegis",
            "4. Hành Tinh Ngục Băng Niflheim",
            "5. Chiến Trường Plinton Prime",
            "6. Thánh Điện Cơ Thần Odin",
        ],
        dst_local=1,
        cancelable=True,
    )
    # Khu 0: Pháo đài Kratos (luôn mở)
    c0 = et.if_param_eq(1, 0)
    et.change_scene("/0182.se", 17, 31, 0)
    f_trg.ret(None)
    f_trg.mark(c0)

    # Khu 1: Vulcan (cần thắng Gerrard)
    c1 = et.if_param_eq(1, 1)
    g1 = et.if_flag(FLG_BOSS_GERRARD, True)
    et.change_scene("/0183.se", 11, 22, 0)
    f_trg.ret(None)
    f_trg.mark(g1)
    et.say(303, "Lưới pháo từ trường Kratos vẫn chưa bị phá! Hãy đánh bại Gerrard ở Khu 1 trước.")
    f_trg.ret(None)
    f_trg.mark(c1)

    # Khu 2: Aegis (cần thắng Normand)
    c2 = et.if_param_eq(1, 2)
    g2 = et.if_flag(FLG_BOSS_NORMAND, True)
    et.change_scene("/0185.se", 11, 36, 0)
    f_trg.ret(None)
    f_trg.mark(g2)
    et.say(303, "Cần chiếm Xưởng Đúc Vulcan và đánh bại tướng Normand ở Khu 2 trước khi bay lên quỹ đạo Aegis!")
    f_trg.ret(None)
    f_trg.mark(c2)

    # Khu 3: Ngục Băng Niflheim (cần thắng Guillian)
    c3 = et.if_param_eq(1, 3)
    g3 = et.if_flag(FLG_BOSS_GUILLIAN, True)
    et.change_scene("/0187.se", 11, 22, 0)
    f_trg.ret(None)
    f_trg.mark(g3)
    et.say(303, "Tọa độ nhà ngục giam Chỉ huy Jack đang bị Guillian khóa trên Trạm Quỹ Đạo Aegis (Khu 3)!")
    f_trg.ret(None)
    f_trg.mark(c3)

    # Khu 4: Plinton Prime (cần giải cứu Cha Jack)
    c4 = et.if_param_eq(1, 4)
    g4 = et.if_flag(FLG_JACK_JOINED, True)
    et.change_scene("/0189.se", 11, 36, 0)
    f_trg.ret(None)
    f_trg.mark(g4)
    et.say(303, "Hãy giải cứu Chỉ huy Jack tại Ngục Băng Niflheim (Khu 4) trước khi tổng tấn công Plinton Prime!")
    f_trg.ret(None)
    f_trg.mark(c4)

    # Khu 5: Thánh Điện Cơ Thần Odin (cần thắng Đô đốc Enoch)
    c5 = et.if_param_eq(1, 5)
    g5 = et.if_flag(FLG_BOSS_ENOCH, True)
    et.change_scene("/0191.se", 11, 36, 0)
    f_trg.ret(None)
    f_trg.mark(g5)
    et.say(303, "Hạm Đội Đen của Đô đốc Enoch đang chắn ngang quỹ đạo Plinton Prime (Khu 5). Phải đánh tan chúng trước!")
    f_trg.ret(None)
    f_trg.mark(c5)
    f_trg.mark(sk_t10)

    # --- NPC 11: TIẾN SĨ ELLEN (GIẢI MÃ 3 HỘP ĐEN, HỒ SƠ MẬT 20 NĂM & ĐẤU TRƯỜNG HUYỀN THOẠI) ---
    sk_t11 = et.if_param_eq(0, 11)
    et.choose_into(
        "Phòng Nghiên Cứu Tiến sĩ Ellen:",
        [
            "Giải mã Hộp Đen / Đấu Trường",
            "Hồ sơ tuyệt mật 20 năm (ZERO-MAX)",
            "Chẩn đoán trạng thái Chiến Giáp",
        ],
        dst_local=1,
    )
    # Nhánh phụ 1: Đọc Hồ Sơ Tuyệt Mật 20 năm kết nối ZERO -> MAX -> Linton
    sk_lore = et.if_param_eq(1, 1)
    et.say(37, "[Hồ sơ 1 - Năm 2295]: Tại hành tinh Emmara, Đô đốc Enoch bí mật ra lệnh kích nổ Tháp Ma Trận. Trung sĩ Hồng Ưng (Rey) và Lý Thế Long (Shinbe) bị cuốn vào khe nứt Trục Thời Gian.")
    et.say(37, "[Hồ sơ 2 - Năm 2315]: Mười năm sau khi trở về, Jack cùng vợ (mẹ của Felix) và Simon khởi động Kế hoạch U trên đảo Maya để nghiên cứu di tích Ars Tila - hậu duệ lưu vong của nền văn minh Emmara!")
    et.say(37, "[Hồ sơ 3 - Bí mật NoBril]: Phát hiện Enoch và Simon muốn đánh thức Cơ Thần Hủy Diệt Odin, mẹ của Felix đã giấu Khóa Cộng Hưởng gốc vào thẳng lõi NoBril trước khi mất tích ở Tinh Vân Babylon!")
    f_trg.ret(None)
    f_trg.mark(sk_lore)

    # Nhánh phụ 2: Chẩn đoán & Động viên tinh thần đội hình
    sk_diag = et.if_param_eq(1, 2)
    et.flash()
    et.say(37, "Cô đã hiệu chỉnh lại toàn bộ mạch đồng bộ Lam Hạch cho các cháu! Nhớ bấm phím Menu -> Tinh Thần để tận dụng Ô Tinh Thần Thức Tỉnh thứ 5 nhé!")
    et.say(33, "Hừ, có cô Ellen bảo dưỡng máy thì lão già này yên tâm càn quét cả cái Tinh Hệ Linton này rồi!")
    f_trg.ret(None)
    f_trg.mark(sk_diag)

    # Nhánh chính 0: Giải mã Hộp Đen / Đấu Trường Mô Phỏng Huyền Thoại
    sk_main_el = et.if_param_eq(1, 0)
    # Nếu đã giải mã đủ 3 Hộp Đen -> cho phép vào Đấu Trường Mô Phỏng Huyền Thoại 4v2 (Battle 117) sau khi đã cứu Jack!
    sk_dec_done = et.if_flag(FLG_ELLEN_DECODED_3, True)
    sk_jack_ok = et.if_flag(FLG_JACK_JOINED, True)
    et.say(37, "Dữ liệu chiến đấu đỉnh cao của Rey và hải tặc vương William III trong Hộp Đen đã được dựng thành Buồng Mô Phỏng Chiến Thuật. Các cháu có muốn thử sức đội hình 4 người không?")
    et.choose_into("Khiêu chiến Đấu Trường Huyền Thoại?", ["Khiêu chiến ngay!", "Để sau"], dst_local=2)
    sk_arena_go = et.if_param_eq(2, 0)
    la, ea_end = et.battle_if_win(117, result_local=3, can_escape=True)
    sk_ar_rpt = et.if_flag(FLG_TRUE_ARENA_WON, False)
    et.set_flag(FLG_TRUE_ARENA_WON, True)
    et.give_goods(4, 52, 1, "Nhận được thần khí: Thần Pháo Odin Lõi Lam!")
    et.give_goods(4, 57, 1, "Nhận được thần khí của Jack: Thánh Pháo Phượng Hoàng!")
    et.give_money(100000, "Thưởng hợp đồng Thợ Săn Cấp S+: 100.000 Vàng!")
    et.say(37, "Tuyệt vời quá... Cả bốn người các cháu thực sự đã vượt qua giới hạn cao nhất của thế hệ chúng ta rồi!")
    sk_ar_done = f_trg.new_label("arena_reward_done")
    f_trg.emit_jmp(16, sk_ar_done)
    f_trg.mark(sk_ar_rpt)
    et.give_goods(8, 2, 5, "Phá kỷ lục mô phỏng: Nhận được Siêu hợp kim *5!")
    et.give_money(50000, "Thưởng phá kỷ lục Buồng Mô Phỏng: 50.000 Vàng!")
    et.say(37, "Phong độ của cả bốn người vẫn đỉnh cao như vậy! Cô đã trích thêm Siêu hợp kim và quỹ thưởng cho đội rồi nhé!")
    f_trg.mark(sk_ar_done)
    et.end_battle_branch(3, la, ea_end)
    f_trg.mark(sk_arena_go)
    f_trg.ret(None)
    f_trg.mark(sk_jack_ok)
    et.say(37, "Cô đã dựng xong Buồng Mô Phỏng Chiến Thuật từ 3 Hộp Đen của Rey rồi! Hãy mau giải cứu anh Jack ở Ngục Băng Niflheim về đây để đủ đội hình 4 Chiến Giáp cùng khiêu chiến nhé!")
    f_trg.ret(None)
    f_trg.mark(sk_dec_done)

    # Kiểm tra đã gom đủ cả 3 Hộp Đen (FLG_BLACKBOX_1 & 2 & 3) chưa:
    b1 = et.if_flag(FLG_BLACKBOX_1, True)
    b2 = et.if_flag(FLG_BLACKBOX_2, True)
    b3 = et.if_flag(FLG_BLACKBOX_3, True)
    et.set_flag(FLG_ELLEN_DECODED_3, True)
    et.say(37, "Đủ cả 3 Hộp Đen Ký Ức của Rey rồi! Để cô ghép nối dải tần mã hóa ngay bây giờ...")
    et.flash()
    et.say(36, "[Băng ghi âm của Rey]: Ellen, Jack, Shinbe... và cả hai đứa nhỏ Karina, Felix nữa. Nếu mọi người nghe được đoạn băng này, nghĩa là chú đã phải dừng bước trước cửa ngõ Linton rồi...")
    et.say(36, "[Băng ghi âm của Rey]: Đừng buồn nhé Karina, con bé mít ướt! Chú đã ghi lại toàn bộ tần số phá giải Trường Hấp Dẫn từ trận Tháp Ma Trận 20 năm trước, kèm tọa độ mật Kế hoạch U mà mẹ của Felix từng liều mạng giấu khỏi tay Đô đốc Enoch!")
    et.say(32, "Ai... ai là con bé mít ướt chứ chú Rey đáng ghét!! Hu hu... Cháu nhất định sẽ mang Hồng Ưng Hiệu bay tới tận cuối bầu trời sao cho chú xem!")
    et.say(31, "Mẹ của cháu...?! Thì ra năm xưa mẹ đã giấu chìa khóa khắc chế Odin ngay trong buồng lái NoBril để bảo vệ hai cha con cháu!")
    et.give_goods(4, 51, 1, "Giải mã Hộp Đen hoàn tất: Nhận được Thánh Kiếm Ars Tila!")
    et.info("Đã mở khóa Kết Cục Chân Chính (True Ending) & Đấu Trường Mô Phỏng chỗ Tiến sĩ Ellen!")
    f_trg.ret(None)
    f_trg.mark(b3)
    f_trg.mark(b2)
    f_trg.mark(b1)
    et.say(37, "Hiện vẫn chưa đủ 3 Hộp Đen Ký Ức của Rey (nằm rải rác tại Kratos, xưởng đúc Vulcan và ngục băng Niflheim). Khi thu thập đủ cả 3, cô sẽ khôi phục được toàn bộ di ngôn cuối cùng của anh ấy!")
    f_trg.mark(sk_main_el)
    f_trg.mark(sk_t11)

    # --- NPC 12: TIẾN SĨ J (XƯỞNG CƯỜNG HÓA ĐẦY ĐỦ 4 CHIẾN GIÁP!) ---
    sk_t12 = et.if_param_eq(0, 12)
    et.say(38, "Xưởng Cường Hóa Lam Hạch đã sẵn sàng! Cháu muốn tinh chỉnh Chiến Giáp nào?")
    sk_4m = et.if_flag(FLG_JACK_JOINED, True)
    et.choose_into("Chọn Chiến Giáp cường hóa:", ["NoBril (Felix)", "Venus (Karina)", "NoDargon (Shinbe)", "Hồng Ưng (Jack)"], dst_local=1)
    for idx_m in range(4):
        cm = et.if_param_eq(1, idx_m)
        f_trg.call("cmdIncreaseMech_1", idx_m + 1)
        f_trg.ret(None)
        f_trg.mark(cm)
    f_trg.ret(None)
    f_trg.mark(sk_4m)
    # Khi Jack chưa gia nhập (Chương 7..9 -> 3 Mech):
    et.choose_into("Chọn Chiến Giáp cường hóa:", ["NoBril (Felix)", "Venus (Karina)", "NoDargon (Shinbe)"], dst_local=1)
    for idx_m in range(3):
        cm = et.if_param_eq(1, idx_m)
        f_trg.call("cmdIncreaseMech_1", idx_m + 1)
        f_trg.ret(None)
        f_trg.mark(cm)
    f_trg.mark(sk_t12)

    # --- NPC 13: QUÂN NHU VŨ KHÍ LAM HẠCH (MUA / BÁN THEO ĐÚNG CHẾ ĐỘ SIÊU CẤP / CHUẨN RPG) ---
    sk_t13 = et.if_param_eq(0, 13)
    et.say("Sĩ quan Quân nhu", "Kho vũ khí kháng chiến vừa nhập về loạt trang bị Lam Hạch và khoáng thạch quý hiếm!")
    et.choose_into("Giao dịch Quân nhu:", ["Mua trang bị", "Bán chiến lợi phẩm"], dst_local=1)
    sk_buy = et.if_param_eq(1, 0)
    sk_std_shop = et.if_flag(FLG_LINTON_STD_MODE, True)
    f_trg.call(
        "cmdBuyGoods_1",
        [[4, 53], [4, 54], [4, 55], [4, 56], [8, 1], [8, 2], [8, 3], [8, 4], [8, 5], [8, 6], [8, 7]],
    )
    f_trg.ret(None)
    f_trg.mark(sk_std_shop)
    f_trg.call(
        "cmdBuyGoods_1",
        [[4, 47], [4, 48], [4, 49], [4, 50], [8, 1], [8, 2], [8, 3], [8, 4], [8, 5], [8, 6], [8, 7]],
    )
    f_trg.ret(None)
    f_trg.mark(sk_buy)
    sk_sale = et.if_param_eq(1, 1)
    f_trg.call("cmdSaleGoods_0")
    f_trg.mark(sk_sale)
    f_trg.mark(sk_t13)

    # --- NPC 14: XƯỞNG RÈN CỔ VẬT ARS TILA (ĐỔI 5 MÀU PHA LÊ LẤY BỘ KIỆN TRUYỀN THUYẾT) ---
    sk_t14 = et.if_param_eq(0, 14)
    et.say("Nghệ nhân Ars Tila", "Đem Pha Lê tinh luyện tới đây, ta sẽ rèn cho các vị Động Cơ Lam Hạch, Giáp Thần Ars Tila và Chip Khóa Ngược Lượng Tử!")
    et.choose_into("Mở Xưởng Rèn Cổ Vật?", ["Rèn Cổ Vật ngay", "Để sau"], dst_local=1)
    sk_cvt = et.if_param_eq(1, 0)
    f_trg.call("cmdConvert_1", [[50, 8, 9], [51, 17, 18], [52, 46, 47]])
    f_trg.mark(sk_cvt)
    f_trg.mark(sk_t14)
    new_css["0181.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 3. MAP 0182: CHƯƠNG 7.2 - PHÁO ĐÀI TỪ TRƯỜNG KRATOS (PHÁ TỤ ĐIỆN & ĐẠI BOSS GERRARD)
    # --------------------------------------------------------------------------
    se_182 = clone_clean_map("0108.se")
    set_se_rect_flag(se_182, 15, 33, 5, 1, 7)  # Trigger 1: Cổng nam về Căn Cứ 0181.se
    add_se_anim_entity(se_182, 40, "/0029.ae", 2, 17, 21, interactable=True)  # Đội vệ binh từ trường
    add_se_anim_entity(se_182, 52, "/0064.ae", 2, 11, 17, interactable=True)  # Bảng điều khiển Tụ Điện Từ Trường!
    add_se_anim_entity(se_182, 41, "/0183.ae", 0, 17, 12, interactable=True)  # Chiến Giáp Khổng Lồ Gerrard Lam Hạch!
    verify_se_reachability("0182.se", se_182, (17, 31), [("guard", (17, 21)), ("capacitor", (11, 17)), ("gerrard", (17, 12)), ("exit", (17, 33))])
    new_ses["0182.se"] = pack_se(se_182)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0011.mid")
    ep.mask(0)
    s_g1 = ep.if_flag(FLG_KRATOS_GUARD, True); ep.remove_sprite(40); f_pre.mark(s_g1)
    s_g2 = ep.if_flag(FLG_BOSS_GERRARD, True); ep.remove_sprite(41); f_pre.mark(s_g2)
    s_g3 = ep.if_flag(FLG_KRATOS_SABOTAGE, True); ep.remove_sprite(52); f_pre.mark(s_g3)
    ea.place("Kratos - Pháo Đài Lưới Từ Trường")

    s_e1 = es.if_param_eq(0, 1); es.change_scene("/0181.se", 18, 14, 2); f_scn.mark(s_e1)

    t40 = et.if_param_eq(0, 40)
    et.say("Chỉ huy Vệ binh", "Bảo vệ tháp phát sóng từ trường! Không cho đám thợ săn phản loạn tiếp cận Chiến Giáp của Ngài Gerrard!")
    l, e = et.battle_if_win(101, 1)
    et.set_flag(FLG_KRATOS_GUARD, True)
    et.remove_sprite(40)
    et.give_goods(8, 1, 5, "Nhận được Hợp kim *5")
    et.say(31, "Khoan đã! Bên cánh trái (11, 17) có Trạm Tụ Điện Từ Trường đang bơm năng lượng cho lá chắn của Gerrard kìa!")
    et.end_battle_branch(1, l, e)
    f_trg.mark(t40)

    # Tương tác chiến thuật Trạm Tụ Điện Từ Trường (id=52): Lựa chọn phong cách phá hoại!
    t52 = et.if_param_eq(0, 52)
    sk_g52 = et.if_flag(FLG_KRATOS_GUARD, False)
    et.say(31, "Đội vệ binh lưới từ trường phía dưới vẫn đang khóa chặt khu vực này! Hãy tiêu diệt chúng trước!")
    f_trg.ret(None)
    f_trg.mark(sk_g52)
    sk_sab = et.if_flag(FLG_KRATOS_SABOTAGE, False)
    et.say(31, "Đây là trạm tụ điện cao áp nuôi lá chắn pháo đài của Gerrard! Chúng ta xử lý nó theo cách nào đây?")
    et.choose_into(
        "Chọn cách phá Tụ Điện Từ Trường:",
        ["Felix đấu nối đoản mạch ngầm", "Karina bắn tỉa nổ tung lõi tụ"],
        dst_local=2,
        cancelable=False,
    )
    sk_opt0 = et.if_param_eq(2, 0)
    et.say(31, "Nghề sửa máy ở xưởng Kelami của tớ phát huy tác dụng rồi... Đảo ngược cực tính cuộn cảm... Xong!")
    et.say(33, "Khà khà! Đúng là con nhà nòi của kỹ sư trưởng Jack, phá máy còn lẹ hơn sửa máy!")
    sk_sab_end = f_trg.new_label("sab_end")
    f_trg.emit_jmp(16, sk_sab_end)
    f_trg.mark(sk_opt0)
    et.say(32, "Mấy thứ dây nhợ rắc rối làm gì cho mệt! Ngắm chuẩn lõi năng lượng... Tiễn Ánh Sáng, khai hỏa!")
    et.say(33, "Ha ha ha! Đúng phong cách của Hồng Ưng truyền dạy, cứ nổ tung là hết chạy!")
    f_trg.mark(sk_sab_end)
    et.shake(22); et.flash()
    et.set_flag(FLG_KRATOS_SABOTAGE, True)
    et.remove_sprite(52)
    et.say(35, "[Tiếng gầm từ đỉnh tháp]: Lũ khốn kiếp nào vừa làm nổ tung trạm tụ điện pháo đài của ta thế hả?!")
    et.give_goods(8, 4, 5, "Thu được lõi năng lượng: Lam Thủy Tinh *5!")
    et.give_money(15000, "Thưởng phá hoại chiến thuật: 15.000 Vàng!")
    f_trg.mark(sk_sab)
    f_trg.mark(t52)

    t41 = et.if_param_eq(0, 41)
    sk_g41 = et.if_flag(FLG_KRATOS_GUARD, False)
    et.say(35, "Lũ chuột nhắt! Chưa bước qua nổi đội vệ binh từ trường của ta mà đòi thách đấu Gerrard này sao?!")
    f_trg.ret(None)
    f_trg.mark(sk_g41)
    sk_mad = et.if_flag(FLG_KRATOS_SABOTAGE, True)
    et.say(35, "Thằng nhóc Felix!! Đã mò tới Linton lại còn dám cho nổ trạm tụ điện của ta! Đừng tưởng cúp được nguồn phụ là thắng nổi Thiết Giáp Lam Hạch của Gerrard này!")
    sk_fight_g = f_trg.new_label("fight_gerrard")
    f_trg.emit_jmp(16, sk_fight_g)
    f_trg.mark(sk_mad)
    et.say(35, "Ha ha ha! Thằng nhóc Felix ở Kelami ngày nào giờ cũng mò được tới tận Linton cơ đấy! Nhưng trước Thiết Giáp Lam Hạch mới của ta, các ngươi chỉ là phế liệu!")
    f_trg.mark(sk_fight_g)
    et.say(31, "Gerrard! Món nợ ngươi đốt xưởng Kelami, bắt cóc cha ta và cô Ellen, hôm nay tính sổ một lượt luôn!")
    # Nếu đã phá Trạm Tụ Điện Từ Trường -> vào Trận 118 (mất 2 Thiết Giáp Từ Trường hộ vệ!), ngược lại đánh Trận 103 đầy đủ!
    sk_btl_full = et.if_flag(FLG_KRATOS_SABOTAGE, True)
    f_trg.fadeout_btl = None
    et.fadeout(10)
    f_trg.call_expr("cmdEnterBattle_3", 118, None, False)
    f_trg.store_local(1)
    sk_btl_chk = f_trg.new_label("gerrard_chk")
    f_trg.emit_jmp(16, sk_btl_chk)
    f_trg.mark(sk_btl_full)
    et.fadeout(10)
    f_trg.call_expr("cmdEnterBattle_3", 103, None, False)
    f_trg.store_local(1)
    f_trg.mark(sk_btl_chk)
    l = f_trg.new_label("g_lose")
    e = f_trg.new_label("g_end")
    f_trg.push_local(1)
    f_trg.push_int(0)
    f_trg.emit(19, 4)
    f_trg.emit_jmp(15, l)
    et.fadein(10)
    et.set_flag(FLG_BOSS_GERRARD, True)
    et.remove_sprite(41)
    et.flash()
    et.say(35, "Khụ... Không thể nào! Dù các ngươi có phá được lưới từ trường của ta... thì ở Xưởng Đúc Vulcan, Tướng Normand cũng đã treo xác máy Hồng Ưng của ông chú ngươi ngay trên lò luyện dung nham rồi! Ha ha...")
    et.say(32, "Cái gì?! Normand dám đem di vật Hồng Ưng Hiệu của chú Rey treo trên lò nấu thép sao?! Felix, chú Shinbe, chúng ta bay thẳng tới hành tinh Vulcan ngay lập tức!")
    et.give_money(35000, "Hợp đồng Thợ Săn Cấp S - Hạ Gerrard: Thưởng 35.000 Vàng!")
    et.prompt("Quay về Căn Cứ Ngầm Linton, mở Bàn Chiến Dịch xuất kích tới Khu 2: Xưởng Đúc Vulcan!")
    et.change_scene("/0181.se", 18, 14, 2)
    et.end_battle_branch(1, l, e)
    f_trg.mark(t41)
    new_css["0182.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 4. MAP 0183 & 0184: CHƯƠNG 8 - XƯỞNG ĐÚC LÒ LỬA VULCAN (BÁO THÙ NORMAND & LẤY HỒNG ƯNG HIỆU)
    # --------------------------------------------------------------------------
    se_183 = clone_clean_map("0157.se")
    set_se_rect_flag(se_183, 8, 23, 7, 1, 7)   # Trigger 1: Về Căn cứ 0181
    set_se_rect_flag(se_183, 10, 7, 5, 2, 8)   # Trigger 2: Vào Lò Phản Ứng Trung Tâm 0184
    add_se_anim_entity(se_183, 40, "/0029.ae", 2, 12, 14, interactable=True)  # Đội gác Vulcan
    add_se_anim_entity(se_183, 50, "/0052.ae", 0, 17, 17, interactable=True)  # Hộp Đen Ký Ức Số 2
    add_se_anim_entity(se_183, 60, "/0077.ae", 2, 12, 8, interactable=False)
    verify_se_reachability("0183.se", se_183, (11, 22), [("guard", (12, 14)), ("bb2", (17, 17)), ("to_core", (12, 8))])
    new_ses["0183.se"] = pack_se(se_183)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0008.mid")
    ep.mask(0)
    sg = ep.if_flag(FLG_VULCAN_GUARD, True); ep.remove_sprite(40); f_pre.mark(sg)
    sb2 = ep.if_flag(FLG_BLACKBOX_2, True); ep.remove_sprite(50); f_pre.mark(sb2)
    ea.place("Hành tinh Vulcan - Thung Lũng Lò Đúc")

    s1 = es.if_param_eq(0, 1); es.change_scene("/0181.se", 18, 14, 2); f_scn.mark(s1)
    s2 = es.if_param_eq(0, 2)
    sg_ok = es.if_flag(FLG_VULCAN_GUARD, True)
    es.change_scene("/0184.se", 17, 31, 0)
    f_scn.ret(None)
    f_scn.mark(sg_ok)
    es.backward()
    es.say(31, "Đội vệ binh chốt chặn vẫn đang khóa cổng vào lò phản ứng trung tâm! Hãy tiêu diệt chúng trước!")
    f_scn.mark(s2)

    t40 = et.if_param_eq(0, 40)
    et.say(33, "Nhìn đám Ma Thần Binh này xem... Buồng lái của chúng đều gắn Chip Khống Chế Thần Kinh! Y hệt công nghệ bẩn thỉu của tên Tiến sĩ Zoff mà ta và Rey từng chạm trán 20 năm trước!")
    l, e = et.battle_if_win(104, 1)
    et.set_flag(FLG_VULCAN_GUARD, True); et.remove_sprite(40)
    et.give_goods(8, 4, 4, "Nhận được Lam Thủy Tinh *4")
    et.end_battle_branch(1, l, e)
    f_trg.mark(t40)

    t50 = et.if_param_eq(0, 50)
    et.say(31, "Bên trong kho phế liệu xưởng đúc là bộ nhớ phụ bị tháo rời từ chính buồng lái Hồng Ưng Hiệu của chú Rey!")
    l, e = et.battle_if_win(105, 1)
    et.set_flag(FLG_BLACKBOX_2, True); et.remove_sprite(50)
    et.give_goods(9, 27, 1, "Thu hồi được Hộp Đen Ký Ức 2 của chú Rey!")
    et.give_goods(8, 7, 4, "Nhận được Tử Thủy Tinh *4")
    et.end_battle_branch(1, l, e)
    f_trg.mark(t50)
    new_css["0183.cs"] = finalize_script(sb)

    # 0184.se: Lò Phản Ứng Trung Tâm Vulcan - Đại Boss Normand & Cỗ máy Hồng Ưng Hiệu của chú Rey!
    se_184 = clone_clean_map("0108.se")
    set_se_rect_flag(se_184, 15, 33, 5, 1, 7)
    add_se_anim_entity(se_184, 42, "/0091.ae", 16, 17, 9, interactable=False)  # Khung máy Hồng Ưng Hiệu đỏ rực treo phía sau lò phản ứng!
    add_se_anim_entity(se_184, 41, "/0199.ae", 5, 17, 13, interactable=True)   # Trọng Giáp Chỉ Huy của Tướng Normand!
    verify_se_reachability("0184.se", se_184, (17, 31), [("normand", (17, 13)), ("exit", (17, 33))])
    new_ses["0184.se"] = pack_se(se_184)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0011.mid"); ep.mask(0)
    sn = ep.if_flag(FLG_BOSS_NORMAND, True); ep.remove_sprite(41); ep.remove_sprite(42); f_pre.mark(sn)
    ea.place("Vulcan - Lò Phản Ứng Trung Tâm")

    s1 = es.if_param_eq(0, 1); es.change_scene("/0183.se", 12, 10, 2); f_scn.mark(s1)

    t41 = et.if_param_eq(0, 41)
    et.say(32, "Nhìn phía sau hắn kìa!! Đúng là cỗ máy Hồng Ưng Hiệu màu đỏ của chú Rey đang bị xích ngay trước cửa lò phản ứng!!")
    et.say(39, "Ha ha ha! Con nhóc mắt tinh đấy! Chỉ 5 phút nữa thôi ta sẽ nấu chảy Hồng Ưng Hiệu thành phôi thép đúc pháo cho Quân đoàn Chiến Quốc Ma Thần! Còn các ngươi sẽ được chôn chung với nó!")
    et.say(33, "Normand... Bình thường lão già này hay đùa cợt thật, nhưng kẻ nào dám sỉ nhục chiến hữu sinh tử 20 năm của Lý Thế Long ta... KẺ ĐÓ PHẢI BỊ NGHIỀN THÀNH TRO BỤI!")
    et.say(32, "Venus - Mở khóa toàn bộ giới hạn hỏa lực! Đòi mạng cho chú Rey và giải cứu Hồng Ưng Hiệu!")
    l, e = et.battle_if_win(106, 1)
    et.set_flag(FLG_BOSS_NORMAND, True); et.remove_sprite(41); et.remove_sprite(42)
    et.shake(20); et.flash()
    et.say(39, "Không... không thể nào! Năng lượng Lam Hạch trên ba cỗ máy của chúng sao lại áp đảo cả chiến giáp chỉ huy của ta... Aaa!!")
    et.say(32, "Cắt xích thu hồi Hồng Ưng Hiệu thành công rồi! Chú Rey ơi... Chúng cháu đưa bạn chiến đấu của chú về nhà đây!")
    et.say(31, "Trên khoang chỉ huy của Normand có lộ trình tiếp vận tuyệt mật: Kẻ Đeo Mặt Nạ Guillian đang trấn giữ Trạm Quỹ Đạo Aegis để phong tỏa tọa độ nhà tù giam cha mình!")
    et.give_money(50000, "Hợp đồng Thợ Săn Cấp S - Hạ Normand & thu hồi Hồng Ưng Hiệu: 50.000 Vàng!")
    et.prompt("Quay về Căn Cứ Ngầm Linton, xuất kích tới Khu 3: Pháo Đài Quỹ Đạo Aegis!")
    et.change_scene("/0181.se", 18, 14, 2)
    et.end_battle_branch(1, l, e)
    f_trg.mark(t41)
    new_css["0184.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 5. MAP 0185 & 0186: CHƯƠNG 9 - PHÁO ĐÀI QUỸ ĐẠO AEGIS (ĐẠI BOSS GUILLIAN & CÚ TWIST SỐ 1)
    # --------------------------------------------------------------------------
    se_185 = clone_clean_map("0161.se")
    set_se_rect_flag(se_185, 9, 38, 5, 1, 7)  # Về 0181
    set_se_rect_flag(se_185, 7, 19, 7, 1, 8)  # Tới Đài chỉ huy Aegis 0186
    add_se_anim_entity(se_185, 40, "/0029.ae", 2, 10, 24, interactable=True)
    add_se_anim_entity(se_185, 60, "/0077.ae", 2, 10, 19, interactable=False)
    verify_se_reachability("0185.se", se_185, (11, 36), [("guard", (10, 24)), ("to_bridge", (10, 19)), ("exit", (11, 38))])
    new_ses["0185.se"] = pack_se(se_185)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0010.mid"); ep.mask(0)
    sg = ep.if_flag(FLG_AEGIS_GUARD, True); ep.remove_sprite(40); f_pre.mark(sg)
    ea.place("Trạm Quỹ Đạo Aegis - Hành Lang Chiến Thuật")
    s1 = es.if_param_eq(0, 1); es.change_scene("/0181.se", 18, 14, 2); f_scn.mark(s1)
    s2 = es.if_param_eq(0, 2)
    sg_ok = es.if_flag(FLG_AEGIS_GUARD, True)
    es.change_scene("/0186.se", 20, 32, 0)
    f_scn.ret(None)
    f_scn.mark(sg_ok)
    es.backward()
    es.say(31, "Đội cận vệ Ám Ảnh vẫn đang phong tỏa cửa vào Đài chỉ huy Aegis! Hãy đánh tan chúng trước!")
    f_scn.mark(s2)

    t40 = et.if_param_eq(0, 40)
    et.say("Đội Cận vệ Ám Ảnh", "Phía trước là Đài chỉ huy của Ngài Guillian! Mọi kẻ xâm nhập đều phải bỏ mạng!")
    l, e = et.battle_if_win(107, 1)
    et.set_flag(FLG_AEGIS_GUARD, True); et.remove_sprite(40)
    et.give_goods(8, 2, 5, "Nhận được Siêu hợp kim *5")
    et.end_battle_branch(1, l, e)
    f_trg.mark(t40)
    new_css["0185.cs"] = finalize_script(sb)

    # 0186.se: Đài Chỉ Huy Aegis - Đại Boss Guillian (Chiến giáp Ám Ảnh /0200.ae)
    se_186 = clone_clean_map("0083.se")
    set_se_rect_flag(se_186, 18, 34, 5, 1, 7)
    add_se_anim_entity(se_186, 41, "/0200.ae", 0, 20, 13, interactable=True)
    verify_se_reachability("0186.se", se_186, (20, 32), [("guillian", (20, 13)), ("exit", (20, 34))])
    new_ses["0186.se"] = pack_se(se_186)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0011.mid"); ep.mask(0)
    sg = ep.if_flag(FLG_BOSS_GUILLIAN, True); ep.remove_sprite(41); f_pre.mark(sg)
    ea.place("Aegis - Đài Chỉ Huy Trung Tâm")
    s1 = es.if_param_eq(0, 1); es.change_scene("/0185.se", 10, 21, 2); f_scn.mark(s1)

    t41 = et.if_param_eq(0, 41)
    et.say(41, "Ở nhà máy điện hạt nhân Orcon, chỉ một nhát chém của ta đã đánh gục cả hai đứa ngươi. Xem ra nhờ viên Tinh thể Lam Hạch dưới mỏ Maya mà các ngươi đã đủ tư cách làm đối thủ của ta rồi.")
    et.say(31, "Guillian! Hôm nay bọn ta sẽ rửa sạch thất bại ở Orcon và mở khóa tọa độ giam giữ cha ta!")
    l, e = et.battle_if_win(108, 1)
    et.set_flag(FLG_BOSS_GUILLIAN, True); et.remove_sprite(41)
    et.flash(); et.shake(20)
    et.say(41, "Khụ... Mặt nạ vỡ rồi sao... Ha ha ha, các ngươi ngây thơ tưởng Simon là trùm cuối giật dây cuộc chiến này ư?")
    et.say(33, "Khoan đã!! Vết sẹo và dấu ấn Đặc Vụ Ngầm Liên Bang dưới lớp mặt nạ kia... Ngươi chính là Kẻ Đeo Mặt Nạ từng tuồn công nghệ Chip Não cho Tiến sĩ Zoff ở rừng Rami 20 năm trước!!")
    et.say(41, "Trí nhớ tốt đấy, Lý Thế Long! Kẻ ra lệnh cho ta cài vào cạnh Simon để chờ thu hoạch Cơ Thần Odin không ai khác chính là... Tư lệnh tối cao Liên Bang, Đô đốc Enoch!! Cha ngươi đang bị nhốt dưới Ngục Băng Niflheim, nhưng trạm Aegis này sẽ tự hủy trong 30 giây nữa! Vĩnh biệt!")
    et.shake(24); et.flash()
    et.say(32, "Trạm vũ trụ đang nổ dây chuyền rồi! Felix, chú Shinbe, tớ tải xong tọa độ Niflheim rồi, rút nhanh lên phi thuyền thôi!!")
    et.give_money(60000, "Hợp đồng Thợ Săn Cấp S - Hạ Guillian & phá bẫy Aegis: 60.000 Vàng!")
    et.prompt("Âm mưu của Đô đốc Enoch đã bại lộ! Mau xuất kích tới Khu 4: Ngục Băng Niflheim cứu Cha Jack!")
    et.change_scene("/0181.se", 18, 14, 2)
    et.end_battle_branch(1, l, e)
    f_trg.mark(t41)
    new_css["0186.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 6. MAP 0187 & 0188: CHƯƠNG 10 - NGỤC BĂNG NIFLHEIM (TILESET BĂNG MỚI & GIẢI CỨU CHA JACK -> 4 MECH!)
    # --------------------------------------------------------------------------
    se_187 = clone_clean_map("0157.se", tileset_override=["/0470.ie", "/0026.ie"], keep_props=False)
    set_se_rect_flag(se_187, 8, 23, 7, 1, 7)
    set_se_rect_flag(se_187, 10, 7, 5, 2, 8)
    add_se_anim_entity(se_187, 40, "/0029.ae", 2, 12, 14, interactable=True)
    add_se_anim_entity(se_187, 50, "/0052.ae", 0, 17, 17, interactable=True)  # Hộp Đen Ký Ức 3 & Lõi Phi Tường
    add_se_anim_entity(se_187, 60, "/0077.ae", 2, 12, 8, interactable=False)
    verify_se_reachability("0187.se", se_187, (11, 22), [("guard", (12, 14)), ("bb3", (17, 17)), ("to_prison", (12, 8))])
    new_ses["0187.se"] = pack_se(se_187)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0009.mid"); ep.mask(0); ep.weather(2)  # Sương băng lạnh giá phủ kín 320x240!
    sg = ep.if_flag(FLG_NIFL_GUARD, True); ep.remove_sprite(40); f_pre.mark(sg)
    sb3 = ep.if_flag(FLG_BLACKBOX_3, True); ep.remove_sprite(50); f_pre.mark(sb3)
    ea.place("Hành tinh Băng Niflheim - Tuyết Vực")

    s1 = es.if_param_eq(0, 1); es.change_scene("/0181.se", 18, 14, 2); f_scn.mark(s1)
    s2 = es.if_param_eq(0, 2)
    sg_ok = es.if_flag(FLG_NIFL_GUARD, True)
    es.change_scene("/0188.se", 17, 31, 0)
    f_scn.ret(None)
    f_scn.mark(sg_ok)
    es.backward()
    es.say(31, "Đội hộ vệ băng Niflheim vẫn đang khóa chặt cửa hầm ngục! Hãy tiêu diệt chúng trước!")
    f_scn.mark(s2)

    t40 = et.if_param_eq(0, 40)
    et.say("Hộ Vệ Băng Niflheim", "Khu vực tuyệt mật giam giữ kỹ sư trưởng Jack! Xâm nhập đồng nghĩa với tử hình!")
    l, e = et.battle_if_win(109, 1)
    et.set_flag(FLG_NIFL_GUARD, True); et.remove_sprite(40)
    et.give_goods(8, 6, 5, "Nhận được Lục Thủy Tinh *5")
    et.end_battle_branch(1, l, e)
    f_trg.mark(t40)

    t50 = et.if_param_eq(0, 50)
    et.say(33, "Kho niêm phong dưới lớp băng này cất giữ kiện hàng bị Simon tịch thu từ hầm ngầm của Jack ở Kelami!")
    l, e = et.battle_if_win(110, 1)
    et.set_flag(FLG_BLACKBOX_3, True); et.remove_sprite(50)
    et.give_goods(9, 28, 1, "Thu hồi được Hộp Đen Ký Ức 3 (Hồ sơ Kế hoạch U)!")
    et.give_goods(9, 29, 1, "Thu hồi được Lõi Động Cơ Phi Tường Hiệu!")
    et.say(31, "Có cả Lõi Động Cơ của Phi Tường Hiệu và Hộp Đen thứ 3 rồi! Đem về cho cô Ellen chắc chắn sẽ giải mã được toàn bộ bí mật!")
    et.end_battle_branch(1, l, e)
    f_trg.mark(t50)
    new_css["0187.cs"] = finalize_script(sb)

    # 0188.se: Ngục Băng Ngầm Niflheim (Tileset Băng /0471.ie -> Giải cứu Cha Jack & Mở Đội Hình 4 Chiến Giáp!)
    se_188 = clone_clean_map("0108.se", tileset_override=["/0471.ie"], keep_props=False)
    set_se_rect_flag(se_188, 15, 33, 5, 1, 7)
    add_se_anim_entity(se_188, 41, "/0048.ae", 0, 17, 12, interactable=True)   # Chỉ huy Jack (/0048.ae state 0 chuẩn 100%)
    add_se_anim_entity(se_188, 42, "/0270.ae", 5, 20, 12, interactable=False)  # Chiến Giáp Hồng Ưng Lam Hạch mới tinh (state 5)!
    verify_se_reachability("0188.se", se_188, (17, 31), [("jack", (17, 12)), ("exit", (17, 33))])
    new_ses["0188.se"] = pack_se(se_188)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0006.mid"); ep.mask(0); ep.weather(2)
    sj = ep.if_flag(FLG_JACK_JOINED, True); ep.remove_sprite(41); ep.remove_sprite(42); f_pre.mark(sj)
    ea.place("Niflheim - Ngục Băng Ngầm")
    s1 = es.if_param_eq(0, 1); es.change_scene("/0187.se", 12, 10, 2); f_scn.mark(s1)

    t41 = et.if_param_eq(0, 41)
    et.say(31, "Cha!! Con phá được khóa từ ngục băng rồi! Cha có bị thương ở đâu không?!")
    et.say(34, "Felix?! Karina, cả Lý Thế Long nữa sao?! Nhìn con chững chạc trong bộ giáp phi công NoBril kìa... Con trai ta thật sự đã trưởng thành rồi!")
    et.say(33, "Trung úy Jack... bọn tôi đến hơi trễ. Hồng Ưng... cậu ấy đã lấy thân mình chắn đạn pháo dưới mỏ Maya để bảo vệ Ellen và bọn trẻ. Chúng tôi đã giành lại Hồng Ưng Hiệu của cậu ấy về đây cho anh rồi...")
    et.say(34, "...Rey, người anh em vào sinh ra tử của ta... Ngươi đã vất vả suốt 20 năm qua rồi. Hãy nhìn cho kỹ nhé: bọn ta sẽ không để sự hy sinh của ngươi uổng phí đâu!")
    et.say(34, "Suốt mấy tháng bị Simon giam lỏng ép hiệu chỉnh Cơ Thần Odin, cha đã giả vờ hợp tác để lén cấy một Chip Khóa Ngược Lượng Tử vào thẳng thần kinh trung ương của Odin!")
    et.flash()
    et.say(34, "Hơn nữa, cha đã hoàn tất sơ đồ dung hợp Tinh thể Lam Hạch vào buồng lái Hồng Ưng Hiệu! Hãy xem uy lực tái sinh của HỒNG ƯNG LAM HẠCH đây!")
    et.say(33, "Khà khà! Hai mươi năm kể từ chiến dịch hành tinh Emmara mới lại được sát cánh cùng Trung úy Jack đấy nhé! Đừng để bọn nhóc cười hai ông già chúng ta lụt nghề!")
    et.say(31, "Cha coi chừng theo không kịp tốc độ NoBril của con đấy nhé!")
    # Thêm Chiến Giáp thứ 4 của Cha Jack theo đúng chế độ (Chuẩn RPG = ID 17, Siêu Cấp = ID 10)!
    sk_std_j = et.if_flag(FLG_LINTON_STD_MODE, True)
    et.append_char(17)
    sk_done_j = f_trg.new_label("jack_added")
    f_trg.emit_jmp(16, sk_done_j)
    f_trg.mark(sk_std_j)
    et.append_char(10)
    f_trg.mark(sk_done_j)
    et.info("Chỉ huy Jack lái Hồng Ưng Lam Hạch gia nhập! Mở khóa ĐỘI HÌNH KIM CƯƠNG 4 CHIẾN GIÁP!")
    et.say(34, "Quân canh ngục Niflheim đã bao vây cửa hầm! Đội hình Kim Cương 4 Chiến Giáp - Mở khóa Tinh Thần Lam Hạch, xung phong!!")
    l, e = et.battle_if_win(111, 1)
    et.set_flag(FLG_JACK_JOINED, True); et.remove_sprite(41); et.remove_sprite(42)
    et.give_money(75000, "Phá vây Ngục Băng Niflheim với 4 Chiến Giáp: Thưởng 75.000 Vàng!")
    et.prompt("Đội hình 4 Chiến Giáp đã hoàn chỉnh! Về Căn Cứ cường hóa Hồng Ưng rồi tiến đánh Khu 5: Plinton Prime!")
    et.change_scene("/0181.se", 18, 14, 2)
    et.end_battle_branch(1, l, e)
    f_trg.mark(t41)
    new_css["0188.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 7. MAP 0189 & 0190: CHƯƠNG 11 - PLINTON PRIME (ĐÁNH SẬP HẠM ĐỘI ĐEN & ĐÔ ĐỐC ENOCH)
    # --------------------------------------------------------------------------
    se_189 = clone_clean_map("0161.se")
    set_se_rect_flag(se_189, 9, 38, 5, 1, 7)
    set_se_rect_flag(se_189, 7, 19, 7, 1, 8)
    add_se_anim_entity(se_189, 40, "/0029.ae", 2, 10, 24, interactable=True)
    add_se_anim_entity(se_189, 60, "/0077.ae", 2, 10, 19, interactable=False)
    verify_se_reachability("0189.se", se_189, (11, 36), [("guard", (10, 24)), ("to_enoch", (10, 19)), ("exit", (11, 38))])
    new_ses["0189.se"] = pack_se(se_189)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0010.mid"); ep.mask(0)
    sg = ep.if_flag(FLG_PLINTON_GUARD, True); ep.remove_sprite(40); f_pre.mark(sg)
    ea.place("Plinton Prime - Quỹ Đạo Tổng Bộ")
    s1 = es.if_param_eq(0, 1); es.change_scene("/0181.se", 18, 14, 2); f_scn.mark(s1)
    s2 = es.if_param_eq(0, 2)
    sg_ok = es.if_flag(FLG_PLINTON_GUARD, True)
    es.change_scene("/0190.se", 20, 32, 0)
    f_scn.ret(None)
    f_scn.mark(sg_ok)
    es.backward()
    es.say(34, "Tuyến phòng thủ tiền tiêu của Hạm Đội Đen vẫn đang khóa khoang đổ bộ lên soái hạm! Phá tan chúng trước!")
    f_scn.mark(s2)

    t40 = et.if_param_eq(0, 40)
    et.say(34, "Đó là Hạm Đội Đen trực thuộc Bộ Tư lệnh của Đô đốc Enoch! Hắn vừa nhảy không gian tới nã pháo phản kích cả Simon để cướp trắng Cơ Thần Odin!")
    l, e = et.battle_if_win(112, 1)
    et.set_flag(FLG_PLINTON_GUARD, True); et.remove_sprite(40)
    et.give_goods(8, 7, 5, "Nhận được Tử Thủy Tinh *5")
    et.end_battle_branch(1, l, e)
    f_trg.mark(t40)
    new_css["0189.cs"] = finalize_script(sb)

    # 0190.se: Soái Hạm Enoch - Đại Boss Đô Đốc Enoch (Chân dung gốc 0302.ae từ ZERO + Rig Soái Hạm /0273.ae!)
    se_190 = clone_clean_map("0083.se")
    set_se_rect_flag(se_190, 18, 34, 5, 1, 7)
    add_se_anim_entity(se_190, 41, "/0273.ae", 0, 20, 13, interactable=True)
    verify_se_reachability("0190.se", se_190, (20, 32), [("enoch", (20, 13)), ("exit", (20, 34))])
    new_ses["0190.se"] = pack_se(se_190)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0011.mid"); ep.mask(0)
    se_fl = ep.if_flag(FLG_BOSS_ENOCH, True); ep.remove_sprite(41); f_pre.mark(se_fl)
    ea.place("Soái Hạm Liên Bang - Đài Chỉ Huy Enoch")
    s1 = es.if_param_eq(0, 1); es.change_scene("/0189.se", 10, 21, 2); f_scn.mark(s1)

    t41 = et.if_param_eq(0, 41)
    et.say(302, "Trung úy Jack, Trung sĩ Lý Thế Long... Không ngờ từ chiến dịch Tháp Ma Trận 20 năm trước tới Kế hoạch U trên đảo Maya, hai quân cờ cũ kỹ các ngươi vẫn còn sống để ngáng đường ta!")
    et.say(33, "Đô đốc Enoch! Vì tham vọng độc bá ngân hà mà lão đẩy Rey và ta vào khe nứt Trục Thời Gian, rồi lại nuôi dưỡng Chiến Quốc Ma Thần của Simon làm cớ thâu tóm quân quyền Liên Bang!")
    et.say(34, "Enoch! Thiếu tướng Lincoln ở Orcon và Công tước Barton ở Lalibela đã phát sóng toàn bộ chứng cứ phản quốc của ông lên Hội Đồng Liên Bang rồi! Chịu sự phán quyết đi!")
    l, e = et.battle_if_win(113, 1)
    et.set_flag(FLG_BOSS_ENOCH, True); et.remove_sprite(41)
    et.shake(24); et.flash()
    et.say(302, "Không thể nào... Soái hạm tối tân nhất của Bộ Tư lệnh lại gục ngã trước 4 cỗ chiến giáp này sao?! Simon! Mau chi viện cho ta!!")
    et.flash(); et.shake(28)
    et.say(40, "[Tia đại pháo từ lòng đất Plinton bắn xuyên thủng soái hạm]: Ha ha ha!! Chi viện ư, Ngài Đô đốc đáng kính? Cảm ơn ông đã làm bia đỡ đạn cầm chân nhóm Jack giúp ta hoàn tất lễ thức tỉnh CƠ THẦN ODIN!! Giờ thì cút xuống địa ngục đi!")
    et.say(302, "Simon!! Thằng phản bội khốn kiếp... Aaaaa!!")
    et.say(31, "Một luồng xung kích vàng kim khổng lồ vừa phá toạc vỏ hành tinh Plinton, lộ ra Thánh Điện Ars Tila dưới lòng đất! Cha, chú Shinbe, Karina - trận quyết chiến cuối cùng đang đợi chúng ta!")
    et.give_money(90000, "Hợp đồng Thợ Săn Cấp S - Đánh sập Hạm Đội Đen Enoch: 90.000 Vàng!")
    et.prompt("Về Căn Cứ chuẩn bị kỹ lưỡng (giải mã đủ 3 Hộp Đen chỗ Ellen nếu có), rồi tiến vào Khu 6: Thánh Điện Cơ Thần Odin!")
    et.change_scene("/0181.se", 18, 14, 2)
    et.end_battle_branch(1, l, e)
    f_trg.mark(t41)
    new_css["0190.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 8. MAP 0191 & 0192: CHƯƠNG 12 - THÁNH ĐIỆN ARS TILA & TRÙM CUỐI CƠ THẦN ODIN 2 GIAI ĐOẠN!
    # --------------------------------------------------------------------------
    se_191 = clone_clean_map("0161.se", tileset_override=["/0472.ie"], keep_props=False)
    set_se_rect_flag(se_191, 9, 38, 5, 1, 7)
    set_se_rect_flag(se_191, 7, 19, 7, 1, 8)
    add_se_anim_entity(se_191, 40, "/0029.ae", 2, 10, 24, interactable=True)
    add_se_anim_entity(se_191, 60, "/0077.ae", 2, 10, 19, interactable=False)
    verify_se_reachability("0191.se", se_191, (11, 36), [("guard", (10, 24)), ("to_odin", (10, 19)), ("exit", (11, 38))])
    new_ses["0191.se"] = pack_se(se_191)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0008.mid"); ep.mask(0)
    sg = ep.if_flag(FLG_ARSTILA_GUARD, True); ep.remove_sprite(40); f_pre.mark(sg)
    ea.place("Thánh Điện Cổ Đại Ars Tila - Tiền Điện")
    s1 = es.if_param_eq(0, 1); es.change_scene("/0181.se", 18, 14, 2); f_scn.mark(s1)
    s2 = es.if_param_eq(0, 2)
    sg_ok = es.if_flag(FLG_ARSTILA_GUARD, True)
    es.change_scene("/0192.se", 20, 32, 0)
    f_scn.ret(None)
    f_scn.mark(sg_ok)
    es.backward()
    es.say(34, "Đội Thần Binh Ars Tila vẫn đang trấn giữ kết giới vào chính điện Cơ Thần Odin! Mở đường máu qua chúng trước!")
    f_scn.mark(s2)

    t40 = et.if_param_eq(0, 40)
    et.say(34, "Những Thần Binh Ars Tila bằng vàng kim này mang cấu trúc năng lượng y hệt tàn tích Emmara năm xưa! Mở đường tiến vào chính điện!")
    l, e = et.battle_if_win(114, 1)
    et.set_flag(FLG_ARSTILA_GUARD, True); et.remove_sprite(40)
    et.give_goods(8, 2, 10, "Nhận được Siêu hợp kim *10")
    et.end_battle_branch(1, l, e)
    f_trg.mark(t40)
    new_css["0191.cs"] = finalize_script(sb)

    # 0192.se: Chính Điện Cơ Thần Odin (Tileset Hoàng Kim Lam Hạch /0472.ie -> Đại Chiến Trùm Cuối 2 Giai Đoạn!)
    se_192 = clone_clean_map("0083.se", tileset_override=["/0472.ie"], keep_props=False)
    set_se_rect_flag(se_192, 18, 34, 5, 1, 7)
    add_se_anim_entity(se_192, 42, "/0274.ae", 0, 16, 13, interactable=False)  # Trụ Khiên Lam Hạch Cánh Trái
    add_se_anim_entity(se_192, 43, "/0274.ae", 0, 24, 13, interactable=False)  # Trụ Khiên Lam Hạch Cánh Phải
    add_se_anim_entity(se_192, 41, "/0271.ae", 0, 20, 12, interactable=True)   # CƠ THẦN ODIN KHỔNG LỒ GIỮA CHÍNH ĐIỆN!
    verify_se_reachability("0192.se", se_192, (20, 32), [("odin", (20, 12)), ("exit", (20, 34))])
    new_ses["0192.se"] = pack_se(se_192)

    sb, f_pre, f_aut, _, f_scn, f_trg = make_script_shell(fchars, frame_size=7)
    ep, ea, es, et = StoryEmitter(f_pre), StoryEmitter(f_aut), StoryEmitter(f_scn), StoryEmitter(f_trg)
    ep.bgm("/0011.mid"); ep.mask(0)
    ea.place("Thánh Điện Trung Tâm - Lõi Cơ Thần Odin")
    s1 = es.if_param_eq(0, 1); es.change_scene("/0191.se", 10, 21, 2); f_scn.mark(s1)

    t41 = et.if_param_eq(0, 41)
    et.say(40, "Jack! Người bạn học cũ xuất sắc nhất của ta! Nhìn lên ngai vàng Ars Tila kia đi - CƠ THẦN ODIN đã thức tỉnh trọn vẹn rồi! Mọi trật tự mục nát của cả Liên Bang lẫn Đế Chế sẽ bị xóa sổ dưới chân ta!")
    et.say(34, "Simon... Người bạn cùng ta thề nguyện dùng khoa học bảo vệ con người dưới mái trường của Tiến sĩ J đã chết từ 10 năm trước trên đảo Maya rồi! Hôm nay bọn ta sẽ đặt dấu chấm hết cho cơn điên của ngươi!")
    # GIAI ĐOẠN 1: CƠ THẦN ODIN + 2 TRỤ KHIÊN LAM HẠCH (Battle 115)
    l1, e1 = et.battle_if_win(115, 1)
    # CẮT CẢNH LỘT XÁC GIỮA TRẬN SANG GIAI ĐOẠN 2: THẦN HỦY DIỆT ODIN BẠO PHÁT!
    et.bgm("/0007.mid")
    et.shake(28); et.flash(); et.wait(300); et.flash()
    et.say(40, "KHÔNG ĐỜI NÀO TA CHỊU THUA!! Khóa Ngược Lượng Tử mà ngươi lén cấy vào Odin chỉ khóa được lớp vỏ ngoài thôi! Ta hiến tế chính sinh mạng này vào Lõi Tinh Thể Lam Hạch... HỢP NHẤT THÀNH THẦN HỦY DIỆT ODIN!!")
    et.say(33, "Nguy to rồi!! Trường Hấp Dẫn Ma Trận quanh người nó đang bóp nghẹt buồng lái cả 4 máy... Áp lực không gian y hệt vụ nổ Tháp Ma Trận 20 năm trước!!")
    et.flash()
    # Nhánh đối thoại đặc biệt khi đã thu thập đủ cả 3 Hộp Đen Ký Ức của chú Rey (hoặc đã giải mã chỗ Tiến sĩ Ellen)!
    bb_o1 = et.if_flag(FLG_BLACKBOX_1, True)
    bb_o2 = et.if_flag(FLG_BLACKBOX_2, True)
    bb_o3 = et.if_flag(FLG_BLACKBOX_3, True)
    et.say(31, "Khoan đã!! Mã khóa Kế hoạch U của mẹ để lại trong NoBril đang cộng hưởng trực tiếp với cả 3 Hộp Đen Ký Ức của chú Rey!!")
    et.say(36, "[Tiếng vọng từ Hộp Đen của Rey vang khắp 4 buồng lái]: ...Jack, Shinbe, Karina, Felix! Đừng lùi bước! Dồn toàn bộ Tinh Thần Thức Tỉnh thứ 5 vào một đòn duy nhất - XUYÊN THỦNG TRÁI TIM ODIN!!")
    et.say(32, "Chú Rey đang chiến đấu cùng cả 4 chúng ta!! Biệt Đội Siêu Robot - CỘNG HƯỞNG LAM HẠCH CỰC ĐẠI, KHAI HỎA!!")
    sk_odin_p2 = f_trg.new_label("odin_p2_go")
    f_trg.emit_jmp(16, sk_odin_p2)
    f_trg.mark(bb_o3)
    f_trg.mark(bb_o2)
    f_trg.mark(bb_o1)
    et.say(31, "Khoan đã!! Bảng điều khiển NoBril đang tự phát sáng... Mã khóa Kế hoạch U của mẹ để lại trong NoBril đang phá giải Trường Hấp Dẫn của Odin!!")
    et.say(34, "Đúng rồi Felix! Cộng hưởng Lõi Lam Hạch của cả 4 máy với Chip Khóa Ngược mà cha đã cấy vào Odin - DỒN TOÀN LỰC KHAI HỎA!!")
    f_trg.mark(sk_odin_p2)
    # GIAI ĐOẠN 2: THẦN HỦY DIỆT ODIN BẠO PHÁT (Battle 116)
    l2, e2 = et.battle_if_win(116, 2)
    et.set_flag(FLG_BOSS_ODIN, True)
    et.shake(30); et.flash()
    et.say(40, "Không... không thể nào... Sức mạnh tuyệt đối của Cơ Thần ngàn năm... lại bị đánh bại bởi sợi dây liên kết của lũ con người nhỏ bé sao... Jack... có lẽ năm xưa... ngươi đã đúng... Aaaaa!!")
    et.give_goods(9, 30, 1, "Nhận được Huân Chương Giải Phóng Tinh Hệ Linton!")
    et.text_card("$A01Cơ Thần Odin tan biến thành muôn vàn hạt sáng xanh...$NBóng tối bao trùm Tinh Hệ Linton suốt một thập kỷ đã khép lại!", 10, 20, 38)
    et.change_scene("/0193.se", 14, 15, 0)
    et.end_battle_branch(2, l2, e2)
    et.end_battle_branch(1, l1, e1)
    f_trg.mark(t41)
    new_css["0192.cs"] = finalize_script(sb)

    # --------------------------------------------------------------------------
    # 9. MAP 0193: ĐÀI TƯỞNG NIỆM HỒI KẾT (4 CHIẾN GIÁP TỀ TỰU) & TRUE ENDING -> DANH ĐỀ /0172.SE
    # --------------------------------------------------------------------------
    se_193 = clone_clean_map("0150.se")
    # Dàn đủ BỐN CHIẾN GIÁP HUYỀN THOẠI đứng sóng đôi trên đồi gió tưởng niệm chú Rey (đối xứng hoàn hảo với cuối Chương 6!):
    add_se_anim_entity(se_193, 71, "/0011.ae", 6, 9, 12, interactable=False)    # NoBril (Felix)
    add_se_anim_entity(se_193, 72, "/0192.ae", 6, 12, 13, interactable=False)   # Venus (Karina)
    add_se_anim_entity(se_193, 73, "/0270.ae", 5, 16, 13, interactable=False)   # Hồng Ưng Lam Hạch mới tinh (state 5, không khói!)
    add_se_anim_entity(se_193, 74, "/0191.ae", 6, 19, 12, interactable=False)   # NoDargon (Shinbe)
    verify_se_reachability("0193.se", se_193, (14, 15), [])
    new_ses["0193.se"] = pack_se(se_193)

    sb, f_pre, f_aut, _, _, _ = make_script_shell(fchars, frame_size=6)
    ep, ea = StoryEmitter(f_pre), StoryEmitter(f_aut)
    ep.bgm("/0002.mid"); ep.mask(0); ep.weather(0)

    ea.place("Atlan - Đồi Gió Tưởng Niệm Hồng Ưng")
    ea.wait(400)
    ea.say(34, "Rey... Cuộc chiến kéo dài suốt 20 năm từ Tháp Ma Trận cho tới Cơ Thần Odin, hôm nay cuối cùng đã khép lại thật rồi.")
    ea.say(32, "Chú Rey ơi! Cháu đã giữ đúng lời hứa với chú... Venus và Hồng Ưng Hiệu đã cùng nhau bảo vệ được hòa bình cho cả thiên hà rồi!")
    ea.say(33, "Hừ, tên ngốc đó chắc đang mỉm cười trên kia rồi. Từ nay ta có thể yên tâm uống rượu Rum mà không sợ cậu ta cằn nhằn nữa...")
    ea.say(37, "Cảm ơn tất cả mọi người... Cảm ơn anh, Rey.")
    ea.say(31, "Cha, cô Ellen, chú Shinbe, Karina! Chừng nào giữa các vì sao còn những kẻ uy hiếp người vô tội, Biệt Đội Siêu Robot của chúng ta sẽ còn tiếp tục cất cánh!")

    # Kiểm tra nhánh KẾT CỤC CHÂN CHÍNH (TRUE ENDING - khi đã thu thập đủ 3 Hộp Đen Ký Ức!)
    b_t1 = ea.if_flag(FLG_BLACKBOX_1, True)
    b_t2 = ea.if_flag(FLG_BLACKBOX_2, True)
    b_t3 = ea.if_flag(FLG_BLACKBOX_3, True)
    ea.flash()
    ea.text_card("$A01[KẾT CỤC CHÂN CHÍNH - TRUE ENDING]$NTín hiệu Hộp Đen Ký Ức hoàn chỉnh vang vọng giữa bầu trời sao...", 10, 18, 36)
    ea.say(37, "Jack, Felix! Nhìn sóng lượng tử trên máy dò của cô này! Khi lõi Cơ Thần Odin tan rã, dư chấn không gian từ Hệ Tinh Babylon vừa phản hồi lại một chuỗi tọa độ sống!")
    ea.say(34, "Chuỗi mã nhận diện đó... là khóa cá nhân năm xưa của mẹ Felix trong nhóm nghiên cứu Kế hoạch U! Bà ấy vẫn còn sống ở rìa Tinh Vân Babylon!")
    ea.say(31, "Thật sao hả cha?! Vậy thì trạm dừng tiếp theo của hai cha con mình và cả đội đã rõ rồi!")
    ea.text_card("$A01Bốn Chiến Giáp Lam Hạch lại rực sáng trên bầu trời...$NHuyền thoại về Biệt Đội Siêu Robot sẽ còn vang mãi giữa ngân hà!", 10, 18, 42)
    ea.change_scene("/0172.se", 13, 11, 0)
    f_aut.ret(None)
    f_aut.mark(b_t3)
    f_aut.mark(b_t2)
    f_aut.mark(b_t1)

    # Normal Ending card (khi chưa gom đủ 3 Hộp Đen -> gợi ý bí mật True Ending!)
    ea.text_card("$A01Hòa bình đã trở lại trên toàn Liên Bang và Đế Chế!$N(Gợi ý: Thu thập đủ 3 Hộp Đen Ký Ức của Rey để mở Kết Cục Chân Chính)", 10, 18, 42)
    ea.change_scene("/0172.se", 13, 11, 0)
    new_css["0193.cs"] = finalize_script(sb)

    return new_ses, new_css


if __name__ == "__main__":
    import zipfile
    from mf_codecs import ROOT, unpack_bin, load_font_charset
    m = zipfile.ZipFile(ROOT / "dist/part2-max/MAX-E72.jar")
    fchars = load_font_charset(m.read("font.bin"))
    se_map = unpack_bin(m.read("se.bin"))[1]
    ses, css = build_linton_maps_and_scripts(se_map, fchars)
    print(f"LINTON_CAMPAIGN_OK: {len(ses)} maps BFS-verified, {len(css)} scripts compiled cleanly!")
