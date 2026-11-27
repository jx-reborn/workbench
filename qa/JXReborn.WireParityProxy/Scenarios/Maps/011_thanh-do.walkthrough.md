# Khảo Sát Toàn Diện Bản Đồ 011 — Thành Đô Phủ (`legacy-server/bin/` 100% Ground Truth)

Tài liệu đặc tả khảo sát đầu-cuối đồng bộ 1-1 với kịch bản tự động [011_thanh-do.scenario.json](./011_thanh-do.scenario.json), được kiểm toán định lượng bằng [audit_map_scenario.py](../../../../.agents/skills/khao-sat-ban-do/scripts/audit_map_scenario.py) đạt **`[PASS]` 100% độ phủ thực thể & nhánh trạng thái**.

---

## 1. Thông tin Bản đồ & Kiểm kê Thực thể Ground Truth

- **Map ID**: `11` (`Thành Đô Phủ` — Đô thành vùng Tây Nam Bắc, trung tâm giao thương nối Giang Tân Thôn, Nga Mi Phái, Đường Môn, Thanh Thành Sơn, Kiếm Các Tây Nam, Trường Giang Nguyên Đầu và Địa Đạo Tín Tương Tự)
- **Đường dẫn nhị phân (`maplist.ini`)**: `西南北区\成都\成都` (`Regions: X = 165..215, Y = 142..172`)
- **Điểm hồi sinh (`revivepos.ini`)**:
  - `RevPos = 5` (tọa độ hồi sinh `(3144, 5073)`, Mps `(100608, 162336)`)
  - `RevPos = 6` (tọa độ hồi sinh `(3182, 5181)`, Mps `(101824, 165792)`)
  - `RevPos = 7` (tọa độ hồi sinh `(3047, 4983)`, Mps `(97504, 159456)`)
  - `RevPos = 8` (tọa độ hồi sinh `(3005, 5106)`, Mps `(96160, 163392)`)
  - `RevPos = 9` (tọa độ hồi sinh `(3245, 5028)`, Mps `(103840, 160896)`)
  - `RevPos = 10` (tọa độ hồi sinh `(3021, 5090)`, Mps `(96672, 162880)`)
- **Trạm xe & Bến thuyền (`station.txt`, `wharf.txt`, `wharfprice.txt`)**:
  - `CurStation = 2` (`Xa phu` gọi `CityStationCommon` — cho phép sử dụng ngay từ `Lv 1`, hỗ trợ đi các thành thị/thôn trấn đã qua, Đảo Tẩy Tủy, Hoa Sơn Cảnh Kỹ Trường `Map 2` và Nhiệm vụ Tín Sứ `Map 387..389`).
  - `CurWharf = N/A`: Thuyền Phu bến sông Thành Đô (3104, 4823).
- **Tổng kiểm kê thực thể Runtime Active trên Legacy Oracle (`v1`)**:
  - **Dialog NPCs (`Kind == 3`)**: **84/84** (`77` tĩnh trong `Region_S.dat` + `5` từ `autoexec.lua` + `2` từ `wlls_autoexec.lua`; loại trừ `1` spawner sự kiện Trung Thu không kích hoạt).
  - **Map Objects (`OBJ_SECTION`)**: **24/24** (`5` Bảo rương `OpenBox() + SetRevPos(...)`, các bảng cáo thị Công Thành Chiến `citybulletin.lua`, bảng xếp hạng `ShowLadder(3, 1, 2, 3)`, cột lộ tiêu và vật thể nhiệm vụ môn phái).
  - **Traps / Portals (`TRAP_SECTION`)**: **11/11** (`4` cổng thành đổi `FightMode` song hướng `0 <-> 1` kèm `AddStation(2)` + `7` portal liên bản đồ: `Trap 689333515` -> `Map 21` (`inMinWorld=False`), `Trap 1638115500` -> `Map 13` (`inMinWorld=True`), `Trap 1820070798` -> `Map 25` (`inMinWorld=True`), `Trap 2532393531` -> `Map 19` (`inMinWorld=False`), `Trap 2856387763` -> `Map 9` (`inMinWorld=False`), `Trap 2978323808` -> `Map 12` (`inMinWorld=False`), `Trap 3189971807` -> `Map 20` (`inMinWorld=True`)).
  - **Scripted Monsters (`OnDeath`)**: **1/1 nhóm** (`Heo rừng` `worldenemy01.lua` x136).
  - **Ambient Monsters ngoại thành**: `682` cá thể (`Nhím` x330, `Linh Miêu` x99, `Heo rừng` x136, `Gấu` x117).

