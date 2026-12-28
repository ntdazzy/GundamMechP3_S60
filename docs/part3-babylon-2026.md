# Báo Cáo Bàn Giao Phần 3 Độc Lập (Bản Remaster Toàn Diện UX • Hiệu Năng • Đồ Họa • Âm Thanh 2026): `PHAN3-E72.jar`

## 1. Thông tin gói bàn giao & Bảo toàn 100% các bản trước

Phiên bản **Phần 3 Độc Lập — `"Biệt Đội Siêu Robot 3: Bí Ẩn Tinh Vân Babylon"`** thiết kế riêng cho **Nokia E72 (`320×240` ngang · `45 FPS` tối ưu phần cứng)** được đóng gói tại `dist/part3-babylon/PHAN3-E72.jar`, tách biệt hoàn toàn khóa lưu trữ RMS (`mechHunterP3` / `mechHunterP3_f`) và tên ứng dụng (`BĐSR 3 Babylon`) để **cài và chơi song song trên cùng máy E72** bên cạnh Phần 1 (`ZERO-E72.jar`) và Phần 2 Mở Rộng (`MAX-FULL-E72.jar`).

| Hạng mục | Thông số kỹ thuật |
|---|---|
| **JAR bàn giao Phần 3** | `dist/part3-babylon/PHAN3-E72.jar` (`3,311,111` byte) |
| **SHA-256 `PHAN3-E72.jar`** | `8a6f63e52211612dd608b755442e5bc316d06b003b54d2af09ba7e86bdaaa962` |
| **Nhịp khung hình & Âm thanh** | `45 FPS` (`22ms`/frame, D-Pad repeat `(8, 5)`) + Luồng âm thanh nền bất đồng bộ `d.class` (`22` khe cache `Player`) + `0` lệnh `System.gc()` (triệt tiêu cả `11` điểm trên `8` class) + Bộ đệm Scene Graph `c.a[1024]` |
| **Kiểm định Telemetry ARM11 E72** | `E72TelemetryVM.java` quét `34,655` frame xuyên suốt `14/14` kịch bản A-Z: tải CPU `1.55 ms/frame` (`7.0%`), Font Cache Hit `93.48%`, đỉnh `c.b = 96/1024`, trống `3,404 KB` ImageCache, **`0` lỗi hiển thị / logic** |
| **Font hiển thị trên Nokia E72** | Bộ chữ Pixel-Art Tiếng Việt `12px` chống dính chữ/số (`/font.bin` kerning `+1px` trên `45` glyph sát rìa, dấu cách `4px` + `y.class` bộ đệm LRU `128` ảnh ARGB + `FontSize = 12`) |
| **Tên hiển thị trên Nokia E72** | `MIDlet-Name: Biệt Đội Siêu Robot 3 Babylon` · `MIDlet-1: BĐSR 3 Babylon` |
| **Khóa lưu Save RMS độc lập** | `mechHunterP3` & `mechHunterP3_f` (`0%` xung đột với `ZERO` hay `MAX`) |
| **Tài nguyên đóng gói** | `579` tệp `.ie` · `280` tệp `.ae` · `130` bản đồ `.se` · `157` kịch bản `.cs` · `10` bảng `.te` · `20` hiệu ứng `.wav` · `5` nhạc nền `.mid` |
| **Bảo toàn SHA-256 bản trước** | `ZERO-E72.jar` (`7ab4159b...`), `MAX-E72.jar` (`6acdafa2...`), `MAX-FULL-E72.jar` (`6f4eb447...`) nguyên vẹn `100%` |

---

## 2. Tám Hạng Mục Đại Tu Toàn Diện Trải Nghiệm Chơi, Hiển Thị & Tối Ưu Phần Cứng Nokia E72

