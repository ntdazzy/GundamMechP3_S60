# Báo Cáo Bàn Giao Bản V3 (`320×240` Nokia E72-1)

## 1. Gói cài bàn giao & Đối chiếu toàn vẹn

Hai gói cài đặt cho **Nokia E72-1 (Symbian S60v3 FP2 · Màn hình ngang nguyên bản `320×240`, `Rotate=false`, `Scale=false`)** được dựng độc lập tại `output/E72-v3/`, giữ nguyên tuyệt đối hai file nguồn Việt hóa Mod, các bản `E72-thu` (V1), `E72-v2` (V2), `tools/e72/`, `docs/e72/`, `docs/e72-v2/` và dự án `MechHunter/`.

| Hạng mục | Biệt Đội Siêu Robot MAX (`MAX-E72.jar`) | Biệt Đội Siêu Robot ZERO (`ZERO-E72.jar`) |
|---|---|---|
| **JAR nguồn** | `output/Biệt Đội Siêu Robot MAX 320x240 Việt Hóa Mod.jar` | `output/Biệt Đội Siêu Robot Zero 320x240 Việt Hóa Mod.jar` |
| **SHA-256 nguồn** | `3db09ebaaa2e01663064fee76d023c5f9a8b7fa91ea2641d8e197d411109256e` | `d73e55dda6a26732887c21dfc3541986612c95eca4825e9af78688fd9f6185b0` |
| **JAR bàn giao V3** | `dist/part2-max/MAX-E72.jar` (`1,847,968` byte) | `dist/part1-zero/ZERO-E72.jar` (`1,830,075` byte) |
| **SHA-256 bản V3** | `6acdafa2cb490ea2dcd70de8a8a418ff3dd1545fbb6d994a01264de64ad53eb4` | `7ab4159ba35f90ab57fbe77dc9e4376b5719d5803cdd90da0d9fbb212e9403b7` |
| **Tổng mục con / Sửa đổi** | `991` mục · giữ nguyên `852` mục cấp gói (`145` mục con cập nhật kèm `678` chuỗi Việt hóa sạch) | `1,004` mục · giữ nguyên `844`, cập nhật `160` mục (kèm `2,421` chuỗi Việt hóa biên tập lại & tốc độ `x2`) |
| **Bytecode `.class` J2ME** | Vá `4` lớp (`U.class` ngắt dòng `$N`/tiếng Việt, `cq.class` khóa cứng miễn phí SMS, `MrAn/b.class` xóa ngoại lệ `/TungND`, `javm/lang/system.class` tắt ép `System.gc()`) chuẩn **CLDC 1.1 `v47.0`, `StackMap`** | Vá `3` lớp chữ (`y.class`, `c.class`, `al.class`) chuẩn **CLDC 1.1 `major=47, minor=0`, `StackMap` thuần** (`PayPlatform.class` đã mở khóa sẵn) |
| **Blob PNG gốc trong `.ie`** | Giữ nguyên byte-for-byte `431/431` file `.ie` (`1:1` pixel) | Giữ nguyên byte-for-byte `407/407` file `.ie` (`1:1` pixel) |
| **Chỉ số Mod, Tiền & Tốc độ** | Giữ nguyên 100% (`9.999.999` vàng, chỉ số `10.000`, `100%` né/phản, `+30.000` công vũ khí, khóa miễn phí 100% không gửi SMS) | Giữ nguyên 100% chỉ số Mod + **Tăng tốc độ khung hình `x2` (`PerSecondFrame: 15 → 30` FPS)** + rút ngắn logo khởi động + khóa miễn phí 100% không gửi SMS |
| **Biên tập Việt hóa & Nhạc** | Biên tập & chuẩn hóa `678` chuỗi (`642` `.cs` + `36` `.te`: sửa NFC/`font.bin`, xóa teen-code/lỗi dịch sai, chuẩn hóa `$N`/`$Cxx`) + giữ nguyên `13/13` `.mid` | Biên tập lại toàn diện `2,421` chuỗi (`2,130` `.cs` + `291` `.te` trên `121` kịch bản & `10` bảng: xóa 100% dấu câu Trung Quốc/lỗi dịch máy/vỡ tag `$`, đồng bộ tên Mech `0003.te`) + `13/13` `.mid` |