---

## 2. Chuẩn bị Nhân vật & Lộ trình Mốc Cấp độ / Trạng thái

1. **Mốc `Lv 1` (`T=0` tạo nhân vật tại `nativePlaceId = 53`, dịch chuyển sang `Map 11`, `FightMode = 0`)**:
   - Kiểm chứng toàn bộ các vật thể tĩnh phi thu thập (`Bảo rương`, `Bảng cáo thị Công Thành`, `Bảng xếp hạng ShowLadder`, `Bia đá / Lộ tiêu`), luôn đóng thoại sạch bằng `close_dialog`.
   - Kiểm chứng nhánh chặn cấp độ thấp trên toàn bộ **2 NPC có điều kiện cấp độ**: `Dã Tẩu` `(3153,5065)` (`Lv >= 10`), `Cô gái hái thuốc` `(3131,5125)` (`Lv >= 20`), đồng thời xác nhận `Xa phu` thành thị mở menu bình thường ở `Lv 1`.
   - Xác nhận các cổng thành thị đều ở trạng thái phi chiến đấu chuẩn bị kiểm tra song hướng.
2. **Kiểm chứng Song Hướng Cổng Thành (`0 <-> 1`)**:
   - Bước qua từng cổng trong tổng số **4/4 cổng thành** theo đủ **2 chiều**: từ nội thành ra ngoại thành (`FightMode 0 -> 1`) và từ ngoại thành trở vào nội thành (`FightMode 1 -> 0`).
3. **Mốc `Lv 80` + `500.000 lượng` + `Hàng Long Bất Vũ (ID 14, Lv 5)`**:
   - Quét phủ `100%` (`84/84`) Dialog NPCs thông qua **26 tâm phủ Greedy Disk Set-Cover + 2-opt TSP** nằm trọn trong biên `3x3 Region AOI`, kết hợp `interact_npc` tường minh theo tọa độ cho toàn bộ `Xa phu`, `Thuyền Phu` và các NPC có cổng cấp độ ở trạng thái đã mở khóa (`Unlocked`).
   - Thực thi **Giao dịch Wire Thực**: mở `Chủ tiệm tạp hóa` (`store_sel_extend()` -> `optionIndex = 2` `"Giao dịch"` -> `Sale(14)`) mua vật phẩm thật bằng `buy_shop_item` (`0x5D`), và mở `Bảo rương 1` gửi/rút thật `500 lượng` bằng `store_money` (`0x73`).
   - Thực thi chuỗi nhiệm vụ đặc thù của `Thành Đô Phủ`, thu thập vật thể nhiệm vụ nội bản đồ (không đi tắt GM) và bước qua toàn bộ **7/7 portal liên bản đồ**.

---

## 3. Lộ trình Khảo sát Từng Phân khu & Tâm phủ Set-Cover

