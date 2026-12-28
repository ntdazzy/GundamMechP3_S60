# Báo Cáo Bàn Giao Bản Mở Rộng `MAX-FULL-E72.jar` (`320×240` Nokia E72-1)

## 1. Gói cài đặt bàn giao & Toàn vẹn tệp gốc

Bản mở rộng **Kiểu 1 — `MAX Mở Rộng Full` ("Quyết Chiến Tinh Hệ Linton")** cho **Nokia E72-1 (Symbian S60v3 FP2 · Màn hình ngang nguyên bản `320×240`)** được đóng gói độc lập tại `dist/part2-max/MAX-FULL-E72.jar`, bảo toàn nguyên vẹn 100% toàn bộ các bản JAR trước đó (`output/`, `output/E72-thu/`, `output/E72-v2/`, `output/E72-v3/`).

| Hạng mục | Thông số kỹ thuật |
|---|---|
| **JAR nền tảng** | `dist/part2-max/MAX-E72.jar` (`SHA-256: bfd4cb6a0d32664f2a141fefd88d5453f63f5afee3520e75a055ac2b7b00bad2`) |
| **Nguồn Pixel Art liên thông** | `dist/part1-zero/ZERO-E72.jar` (`SHA-256: 7ab4159ba35f90ab57fbe77dc9e4376b5719d5803cdd90da0d9fbb212e9403b7`) |
| **JAR bàn giao mới** | `dist/part2-max/MAX-FULL-E72.jar` (`1,955,621` byte) |
| **SHA-256 bản bàn giao** | `d2043adb64817a9926a3e188fd9d618f881c6de51fcd5a320e9f07f7fff0c4c3` |
| **Quy mô gói nhị phân** | `272` mục `ae.bin` · `10` bảng `te.bin` · `164` bản đồ `se.bin` · `186` kịch bản `cs.bin` (mọi mục `< 32,767` byte chuẩn signed-short) |
| **Phong cách đồ họa** | **100% Pixel Art gốc `1:1` của `ZERO` + `MAX` (NPC.studio)** — không pha ảnh ngoài, không kéo giãn |
| **Thanh toán SMS** | Khóa cứng miễn phí `0` đồng (`cq.class` + `story.cs::cmdPayment_3`), không bao giờ gửi tin nhắn thật trên SIM |

---

## 2. Hai cách vào Phần Mở Rộng Tinh Hệ Linton (Kiểu 1)

1. **Chơi nối tiếp liền mạch từ cuối Chương 6 (`0150.cs` → `/0180.se`):**
   - Khi phá đảo Chương 6, thay vì dừng ở dòng chữ kết thúc dang dở của hãng gốc, game phát thẻ chuyển chương **"PHẦN MỞ RỘNG TIẾP NỐI: QUYẾT CHIẾN TINH HỆ LINTON"** rồi bay thẳng tới **Phế tích Kratos (`/0180.se`)**.
   - **Giữ nguyên 100% dữ liệu file Save** của người chơi (toàn bộ Vàng, Hợp kim, Vật phẩm và chỉ số đã cường hóa — kể cả khi đã đập Hợp kim vượt ngưỡng `30.000` HP), đồng thời tự động cộng hưởng Lõi Lam Hạch cho 3 Chiến Giáp (`NoBril`, `Venus`, `NoDargon`), mở khóa **Ô Tinh Thần Cấp 20 thứ 5** và tặng kèm bộ **Vũ khí Lam Hạch (`47..49`) + Cổ vật Ars Tila (`50..51`)**.
