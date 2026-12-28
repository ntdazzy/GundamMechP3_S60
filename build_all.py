# -*- coding: utf-8 -*-
"""
Trình dựng tổng hợp toàn bộ Tam Bộ Khúc Biệt Đội Siêu Robot (Symbian S60v3 • Nokia E72 • 320x240):
  - Part 1: dist/part1-zero/ZERO-E72.jar
  - Part 2: dist/part2-max/MAX-E72.jar & dist/part2-max/MAX-FULL-E72.jar
  - Part 3: dist/part3-babylon/PHAN3-E72.jar
"""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

EXPECTED_FINAL_JARS = [
    ("Part 1 - ZERO", ROOT / "dist/part1-zero/ZERO-E72.jar", "7ab4159ba35f90ab57fbe77dc9e4376b5719d5803cdd90da0d9fbb212e9403b7"),
    ("Part 2 - MAX Base", ROOT / "dist/part2-max/MAX-E72.jar", "6acdafa2cb490ea2dcd70de8a8a418ff3dd1545fbb6d994a01264de64ad53eb4"),
    ("Part 2 - MAX Linton", ROOT / "dist/part2-max/MAX-FULL-E72.jar", "6f4eb4472758c97a7eb8bbe9a0202b997ac7d512984be8c492eda9a83739122d"),
    ("Part 3 - Babylon 2026", ROOT / "dist/part3-babylon/PHAN3-E72.jar", "8a6f63e52211612dd608b755442e5bc316d06b003b54d2af09ba7e86bdaaa962"),
]

BUILD_STEPS = [
    ("Part 1 (ZERO)", ROOT / "src/part1-zero/build_part1.py"),
    ("Part 2 (MAX + Linton)", ROOT / "src/part2-max/build_part2.py"),
    ("Part 3 (Babylon 2026)", ROOT / "src/part3-babylon/build_part3.py"),
]


def main():
    for title, script in BUILD_STEPS:
        print(f"==> Building {title}: {script.relative_to(ROOT)}")
        subprocess.run([sys.executable, "-B", str(script)], cwd=str(ROOT), check=True)

    print("\n==> Verifying final release JARs (SHA-256):")
    for label, jar_path, expected_sha in EXPECTED_FINAL_JARS:
        assert jar_path.exists(), f"Missing output JAR: {jar_path}"
        actual_sha = sha256(jar_path.read_bytes()).hexdigest()
        assert actual_sha == expected_sha, f"{label} SHA-256 mismatch: {actual_sha} != {expected_sha}"
        print(f"  [OK] {label:22s} | {jar_path.relative_to(ROOT)} ({jar_path.stat().st_size:,} bytes) | {actual_sha[:16]}...")

    print("\nALL_3_PARTS_BUILT_AND_VERIFIED_OK")


if __name__ == "__main__":
    main()