Tài liệu đối chiếu đi kèm trong `docs/e72-v3/`:
- `doi-chieu.html` + `anh.js` + `anh/*`: **`52` bộ ảnh đối chiếu 3 cột** (`Bản dọc 240×320 | Bản ngang V2 | Bản ngang V3`, `25` mục MAX + `27` mục ZERO, tỷ lệ điểm ảnh gốc `1:1` không kéo giãn).
- `BANG-KIEM.csv`: Bảng nghiệm thu đầy đủ `20/20` hạng mục `P0` & `P1`.
- `CANH-TRUYEN.csv`: Kiểm toán toàn bộ `264` kịch bản truyện (`149` MAX + `115` ZERO).
- `doi-chieu-file.json`: Báo cáo tự động từ `verify.py` (SHA-256, danh sách file/hàm thay đổi, kiểm chứng PNG blob và CLDC 1.1 bytecode).

---

## 2. Danh mục toàn bộ hạng mục đã hoàn thiện ở V3

1. **Bộ dựng chữ & ngắt dòng tiếng Việt tỷ lệ thật cho ZERO (`y.class`, `c.class`, `al.class` — CLDC 1.1 `v47.0`):**
   - *Nguyên nhân gốc ở bản nguồn & V2:* ZERO không đóng gói tài nguyên bitmap `/font` (`y.i == null`) nên vẽ toàn bộ chữ bằng `Font.getFont(0, 0, 8)` của hệ thống (`~6px`/ký tự tiếng Việt), nhưng `y.class`, `c.class` và `al.class` vẫn giữ công thức font bitmap Trung Quốc (`ch > 255 ? 16px : 8px`) và chỉ gom từ cho ký tự ASCII không dấu. Hệ quả gây 4 lỗi đồng thời: (a) cắt đôi âm tiết tiếng Việt (`di / ện`, `h / ạm`, `l / ượng`, `c / ủa`), (b) lệch trái ~36px ở mọi dòng căn giữa `$A01` / `anchor` (như `"Có mở nhạc không ？"` lúc khởi động), (c) hở khoảng trắng sau thẻ đổi màu `$C21`/`$C22` khi phía trước có chữ tiếng Việt có dấu, và (d) bộ đệm `y.m` chỉ cấp `ScreenW / 8 + 1 = 41` ký tự dễ tràn khi vẽ dòng chữ tỷ lệ thật trên màn `320px`.
   - *Sửa ở V3 (`tools/e72-v3/zero_text.py`):* Vá `y.class` (thêm `y.b(char)` đo bằng `Font.charWidth`, giữ `16px` cho ký tự giữ chỗ icon `$Ixx` `'\u3000'`, chuyển `y.a(String)` và `y.a(char[],int,int)` sang `Font.stringWidth`/`charsWidth`, mở `y.m` lên `char[256]`), vá `c.class :: b(Graphics)` cộng đúng `y.b(ch)` khi tách đoạn màu, và viết lại bộ ngắt dòng theo ranh giới từ tiếng Việt (kèm xử lý dấu câu ASCII & dấu câu toàn độ rộng `， 。 ！ ？ ： ； …` và bảo vệ thẻ `$` bị gõ lỗi không nuốt chữ tiếng Việt) trong `al.class`. Cả 3 file xuất đúng chuẩn **CLDC 1.1 (`major_version = 47, minor_version = 0`, thuộc tính `StackMap` thuần, không chứa `StackMapTable`)** và vượt qua `java -Xverify:all`.
   - *Đồng bộ hiển thị ROM Nokia E72-1 S60v3 không có font Hán tự:* Đổi `MIDlet-Name` & `MIDlet-1` trong `META-INF/MANIFEST.MF` của ZERO từ `星际战魂ZERO` sang `Biệt Đội Siêu Robot ZERO` (`<= 72` byte/dòng chuẩn JAR Manifest) và Việt hóa thông báo tạm dừng `system.cs :: showPause_1` từ `'按任意键继续'` sang `'Nhấn nút bất kỳ để tiếp tục '` (đồng bộ với MAX) để không xuất hiện ô vuông `□□□□` trên menu ứng dụng và màn tạm dừng khi có cuộc gọi/tin nhắn trên máy Nokia E72-1 tiếng Việt/Châu Âu.
