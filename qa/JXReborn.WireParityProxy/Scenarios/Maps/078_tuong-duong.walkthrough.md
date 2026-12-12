# Khảo Sát Toàn Diện Bản Đồ 078 — Tương Dương Phủ (`legacy-server/bin/` 100% Ground Truth)

Tài liệu đặc tả khảo sát đầu-cuối đồng bộ 1-1 với kịch bản tự động [078_tuong-duong.scenario.json](./078_tuong-duong.scenario.json), được kiểm toán định lượng bằng [audit_map_scenario.py](../../../../.agents/skills/khao-sat-ban-do/scripts/audit_map_scenario.py) đạt **`[PASS]` 100% độ phủ thực thể & nhánh trạng thái**.

---

## 1. Thông tin Bản đồ & Kiểm kê Thực thể Ground Truth

- **Map ID**: `78` (`Tương Dương Phủ` — Trọng trấn quân sự vùng Trung Nguyên Nam, nơi đặt Quảng trường Chế tạo 15 NPC autoexec, kết nối Đạo Hương Thôn, Võ Đang Phái, Phục Ngưu Sơn Đông, Báo danh Tống Kim và Nha Môn Bí Đạo (Map 79))
- **Đường dẫn nhị phân (`maplist.ini`)**: `中原南区\襄阳\襄阳` (`Regions: X = 78..117, Y = 88..113`)
- **Điểm hồi sinh (`revivepos.ini`)**:
  - `RevPos = 29` (tọa độ hồi sinh `(1577, 3238)`, Mps `(50464, 103616)`)
  - `RevPos = 30` (tọa độ hồi sinh `(1573, 3357)`, Mps `(50336, 107424)`)
  - `RevPos = 31` (tọa độ hồi sinh `(1454, 3270)`, Mps `(46528, 104640)`)
  - `RevPos = 32` (tọa độ hồi sinh `(1474, 3177)`, Mps `(47168, 101664)`)
  - `RevPos = 33` (tọa độ hồi sinh `(1704, 3236)`, Mps `(54528, 103552)`)
- **Trạm xe & Bến thuyền (`station.txt`, `wharf.txt`, `wharfprice.txt`)**:
  - `CurStation = 5` (`Xa phu` gọi `CityStationCommon` — cho phép sử dụng ngay từ `Lv 1`, hỗ trợ đi các thành thị/thôn trấn đã qua, Đảo Tẩy Tủy, Hoa Sơn Cảnh Kỹ Trường `Map 2` và Nhiệm vụ Tín Sứ `Map 387..389`).
  - `CurWharf = 4`: 2 Thuyền Phu bến Hán Thủy (1296,3480 / 1311,3476 — CurWharf = 4, yêu cầu Lv >= 5).
- **Tổng kiểm kê thực thể Runtime Active trên Legacy Oracle (`v1`)**:
  - **Dialog NPCs (`Kind == 3`)**: **94/94** (`71` tĩnh trong `Region_S.dat` + `21` từ `autoexec.lua` + `2` từ `wlls_autoexec.lua`; loại trừ `1` spawner sự kiện Trung Thu không kích hoạt).
  - **Map Objects (`OBJ_SECTION`)**: **25/25** (`5` Bảo rương `OpenBox() + SetRevPos(...)`, các bảng cáo thị Công Thành Chiến `citybulletin.lua`, bảng xếp hạng `ShowLadder(3, 1, 2, 3)`, cột lộ tiêu và vật thể nhiệm vụ môn phái).
  - **Traps / Portals (`TRAP_SECTION`)**: **9/9** (`4` cổng thành đổi `FightMode` song hướng `0 <-> 1` kèm `AddStation(5)` + `5` portal liên bản đồ: `Trap 948300338` -> `Map 323` (`inMinWorld=True`), `Trap 1397835010` -> `Map 90` (`inMinWorld=True`), `Trap 1938385781` -> `Map 81` (`inMinWorld=True`), `Trap 2366506913` -> `Map 101` (`inMinWorld=True`), `Trap 3721490225` -> `Map 79` (`inMinWorld=True`)).
  - **Scripted Monsters (`OnDeath`)**: **0/0 nhóm** (thành thị không có mộc nhân/quái gắn script tĩnh trong `Region_S`).
  - **Ambient Monsters ngoại thành**: `1265` cá thể (`Gấu` x204, `Nhím` x672, `Heo rừng` x254, `Linh Miêu` x135).