1. **Tối Ưu Triệt Để Hiệu Năng Phần Cứng Nokia E72 (Không Cắt Giảm Bất Kỳ Hiệu Ứng Đồ Họa Nào!):**
   - **Xóa sạch hiện tượng giật/khựng sau khi diệt địch, đóng menu & lưu/nạp RMS (`p3_engine_opt.py`):** Loại bỏ toàn bộ `11` lệnh ép thu gom rác đồng bộ `System.gc()` trên `8` class (`ao, t, as, ad, j, an, at, x`), nâng sức chứa hàng đợi lệnh vẽ Scene Graph `c.a` từ `256` lên `1024` khe, và cắt bỏ 2 lượt gọi hàm rỗng `adapter.cs` (`beforeUpdate_0` / `afterPaint_0`) tiết kiệm `90` lượt tra hàm VM/giây + `45` lượt quét lại 9 lớp vẽ/giây trên CPU ARM11.
   - **Luồng Âm Thanh Bất Đồng Bộ (`d.class` Async Audio Worker):** Toàn bộ thao tác giải mã và phát `.wav` / `.mid` được đẩy sang luồng nền riêng với bộ đệm `22` `Player` khởi tạo sẵn (`prefetch`), giúp luồng vẽ màn hình không bao giờ phải chờ MMAPI của Symbian S60v3.
   - **Bộ Đệm Chuỗi Chữ Đồ Họa LRU `128` Khe (`y.class`) & Loại Bỏ `createImage_2` Lặp Mỗi Khung Hình:** Nâng cấp `y.class` sang bộ đệm băm-LRU `128` ảnh chuỗi ARGB kết xuất sẵn (giảm `>95%` lời gọi `fillRect` mỗi khung hình) và đưa toàn bộ lệnh nạp khung VIP `/0591.ie`, `/0592.ie`, chữ số đỏ `/0599.ie` ra ngoài vòng lặp vẽ trong `menu.cs`, `increase.cs`, `rise.cs`, `shop.cs`, `fusion.cs`.
2. **Xử Lý Triệt Để 100% Lỗi Chữ/Số Dính Nhau, Tràn Khung & Vỡ Nhãn Giao Diện Cũ (`p3_bitmap_font.py` + `p3_ui_typography_and_biomes.py`):**
   - Mở rộng khoảng cách ký tự (`kerning +1px`) cho toàn bộ `45` ký tự/chữ số sát mép trong `font.bin` và nới rộng khoảng trắng `' '` lên `4px`.
   - Đồng bộ `FontSize = 12` trong cả `config.cs` lẫn `edition.cs` để mọi khung văn bản `cols=36` (`216px`) nằm gọn tuyệt đối trong bảng Hologram `236px` (`0309.ie`), xóa sạch lỗi tràn lề phải và tràn đáy `5` Tinh Thần (`showSkill_0`: `y=74, dy=18`).
   - Tách khoảng cách cột số `HP` / `SP` (`+122/+132 → +136/+144`) và `LV.` (`+45/+69 → +55/+79`) trong `menu.cs`, `'x' → ' x'` (`+80 → +84`) trong `increase.cs`, `'x' → ' x'` cùng cột số lượng vật phẩm rơi (`+105 → +124`) trong `battle.cs::showBonus_1`, lề phải lời thoại `ScreenW - 28` chống chạm mũi tên `/0088.ae`, và chống chồng hộp thông báo liên tiếp trong `cmdShowInfo_1` / `showInfo_1`.
   - Vẽ mới hoàn toàn **19 tấm nhãn UI Tiếng Việt `.ie`** (`0365.ie` menu tiêu đề sắc nét, `0038.ie` hộp chiêu thức `CÔNG / SP / CHÍNH XÁC`, `0057.ie`, `0303.ie`, `0304.ie`, `0312.ie`, `0453.ie`, `0500.ie`...) + làm lại **Hộp tên chiêu thức nổi giữa trận (`drawActionName_0`)** nền Sapphire viền Vàng Hoàng Kim chữ viền đen 4 hướng sắc nét + bổ sung Sổ Tay Tân Thủ A-Z Tiếng Việt trong `Hướng dẫn` / `Giới thiệu` (`text.cs`) và phím tắt `Phím 7` mở nhanh Radar GPS nhiệm vụ.