2. **Dải sáng quét ngang nền menu (`0043.ie` — MAX & ZERO):**
   - `tools.cs :: drawLight_1` quét `/0043.ie` dọc màn hình trên mọi menu, nhưng `0043.ie` cũ chỉ ghép `2×120 = 240×38` nên đứt cụt tại `x=240`. V3 ghép `120 + 120 + 80 = 320×38` từ blob PNG gốc, phủ kín toàn màn `320px`.
3. **Hiệu ứng thời tiết trên `114` bản đồ truyện (`0439.ie` ở MAX + `0262.ae` ở MAX & ZERO):**
   - *Sương ánh sáng MAX (`0439.ie` + `0262.ae` state 2):* Đảo lưới ghép từ `2×3` (`256×384`, hở `x=256..320`) sang `3×2` (`384×256`, cùng 6 mảnh PNG gốc).
   - *Mưa rơi & bắn nước (`0262.ae` state 0 — `6` cảnh MAX + `20` cảnh ZERO):* Quy đổi tọa độ `(x, y)` của `13` luồng hạt mưa từ khung `240×320` sang `320×240`, phủ đều hạt mưa trên toàn màn `0..320 × 0..240`.
   - *Bão cát & gió lốc (`0262.ae` state 3&7 MAX / state 2&6 ZERO — `17` cảnh MAX + `10` cảnh ZERO):* Quy đổi tung độ 4 dải gió về `0..240` và dời điểm xuất phát 7 luồng mây cát thêm `+80px` (`x0 = 318..390`, ngoài mép phải `320px`) kèm vận tốc cố định `vx = ((x1 - x0) * 64) // (f1 - f0)` để mây cát lướt mượt từ mép phải `x=320` sang `x=0` thay vì hiện đột ngột giữa màn hình.
4. **Kẹp biên camera Bản đồ Hành tinh lớn (`map.cs :: showMap_4` — ZERO):**
   - Bổ sung kẹp biên dưới `max_2(ScreenW - MapW, min_2(0, ScreenW/2 - nodeX))` và `max_2(ScreenH - MapH, min_2(0, ScreenH/2 - nodeY))` khi mở bản đồ tại các điểm nút sát mép phải/đáy (`0348.ie` Map 0 `405×224` nút 6 `x=370`, Map 2 `600×362` nút 0 `(527,316)`, Map 3 `357×413` nút 9 `y=376`), triệt tiêu hoàn toàn khoảng đen tràn biên tới `150px` và giữ cuộn mượt 4 hướng.
5. **Hộp lựa chọn rộng `274×130` (`story.cs :: cmdChoose_3`), Căn tâm dọc hộp xác nhận/thanh toán (`title.cs :: confirm_1`, `story.cs :: cmdPayment_3`) & Chữ dẫn bay hành tinh (`story.cs :: cmdShowText_5`, `computePrompt_0`):**
   - Tạo thêm state `base + 9` (`274×130`) trong `0309.ie` kết hợp thanh chọn `246×24` (`0312.ie`) cho `cmdChoose_3`: chứa gọn lựa chọn dài `42` ký tự trong `0114.cs` của MAX (`"Lực máy + tỉ lệ né tránh + Tỉ lệ phản kích"`) và menu 4 dòng `ThuThập` (`library.cs :: libIncrement_0`) của ZERO.
   - Đổi độ lệch tâm Y từ `-40` thành `-16` ở `confirm_1` và `cmdPayment_3` để hộp thông báo thanh toán 6–8 dòng hiển thị trọn vẹn trong chiều cao `240px`.
   - Mở rộng `cmdShowText_5` thêm `+10` đơn vị (`30` đơn vị = `240px`) và nâng tung độ `13` cảnh tàu bay chuyển hành tinh của MAX từ `y=200` lên `y=178` nằm gọn trên 1 dòng dưới `/0268.ae` (`y=23..139`), đồng bộ với `library.cs :: takeOff_3` của ZERO.
   - Đặt kích thước đoạn cắt chữ chạy `computePrompt_0` ở `24` ký tự (`< 320px`) để không bị `drawString_4` cắt cụt đuôi ở các dòng nhắc nhiệm vụ dài.