| Phân khu | Tâm `gm_teleport` sạch (`srvObs=0, cliObs=0, trapId=0`) | Phạm vi & Thực thể kiểm chứng |
| :--- | :--- | :--- |
| **Stage 1 — Vật Thể & Cổng Chặn `Lv 1`** | `(3275,4609)`, `(2829,4798)`, `(3008,4957)`, `(3052,4983)`, `(3280,4986)`, `(3240,5026)`, `(2855,5081)`, `(3157,5081)` *(+12 tâm sạch)* | Toàn bộ Map Objects tĩnh (Rương, Cáo thị, Bia đá, Lộ tiêu) + 2 NPC chặn cấp `Lv 1` + `Xa phu` `Lv 1` |
| **Stage 2 — 4 Cổng Thành Song Hướng (`0 <-> 1`)** | `(3283,4990)`, `(3287,4985)`, `(3216,5227)`, `(3220,5232)`, `(2982,5139)`, `(2979,5144)`, `(3014,4951)`, `(3011,4945)` | Kiểm chứng đủ chiều xuất thành (`0 -> 1`) và nhập thành (`1 -> 0`) trên toàn bộ 4/4 cổng thành |
| **Stage 3 — Set-Cover 84 NPC & Thương Mại (`Lv 80`)** | **Hub #01..#26**: #01`(3215,5125)`, #02`(3207,5170)`, #03`(3167,5174)`, #04`(3220,5231)`, #05`(3129,5237)`, #06`(3110,5188)`, #07`(3080,5169)`, #08`(3023,5129)`, #09`(2979,5145)`, #10`(3025,5078)` .. #26`(3368,4865)` | Phủ `84/84` Dialog NPCs (`3x3 Region AOI`), mở khóa toàn bộ `Xa phu` / `Thuyền Phu` / `Dã Tẩu`, mua thật tại `Sale(14)` (`0x5D`) & gửi/rút `500 lượng` tại Rương (`0x73`) |
| **Stage 4 — Nhiệm Vụ Thành Thị, Vật Thể Thu Thập & Chiến Đấu** | `(3081,5064)`, `(3108,5213)`, `(3150,5180)`, `(3094,5136)`, `(2999,4764)`, `(2965,4795)`, `(3037,4792)`, `(3001,4821)` *(+4 tâm sạch)* | Chuỗi nhiệm vụ đặc thù nội thành, sòng bạc `input_number`, Ăn mày `Skill 400`, vật thể môn phái & quái gắn script |
| **Stage 5 — 7 Portal Liên Bản Đồ (`Lv 80`)** | `(2820,4795)`, `(2841,5089)`, `(3227,5441)`, `(3303,4617)`, `(2718,5337)`, `(3258,5065)`, `(3407,5306)`, `(3143,5073)` | Bước qua toàn bộ `7/7` portal ngoại cảnh và quay về tâm thành |

---

## 4. Ma trận Nhiệm vụ, Học Kỹ năng & Chức năng Liên phái

| Mã / Tên cơ chế | NPC / Vật thể tham gia | Biến `Task` & Vật phẩm Ground Truth | Chuỗi chuyển trạng thái kiểm chứng |
| :--- | :--- | :--- | :--- |
| **Đường Môn Cấp 10 (`Task 2`)** | Tôn Uyển `(3151,5180)`, Chủ tiệm tạp hóa `(3093,5135)` | `Task 2`: `2580 -> 2600 -> 2640`; `Nhẫn Mã Não` `(4,165)` (`500 lượng`) -> `Ma Vũ Châm` | Gặp Tôn Uyển (`2580 -> 2600`) -> mua thật Nhẫn Mã Não ngay tại Tạp hóa Thành Đô (`optionIndex = 0`) -> trả Tôn Uyển nhận Ma Vũ Châm (`2640`) |
| **Nga Mi Cấp 10 Đào Khoáng (`Task 1`)** | 7 mỏ `Lượng Ngân Khoáng` (`emobj01.lua`, `dataId = 283`) | `Task 1`: `10*256+20`; `AddEventItem(118)` | Thu thập trực tiếp đủ `7/7` mỏ Lượng Ngân Khoáng ở rừng phía Tây Bắc Thành Đô |
| **Diệt Heo Rừng Thành Đô (`Task 11` & `OnDeath`)** | Bảng cáo thị Nha Môn `(3160,5079)`, Nha Môn sai dịch, `Heo rừng` (`tpl = 11`, `worldenemy01.lua`) | `Task 11`; `ScriptedMonster` `worldenemy01.lua` (x136) | Đọc Cáo thị Nha Môn -> hạ gục thật `Heo rừng` `(3261,4695)` kích hoạt `OnDeath` (`1/1` nhóm quái gắn script) |
| **Chính Phái Nhánh Phụ (`Task 1052` / `1056`) & Thuốc (`Task 132`)** | Du Tương Tân `(3369,4865)`, Công Tử Tiếu `(3226,5118)`, Cô gái hái thuốc `(3131,5125)` | `Task 1052`, `Task 1001`, `Task 132` (`Lv >= 20`) | Kiểm chứng chặn `Lv 1` & mở khóa `Lv >= 20` tại Cô gái hái thuốc + chuỗi thoại Công Tử Tiếu |

