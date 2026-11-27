# Khảo Sát Toàn Diện Bản Đồ 162 — Đại Lý Phủ (`legacy-server/bin/` 100% Ground Truth)

Tài liệu đặc tả khảo sát đầu-cuối đồng bộ 1-1 với kịch bản tự động [162_dai-ly.scenario.json](./162_dai-ly.scenario.json), được kiểm toán định lượng bằng [audit_map_scenario.py](../../../../.agents/skills/khao-sat-ban-do/scripts/audit_map_scenario.py) đạt **`[PASS]` 100% độ phủ thực thể & nhánh trạng thái**.

---

## 1. Thông tin Bản đồ & Kiểm kê Thực thể Ground Truth

- **Map ID**: `162` (`Đại Lý Phủ` — Kinh thành vùng Tây Nam Nam bên bờ Nhĩ Hải, kết nối Thạch Cổ Trấn, Thúy Yên Môn, Điểm Thương Sơn, Thiên Tầm Tháp Tầng 1 và Ác Bá Gia Địa Đạo)
- **Đường dẫn nhị phân (`maplist.ini`)**: `西南南区\大理\大理府` (`Regions: X = 76..117, Y = 90..112`)
- **Điểm hồi sinh (`revivepos.ini`)**:
  - `RevPos = 63` (tọa độ hồi sinh `(1579, 3135)`, Mps `(50528, 100320)`)
  - `RevPos = 64` (tọa độ hồi sinh `(1629, 3156)`, Mps `(52128, 100992)`)
- **Trạm xe & Bến thuyền (`station.txt`, `wharf.txt`, `wharfprice.txt`)**:
  - `CurStation = 3` (`Xa phu` gọi `CityStationCommon` — cho phép sử dụng ngay từ `Lv 1`, hỗ trợ đi các thành thị/thôn trấn đã qua, Đảo Tẩy Tủy, Hoa Sơn Cảnh Kỹ Trường `Map 2` và Nhiệm vụ Tín Sứ `Map 387..389`).
  - `CurWharf = 9`: Thuyền Phu bến Nhĩ Hải (1633, 2932 — CurWharf = 9, yêu cầu Lv >= 5) & Thuyền gia (1639, 2927).
- **Tổng kiểm kê thực thể Runtime Active trên Legacy Oracle (`v1`)**:
  - **Dialog NPCs (`Kind == 3`)**: **84/84** (`75` tĩnh trong `Region_S.dat` + `7` từ `autoexec.lua` + `2` từ `wlls_autoexec.lua`; loại trừ `1` spawner sự kiện Trung Thu không kích hoạt).
  - **Map Objects (`OBJ_SECTION`)**: **13/13** (`2` Bảo rương `OpenBox() + SetRevPos(...)`, các bảng cáo thị Công Thành Chiến `citybulletin.lua`, bảng xếp hạng `ShowLadder(3, 1, 2, 3)`, cột lộ tiêu và vật thể nhiệm vụ môn phái).
  - **Traps / Portals (`TRAP_SECTION`)**: **8/8** (`3` cổng thành đổi `FightMode` song hướng `0 <-> 1` kèm `AddStation(3)` + `5` portal liên bản đồ: `Trap 60994317` -> `Map 163` (`inMinWorld=False`), `Trap 1515899770` -> `Map 164` (`inMinWorld=False`), `Trap 2633552488` -> `Map 154` (`inMinWorld=True`), `Trap 2665811767` -> `Map 153` (`inMinWorld=True`), `Trap 3188793976` -> `Map 167` (`inMinWorld=False`)).
  - **Scripted Monsters (`OnDeath`)**: **0/0 nhóm** (thành thị không có mộc nhân/quái gắn script tĩnh trong `Region_S`).
  - **Ambient Monsters ngoại thành**: `637` cá thể (`Kim Di Hầu` x154, `Di hầu` x230, `Thằn lằn đỏ` x253).

---

## 2. Chuẩn bị Nhân vật & Lộ trình Mốc Cấp độ / Trạng thái

1. **Mốc `Lv 1` (`T=0` tạo nhân vật tại `nativePlaceId = 53`, dịch chuyển sang `Map 162`, `FightMode = 0`)**:
   - Kiểm chứng toàn bộ các vật thể tĩnh phi thu thập (`Bảo rương`, `Bảng cáo thị Công Thành`, `Bảng xếp hạng ShowLadder`, `Bia đá / Lộ tiêu`), luôn đóng thoại sạch bằng `close_dialog`.
   - Kiểm chứng nhánh chặn cấp độ thấp trên toàn bộ **2 NPC có điều kiện cấp độ**: `Thuyền Phu` `(1633,2932)` (`Lv >= 5`), `Dã Tẩu` `(1651,3225)` (`Lv >= 10`), đồng thời xác nhận `Xa phu` thành thị mở menu bình thường ở `Lv 1`.
   - Xác nhận các cổng thành thị đều ở trạng thái phi chiến đấu chuẩn bị kiểm tra song hướng.