3. **Đánh Dấu Chữ & Số Màu Đỏ Thẫm Trực Quan Cho Mọi Vật Phẩm / Tài Nguyên Bị Thiếu:**
   - **Cửa Hàng Quân Nhu (`shop.cs::buyGoods_0`):** Món đồ nào có giá vượt số Vàng hiện có sẽ chuyển **cả tên vật phẩm sang Đỏ Thẫm (`color 23`) lẫn giá tiền sang chữ số Đỏ (`/0599.ie`)**.
   - **Cải Tiến Khung Gầm (`increase.cs`):** Chi phí Vàng thiếu, từng dòng khoáng thạch/pha lê yêu cầu bị thiếu và nguyên liệu đang có bằng `0` dưới thanh đáy đều tự động chuyển sang **Đỏ Thẫm (`color 23`)**.
   - **Tiến Hóa Vũ Khí (`rise.cs`), Hợp Dung Pha Lê (`fusion.cs`) & Đài Rèn Cổ Vật (`shop.cs::convert_0`):** Mọi cột Pha Lê chưa đủ số lượng yêu cầu (hoặc `< 3` viên ở Lò Hợp Dung) và tên Bộ Kiện chưa đủ Pha Lê rèn đều nổi bật bằng **Đỏ Thẫm (`color 23` + `/0599.ie`)**.
   - **Hộp Chiêu Thức & Lệnh Chiến Đấu (`battle.cs`):** Kỹ năng vũ khí không đủ `SP`, lệnh `Quá Tải` / `Tinh thần` chưa đủ năng lượng hoặc `Rút lui` trong trận Boss đều hiển thị màu **Đỏ Thẫm (`color 31 = 0xFF4848`)**.
   - **Xưởng Bản Vẽ Tiến sĩ J, Lò Đột Phá, Quầy Huy Hiệu Ellen, Tháp Thử Thách & Khoang Skin Gundam:** Mọi dòng lựa chọn chưa đủ Bản Vẽ / Huy Hiệu / Lõi Skin / chưa mở tầng đều tự động tô **Đỏ Thẫm** ngay trong danh sách chọn.
4. **Luôn Hiển Thị Nhiệm Vụ Hiện Tại Góc Trên Màn Hình + Bảng Tên NPC / Công Trình Bay Trên Đầu (`drawExploreHud_0`):**
   - Góc trên bên trái màn hình bản đồ luôn hiển thị cố định mục tiêu hiện tại (`★ NV: ...`) rõ nét, không còn bị trôi khuất như dải chữ chạy cũ.
   - Toàn bộ NPC, Xưởng Cơ Khí, Quân Nhu, Trạm Radar, Mỏ Khoáng, Rương Nhật Ký và Đại Boss trên cả 15 bản đồ đều có **bảng tên bay lơ lửng ngay trên đầu** di chuyển mượt theo camera (tự ẩn gọn khi mở hội thoại, cửa hàng hoặc menu).
5. **Nhịp Độ Tân Thủ LV.1 → Đại Sư Mượt Mà & Sát Thương Cân Bằng Chuẩn RPG Cổ Điển:**
   - Gộp thành một chiến dịch RPG thống nhất (bỏ bảng hỏi 2 chế độ gây rối lúc đầu game), khởi đầu ở **Cấp 1 Tân Thủ** (`Bá Vương Hiệu`: `640 HP, 95 Công, 62 Giáp`) trên **Boong Tập Huấn Soái Hạm (`0120.se`)** với bài đấu tập nhẹ nhàng cùng `Drone Tập Huấn` (`Battle 199`) và mở khóa từng tính năng theo tiến độ thực chiến.
   - Chiêu mộ đồng đội tuần tự theo cốt truyện: `1 máy (Bá Vương - Mở màn)` → `2 máy (+NoBril - Chương 1)` → `3 máy (+Phi Tường - Chương 2 Ur-Nammu)` → `4 máy (+Venus đủ Đội Kim Cương - Chương 3 Emmara)` → `6 máy (+Nodragon & Hồng Ưng - Chương 4 Borsippa)` → `7 máy (+Thiên Vũ Seraph - Tầng 3 Tháp Thử Thách)`.
   - Gỡ bỏ hoàn toàn hệ số nhân `x3` sát thương cũ và xóa toàn bộ chỉ số `+30.000 Công` thừa trong `0004.te`; xây dựng trọn vẹn **cây tiến hóa vũ khí 5 Đời (`Đời 1 → 5`, `102 → 530 Công`)** cho đủ cả 7 Chiến Giáp.