2. **Vào thẳng Phần Mới ngay từ Menu "Trò chơi mới" (`0179.se` / `0179.cs`):**
   - Bấm **"Trò chơi mới"** sẽ mở bảng chọn 3 chế độ rộng `274×130`:
     - **`Từ Đầu (Chương 1 -> Linton)`**: Chơi trọn vẹn từ Chương 1 xuyên suốt hết Chương 12 (Hồi kết Linton).
     - **`Phần Mới Linton (Siêu Cấp)`**: Nhảy thẳng vào Chương 7 tại Tinh hệ Linton với đội hình Cấp 20 Siêu Cấp Mod (`Công 32.767`, `300.000` Vàng) để thưởng thức cốt truyện và đại chiến Boss hoành tráng.
     - **`Phần Mới Linton (Chuẩn RPG)`**: Nhảy thẳng vào Chương 7 với hệ thống chỉ số cân bằng chiến thuật RPG (`HP 12.800–16.800`, `Công 8.200–9.400`, cửa hàng Quân nhu bán riêng kho vũ khí `Chuẩn RPG` `53..56`, bật cờ `FLG_LINTON_STD_MODE = 610` cân chỉnh sát thương vũ khí thường `x3` mà vẫn giữ các Thần Khí cuối game `51, 52, 57` tăng tiến mượt mà không gây vỡ cân bằng 1 đòn hạ trùm).

---

## 3. Các tính năng hãng gốc bỏ dở đã được khai mở trọn vẹn

1. **Đội hình Kim Cương 4 Chiến Giáp cùng xuất trận (`battle.cs`, `menu.cs`, `increase.cs`, `0300.ie`, `0270.ae`):**
   - Mở rộng mảng tọa độ xuất trận trong `battle.cs::appendBattleRole_0` lên 4 vị trí Kim Cương `[(6,13), (4,15), (8,15), (6,17)]`.
   - Khi giải cứu **Chỉ huy Jack** tại Ngục Băng Niflheim, Jack lái **Hồng Ưng Lam Hạch** (`0270.ae` 7 trạng thái + giáp `/0460.ie` + chân dung `/0469.ie`) gia nhập làm **Chiến Giáp thứ 4** điều khiển trực tiếp trong trận.
   - Bổ sung nhãn chữ Pixel Art **`HồngƯng`** (frame 4 trong `0300.ie`, đúng bảng màu Cyan sáng + viền xanh đậm 1px gốc), mở cuộn Lên/Xuống 4 thẻ ở Menu chính (`showMain_0`), sửa luôn lỗi 15 năm của bản gốc vẽ nhầm cấp độ `LV.` của máy số 1 cho mọi thẻ, hỗ trợ duyệt đủ 4 máy ở **Thuộc tính**, **Trang bị**, **5 Tinh thần** và **Xưởng Cường Hóa Tiến sĩ J (`cmdIncreaseMech_1(4)`)**.
2. **Mở khóa Ô Tinh Thần Cấp 20 thứ 5 (`0006.te` ID `9..13`, `menu.cs::showSkill_0`, `battle.cs::showSkillMenu_2` & `playerControl_0`):**
   - Hoàn thiện dòng `id = 9` (`"???"` bỏ dở trong `0006.te`) và khai mở bộ 4 Tinh Thần Thức Tỉnh Cấp 20 riêng cho từng phi công:
     - **Felix (`NoBril`) — `Thần Vũ`**: Tăng `+120%` Công kích trong `2` lượt.
     - **Karina (`Venus`) — `Nữ Thần`**: Hồi phục tức thì **`65%` Max HP cho toàn bộ đồng đội** đang tham chiến (`case 98`).
     - **Shinbe (`NoDargon`) — `Hàng Long`**: Dồn lực tăng `250%` sát thương đòn kế tiếp.
     - **Jack (`Hồng Ưng`) — `Lam Hạch`**: Cộng hưởng toàn đội — **Hồi `50%` Max HP + tăng `+60%` Công kích trong `3` lượt cho cả 4 Chiến Giáp** (`case 99`).
   - Nâng cấp bảng Kỹ năng `menu.cs::showSkill_0` hiển thị đủ **5 hàng × cửa sổ trượt 3 cột** cho 4 Chiến Giáp, và căn tâm dọc 5 nút Tinh Thần trong trận (`battle.cs::showSkillMenu_2`, `y=52..176`) không chạm thanh mô tả trên.