2. **Kiểm chứng Song Hướng Cổng Thành (`0 <-> 1`)**:
   - Bước qua từng cổng trong tổng số **3/3 cổng thành** theo đủ **2 chiều**: từ nội thành ra ngoại thành (`FightMode 0 -> 1`) và từ ngoại thành trở vào nội thành (`FightMode 1 -> 0`).
3. **Mốc `Lv 80` + `500.000 lượng` + `Hàng Long Bất Vũ (ID 14, Lv 5)`**:
   - Quét phủ `100%` (`84/84`) Dialog NPCs thông qua **26 tâm phủ Greedy Disk Set-Cover + 2-opt TSP** nằm trọn trong biên `3x3 Region AOI`, kết hợp `interact_npc` tường minh theo tọa độ cho toàn bộ `Xa phu`, `Thuyền Phu` và các NPC có cổng cấp độ ở trạng thái đã mở khóa (`Unlocked`).
   - Thực thi **Giao dịch Wire Thực**: mở `Chủ tiệm tạp hóa` (`store_sel_extend()` -> `optionIndex = 2` `"Giao dịch"` -> `Sale(17)`) mua vật phẩm thật bằng `buy_shop_item` (`0x5D`), và mở `Bảo rương 1` gửi/rút thật `500 lượng` bằng `store_money` (`0x73`).
   - Thực thi chuỗi nhiệm vụ đặc thù của `Đại Lý Phủ`, thu thập vật thể nhiệm vụ nội bản đồ (không đi tắt GM) và bước qua toàn bộ **5/5 portal liên bản đồ**.

---

## 3. Lộ trình Khảo sát Từng Phân khu & Tâm phủ Set-Cover

| Phân khu | Tâm `gm_teleport` sạch (`srvObs=0, cliObs=0, trapId=0`) | Phạm vi & Thực thể kiểm chứng |
| :--- | :--- | :--- |
| **Stage 1 — Vật Thể & Cổng Chặn `Lv 1`** | `(1575,3132)`, `(1678,3132)`, `(1625,3152)`, `(1279,3254)`, `(1482,3276)`, `(1689,3286)`, `(1841,3366)`, `(1687,3505)` *(+3 tâm sạch)* | Toàn bộ Map Objects tĩnh (Rương, Cáo thị, Bia đá, Lộ tiêu) + 2 NPC chặn cấp `Lv 1` + `Xa phu` `Lv 1` |
| **Stage 2 — 3 Cổng Thành Song Hướng (`0 <-> 1`)** | `(1684,3117)`, `(1689,3110)`, `(1443,3308)`, `(1438,3316)`, `(1723,3311)`, `(1727,3318)` | Kiểm chứng đủ chiều xuất thành (`0 -> 1`) và nhập thành (`1 -> 0`) trên toàn bộ 3/3 cổng thành |
| **Stage 3 — Set-Cover 84 NPC & Thương Mại (`Lv 80`)** | **Hub #01..#26**: #01`(1570,3209)`, #02`(1538,3179)`, #03`(1515,3150)`, #04`(1467,3167)`, #05`(1505,3194)`, #06`(1540,3247)`, #07`(1487,3232)`, #08`(1438,3313)`, #09`(1507,3290)`, #10`(1550,3292)` .. #26`(1639,2927)` | Phủ `84/84` Dialog NPCs (`3x3 Region AOI`), mở khóa toàn bộ `Xa phu` / `Thuyền Phu` / `Dã Tẩu`, mua thật tại `Sale(17)` (`0x5D`) & gửi/rút `500 lượng` tại Rương (`0x73`) |
| **Stage 4 — Nhiệm Vụ Thành Thị, Vật Thể Thu Thập & Chiến Đấu** | `(1536,3241)`, `(1459,3160)`, `(1457,3141)`, `(1457,3145)`, `(1484,3142)`, `(1474,3146)`, `(1676,3115)`, `(1468,3168)` *(+2 tâm sạch)* | Chuỗi nhiệm vụ đặc thù nội thành, sòng bạc `input_number`, Ăn mày `Skill 400`, vật thể môn phái & quái gắn script |
| **Stage 5 — 5 Portal Liên Bản Đồ (`Lv 80`)** | `(1702,3184)`, `(1721,3242)`, `(1846,3368)`, `(1684,3504)`, `(1273,3257)`, `(1578,3135)` | Bước qua toàn bộ `5/5` portal ngoại cảnh và quay về tâm thành |

---

## 4. Ma trận Nhiệm vụ, Học Kỹ năng & Chức năng Liên phái