---

## 2. Chuẩn bị Nhân vật & Lộ trình Mốc Cấp độ / Trạng thái

1. **Mốc `Lv 1` (`T=0` tạo nhân vật tại `nativePlaceId = 53`, dịch chuyển sang `Map 78`, `FightMode = 0`)**:
   - Kiểm chứng toàn bộ các vật thể tĩnh phi thu thập (`Bảo rương`, `Bảng cáo thị Công Thành`, `Bảng xếp hạng ShowLadder`, `Bia đá / Lộ tiêu`), luôn đóng thoại sạch bằng `close_dialog`.
   - Kiểm chứng nhánh chặn cấp độ thấp trên toàn bộ **3 NPC có điều kiện cấp độ**: `Dã Tẩu` `(1595,3288)` (`Lv >= 10`), `Thuyền Phu` `(1296,3480)` (`Lv >= 5`), `Thuyền Phu` `(1311,3476)` (`Lv >= 5`), đồng thời xác nhận `Xa phu` thành thị mở menu bình thường ở `Lv 1`.
   - Kiểm chứng nhánh chặn `Lv < 40` tại portal Chiến trường Tống Kim (`948300338`).
2. **Kiểm chứng Song Hướng Cổng Thành (`0 <-> 1`)**:
   - Bước qua từng cổng trong tổng số **4/4 cổng thành** theo đủ **2 chiều**: từ nội thành ra ngoại thành (`FightMode 0 -> 1`) và từ ngoại thành trở vào nội thành (`FightMode 1 -> 0`).
3. **Mốc `Lv 80` + `500.000 lượng` + `Hàng Long Bất Vũ (ID 14, Lv 5)`**:
   - Quét phủ `100%` (`94/94`) Dialog NPCs thông qua **26 tâm phủ Greedy Disk Set-Cover + 2-opt TSP** nằm trọn trong biên `3x3 Region AOI`, kết hợp `interact_npc` tường minh theo tọa độ cho toàn bộ `Xa phu`, `Thuyền Phu` và các NPC có cổng cấp độ ở trạng thái đã mở khóa (`Unlocked`).
   - Thực thi **Giao dịch Wire Thực**: mở `Chủ tiệm tạp hóa` (`store_sel_extend()` -> `optionIndex = 2` `"Giao dịch"` -> `Sale(11)`) mua vật phẩm thật bằng `buy_shop_item` (`0x5D`), và mở `Bảo rương 1` gửi/rút thật `500 lượng` bằng `store_money` (`0x73`).
   - Thực thi chuỗi nhiệm vụ đặc thù của `Tương Dương Phủ`, thu thập vật thể nhiệm vụ nội bản đồ (không đi tắt GM) và bước qua toàn bộ **5/5 portal liên bản đồ**.

---

## 3. Lộ trình Khảo sát Từng Phân khu & Tâm phủ Set-Cover

