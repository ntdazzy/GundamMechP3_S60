# Biệt Đội Siêu Robot — Tam Bộ Khúc Symbian S60v3 (`320×240` Nokia E72)

Bộ mã nguồn biên dịch, tối ưu bytecode J2ME `CLDC-1.1 / MIDP-2.0` và các gói cài đặt `.jar` hoàn chỉnh cho **3 Phần** của dòng game chiến thuật theo lượt **Biệt Đội Siêu Robot (Mech Hunter Trilogy)** thiết kế riêng cho màn hình ngang nguyên bản **`320×240`** trên **Nokia E72 (Symbian S60v3 FP2)**.

Tất cả các bản phát hành trong `dist/` đều sử dụng khóa lưu trữ `RecordStore (RMS)` tách biệt hoàn toàn để cài đặt và chơi song song trên cùng một máy Nokia E72 mà không đụng độ dữ liệu Save.

---

## 1. Gói Cài Đặt Hoàn Chỉnh (`dist/`)

| Phần | Tên phiên bản | Tệp `.jar` phát hành | Dung lượng | Khóa RMS | SHA-256 |
|---|---|---|---:|---|---|
| **Part 1** | Biệt Đội Siêu Robot ZERO (`320×240` V3) | `dist/part1-zero/ZERO-E72.jar` | `1,830,075 B` | `mechzero` | `7ab4159ba35f90ab...` |
| **Part 2** | Biệt Đội Siêu Robot MAX (`320×240` V3) | `dist/part2-max/MAX-E72.jar` | `1,847,968 B` | `mechmax` | `6acdafa2cb490ea2...` |
| **Part 2+** | MAX Mở Rộng Full: *Quyết Chiến Tinh Hệ Linton* (Chương 7–12) | `dist/part2-max/MAX-FULL-E72.jar` | `1,955,630 B` | `mechmax` | `6f4eb4472758c97a...` |
| **Part 3** | Biệt Đội Siêu Robot 3: *Bí Ẩn Tinh Vân Babylon* (2026 Remastered • `45 FPS`) | `dist/part3-babylon/PHAN3-E72.jar` | `3,311,111 B` | `mechHunterP3` | `8a6f63e52211612d...` |

---

## 2. Cấu Trúc Mã Nguồn (`src/`)

```text
GundamMechP3_S60/
├── build_all.py                          # Dựng & kiểm định SHA-256 trọn bộ Part 1 -> Part 2 -> Part 3
├── base/                                 # ROM nền đầu vào để tái tạo bit-for-bit Part 1 & Part 2
│   ├── zero-base-320x240.jar
│   └── max-base-320x240.jar
├── src/
│   ├── common/                           # SDK J2ME S60v3 / CLDC-1.1 dùng chung
│   │   ├── maxbin.py                     # Đóng/mở gói archive nhị phân (cs.bin, ae.bin, te.bin, se.bin)
│   │   ├── max_cs_codec.py               # Bộ mã hóa/giải mã tập lệnh Script VM 16-bit (.cs)
│   │   ├── mf_codecs.py                  # Codec .te / .se / .ie + trình phát bytecode CsScriptBuilder
│   │   ├── symbolic_patcher.py           # Bộ vá bytecode biểu tượng tự động dịch đích nhảy PC
│   │   ├── cldc11_compiler.py            # Trình hạ cấp Java 8 -> J2ME CLDC 1.1 (v47.0 StackMap)
│   │   ├── menu_assets.py                # Bộ khung UI 320x240 & vá bảng chuỗi .te dùng chung
│   │   ├── v3_remaster_core.py           # Lõi chuyển hệ màn hình ngang 320x240 cho Part 1 & Part 2
│   │   └── lib/j2me-midp20-stubs.jar     # Header API J2ME MIDP-2.0 / MMAPI phục vụ javac
│   ├── part1-zero/                       # [PART 1] Biệt Đội Siêu Robot ZERO (320x240)
│   │   ├── build_part1.py                # Xuất dist/part1-zero/ZERO-E72.jar
│   │   ├── zero_text.py                  # Bộ chữ tỷ lệ thật & ngắt dòng tiếng Việt (y, c, al.class)
│   │   ├── vn_patches.json               # 2,421 chuỗi Việt hóa biên tập chuẩn cho ZERO
│   │   └── push_e72.ps1                  # Chép & đối chiếu SHA-256 hai chiều lên Nokia E72
│   ├── part2-max/                        # [PART 2] Biệt Đội Siêu Robot MAX & Mở Rộng Tinh Hệ Linton
│   │   ├── build_part2.py                # Xuất MAX-E72.jar & MAX-FULL-E72.jar
│   │   ├── max_text.py                   # Ngắt dòng U.class, khóa miễn phí cq.class, tối ưu GC & MrAn.b
│   │   ├── assets_and_data.py             # Đội hình 4 Chiến Giáp, Hồng Ưng, Tinh Thần thứ 5 Cấp 20
│   │   ├── linton_campaign.py            # Bản đồ & kịch bản Chương 7-12 (Tinh Hệ Linton)
│   │   ├── vn_patches.json               # 678 chuỗi Việt hóa biên tập chuẩn cho MAX
│   │   └── push_e72.ps1                  # Chép MAX-FULL-E72.jar lên Nokia E72
│   └── part3-babylon/                    # [PART 3] Biệt Đội Siêu Robot 3: Bí Ẩn Tinh Vân Babylon (2026)
│       ├── build_part3.py                # Xuất dist/part3-babylon/PHAN3-E72.jar + kiểm định CFG 341 hàm
│       ├── babylon_campaign.py           # 15 bản đồ khám phá kiến trúc độc nhất (0120..0134.se) & cốt truyện A-Z
│       ├── p3_assets.py                  # 7 Chiến Giáp điều khiển được, 28 trận chiến thuật, vũ khí 5 đời
│       ├── p3_remaster_2026.py           # Giao diện Hologram 2026, viền tướng VIP 5 bậc, 7 Skin Gundam mới
│       ├── p3_ui_typography_and_biomes.py# 19 tấm nhãn UI Tiếng Việt sắc nét & 8 hệ sinh thái hành tinh
│       ├── p3_bitmap_font.py             # Font Pixel-Art Tiếng Việt 12px (/font.bin) + LRU cache 128 khe
│       ├── p3_engine_opt.py              # Tối ưu ARM11 E72: Async Audio d.class, xóa 11 lệnh System.gc(), c.a[1024]
│       ├── p3_audio_2026.py              # 20 hiệu ứng âm thanh .wav đa pha & 5 bản nhạc nền .mid
│       ├── ae_rig_builder.py             # Trình tạo khung xương hoạt ảnh Chiến Giáp đa khung hình (.ae/.ie)
│       ├── assets/                       # Nguồn sprite & poster Pixel-Art 2026 của Phần 3
│       └── push_e72.ps1                  # Chép PHAN3-E72.jar lên Nokia E72
├── dist/                                 # Các gói .jar hoàn chỉnh sẵn sàng cài đặt lên máy E72
├── tests/                                # Máy ảo hiển thị trực tiếp Nokia E72 & Kiểm thử chụp Full A-Z
│   ├── LiveE72Viewer.java                # Cửa sổ GUI 320x240 phóng 3x Pixel-Art + Telemetry Scene Graph 9 lớp
│   └── test_atoz_review.py               # Chạy live review chụp 40 ảnh A-Z (HTML dashboard) & chế độ --play
└── docs/                                 # Tài liệu kỹ thuật chi tiết từng Phần
    ├── part1-zero-v3.md
    ├── part2-max-linton.md
    └── part3-babylon-2026.md
```

