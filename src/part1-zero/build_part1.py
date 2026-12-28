# -*- coding: utf-8 -*-
"""
Trình dựng Phần 1 (Nokia E72 • Symbian S60v3 • 320x240):
  Output: dist/part1-zero/ZERO-E72.jar (Biệt Đội Siêu Robot ZERO 320x240 chuẩn V3)
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_DIR = HERE.parent / "common"
for p in (HERE, COMMON_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from v3_remaster_core import build_widescreen_remaster
from zero_text import patch_y_class, patch_c_class, build_al_class

BASE_ZERO_JAR = ROOT / "base" / "zero-base-320x240.jar"
BASE_ZERO_SHA256 = "d73e55dda6a26732887c21dfc3541986612c95eca4825e9af78688fd9f6185b0"
OUT_JAR = ROOT / "dist" / "part1-zero" / "ZERO-E72.jar"
EXPECTED_ZERO_E72_SHA256 = "7ab4159ba35f90ab57fbe77dc9e4376b5719d5803cdd90da0d9fbb212e9403b7"


def build_part1_zero() -> dict:
    def _zero_classes(zf, src_path):
        patched_y = patch_y_class(zf.read("y.class"))
        return {
            "y.class": patched_y,
            "c.class": patch_c_class(zf.read("c.class")),
            "al.class": build_al_class(patched_y, src_path),
        }

    return build_widescreen_remaster(
        game="ZERO",
        src_jar=BASE_ZERO_JAR,
        expected_src_sha256=BASE_ZERO_SHA256,
        dest_jar=OUT_JAR,
        vn_patches_path=HERE / "vn_patches.json",
        class_overrides_fn=_zero_classes,
        expected_dest_sha256=EXPECTED_ZERO_E72_SHA256,
    )


if __name__ == "__main__":
    res = build_part1_zero()
    print("BUILD_PART1_OK:", res)