3. **Liên thông Pixel Art & Cốt truyện 20 năm `ZERO` ↔ `MAX` (`0302.ae` + `/0474.ie`, `0303.ae` + `/0475.ie`):**
   - Đưa chân dung bán thân Pixel Art gốc của **Đô đốc Enoch** (`0302.ae` + `/0474.ie`) và **Tư lệnh Kháng chiến Linton** (`0303.ae` + `/0475.ie`) từ bản `ZERO` sang `MAX`, đăng ký bảng tên vàng trong `start.cs`.
   - Bổ sung **Hồ sơ Tuyệt mật 20 năm (Từ Tháp Ma Trận `ZERO` tới Cơ Thần Odin `MAX`)** tại Phòng thí nghiệm Tiến sĩ Ellen, Xưởng Rèn Pha Lê Cổ Vật Ars Tila (`shop.cs::cmdConvert_1`) và Võ Đài Huyền Thoại 4 đấu 2.

---

## 4. Tóm tắt 6 Chương Kịch Bản Mới ("Quyết Chiến Tinh Hệ Linton" — `15` Bản Đồ, `19` Trận Đánh `100..118`)

- **Chương 7 — Phế Tích Tiền Đồn Kratos (`0180.se`, `0182.se`, `0183.se` | Trận `100..103` & biến thể `118`):**
  Tàu của nhóm Felix bị lưới pháo quỹ đạo bắn hạ xuống vành đai Kratos. Giữa vòng vây Thiết Giáp, người chơi có **lựa chọn chiến thuật** trước khi đụng độ Tướng tiên phong **Gerrard** (`/0183.ae`): để Felix đoản mạch tụ điện từ hoặc để Karina bắn tỉa phá lồng năng lượng, trực tiếp đánh sập **2 Thiết Giáp Từ Trường hộ vệ** của Gerrard (kích hoạt biến thể Trận `118`) và thu hồi **Hộp Đen Ký Ức #1** của chú Rey.
- **Chương 8 — Căn Cứ Ngầm Sao Hỏa Mới & Lò Phản Ứng Vulcan (`0181.se`, `0184.se`, `0185.se` | Trận `103..105`):**
  Hội quân cùng **Tư lệnh Linton** và **Tiến sĩ Ellen** tại căn cứ ngầm (`0181.se`: Quân nhu Lam Hạch, Lò Rèn Pha Lê Ars Tila, Cường hóa 4 Chiến Giáp, Giải mã Hộp Đen). Đột kích mỏ dung nham Vulcan, phát hiện khung máy **Hồng Ưng Hiệu** đỏ rực đầy thương tích của chú Rey bị treo ngay sau lưng Tư lệnh **Normand** (`/0199.ae`). Đánh bại Normand để giành lại di vật của Rey và **Hộp Đen Ký Ức #2**.
- **Chương 9 — Pháo Đài Quỹ Đạo Aegis (`0186.se`, `0187.se` | Trận `106..108`):**
  Vượt tầng mây phòng không Aegis đối đầu Chiến lược gia **Guillian** (`/0200.ae`). Bị dồn vào đường cùng, Guillian kích hoạt bom tự hủy toàn trạm quỹ đạo hòng kéo cả phi đội chôn vùi, buộc nhóm Felix mở đường máu thoát hiểm trong gang tấc và đoạt mật lệnh tọa độ Ngục Băng Niflheim.
- **Chương 10 — Ngục Băng Vĩnh Cửu Niflheim (`0188.se`, `0189.se` | Trận `109..111`):**
  Đặt chân lên hành tinh băng giá Niflheim (gạch Pixel Art băng tuyết mới `/0470.ie`, `/0471.ie`), phá vỡ buồng giam giải cứu **Cha Jack**. Jack tiếp nhận khung máy **Hồng Ưng Lam Hạch** do Ellen tái thiết từ di vật của Rey, thu thập **Hộp Đen Ký Ức #3**, kích hoạt **Đội hình Kim Cương 4 Chiến Giáp** lần đầu tiên nghiền nát Quân đoàn Thiết Giáp Băng Giá.
- **Chương 11 — Soái Hạm Quỹ Đạo Enoch (`0190.se`, `0191.se` | Trận `112..114`):**
  Tổng tiến công Soái hạm của **Đô đốc Enoch** (`/0273.ae`, chân dung gốc `0302.ae`). Ngay khoảnh khắc Enoch thất thủ trước 4 cha con Jack – Felix, **Tướng Simon** bất ngờ lộ mặt phản bội từ quỹ đạo: khóa trái cầu tàu, nã pháo xuyên thủng chính Soái hạm của Enoch để cướp quyền điều khiển Thánh Điện Ars Tila và đánh thức Cơ Thần Cổ Đại Odin!