---

## 3. Yêu Cầu Môi Trường & Lệnh Biên Dịch

- **Python**: `3.10+` kèm thư viện `Pillow` (`pip install Pillow`)
- **Java JDK**: `JDK 8+` (`javac` có sẵn trong `PATH`)

### Dựng lại toàn bộ cả 3 Phần (kiểm định khớp 100% SHA-256)
```powershell
python -B build_all.py
```

### Dựng riêng từng Phần
```powershell
python -B src\part1-zero\build_part1.py
python -B src\part2-max\build_part2.py
python -B src\part3-babylon\build_part3.py
```

### Đẩy trực tiếp gói `.jar` sang máy Nokia E72 qua cáp USB
```powershell
powershell -ExecutionPolicy Bypass -File src\part1-zero\push_e72.ps1
powershell -ExecutionPolicy Bypass -File src\part2-max\push_e72.ps1
powershell -ExecutionPolicy Bypass -File src\part3-babylon\push_e72.ps1
```

---

## 4. Chạy Hiển Thị Trực Tiếp Trên PC & Kiểm Thử Chụp Full A-Z (`tests/`)

### Chạy Live Test A-Z (hiển thị trực tiếp cửa sổ game + chụp 40 ảnh `320×240` & mở bảng Review HTML)
```powershell
python -B tests\test_atoz_review.py
```
- Mở cửa sổ máy ảo **Nokia E72 (`320×240` phóng `3x` Nearest-Neighbor = `960×720`)** kèm thanh thông số thời gian thực (`FPS`, tải CPU `ARM11`, hàng đợi vẽ `c.b/1024`, Nhiệm vụ, Vàng, Đội hình) và quét tự động 9 lớp Scene Graph (`c.c[1..9]`) bắt lỗi tràn khung/đè chữ/thiếu ký tự.
- Xuất trọn bộ **40 ảnh chụp màn hình `320×240`** từ Khởi động → Tân Thủ → 6 Xưởng Nhanh → 6 Tab Menu VIP/`[THẦN]` → Quá Tải & Cut-In Tất Sát Kỹ → 5 Hành Tinh → Tháp Thử Thách → Đoàn Viên & Danh Đề vào `review/phan3-atoz/shots/` và tự mở bảng đối chiếu `review/phan3-atoz/index.html` (hỗ trợ zoom `1x / 2x / 3x`).

### Mở cửa sổ chơi trực tiếp bằng bàn phím PC (lưu Save RMS thật)
```powershell
python -B tests\test_atoz_review.py --play          # Chơi Phần 3: Babylon (2026 Remastered)
python -B tests\test_atoz_review.py --play part2    # Chơi Phần 2: MAX Mở Rộng Tinh Hệ Linton
python -B tests\test_atoz_review.py --play part1    # Chơi Phần 1: ZERO (320x240 V3)
```
- **Phím điều khiển**: `Mũi tên / WASD` = D-Pad 4 hướng • `Enter / Space` = Phím Giữa (`-5`) • `Q / F1` = Phím Mềm Trái (`-6`) • `E / Esc / F2` = Phím Mềm Phải (`-7`) • `0–9` = Bàn phím số E72 (`Phím 7` bật nhanh Radar GPS nhiệm vụ) • `F12` = Chụp nhanh ảnh PNG `320×240`.