| Phân khu | Tâm `gm_teleport` sạch (`srvObs=0, cliObs=0, trapId=0`) | Phạm vi & Thực thể kiểm chứng |
| :--- | :--- | :--- |
| **Stage 1 — Vật Thể & Cổng Chặn `Lv 1`** | `(1527,2919)`, `(1555,2919)`, `(1643,2999)`, `(1660,3017)`, `(1757,3095)`, `(1482,3164)`, `(1465,3179)`, `(1562,3220)` *(+13 tâm sạch)* | Toàn bộ Map Objects tĩnh (Rương, Cáo thị, Bia đá, Lộ tiêu) + 3 NPC chặn cấp `Lv 1` + `Xa phu` `Lv 1` |
| **Stage 2 — 4 Cổng Thành Song Hướng (`0 <-> 1`)** | `(1429,3297)`, `(1426,3301)`, `(1711,3220)`, `(1714,3216)`, `(1463,3165)`, `(1460,3161)`, `(1618,3413)`, `(1621,3417)` | Kiểm chứng đủ chiều xuất thành (`0 -> 1`) và nhập thành (`1 -> 0`) trên toàn bộ 4/4 cổng thành |
| **Stage 3 — Set-Cover 94 NPC & Thương Mại (`Lv 80`)** | **Hub #01..#26**: #01`(1556,3213)`, #02`(1530,3224)`, #03`(1540,3256)`, #04`(1570,3264)`, #05`(1597,3229)`, #06`(1629,3261)`, #07`(1667,3251)`, #08`(1712,3224)`, #09`(1781,3213)`, #10`(1615,3185)` .. #26`(1358,3514)` | Phủ `94/94` Dialog NPCs (`3x3 Region AOI`), mở khóa toàn bộ `Xa phu` / `Thuyền Phu` / `Dã Tẩu`, mua thật tại `Sale(11)` (`0x5D`) & gửi/rút `500 lượng` tại Rương (`0x73`) |
| **Stage 4 — Nhiệm Vụ Thành Thị, Vật Thể Thu Thập & Chiến Đấu** | `(1605,3301)`, `(1609,3339)`, `(1628,3260)`, `(1647,3274)`, `(1552,3215)`, `(1419,2984)`, `(1465,2984)`, `(1359,3088)` *(+6 tâm sạch)* | Chuỗi nhiệm vụ đặc thù nội thành, sòng bạc `input_number`, Ăn mày `Skill 400`, vật thể môn phái & quái gắn script |
| **Stage 5 — 5 Portal Liên Bản Đồ (`Lv 80`)** | `(1771,3085)`, `(1656,2991)`, `(1545,2907)`, `(1802,3430)`, `(1638,3194)`, `(1584,3238)` | Bước qua toàn bộ `5/5` portal ngoại cảnh + khứ hồi Nha Môn Bí Đạo `Map 78 <-> Map 79` và quay về tâm thành |

---

## 4. Ma trận Nhiệm vụ, Học Kỹ năng & Chức năng Liên phái

| Mã / Tên cơ chế | NPC / Vật thể tham gia | Biến `Task` & Vật phẩm Ground Truth | Chuỗi chuyển trạng thái kiểm chứng |
| :--- | :--- | :--- | :--- |
| **Võ Đang Cấp 20 & Cấp 50 (`Task 5`)** | Chủ tiệm tạp hóa `(1629,3260)`, Đặng Gia tẩu tử `(1647,3273)` | `Task 5`: `5160 -> 5170 -> 5200` (Đạo bào `66/67/68`); `12850 -> 12880` | Giao đạo bào rách & tơ Thiên Tằm sửa áo đạo bào tại Tạp hóa; cứu trợ Đặng Gia tẩu tử |
| **Võ Đang Xuất Sư Cấp 60 (`Task 5` & `Task 17`)** | Thợ rèn `(1551,3214)`, 9 mỏ khoáng Tây Nam (`wdobj09/10/11.lua`), Nha Môn Vệ binh `(1593,3206)` & `Map 79` | `Task 5 = 15380`, `Task 17` byte `1..3`; `Từ Thiết (138)`, `Lượng Ngân (118)`, `Xích Đồng (121)` | Nhận nhiệm vụ rèn binh khí -> đào thật đủ `9/9` mỏ khoáng rừng Tây Nam -> vượt hành lang 45° vào Nha Môn Bí Đạo (`Map 79`) khứ hồi |
| **Quảng Trường Chế Tạo 15 NPC (`autoexec.lua`)** | Hoàng Bảo Câu, Bậc Thầy Dị Dung, Thợ Rèn Huyền Tinh / Truyền Thuyết / Vô Song / Kim Hoàng, Thợ Luyện Đồ Xanh, Thảo Dược Tỷ Tỷ, Dược Sư Thần Bí, Nông Dân Đảo Đào Hoa, Túy Tiên, Công Trạng Quan, Thương Nhân Vô Danh / Trang Bị, Cột Cờ | Tiền Đồng, Huyền Tinh, Phúc Duyên, Tống Kim (`Task 747`), Tín Sứ (`Task 1205`) | Phủ trọn 15/15 NPC chế tạo & quy đổi đặc thù tại Quảng trường Nha Môn Tương Dương |
| **Cổng Báo Danh Tống Kim (`Trap 948300338`)** | Cổng Chiến trường Tống Kim `(1774,3084)` | `Lv < 40` chặn `Talk` vs `Lv 80` vào `Map 324` (`SetFightState(0)`) | Kiểm chứng đối ngẫu chặn ở `Lv 1` và chuyển map thật sang `Map 324` ở `Lv 80` |

---

## 5. Dự báo Sai lệch (`Legacy-vs-Reborn Gap Forecast`)

