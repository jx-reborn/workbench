# Khảo Sát Toàn Diện Bản Đồ 001 — Phượng Tường Phủ (`legacy-server/bin/` 100% Ground Truth)

Tài liệu đặc tả khảo sát đầu-cuối đồng bộ 1-1 với kịch bản tự động [001_phuong-tuong.scenario.json](./001_phuong-tuong.scenario.json), được kiểm toán định lượng bằng [audit_map_scenario.py](../../../../.agents/skills/khao-sat-ban-do/scripts/audit_map_scenario.py) đạt **`[PASS]` 100% độ phủ thực thể & nhánh trạng thái**.

---

## 1. Thông tin Bản đồ & Kiểm kê Thực thể Ground Truth

- **Map ID**: `1` (`Phượng Tường Phủ` — Đô thành vùng Tây Bắc Nam, đầu mối kết nối Vĩnh Lạc Trấn, Hoa Sơn, Tần Lăng và Kiếm Các Tây Bắc)
- **Đường dẫn nhị phân (`maplist.ini`)**: `西北南区\凤翔` (`Regions: X = 73..121, Y = 84..114`)
- **Điểm hồi sinh (`revivepos.ini`)**:
  - `RevPos = 0` (tọa độ hồi sinh `(1597, 3206)`, Mps `(51104, 102592)`)
  - `RevPos = 1` (tọa độ hồi sinh `(1639, 3272)`, Mps `(52448, 104704)`)
  - `RevPos = 2` (tọa độ hồi sinh `(1572, 3126)`, Mps `(50304, 100032)`)
  - `RevPos = 3` (tọa độ hồi sinh `(1543, 3227)`, Mps `(49376, 103264)`)
  - `RevPos = 4` (tọa độ hồi sinh `(1662, 3157)`, Mps `(53184, 101024)`)
- **Trạm xe & Bến thuyền (`station.txt`, `wharf.txt`, `wharfprice.txt`)**:
  - `CurStation = 1` (`Xa phu` gọi `CityStationCommon` — cho phép sử dụng ngay từ `Lv 1`, hỗ trợ đi các thành thị/thôn trấn đã qua, Đảo Tẩy Tủy, Hoa Sơn Cảnh Kỹ Trường `Map 2` và Nhiệm vụ Tín Sứ `Map 387..389`).
  - `CurWharf = 1`: Phong Lăng Độ / bến Vị Thủy (Thuyền phu Giáp & Thuyền phu Bính yêu cầu Lv >= 5).
- **Tổng kiểm kê thực thể Runtime Active trên Legacy Oracle (`v1`)**:
  - **Dialog NPCs (`Kind == 3`)**: **76/76** (`65` tĩnh trong `Region_S.dat` + `9` từ `autoexec.lua` + `2` từ `wlls_autoexec.lua`; loại trừ `1` spawner sự kiện Trung Thu không kích hoạt).
  - **Map Objects (`OBJ_SECTION`)**: **15/15** (`5` Bảo rương `OpenBox() + SetRevPos(...)`, các bảng cáo thị Công Thành Chiến `citybulletin.lua`, bảng xếp hạng `ShowLadder(3, 1, 2, 3)`, cột lộ tiêu và vật thể nhiệm vụ môn phái).
  - **Traps / Portals (`TRAP_SECTION`)**: **7/7** (`4` cổng thành đổi `FightMode` song hướng `0 <-> 1` kèm `AddStation(1)` + `3` portal liên bản đồ: `Trap 752353516` -> `Map 99` (`inMinWorld=True`), `Trap 1513380131` -> `Map 7` (`inMinWorld=False`), `Trap 2229073517` -> `Map 3` (`inMinWorld=False`)).
  - **Scripted Monsters (`OnDeath`)**: **0/0 nhóm** (thành thị không có mộc nhân/quái gắn script tĩnh trong `Region_S`).
  - **Ambient Monsters ngoại thành**: `1344` cá thể (`Linh Miêu` x204, `Nhím` x662, `Heo rừng` x302, `Gấu` x176).

---

## 2. Chuẩn bị Nhân vật & Lộ trình Mốc Cấp độ / Trạng thái

1. **Mốc `Lv 1` (`T=0` tạo nhân vật tại `nativePlaceId = 53`, dịch chuyển sang `Map 1`, `FightMode = 0`)**:
   - Kiểm chứng toàn bộ các vật thể tĩnh phi thu thập (`Bảo rương`, `Bảng cáo thị Công Thành`, `Bảng xếp hạng ShowLadder`, `Bia đá / Lộ tiêu`), luôn đóng thoại sạch bằng `close_dialog`.
   - Kiểm chứng nhánh chặn cấp độ thấp trên toàn bộ **3 NPC có điều kiện cấp độ**: `Thuyền phu Giáp` `(1511,2744)` (`Lv >= 5`), `Thuyền phu Bính` `(1557,2756)` (`Lv >= 5`), `Dã Tẩu` `(1619,3090)` (`Lv >= 10`), đồng thời xác nhận `Xa phu` thành thị mở menu bình thường ở `Lv 1`.
   - Xác nhận các cổng thành thị đều ở trạng thái phi chiến đấu chuẩn bị kiểm tra song hướng.