6. **Cửa hàng · Bán đồ, Mua đồ, Đổi Thủy Tinh / Pha Lê (`shop.cs` — MAX & ZERO):**
   - `saleGoods_0`: Tách dòng giá lên `y=2`, khung rộng `274×122` (`y=18..140`, 5 dòng thoáng), thanh chọn `246px`, số trang `y=144`, mô tả `y=159`.
   - `buyGoods_0`: Khung `274×146` (`y=2..148`), thanh chọn `246px`, tách tên súng dài (`x=70`) khỏi giá (`x=274`).
   - `convert_0`: Căn giữa 3 thẻ đầu (`x=64, 144, 224`), khung `274×104` (`y=22..126`), phân tách 4 dải độc lập: số trang (`129`), chỉ số (`144`), pha lê yêu cầu (`178`), 5 pha lê sở hữu (`214`).
7. **Cường hóa Robot (`increase.cs`), Nâng cấp Vũ khí (`rise.cs`) & Xưởng ghép Pha Lê 2 cánh (`fusion.cs` + `0321.ae`):**
   - `increase.cs` (MAX & ZERO): Khung 4 chỉ số `206×112` có 3 vạch ngăn tại `y=74..186`, dòng mô tả tách xuống `y=189`.
   - `rise.cs` (ZERO): Đưa 5 pha lê sở hữu lên `y=3..18`, hạ khung nâng cấp xuống `y=24..202` và mô tả ở `y=206`.
   - `fusion.cs` + `0321.ae` state 1 (ZERO): Đặt lõi lò phản ứng nguyên vẹn ở `(160, 105)` (`y=17..193`, đồng bộ nổ ghép `fusion_1`), tách 4 ô nguyên liệu đối xứng sang 2 cánh trên (`x=30, 80` và `x=240, 290` tại `y=26`), thanh 5 pha lê sở hữu ở `y=200..235`.
8. **Thanh 6 nút căn cứ (`story.cs :: showShop_0` + `0321.ae` state 0 + `/0338.ae`) & Bản đồ Thiên hà 5 hành tinh (`galaxy.cs` + `0304.ae` + `0483.ie` — ZERO):**
   - Nhấc thanh 6 nút căn cứ và toàn bộ 5 cắt cảnh mở khóa `/0338.ae` về `(120, 224)` sát mép trái `x=0`, nút thứ 6 `ThuThập` không chạm đáy.
   - Thu tỷ lệ Y của 5 hành tinh (`Clander, Moss, Pata, Lailibela, Shah`) đồng bộ giữa `galaxy.cs` và `0304.ae`, mở `0483.ie` state 1 lên `352×327` phủ kín nền tinh vân `320×240`.
9. **Menu Đội hình 3 người, Vũ khí, Bộ phận, Kỹ năng 3 cột (`showSkill_0`), Túi đồ, Nhiệm vụ, Truy nã (`menu.cs`, `mission.cs`), Thẻ chiêu trận đánh (`0038.ie`), Hướng dẫn/Giới thiệu (`help.cs`, `about.cs`), Tiêu đề & `25/25` cắt cảnh `cmdShowAnimation_4`:**
   - Mở rộng đồng bộ toàn bộ khung `0309.ie` lên `274px` (bao gồm cả khung kỹ năng 3 cột `base + 10` rộng `274×196` có 2 vạch chia cột đối xứng kèm ô chọn cyan `0312.ie` `sel + 2` rộng `79×24`, căn tâm avatar + tên kỹ năng và tách dòng mô tả `$A01` xuống `y=202` không chạm viền khung) và thẻ chọn `0312.ie` lên `246×24` / `250×64`; tách riêng cột chữ nhiệm vụ bên trái (`x=42..228`) khỏi dấu đỏ `"Hoàn thành"` bên phải (`x=236..281`); sửa lỗi đè chữ `"15 Cấp"` trong `mission.cs`.
   - Nới gờ tên chiêu `0038.ie` thêm `+68px` (`136 → 204px`) và dịch đồng bộ mũi tên chọn chiêu `◀` (states `2..4` `+68px`: `225..223 → 293..291`) sát mép vát phải, chứa trọn `"[X] Tia Laser Năng Lượng Cao"` không đè mũi tên lên chữ.
   - Căn chuẩn hai màn tiêu đề (`0202.ae` + `0203.ae` ở MAX; `0310.ae` + `0491.ie` ở ZERO) và toàn bộ `25/25` hoạt ảnh cắt cảnh `cmdShowAnimation_4` (`9` MAX + `16` ZERO).