1. **Độ phủ Resolver & Script Thành Thị (Wave 2A Parity)**:
   - Toàn bộ script NPC chức năng dùng chung (`MoneychangerDialogScript`, `TownTeleporterDialogScript`, `CourierOfficialDialogScript`, `MapSignboardObjectScript` `citybulletin.lua`), 15 NPC chế tạo/quy đổi Quảng trường Tương Dương, 13 NPC Sự kiện Tháng (`sukien_nam`), Thần bí Thương Nhân / Thiết Tượng Lâm An, chuỗi Tôn Uyển (`Map 11`), Du Tương Tân (`Map 11`), Bạch Công Tử (`Map 37`) và 3 hàng kẹo Thiên Nhẫn 150 (`Map 176`) đã được ánh xạ và khóa kiểm thử trong `SevenCitiesFullParityTests.cs`.
   - Menu `Chủ tiệm tạp hóa` thành thị trên Legacy gọi `store_sel_extend()` trong `global_zahuodian.lua`, chèn 2 dòng sự kiện (`"Mua Kim thạch"` `Sale(165)` ở `optionIndex = 0` và `"Mua thiệp chúc Tết"` `Sale(148)` ở `optionIndex = 1`) trước `"Giao dịch/yes"` (`optionIndex = 2` -> `Sale(11)`) — cần lưu ý thứ tự nút khi đối chiếu gói tin `Say` 1-1 trên WireParityProxy.
2. **Tuyến Thuyền Phu (`wharf.txt`) & Nhiệm vụ Phụ Liên Bản Đồ**:
   - Các tuyến thuyền thành thị (`CurWharf`) và một số NPC nhiệm vụ thế giới/nhánh phụ sâu (`yandibaozang_main.lua` Viêm Đế Bảo Tàng, `gongnv_npc.lua` Chưởng Đăng Cung Nữ thuộc phạm vi phó bản) cần đảm bảo đồng bộ đầy đủ menu khi chạy E2E đối chiếu Wire.
3. **Cấu hình Gói Zero-Sim (`MINIMAL_TEST_MAPS`)**:
   - Bản đồ chính `Map 78` (`Tương Dương Phủ`) đã có mặt trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`).
   - Toàn bộ `5/5` bản đồ đích của portal ngoại cảnh (`[323, 90, 81, 101, 79]`) đều đã nằm sẵn trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`), sẵn sàng chạy Live E2E `T=0` ngay lập tức.

---

## 6. Kết quả Kiểm toán Tĩnh & Đối Chiếu Sống `T=0` (`Zero-Drift Locked`)

- **Kiểm toán tĩnh (`audit_map_scenario.py audit --strict`)**: **`[PASS]` 100%**
  - `TotalSteps`: **237 bước**
  - `DialogNPCs`: **94/94 (`100%`)**
  - `MapObjects`: **25/25 (`100%`)**
  - `Traps`: **9/9 (`100%`)**
  - `ScriptedMonsterGroups`: **0/0 (`100%`)**
  - `Terrain / Sequence / State & Economy Branch Gaps`: **`0`**
- **Đối chiếu sống `T=0` (`WireParityProxy` Dual-Run `wf-iter-13` — `legacy-linux` `v1` vs `reborn-server`)**: **`[PASS]` `Zero-Drift Locked`**
  - `PassedSteps`: **`237 / 237` (`100%`)**
  - `StepFailures`: **`0`**
  - `ProtocolViolations`: **`0`**
  - `CriticalFindings`: **`0`** (hội tụ từ `6.161 -> 0` qua 33 cụm đối chứng Ground Truth `C01..C33`, khóa kiểm thử bất biến trong `Map078XiangyangConvergenceParityTests.cs` và `TownPortalDisabledFlagTransitionIntegrationTests.cs`)
  - `WarningFindings`: `372` (nhiễu bất đồng bộ AOI/PRNG hợp lệ trong pool đã xác minh)
- **Khóa kiểm thử tự động**: Đã đăng ký vào `WireParityScenarioAndPathfinderTests.cs` (kiểm chứng đồng thời tính hợp lệ địa hình `Region_S` + `Region_C` + `TrapGrid` và cổng `audit_map_scenario.py --strict`) và khóa sổ cơ học `maps_world::map_078 -> zero_drift_locked` trong `parity_master_ledger.json`.