2. **Kiểm chứng Song Hướng Cổng Thành (`0 <-> 1`)**:
   - Bước qua từng cổng trong tổng số **4/4 cổng thành** theo đủ **2 chiều**: từ nội thành ra ngoại thành (`FightMode 0 -> 1`) và từ ngoại thành trở vào nội thành (`FightMode 1 -> 0`).
3. **Mốc `Lv 80` + `500.000 lượng` + `Hàng Long Bất Vũ (ID 14, Lv 5)`**:
   - Quét phủ `100%` (`76/76`) Dialog NPCs thông qua **22 tâm phủ Greedy Disk Set-Cover + 2-opt TSP** nằm trọn trong biên `3x3 Region AOI`, kết hợp `interact_npc` tường minh theo tọa độ cho toàn bộ `Xa phu`, `Thuyền Phu` và các NPC có cổng cấp độ ở trạng thái đã mở khóa (`Unlocked`).
   - Thực thi **Giao dịch Wire Thực**: mở `Chủ tiệm tạp hóa` (`store_sel_extend()` -> `optionIndex = 2` `"Giao dịch"` -> `Sale(20)`) mua vật phẩm thật bằng `buy_shop_item` (`0x5D`), và mở `Bảo rương 1` gửi/rút thật `500 lượng` bằng `store_money` (`0x73`).
   - Thực thi chuỗi nhiệm vụ đặc thù của `Phượng Tường Phủ`, thu thập vật thể nhiệm vụ nội bản đồ (không đi tắt GM) và bước qua toàn bộ **3/3 portal liên bản đồ**.

---

## 3. Lộ trình Khảo sát Từng Phân khu & Tâm phủ Set-Cover

| Phân khu | Tâm `gm_teleport` sạch (`srvObs=0, cliObs=0, trapId=0`) | Phạm vi & Thực thể kiểm chứng |
| :--- | :--- | :--- |
| **Stage 1 — Vật Thể & Cổng Chặn `Lv 1`** | `(1541,3108)`, `(1571,3118)`, `(1658,3156)`, `(1662,3150)`, `(1587,3175)`, `(1591,3170)`, `(1542,3217)`, `(1890,3217)` *(+11 tâm sạch)* | Toàn bộ Map Objects tĩnh (Rương, Cáo thị, Bia đá, Lộ tiêu) + 3 NPC chặn cấp `Lv 1` + `Xa phu` `Lv 1` |
| **Stage 2 — 4 Cổng Thành Song Hướng (`0 <-> 1`)** | `(1671,3150)`, `(1674,3145)`, `(1513,3260)`, `(1511,3264)`, `(1664,3307)`, `(1667,3312)`, `(1541,3098)`, `(1536,3093)` | Kiểm chứng đủ chiều xuất thành (`0 -> 1`) và nhập thành (`1 -> 0`) trên toàn bộ 4/4 cổng thành |
| **Stage 3 — Set-Cover 76 NPC & Thương Mại (`Lv 80`)** | **Hub #01..#22**: #01`(1591,3150)`, #02`(1602,3208)`, #03`(1575,3188)`, #04`(1527,3204)`, #05`(1523,3159)`, #06`(1550,3108)`, #07`(1583,3056)`, #08`(1622,3015)`, #09`(1763,3052)`, #10`(1629,3063)` .. #22`(1667,3311)` | Phủ `76/76` Dialog NPCs (`3x3 Region AOI`), mở khóa toàn bộ `Xa phu` / `Thuyền Phu` / `Dã Tẩu`, mua thật tại `Sale(20)` (`0x5D`) & gửi/rút `500 lượng` tại Rương (`0x73`) |
| **Stage 4 — Nhiệm Vụ Thành Thị, Vật Thể Thu Thập & Chiến Đấu** | `(1592,3143)`, `(1582,3056)`, `(1535,3213)`, `(1763,3052)`, `(1586,3303)` | Chuỗi nhiệm vụ đặc thù nội thành, sòng bạc `input_number`, Ăn mày `Skill 400`, vật thể môn phái & quái gắn script |
| **Stage 5 — 3 Portal Liên Bản Đồ (`Lv 80`)** | `(1811,3611)`, `(1915,3228)`, `(1208,3398)`, `(1596,3206)` | Bước qua toàn bộ `3/3` portal ngoại cảnh và quay về tâm thành |

---

## 4. Ma trận Nhiệm vụ, Học Kỹ năng & Chức năng Liên phái