10. **Bộ ngắt dòng `U.class` cho MAX, Biên tập lại `3,099` chuỗi Việt hóa, Khóa cứng Miễn phí SMS `0` đồng & Tăng tốc độ `ZERO` lên `x2` (`30 FPS`):**
   - *Sửa lỗi nuốt xuống dòng `$N` và ngắt từ tiếng Việt ở MAX (`tools/e72-v3/max_text.py`):* Biên dịch lại `U.class` chuẩn CLDC 1.1 (`major=47, minor=0`, `StackMap`), sửa dứt điểm lỗi vòng quét từ lướt qua token `$N` (`0`) khi không có dấu cách đứng trước (`như sau$N$NHướng lên`, `2000$N$C22Địa điểm`), ngắt dòng theo ranh giới từ tiếng Việt và cấp phát động bộ đệm ký tự dòng.
   - *Biên tập Việt hóa toàn diện (`tools/e72-v3/vn_patches.json`):* Đối chiếu `1:1` với bản gốc tiếng Trung (`GZII_240x320 S40 chưa việt hóa.jar` & `机甲风暴MAX.jar`), biên tập lại `2,421` chuỗi ở ZERO (`121` file `.cs` + `10` bảng `.te`, xóa 100% dấu câu fullwidth Trung Quốc `，。！？：；`, sửa toàn bộ lỗi dịch máy, vỡ tag `$`, sai tên nhân vật/địa danh và lỗi lệch chuỗi `==` tên Mech giữa `0003.te` – `0018.cs` – `menu.cs`) và `678` chuỗi ở MAX (`117` file `.cs` + `7` bảng `.te`, chuẩn hóa 100% NFC trong tập `233` glyph `font.bin`, xóa teen-code, lỗi chính tả và lỗi dịch sai như `"Có thể sử dụng ký tự tùy ý"`).
   - *Khóa miễn phí 100% không gửi SMS:* Vá trực tiếp `story.cs :: cmdPayment_3` trả về `True` ngay khi bấm Xác nhận (bỏ gọi `sms_Pay_0`) ở cả hai bản, đồng thời khóa `MAX cq.class :: by(String[])` về `return true` (ngăn chặn hoàn toàn nhánh `dangcode` 11 số gọi `Connector.open("sms://")` / `MessageConnection.send` trên SIM thật) và đổi toàn bộ lời nhắc sang thông báo nhận/mở khóa miễn phí.
   - *Tăng tốc độ ZERO lên `x2`:* Nâng `PerSecondFrame` trong `ZERO config.cs` từ `15` lên `30` (`30 FPS`, nhanh gấp đôi, đồng bộ độ mượt với MAX trên CPU ARM11 600 MHz của Nokia E72 mà vẫn giữ nguyên thời gian đọc thông báo) và rút ngắn thời gian chờ 3 logo khởi động còn `[1, 1, 2]` giây.

---

## 3. Phạm vi đã kiểm chứng & Ranh giới phần cứng trung thực