- **Chương 12 — Thánh Điện Cổ Đại Ars Tila & Hồi Kết Chân Chính (`0192.se`, `0193.se` | Trận `115..117`):**
  Tiến vào Thánh Điện Hoàng Kim Ars Tila (`/0472.ie`, `/0473.ie`), phá hủy hai Trụ Khiên Hấp Dẫn (`/0274.ae`) và quyết chiến 2 giai đoạn liên hoàn với **Cơ Thần Odin Hoàng Kim** (`/0271.ae` — Trận `115`) cùng **Thần Hủy Diệt Odin Bạo Phát** (`/0272.ae` — Trận `116`, có nhánh đối thoại đặc biệt nếu đã giải mã đủ **3 Hộp Đen của Rey** tại chỗ Tiến sĩ Ellen). Khép lại tại Đồi Tưởng Niệm (`0193.se`) với cảnh **4 Chiến Giáp đứng trang nghiêm bên nhau** và **Hồi Kết Chân Chính (True Ending)** nối trọn vòng tròn 20 năm của cả hai phần `ZERO` & `MAX` (cùng **Võ Đài Huyền Thoại Trận `117`** tại chỗ Tiến sĩ Ellen).

---

## 5. Kiểm chứng thực tế trên MicroEmulator `320×240` & Bộ công cụ dựng lại

- **Kiểm định tự động nhị phân & Phân tích luồng dữ liệu VM (`verify_built_jar` + CFG Backward Liveness):**
  - `100%` mục trong `ae.bin`, `te.bin`, `se.bin`, `cs.bin` đạt `< 32,767` byte; `0` lỗi CRC; `100%` ký tự Việt hóa thuộc bảng `233` glyph `font.bin`; `100%` tham chiếu `/0xxx.ie`, `/0xxx.ae`, `/0xxx.se`, `/0xxx.cs`, `/0xxx.mid` tồn tại thật; `100%` lối đi trên `15` bản đồ `.se` thông suốt qua kiểm định tìm đường `BFS`; `0` xung đột khung biến cục bộ (`frame_size`) trên toàn bộ `85` hàm của `20` kịch bản `.cs` mới/đã vá; khóa chặt thứ tự vượt chốt vệ binh trên cả `6` chiến khu và điều kiện đủ `4` Chiến Giáp trước khi mở Võ Đài Huyền Thoại.
- **Kiểm thử hình ảnh & luồng chơi trên MicroEmulator 2.0.4 (`320×240`, `real_err = []` — `0` ngoại lệ Java/VM):**
  - Đã chụp và kiểm tra trực quan bộ **`16` ảnh thực tế `320×240`** lưu tại `docs/max-full/anh/01..16.png`: bảng chọn 3 chế độ, chuyển tiếp Chương 6 → Chương 7 giữ nguyên `45.000` HP, chế độ Chuẩn RPG, chân dung `Đô đốc Enoch` & `Tư lệnh Linton` từ `ZERO`, cuộn 4 thẻ Chiến Giáp (`HồngƯng LV. 22`), Thuộc tính & Trang bị `Hồng Ưng Lam Hạch`, bảng 5 Tinh Thần 3 cột trượt, 5 nút Tinh Thần căn giữa trong trận, Xưởng Cường Hóa 4 máy, Lò Rèn Cổ Vật Ars Tila, cảnh cứu Hồng Ưng Hiệu tại Vulcan, Thánh Điện Cơ Thần Odin và Hồi kết 4 Chiến Giáp trên Đồi Tưởng Niệm.
- **Lệnh dựng lại trọn gói từ mã nguồn:**
  ```powershell
  python "c:\Users\NTD\Desktop\Gundam_Remake\tools\max-full\build_max_full.py"
  python "c:\Users\NTD\Desktop\Gundam_Remake\tools\max-full\export_gallery_max_full.py"
  powershell -ExecutionPolicy Bypass -File "c:\Users\NTD\Desktop\Gundam_Remake\tools\max-full\push_max_full_e72.ps1"
  ```
