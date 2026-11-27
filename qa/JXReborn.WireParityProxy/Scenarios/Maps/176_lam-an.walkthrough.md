# Khảo Sát Toàn Diện Bản Đồ 176 — Lâm An Phủ (`legacy-server/bin/` 100% Ground Truth)

Tài liệu đặc tả khảo sát đầu-cuối đồng bộ 1-1 với kịch bản tự động [176_lam-an.scenario.json](./176_lam-an.scenario.json), được kiểm toán định lượng bằng [audit_map_scenario.py](../../../../.agents/skills/khao-sat-ban-do/scripts/audit_map_scenario.py) đạt **`[PASS]` 100% độ phủ thực thể & nhánh trạng thái**.

---

## 1. Thông tin Bản đồ & Kiểm kê Thực thể Ground Truth

- **Map ID**: `176` (`Lâm An Phủ` — Kinh đô Nam Tống vùng Giang Nam (126 Dialog NPCs), nơi đặt Hoàng Cung, Tiền Trang Tiền Đồng, Thần Bí Thương Nhân & Thần Bí Thiết Tượng, kết nối La Tiêu Sơn và Mạc Không Nguyệt Cư Sở)
- **Đường dẫn nhị phân (`maplist.ini`)**: `江南区\临安\临安` (`Regions: X = 54..122, Y = 70..116`)
- **Điểm hồi sinh (`revivepos.ini`)**:
  - `RevPos = 67` (tọa độ hồi sinh `(1395, 3318)`, Mps `(44640, 106176)`)
  - `RevPos = 68` (tọa độ hồi sinh `(1685, 3285)`, Mps `(53920, 105120)`)
  - `RevPos = 69` (tọa độ hồi sinh `(1569, 2938)`, Mps `(50208, 94016)`)
  - `RevPos = 70` (tọa độ hồi sinh `(1592, 2925)`, Mps `(50944, 93600)`)
- **Trạm xe & Bến thuyền (`station.txt`, `wharf.txt`, `wharfprice.txt`)**:
  - `CurStation = 7` (`Xa phu` gọi `CityStationCommon` — cho phép sử dụng ngay từ `Lv 1`, hỗ trợ đi các thành thị/thôn trấn đã qua, Đảo Tẩy Tủy, Hoa Sơn Cảnh Kỹ Trường `Map 2` và Nhiệm vụ Tín Sứ `Map 387..389`).
  - `CurWharf = 11`: Thuyền Phu bến Tiền Đường (1604, 2550 — CurWharf = 11, yêu cầu Lv >= 5).
- **Tổng kiểm kê thực thể Runtime Active trên Legacy Oracle (`v1`)**:
  - **Dialog NPCs (`Kind == 3`)**: **126/126** (`106` tĩnh trong `Region_S.dat` + `18` từ `autoexec.lua` + `2` từ `wlls_autoexec.lua`; loại trừ `1` spawner sự kiện Trung Thu không kích hoạt).
  - **Map Objects (`OBJ_SECTION`)**: **6/6** (`3` Bảo rương `OpenBox() + SetRevPos(...)`, các bảng cáo thị Công Thành Chiến `citybulletin.lua`, bảng xếp hạng `ShowLadder(3, 1, 2, 3)`, cột lộ tiêu và vật thể nhiệm vụ môn phái).
  - **Traps / Portals (`TRAP_SECTION`)**: **7/7** (`5` cổng thành đổi `FightMode` song hướng `0 <-> 1` kèm `AddStation(7)` + `2` portal liên bản đồ: `Trap 622381604` -> `Map 233` (`inMinWorld=False`), `Trap 2493074138` -> `Map 179` (`inMinWorld=True`)).
  - **Scripted Monsters (`OnDeath`)**: **0/0 nhóm** (thành thị không có mộc nhân/quái gắn script tĩnh trong `Region_S`).
  - **Ambient Monsters ngoại thành**: `1000` cá thể (`Linh Miêu` x200, `Heo rừng` x386, `Nhím` x414).

---

## 2. Chuẩn bị Nhân vật & Lộ trình Mốc Cấp độ / Trạng thái

1. **Mốc `Lv 1` (`T=0` tạo nhân vật tại `nativePlaceId = 53`, dịch chuyển sang `Map 176`, `FightMode = 0`)**:
   - Kiểm chứng toàn bộ các vật thể tĩnh phi thu thập (`Bảo rương`, `Bảng cáo thị Công Thành`, `Bảng xếp hạng ShowLadder`, `Bia đá / Lộ tiêu`), luôn đóng thoại sạch bằng `close_dialog`.
   - Kiểm chứng nhánh chặn cấp độ thấp trên toàn bộ **2 NPC có điều kiện cấp độ**: `Thuyền Phu` `(1604,2550)` (`Lv >= 5`), `Dã Tẩu` `(1562,2979)` (`Lv >= 10`), đồng thời xác nhận `Xa phu` thành thị mở menu bình thường ở `Lv 1`.
   - Xác nhận các cổng thành thị đều ở trạng thái phi chiến đấu chuẩn bị kiểm tra song hướng.