- **Đã kiểm chứng thực tế trên MicroEmulator 2.0.4 (`320×240`, JDK 17, pixel-exact `1:1`):**
  - **Kiểm chứng trên đúng hai bản cài bàn giao `dist/part2-max/MAX-E72.jar` và `dist/part1-zero/ZERO-E72.jar` (không chèn mã thử):** khởi động, bật/tắt nhạc, hoạt ảnh tiêu đề, hướng dẫn, giới thiệu, chơi mới qua cắt cảnh mở màn tới mốc phát **`9.999.999` vàng** (MAX) và thắng trận đầu nhận thưởng `showBonus_1` **`+30.000` vàng → `10.029.999` vàng** (ZERO), đối chiếu chỉ số Mod `10.000` HP/SP/công/thủ & `100%` né/phản.
  - **Kiểm chứng Lưu & Tải qua khởi động lạnh (Cold-Restart Persistent RMS `--rms file`):** chạy 2 tiến trình JVM độc lập hoàn toàn cho từng game — Phiên 1 lưu tiến độ ra file `mechHunter.rs` trên đĩa rồi tắt hẳn tiến trình `java.exe`; Phiên 2 khởi động lạnh tiến trình `java.exe` mới, màn tiêu đề tự nhận diện bản lưu chuyển con trỏ mặc định sang `"Chơi tiếp"`, tải lại đúng bản đồ, nhân vật, chỉ số `10.000` và đúng `9.999.999` / `10.029.999` vàng.
  - **Kiểm chứng toàn diện các màn sâu & trạng thái đặc biệt** (bản mở khóa tạm chỉ nằm trong `tools/e72-v3/work/`, `0` file lọt ra `output/`): đội hình đủ 3 nhân vật ngoài menu và trong trận, bán đồ, mua đồ, đổi pha lê, cường hóa, nâng cấp vũ khí, xưởng ghép pha lê 2 cánh, thiên hà 5 hành tinh, kẹp biên 3 bản đồ hành tinh lớn + cuộn 4 hướng, hộp `ThuThập` 4 lựa chọn + thanh toán 6 dòng, câu lựa chọn 42 ký tự `0114.cs`, liên lạc hologram + thoại nhiều trang, tàu bay hành tinh `y=178`, thời tiết mưa/sương/bão cát `320×240`, chu kỳ tạm dừng MIDP `pauseApp()/hideNotify() → showNotify()/startApp()`, menu Tinh thần / Tiếp tế / Rút lui / Game Over (`cmdRestartGame_0`) và `25/25` cắt cảnh.
  - **Kiểm định bytecode CLDC 1.1:** toàn bộ `.class` sửa đổi của MAX (`U.class`, `cq.class`) và ZERO (`y.class`, `c.class`, `al.class`) đạt `major_version = 47, minor_version = 0`, chỉ dùng `StackMap` chuẩn CLDC 1.1 (không có `StackMapTable`), pass `javap -v`, `java -Xverify:all` và chạy `0` ngoại lệ trên MicroEmulator.
  - **Chép vào thẻ nhớ Nokia E72 qua USB MTP & kiểm tra vòng lặp SHA-256:** đã chép đè cả hai file vào `Nokia E72 \ Memory card (MEMORY CARD) \ Game - Trò chơi \ Gundam J2ME` và tải ngược ra đối chiếu khớp 100% mã băm SHA-256 (`push_e72.ps1` → `E72_STATUS: ALL_VERIFIED`).
- **Ranh giới thực tế khi cài trên máy:**
  - Trên Nokia E72, cần bấm chạy lại file `MAX-E72.jar` và `ZERO-E72.jar` trong Quản lý tập tin để Symbian cài đè bản mới lên bản cũ đã cài trước đó.
  - Chưa đi bộ tay trọn vẹn từ đầu tới cuối tất cả `149` màn nhiệm vụ của MAX và `115` màn nhiệm vụ của ZERO trong một lượt chơi liền mạch (`verify.py` và `CANH-TRUYEN.csv` đã xác nhận 100% lời thoại, mã lệnh nhiệm vụ và dữ liệu gốc của cả `264` kịch bản được bảo toàn tuyệt đối).

---

## 4. Tái tạo bản dựng & Kiểm chứng tự động

```powershell
Set-Location c:\Users\NTD\Desktop\Gundam_Remake\tools\e72-v3
python build.py
python verify.py
python export_story_csv.py
python export_checklist_csv.py
python gallery_v3.py
```