---

## 5. Dự báo Sai lệch (`Legacy-vs-Reborn Gap Forecast`)

1. **Độ phủ Resolver & Script Thành Thị (Wave 2A Parity)**:
   - Toàn bộ script NPC chức năng dùng chung (`MoneychangerDialogScript`, `TownTeleporterDialogScript`, `CourierOfficialDialogScript`, `MapSignboardObjectScript` `citybulletin.lua`), 15 NPC chế tạo/quy đổi Quảng trường Tương Dương, 13 NPC Sự kiện Tháng (`sukien_nam`), Thần bí Thương Nhân / Thiết Tượng Lâm An, chuỗi Tôn Uyển (`Map 11`), Du Tương Tân (`Map 11`), Bạch Công Tử (`Map 37`) và 3 hàng kẹo Thiên Nhẫn 150 (`Map 176`) đã được ánh xạ và khóa kiểm thử trong `SevenCitiesFullParityTests.cs`.
   - Menu `Chủ tiệm tạp hóa` thành thị trên Legacy gọi `store_sel_extend()` trong `global_zahuodian.lua`, chèn 2 dòng sự kiện (`"Mua Kim thạch"` `Sale(165)` ở `optionIndex = 0` và `"Mua thiệp chúc Tết"` `Sale(148)` ở `optionIndex = 1`) trước `"Giao dịch/yes"` (`optionIndex = 2` -> `Sale(14)`) — cần lưu ý thứ tự nút khi đối chiếu gói tin `Say` 1-1 trên WireParityProxy.
2. **Tuyến Thuyền Phu (`wharf.txt`) & Nhiệm vụ Phụ Liên Bản Đồ**:
   - Các tuyến thuyền thành thị (`CurWharf`) và một số NPC nhiệm vụ thế giới/nhánh phụ sâu (`yandibaozang_main.lua` Viêm Đế Bảo Tàng, `gongnv_npc.lua` Chưởng Đăng Cung Nữ thuộc phạm vi phó bản) cần đảm bảo đồng bộ đầy đủ menu khi chạy E2E đối chiếu Wire.
3. **Cấu hình Gói Zero-Sim (`MINIMAL_TEST_MAPS`)**:
   - Bản đồ chính `Map 11` (`Thành Đô Phủ`) đã có mặt trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`).
   - Các bản đồ ngoại vi `[21, 19, 9, 12]` hiện có `inMinWorld = False` trong `MINIMAL_TEST_MAPS` của `pack_legacy_profiles.py`; trước khi chạy Live E2E `T=0` qua các portal này, cần mở thêm các ID đích tương ứng vào `MINIMAL_TEST_MAPS` và đóng gói lại `jxser-v1.tar.gz` (các portal nối sang `[13, 25, 20]` đã sẵn sàng `inMinWorld = True`).

---

## 6. `Open Gaps` & Trạng thái Kiểm toán Tĩnh

- **Kiểm toán tĩnh (`audit_map_scenario.py audit --strict`)**: **`[PASS]` 100%**
  - `TotalSteps`: **224 bước**
  - `DialogNPCs`: **84/84 (`100%`)**
  - `MapObjects`: **24/24 (`100%`)**
  - `Traps`: **11/11 (`100%`)**
  - `ScriptedMonsterGroups`: **1/1 (`100%`)**
  - `Terrain / Sequence / State & Economy Branch Gaps`: **`0`**
- **Khóa kiểm thử tự động**: Đã đăng ký vào `WireParityScenarioAndPathfinderTests.cs` (kiểm chứng đồng thời tính hợp lệ địa hình `Region_S` + `Region_C` + `TrapGrid` và cổng `audit_map_scenario.py --strict`).
