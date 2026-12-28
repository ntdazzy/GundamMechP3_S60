# -*- coding: utf-8 -*-
"""Bộ vá bytecode biểu tượng cho kịch bản 16-bit .cs (tự động cập nhật 100% đích nhảy PC)."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from max_cs_codec import enc_ins, enc_jump
from mf_codecs import sanitize_for_max_font

JUMP_OPS = (15, 16, 17, 24, 25)


class SymbolicPatcher:
    """Chuyển mảng lệnh 16-bit của 1 hàm .cs sang danh sách nhãn PC_0..PC_N để chèn/sửa an toàn tuyệt đối."""
    def __init__(self, sc: dict, fn_name: str, allowed_chars: set = None):
        self.sc = sc
        self.fi = sc["functions"].index(fn_name)
        self.fn_name = fn_name
        self.allowed_chars = allowed_chars
        self.sa = sc["str_arrays"][self.fi]
        self.ia = sc["int_arrays"][self.fi]
        orig_h = sc["short_arrays"][self.fi]

        self.stream = []
        for pc, raw_ins in enumerate(orig_h):
            self.stream.append(("LBL", f"PC_{pc}"))
            op = raw_ins & 0x1F
            if op in JUMP_OPS:
                target = (raw_ins & 0xFFFF) >> 5
                self.stream.append(("ORIG_JMP", pc, op, f"PC_{target}"))
            else:
                self.stream.append(("ORIG_INS", pc, raw_ins))
        self.stream.append(("LBL", f"PC_{len(orig_h)}"))

    def str_id(self, s: str) -> int:
        if self.allowed_chars is not None and any(ord(c) > 127 or c in "=–“”’‘" for c in s):
            s = sanitize_for_max_font(s, self.allowed_chars)
        if s not in self.sc["strings"]:
            self.sc["strings"].append(s)
        if s not in self.sa:
            self.sa.append(s)
        return self.sa.index(s)

    def int_id(self, v: int) -> int:
        if v not in self.ia:
            self.ia.append(v)
        return self.ia.index(v)

    def ins(self, op: int, arg: int = 0):
        return ("INS", enc_ins(op, arg))

    def push_int(self, v: int):
        if -1024 <= v <= 1023:
            return self.ins(2, v)
        return self.ins(3, self.int_id(v))

    def push_str(self, s: str):
        return self.ins(4, self.str_id(s))

    def push_bool(self, b: bool):
        return self.ins(1, 1 if b else 0)

    def push_null(self):
        return self.ins(10, 0)

    def jmp(self, op: int, label: str):
        return ("JMP", op, label)

    def lbl(self, label: str):
        return ("LBL", label)

    def _find_pc_ins_idx(self, pc: int) -> int:
        for i, tok in enumerate(self.stream):
            if tok[0] in ("ORIG_INS", "ORIG_JMP") and tok[1] == pc:
                return i
        raise KeyError(f"{self.fn_name}: không tìm thấy lệnh gốc PC_{pc} (có thể đã bị thay thế trước đó)")

    def replace_at_pc(self, pc: int, new_items: list):
        """Thay thế đúng 1 lệnh gốc tại PC_{pc} bằng danh sách new_items (bất kể đã insert_before_pc hay chưa)."""
        ins_idx = self._find_pc_ins_idx(pc)
        self.stream[ins_idx : ins_idx + 1] = new_items

    def replace_pc_range(self, pc_start: int, pc_end_inclusive: int, new_items: list):
        """Thay thế dải lệnh gốc liên tiếp PC_{pc_start} .. PC_{pc_end_inclusive} bằng new_items."""
        i0 = self._find_pc_ins_idx(pc_start)
        i1 = self._find_pc_ins_idx(pc_end_inclusive)
        assert i0 <= i1
        self.stream[i0 : i1 + 1] = new_items

    def insert_before_pc(self, pc: int, new_items: list, after_label: bool = True):
        """
        Chèn new_items ngay trước lệnh gốc tại PC_{pc}.
        - after_label=True : đặt sau nhãn PC_{pc} -> các lệnh nhảy cũ tới PC_{pc} sẽ đi vào khối mới trước rồi rơi xuống lệnh gốc.
        - after_label=False: đặt trước nhãn PC_{pc} -> các lệnh nhảy cũ tới PC_{pc} vẫn nhảy thẳng vào lệnh gốc.
        """
        lbl_idx = self.stream.index(("LBL", f"PC_{pc}"))
        pos = lbl_idx + 1 if after_label else lbl_idx
        self.stream[pos:pos] = new_items

    def commit(self):
        labels = {}
        pc_count = 0
        for tok in self.stream:
            if tok[0] == "LBL":
                labels[tok[1]] = pc_count
            else:
                pc_count += 1
        assert pc_count < 2048, f"{self.fn_name}: vượt ngưỡng 2048 lệnh ({pc_count})"

        out_h = []
        for tok in self.stream:
            kind = tok[0]
            if kind == "LBL":
                continue
            elif kind == "INS":
                out_h.append(tok[1])
            elif kind == "ORIG_INS":
                out_h.append(tok[2])
            elif kind == "JMP":
                _, op, target_lbl = tok
                assert target_lbl in labels, f"{self.fn_name}: thiếu nhãn {target_lbl}"
                out_h.append(enc_jump(op, labels[target_lbl]))
            elif kind == "ORIG_JMP":
                _, _, op, target_lbl = tok
                assert target_lbl in labels, f"{self.fn_name}: thiếu nhãn {target_lbl}"
                out_h.append(enc_jump(op, labels[target_lbl]))
            else:
                raise ValueError(tok)
        self.sc["short_arrays"][self.fi] = out_h


# ==============================================================================
# 5 BẢN VÁ SCRIPT HỆ THỐNG CỐT LÕI
# ==============================================================================