2. **Kiểm chứng Song Hướng Cổng Thành (`0 <-> 1`)**:
   - Bước qua từng cổng trong tổng số **5/5 cổng thành** theo đủ **2 chiều**: từ nội thành ra ngoại thành (`FightMode 0 -> 1`) và từ ngoại thành trở vào nội thành (`FightMode 1 -> 0`).
3. **Mốc `Lv 80` + `500.000 lượng` + `Hàng Long Bất Vũ (ID 14, Lv 5)`**:
   - Quét phủ `100%` (`126/126`) Dialog NPCs thông qua **39 tâm phủ Greedy Disk Set-Cover + 2-opt TSP** nằm trọn trong biên `3x3 Region AOI`, kết hợp `interact_npc` tường minh theo tọa độ cho toàn bộ `Xa phu`, `Thuyền Phu` và các NPC có cổng cấp độ ở trạng thái đã mở khóa (`Unlocked`).
   - Thực thi **Giao dịch Wire Thực**: mở `Chủ tiệm tạp hóa` (`store_sel_extend()` -> `optionIndex = 2` `"Giao dịch"` -> `Sale(2)`) mua vật phẩm thật bằng `buy_shop_item` (`0x5D`), và mở `Bảo rương 1` gửi/rút thật `500 lượng` bằng `store_money` (`0x73`).
   - Thực thi chuỗi nhiệm vụ đặc thù của `Lâm An Phủ`, thu thập vật thể nhiệm vụ nội bản đồ (không đi tắt GM) và bước qua toàn bộ **2/2 portal liên bản đồ**.

---

## 3. Lộ trình Khảo sát Từng Phân khu & Tâm phủ Set-Cover

| Phân khu | Tâm `gm_teleport` sạch (`srvObs=0, cliObs=0, trapId=0`) | Phạm vi & Thực thể kiểm chứng |
| :--- | :--- | :--- |
| **Stage 1 — Vật Thể & Cổng Chặn `Lv 1`** | `(1608,2909)`, `(1573,2933)`, `(1687,3278)`, `(1390,3313)`, `(1690,3312)`, `(1764,3432)`, `(1603,2550)`, `(1561,2979)` *(+1 tâm sạch)* | Toàn bộ Map Objects tĩnh (Rương, Cáo thị, Bia đá, Lộ tiêu) + 2 NPC chặn cấp `Lv 1` + `Xa phu` `Lv 1` |
| **Stage 2 — 5 Cổng Thành Song Hướng (`0 <-> 1`)** | `(1252,2816)`, `(1250,2806)`, `(1329,2723)`, `(1325,2716)`, `(1617,2911)`, `(1621,2904)`, `(1714,3328)`, `(1719,3334)` *(+2 tâm sạch)* | Kiểm chứng đủ chiều xuất thành (`0 -> 1`) và nhập thành (`1 -> 0`) trên toàn bộ 5/5 cổng thành |
| **Stage 3 — Set-Cover 126 NPC & Thương Mại (`Lv 80`)** | **Hub #01..#39**: #01`(1473,3241)`, #02`(1439,3267)`, #03`(1417,3306)`, #04`(1475,3361)`, #05`(1469,3431)`, #06`(1350,3371)`, #07`(1359,3232)`, #08`(1314,3194)`, #09`(1351,3155)`, #10`(1316,3077)` .. #39`(1665,2562)` | Phủ `126/126` Dialog NPCs (`3x3 Region AOI`), mở khóa toàn bộ `Xa phu` / `Thuyền Phu` / `Dã Tẩu`, mua thật tại `Sale(2)` (`0x5D`) & gửi/rút `500 lượng` tại Rương (`0x73`) |
| **Stage 4 — Nhiệm Vụ Thành Thị, Vật Thể Thu Thập & Chiến Đấu** | `(1456,3027)`, `(1442,3061)`, `(1313,2844)`, `(1313,3194)`, `(1589,2925)`, `(1580,2934)`, `(1696,3059)`, `(1418,3091)` | Chuỗi nhiệm vụ đặc thù nội thành, sòng bạc `input_number`, Ăn mày `Skill 400`, vật thể môn phái & quái gắn script |
| **Stage 5 — 2 Portal Liên Bản Đồ (`Lv 80`)** | `(1414,2988)`, `(1765,3462)`, `(1394,3318)` | Bước qua toàn bộ `2/2` portal ngoại cảnh và quay về tâm thành |

---

## 4. Ma trận Nhiệm vụ, Học Kỹ năng & Chức năng Liên phái