6. **15 Bản Đồ Khám Phá Kiến Trúc Độc Nhất + 8 Hệ Sinh Thái Hành Tinh (`Biomes`):**
   - `15/15` bản đồ (`0120..0134.se`) sử dụng **15 bố cục địa hình `.se` hoàn toàn khác nhau** (`0` phòng lặp lại), kết hợp biến đổi đồng bộ cả `tilesets`, `overlays` lẫn `imgs` (`/0601..0702.ie`) cho 8 môi trường: *Boong Soái Hạm Sapphire, Vành Đai Thiên Thạch, Hải Cảng Citadel, Sa Mạc Đỏ Ur-Nammu, Rừng Tinh Thể Ngọc Lục Bảo Emmara, Sông Băng Borsippa, Tâm Bão Lượng Tử Tháp Babel, và Thánh Điện Hoàng Kim Marduk* (áp dụng đồng bộ cho cả 8 lưới chiến thuật `0109..0116.se`).
7. **20 Hiệu Ứng Âm Thanh `.wav` (Hoạt Cảnh Tung Chiêu 3 Pha) & 5 Bản Nhạc Nền `.mid`:**
   - Hoạt cảnh chiến đấu trong `fight.cs` phát đầy đủ 3 lớp âm thanh theo từng động tác: **Pha 1 Nạp năng lượng / Cut-In (`/sfx_charge.wav` / `/sfx_ult.wav`) → Pha 2 Phản lực lao tới (`/sfx_boost.wav`) → Pha 3 Khai hỏa đúng hệ vũ khí (`/sfx_slash.wav`, `/sfx_gatling.wav`, `/sfx_missile.wav`, `/sfx_laser.wav`, `/sfx_cannon.wav`, `/sfx_beam_heavy.wav`) → Pha Va chạm Né đòn (`/sfx_dodge.wav`) / Trúng đòn (`/sfx_hit.wav`) / Nổ tung (`/sfx_boom.wav`)**, cùng âm thanh bộ đàm `/sfx_radio.wav`, Tinh thần `/sfx_spirit.wav` và điều hướng `/sfx_cursor.wav` / `/sfx_cancel.wav`.
8. **Kiểm Định & Vá Triệt Để 100% Khung Xương Hoạt Cảnh Chiến Đấu (`fight.cs` / `.ae`) & Tâm Ngắm Bàn Cờ Chiến Thuật (`0009.ae` / `ani_aimer`):**
   - Khôi phục đầy đủ `st[1..2]` (`prepare=0` & `attack=1` opcode `3`) từ cặp `st[10]/st[9]` gốc cho `0011.ae` (`NoBril` — khắc phục triệt để lỗi treo hoạt cảnh khi dùng `Quang Vũ Trảm`, `Thánh Kiếm Lượng Tử 00` và `Thánh Kiếm Marduk` không bấm `QUA >>`) và đồng bộ `0305.ae` (`st[3..4]`), kèm kiểm định tự động 100% tổ hợp `23` khung đồng minh + `7` Skin Gundam VIP + `127` khung địch + `126` vũ khí ngay trong `verify_phan3_jar`.
   - Chuẩn hóa điểm neo `(ox = -1, oy = -1/0)` trong `ae_rig_builder.py::build_sd_token_4frame_ie` khớp tuyệt đối hệ quy chiếu `0009.ae` (`dx = -11, dy = -26`), triệt tiêu hoàn toàn độ lệch kép `(-12px, -24px)` giữa sprite `25×27`, bóng chân `/0012.ie`, thanh máu trên đầu (`y - 31`) và hồng tâm khóa mục tiêu đỏ `ani_aimer` (`/0074.ae`) cho toàn bộ Boss/Chiến Giáp mới & 7 Skin Gundam VIP (kèm chốt kiểm định tọa độ tự động trong `verify_phan3_jar`).

---

## 3. Lệnh Dựng Từ Mã Nguồn & Chép Sang Máy Nokia E72

```powershell
python -B src\part3-babylon\build_part3.py
powershell -ExecutionPolicy Bypass -File src\part3-babylon\push_e72.ps1
```