| Mã / Tên cơ chế | NPC / Vật thể tham gia | Biến `Task` & Vật phẩm Ground Truth | Chuỗi chuyển trạng thái kiểm chứng |
| :--- | :--- | :--- | :--- |
| **Thúy Yên Cấp 30 Bắt Côn Trùng (`Task 6`)** | 3 `Trùng đỏ` (`dataId = 273`) & 2 `Bích thường Phụng Điệp` (`dataId = 274`) | `Task 6`: `30*256+20`; `AddEventItem(4)` & `AddEventItem(3)` | Thu thập trực tiếp đủ `5/5` vật thể côn trùng/bướm quanh bờ hồ Đại Lý |
| **Chính Tuyến Nam Cung Phi Vân (`Task 1001`) & Trung Lập (`Task 1057`)** | Mạc Sầu `(1469,3168)`, Mạc Xảo Nhi `(1468,3167)`, Long Truy Vũ `(1446,3179)`, Đoàn Lão Hán `(1510,3275)` | `Task 1001`, `Task 1057`, `Task 6` | Kiểm chứng cụm NPC cốt truyện chính phái & trung lập tại Đại Lý Phủ |
| **Dịch Quan Đại Lý & Sòng Bạc** | Dịch quan `(职能_驿官.lua)`, Chủ sòng bạc `(职能_赌场老板.lua)` | `Task 12`, `AskClientForNumber` (`0x82`) | Kiểm chứng Dịch quan đưa thư và đặt cược `input_number = 10` |

---

## 5. Dự báo Sai lệch (`Legacy-vs-Reborn Gap Forecast`)

1. **Độ phủ Resolver & Script Thành Thị (Wave 2A Parity)**:
   - Toàn bộ script NPC chức năng dùng chung (`MoneychangerDialogScript`, `TownTeleporterDialogScript`, `CourierOfficialDialogScript`, `MapSignboardObjectScript` `citybulletin.lua`), 15 NPC chế tạo/quy đổi Quảng trường Tương Dương, 13 NPC Sự kiện Tháng (`sukien_nam`), Thần bí Thương Nhân / Thiết Tượng Lâm An, chuỗi Tôn Uyển (`Map 11`), Du Tương Tân (`Map 11`), Bạch Công Tử (`Map 37`) và 3 hàng kẹo Thiên Nhẫn 150 (`Map 176`) đã được ánh xạ và khóa kiểm thử trong `SevenCitiesFullParityTests.cs`.
   - Menu `Chủ tiệm tạp hóa` thành thị trên Legacy gọi `store_sel_extend()` trong `global_zahuodian.lua`, chèn 2 dòng sự kiện (`"Mua Kim thạch"` `Sale(165)` ở `optionIndex = 0` và `"Mua thiệp chúc Tết"` `Sale(148)` ở `optionIndex = 1`) trước `"Giao dịch/yes"` (`optionIndex = 2` -> `Sale(17)`) — cần lưu ý thứ tự nút khi đối chiếu gói tin `Say` 1-1 trên WireParityProxy.
2. **Tuyến Thuyền Phu (`wharf.txt`) & Nhiệm vụ Phụ Liên Bản Đồ**:
   - Các tuyến thuyền thành thị (`CurWharf`) và một số NPC nhiệm vụ thế giới/nhánh phụ sâu (`yandibaozang_main.lua` Viêm Đế Bảo Tàng, `gongnv_npc.lua` Chưởng Đăng Cung Nữ thuộc phạm vi phó bản) cần đảm bảo đồng bộ đầy đủ menu khi chạy E2E đối chiếu Wire.
3. **Cấu hình Gói Zero-Sim (`MINIMAL_TEST_MAPS`)**:
   - Bản đồ chính `Map 162` (`Đại Lý Phủ`) đã có mặt trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`).
   - Các bản đồ ngoại vi `[163, 164, 167]` hiện có `inMinWorld = False` trong `MINIMAL_TEST_MAPS` của `pack_legacy_profiles.py`; trước khi chạy Live E2E `T=0` qua các portal này, cần mở thêm các ID đích tương ứng vào `MINIMAL_TEST_MAPS` và đóng gói lại `jxser-v1.tar.gz` (các portal nối sang `[154, 153]` đã sẵn sàng `inMinWorld = True`).

---

## 6. `Open Gaps` & Trạng thái Kiểm toán Tĩnh

- **Kiểm toán tĩnh (`audit_map_scenario.py audit --strict`)**: **`[PASS]` 100%**
  - `TotalSteps`: **171 bước**
  - `DialogNPCs`: **84/84 (`100%`)**
  - `MapObjects`: **13/13 (`100%`)**
  - `Traps`: **8/8 (`100%`)**
  - `ScriptedMonsterGroups`: **0/0 (`100%`)**
  - `Terrain / Sequence / State & Economy Branch Gaps`: **`0`**
- **Khóa kiểm thử tự động**: Đã đăng ký vào `WireParityScenarioAndPathfinderTests.cs` (kiểm chứng đồng thời tính hợp lệ địa hình `Region_S` + `Region_C` + `TrapGrid` và cổng `audit_map_scenario.py --strict`).