| Mã / Tên cơ chế | NPC / Vật thể tham gia | Biến `Task` & Vật phẩm Ground Truth | Chuỗi chuyển trạng thái kiểm chứng |
| :--- | :--- | :--- | :--- |
| **Thiên Nhẫn Kỹ Năng Cấp 150 (`Task 2885`)** | Người bán dầu (`路人_卖油货的.lua`), Diệp Tiểu Ngọc (`路人_叶小玉.lua`), Tô Tam Nương (`粽嫂.lua`) | `Task 2885`: `4 -> 5`; `Tây Xuyên Nhũ Đường`, `Băng Đường Hồ Lô`, `Hạt Dẻ Đường` | Gia nhập Thiên Nhẫn + học kỹ năng 90/120 -> mồi `Task 2885 = 4` -> nhận đủ 3 loại kẹo tại Lâm An (`Task 2885 -> 5`) |
| **Tiền Trang Tiền Đồng & Thần Bí Lâm An** | Chủ Tiền trang `(1441,3060)`, Thần bí Thương Nhân, Thần bí thiết tượng `(1314,3194)` | Tiền Đồng (`gamebank_proc`), `Băng Tằm Vô Cực Tơ`, `Thiết Huyết Đơn` | Kiểm chứng chuỗi `Talk -> Say` Tiền Trang Lâm An và 2 NPC chế tạo/đổi vật phẩm thần bí |
| **Hoàng Cung Nam Tống & Dịch Quan Lâm An** | Tiểu Thái giám `(1630,3201)`, Thái Công Công `(1628,3209)`, Nội các thượng thư `(1478,3238)`, Dịch quan Lâm An | `Task 8`, `Task 1003`, `Task 12` | Phủ toàn bộ cụm Vệ binh Hoàng Cung, Thái giám, Nội các thượng thư và Dịch quan |

---

## 5. Dự báo Sai lệch (`Legacy-vs-Reborn Gap Forecast`)

1. **Độ phủ Resolver & Script Thành Thị (Wave 2A Parity)**:
   - Toàn bộ script NPC chức năng dùng chung (`MoneychangerDialogScript`, `TownTeleporterDialogScript`, `CourierOfficialDialogScript`, `MapSignboardObjectScript` `citybulletin.lua`), 15 NPC chế tạo/quy đổi Quảng trường Tương Dương, 13 NPC Sự kiện Tháng (`sukien_nam`), Thần bí Thương Nhân / Thiết Tượng Lâm An, chuỗi Tôn Uyển (`Map 11`), Du Tương Tân (`Map 11`), Bạch Công Tử (`Map 37`) và 3 hàng kẹo Thiên Nhẫn 150 (`Map 176`) đã được ánh xạ và khóa kiểm thử trong `SevenCitiesFullParityTests.cs`.
   - Menu `Chủ tiệm tạp hóa` thành thị trên Legacy gọi `store_sel_extend()` trong `global_zahuodian.lua`, chèn 2 dòng sự kiện (`"Mua Kim thạch"` `Sale(165)` ở `optionIndex = 0` và `"Mua thiệp chúc Tết"` `Sale(148)` ở `optionIndex = 1`) trước `"Giao dịch/yes"` (`optionIndex = 2` -> `Sale(2)`) — cần lưu ý thứ tự nút khi đối chiếu gói tin `Say` 1-1 trên WireParityProxy.
2. **Tuyến Thuyền Phu (`wharf.txt`) & Nhiệm vụ Phụ Liên Bản Đồ**:
   - Các tuyến thuyền thành thị (`CurWharf`) và một số NPC nhiệm vụ thế giới/nhánh phụ sâu (`yandibaozang_main.lua` Viêm Đế Bảo Tàng, `gongnv_npc.lua` Chưởng Đăng Cung Nữ thuộc phạm vi phó bản) cần đảm bảo đồng bộ đầy đủ menu khi chạy E2E đối chiếu Wire.
3. **Cấu hình Gói Zero-Sim (`MINIMAL_TEST_MAPS`)**:
   - Bản đồ chính `Map 176` (`Lâm An Phủ`) đã có mặt trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`).
   - Các bản đồ ngoại vi `[233]` hiện có `inMinWorld = False` trong `MINIMAL_TEST_MAPS` của `pack_legacy_profiles.py`; trước khi chạy Live E2E `T=0` qua các portal này, cần mở thêm các ID đích tương ứng vào `MINIMAL_TEST_MAPS` và đóng gói lại `jxser-v1.tar.gz` (các portal nối sang `[179]` đã sẵn sàng `inMinWorld = True`).

---

## 6. `Open Gaps` & Trạng thái Kiểm toán Tĩnh

- **Kiểm toán tĩnh (`audit_map_scenario.py audit --strict`)**: **`[PASS]` 100%**
  - `TotalSteps`: **198 bước**
  - `DialogNPCs`: **126/126 (`100%`)**
  - `MapObjects`: **6/6 (`100%`)**
  - `Traps`: **7/7 (`100%`)**
  - `ScriptedMonsterGroups`: **0/0 (`100%`)**
  - `Terrain / Sequence / State & Economy Branch Gaps`: **`0`**
- **Khóa kiểm thử tự động**: Đã đăng ký vào `WireParityScenarioAndPathfinderTests.cs` (kiểm chứng đồng thời tính hợp lệ địa hình `Region_S` + `Region_C` + `TrapGrid` và cổng `audit_map_scenario.py --strict`).