| Mã / Tên cơ chế | NPC / Vật thể tham gia | Biến `Task` & Vật phẩm Ground Truth | Chuỗi chuyển trạng thái kiểm chứng |
| :--- | :--- | :--- | :--- |
| **Khuynh Thành Chi Luyến / Chính Phái (`Task 1050`)** | Sầm Hùng `(1536,3213)`, Phan Như Long `(1764,3052)`, Ngạo Vân Tông `(1587,3303)` | `Task 1050`: `20 -> 30 -> ...` | Mồi tiền điều kiện Chính phái -> đối thoại Sầm Hùng, Phan Như Long và Ngạo Vân Tông |
| **Kiếp Phú Tế Bần (`Skill 400`, `Task 16`)** | Ăn mày `(1583,3056)` (`汴京_乞丐.lua`) | `Task 16`, ngân lượng gấp đôi `100 * 2^n`, `AddMagic(400)` | Bố thí ngân lượng tại Ăn mày góc Bắc thành Phượng Tường |
| **Đổ Xúc Xắc (`dicegame.lua`)** | Chủ sòng bạc (`西北南区-凤翔府-赌场老板对话.lua`) | `AskClientForNumber` (`0x82`) | Chọn đặt cược -> nhập `10` lượng qua gói tin `input_number` |
| **Sự Kiện Năm Quý 4 (`sukien_nam`)** | Sứ Giả Quốc Khánh, Hằng Nga Tiên Tử, Tửu Dược Sư, Thiên Sứ Giáng Sinh | Cổng thời gian Tháng 9 / 10 / 11 / 12 | Kiểm chứng phản hồi cổng mùa lễ hội tại quảng trường trung tâm |

---

## 5. Dự báo Sai lệch (`Legacy-vs-Reborn Gap Forecast`)

1. **Độ phủ Resolver & Script Thành Thị (Wave 2A Parity)**:
   - Toàn bộ script NPC chức năng dùng chung (`MoneychangerDialogScript`, `TownTeleporterDialogScript`, `CourierOfficialDialogScript`, `MapSignboardObjectScript` `citybulletin.lua`), 15 NPC chế tạo/quy đổi Quảng trường Tương Dương, 13 NPC Sự kiện Tháng (`sukien_nam`), Thần bí Thương Nhân / Thiết Tượng Lâm An, chuỗi Tôn Uyển (`Map 11`), Du Tương Tân (`Map 11`), Bạch Công Tử (`Map 37`) và 3 hàng kẹo Thiên Nhẫn 150 (`Map 176`) đã được ánh xạ và khóa kiểm thử trong `SevenCitiesFullParityTests.cs`.
   - Menu `Chủ tiệm tạp hóa` thành thị trên Legacy gọi `store_sel_extend()` trong `global_zahuodian.lua`, chèn 2 dòng sự kiện (`"Mua Kim thạch"` `Sale(165)` ở `optionIndex = 0` và `"Mua thiệp chúc Tết"` `Sale(148)` ở `optionIndex = 1`) trước `"Giao dịch/yes"` (`optionIndex = 2` -> `Sale(20)`) — cần lưu ý thứ tự nút khi đối chiếu gói tin `Say` 1-1 trên WireParityProxy.
2. **Tuyến Thuyền Phu (`wharf.txt`) & Nhiệm vụ Phụ Liên Bản Đồ**:
   - Các tuyến thuyền thành thị (`CurWharf`) và một số NPC nhiệm vụ thế giới/nhánh phụ sâu (`yandibaozang_main.lua` Viêm Đế Bảo Tàng, `gongnv_npc.lua` Chưởng Đăng Cung Nữ thuộc phạm vi phó bản) cần đảm bảo đồng bộ đầy đủ menu khi chạy E2E đối chiếu Wire.
3. **Cấu hình Gói Zero-Sim (`MINIMAL_TEST_MAPS`)**:
   - Bản đồ chính `Map 1` (`Phượng Tường Phủ`) đã có mặt trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`).
   - Các bản đồ ngoại vi `[7, 3]` hiện có `inMinWorld = False` trong `MINIMAL_TEST_MAPS` của `pack_legacy_profiles.py`; trước khi chạy Live E2E `T=0` qua các portal này, cần mở thêm các ID đích tương ứng vào `MINIMAL_TEST_MAPS` và đóng gói lại `jxser-v1.tar.gz` (các portal nối sang `[99]` đã sẵn sàng `inMinWorld = True`).

---

## 6. `Open Gaps` & Trạng thái Kiểm toán Tĩnh

- **Kiểm toán tĩnh (`audit_map_scenario.py audit --strict`)**: **`[PASS]` 100%**
  - `TotalSteps`: **182 bước**
  - `DialogNPCs`: **76/76 (`100%`)**
  - `MapObjects`: **15/15 (`100%`)**
  - `Traps`: **7/7 (`100%`)**
  - `ScriptedMonsterGroups`: **0/0 (`100%`)**
  - `Terrain / Sequence / State & Economy Branch Gaps`: **`0`**
- **Khóa kiểm thử tự động**: Đã đăng ký vào `WireParityScenarioAndPathfinderTests.cs` (kiểm chứng đồng thời tính hợp lệ địa hình `Region_S` + `Region_C` + `TrapGrid` và cổng `audit_map_scenario.py --strict`).
