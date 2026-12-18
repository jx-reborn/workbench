# Khảo Sát Toàn Diện Bản Đồ 037 — Biện Kinh Phủ (`legacy-server/bin/` 100% Ground Truth)

Tài liệu đặc tả khảo sát đầu-cuối đồng bộ 1-1 với kịch bản tự động [037_bien-kinh.scenario.json](./037_bien-kinh.scenario.json), được kiểm toán định lượng bằng [audit_map_scenario.py](../../../../.agents/skills/khao-sat-ban-do/scripts/audit_map_scenario.py) đạt **`[PASS]` 100% độ phủ thực thể & nhánh trạng thái**.

---

## 1. Thông tin Bản đồ & Kiểm kê Thực thể Ground Truth

- **Map ID**: `37` (`Biện Kinh Phủ` — Kinh đô vùng Trung Nguyên Bắc, giao điểm chiến lược nối Chu Tiên Trấn, Thiếu Lâm Phái, Thiên Nhẫn Giáo, Thiết Tháp Mê Cung, Phục Ngưu Sơn Tây và Lâm Du Quan)
- **Đường dẫn nhị phân (`maplist.ini`)**: `中原北区\汴京\汴京` (`Regions: X = 68..140, Y = 71..121`)
- **Điểm hồi sinh (`revivepos.ini`)**:
  - `RevPos = 23` (tọa độ hồi sinh `(1726, 3100)`, Mps `(55232, 99200)`)
  - `RevPos = 24` (tọa độ hồi sinh `(1696, 3218)`, Mps `(54272, 102976)`)
  - `RevPos = 25` (tọa độ hồi sinh `(1622, 3016)`, Mps `(51904, 96512)`)
  - `RevPos = 26` (tọa độ hồi sinh `(1856, 2966)`, Mps `(59392, 94912)`)
- **Trạm xe & Bến thuyền (`station.txt`, `wharf.txt`, `wharfprice.txt`)**:
  - `CurStation = 4` (`Xa phu` gọi `CityStationCommon` — cho phép sử dụng ngay từ `Lv 1`, hỗ trợ đi các thành thị/thôn trấn đã qua, Đảo Tẩy Tủy, Hoa Sơn Cảnh Kỹ Trường `Map 2` và Nhiệm vụ Tín Sứ `Map 387..389`).
  - `CurWharf = 3`: 3 Thuyền Phu bến Hoàng Hà (1924,2448 / 1905,2464 / 1931,2470 — CurWharf = 3, yêu cầu Lv >= 5).
- **Tổng kiểm kê thực thể Runtime Active trên Legacy Oracle (`v1`)**:
  - **Dialog NPCs (`Kind == 3`)**: **81/81** (`68` tĩnh trong `Region_S.dat` + `11` từ `autoexec.lua` + `2` từ `wlls_autoexec.lua`; loại trừ `1` spawner sự kiện Trung Thu không kích hoạt).
  - **Map Objects (`OBJ_SECTION`)**: **14/14** (`4` Bảo rương `OpenBox() + SetRevPos(...)`, các bảng cáo thị Công Thành Chiến `citybulletin.lua`, bảng xếp hạng `ShowLadder(3, 1, 2, 3)`, cột lộ tiêu và vật thể nhiệm vụ môn phái).
  - **Traps / Portals (`TRAP_SECTION`)**: **10/10** (`4` cổng thành đổi `FightMode` song hướng `0 <-> 1` kèm `AddStation(4)` + `6` portal liên bản đồ: `Trap 603178109` -> `Map 38` (`inMinWorld=False`), `Trap 1226746604` -> `Map 45` (`inMinWorld=True`), `Trap 1519135288` -> `Map 103` (`inMinWorld=True`), `Trap 1869786836` -> `Map 100` (`inMinWorld=True`), `Trap 3473384731` -> `Map 41` (`inMinWorld=False`), `Trap 3824859199` -> `Map 319` (`inMinWorld=False`)).
  - **Scripted Monsters (`OnDeath`)**: **0/0 nhóm** (thành thị không có mộc nhân/quái gắn script tĩnh trong `Region_S`).
  - **Ambient Monsters ngoại thành**: `3030` cá thể (`Linh Miêu` x407, `Nhím` x1459, `Heo rừng` x640, `Gấu` x524).

---

## 2. Chuẩn bị Nhân vật & Lộ trình Mốc Cấp độ / Trạng thái

1. **Mốc `Lv 1` (`T=0` tạo nhân vật tại `nativePlaceId = 53`, dịch chuyển sang `Map 37`, `FightMode = 0`)**:
   - Kiểm chứng toàn bộ các vật thể tĩnh phi thu thập (`Bảo rương`, `Bảng cáo thị Công Thành`, `Bảng xếp hạng ShowLadder`, `Bia đá / Lộ tiêu`), luôn đóng thoại sạch bằng `close_dialog`.
   - Kiểm chứng nhánh chặn cấp độ thấp trên toàn bộ **5 NPC có điều kiện cấp độ**: `Thuyền Phu` `(1924,2448)` (`Lv >= 5`), `Thuyền Phu` `(1905,2464)` (`Lv >= 5`), `Thuyền Phu` `(1931,2470)` (`Lv >= 5`), `Bạch Công Tử` `(1659,3065)` (`Lv >= 20`), `Dã Tẩu` `(1735,3100)` (`Lv >= 10`), đồng thời xác nhận `Xa phu` thành thị mở menu bình thường ở `Lv 1`.
   - Xác nhận các cổng thành thị đều ở trạng thái phi chiến đấu chuẩn bị kiểm tra song hướng.
2. **Kiểm chứng Song Hướng Cổng Thành (`0 <-> 1`)**:
   - Bước qua từng cổng trong tổng số **4/4 cổng thành** theo đủ **2 chiều**: từ nội thành ra ngoại thành (`FightMode 0 -> 1`) và từ ngoại thành trở vào nội thành (`FightMode 1 -> 0`).
3. **Mốc `Lv 80` + `500.000 lượng` + `Hàng Long Bất Vũ (ID 14, Lv 5)`**:
   - Quét phủ `100%` (`81/81`) Dialog NPCs thông qua **25 tâm phủ Greedy Disk Set-Cover + 2-opt TSP** nằm trọn trong biên `3x3 Region AOI`, kết hợp `interact_npc` tường minh theo tọa độ cho toàn bộ `Xa phu`, `Thuyền Phu` và các NPC có cổng cấp độ ở trạng thái đã mở khóa (`Unlocked`).
   - Thực thi **Giao dịch Wire Thực**: mở `Chủ tiệm tạp hóa` (`store_sel_extend()` -> `optionIndex = 2` `"Giao dịch"` -> `Sale(8)`) mua vật phẩm thật bằng `buy_shop_item` (`0x5D`), và mở `Bảo rương 1` gửi/rút thật `500 lượng` bằng `store_money` (`0x73`).
   - Thực thi chuỗi nhiệm vụ đặc thù của `Biện Kinh Phủ`, thu thập vật thể nhiệm vụ nội bản đồ (không đi tắt GM) và bước qua toàn bộ **6/6 portal liên bản đồ**.

---

## 3. Lộ trình Khảo sát Từng Phân khu & Tâm phủ Set-Cover

| Phân khu | Tâm `gm_teleport` sạch (`srvObs=0, cliObs=0, trapId=0`) | Phạm vi & Thực thể kiểm chứng |
| :--- | :--- | :--- |
| **Stage 1 — Vật Thể & Cổng Chặn `Lv 1`** | `(1877,2911)`, `(1853,2956)`, `(1589,2994)`, `(1881,3000)`, `(1611,3012)`, `(1648,3036)`, `(1723,3081)`, `(1763,3141)` *(+12 tâm sạch)* | Toàn bộ Map Objects tĩnh (Rương, Cáo thị, Bia đá, Lộ tiêu) + 5 NPC chặn cấp `Lv 1` + `Xa phu` `Lv 1` |
| **Stage 2 — 4 Cổng Thành Song Hướng (`0 <-> 1`)** | `(1611,3218)`, `(1609,3223)`, `(1885,2909)`, `(1888,2905)`, `(1587,2998)`, `(1575,2987)`, `(1724,3251)`, `(1727,3255)` | Kiểm chứng đủ chiều xuất thành (`0 -> 1`) và nhập thành (`1 -> 0`) trên toàn bộ 4/4 cổng thành |
| **Stage 3 — Set-Cover 81 NPC & Thương Mại (`Lv 80`)** | **Hub #01..#25**: #01`(1767,3053)`, #02`(1777,3026)`, #03`(1815,2941)`, #04`(1885,2909)`, #05`(1862,2975)`, #06`(1861,3043)`, #07`(1845,3111)`, #08`(1791,3106)`, #09`(1760,3084)`, #10`(1723,3104)` .. #25`(1728,3254)` | Phủ `81/81` Dialog NPCs (`3x3 Region AOI`), mở khóa toàn bộ `Xa phu` / `Thuyền Phu` / `Dã Tẩu`, mua thật tại `Sale(8)` (`0x5D`) & gửi/rút `500 lượng` tại Rương (`0x73`) |
| **Stage 4 — Nhiệm Vụ Thành Thị, Vật Thể Thu Thập & Chiến Đấu** | `(1607,3108)`, `(1633,3134)`, `(1658,3065)`, `(1601,3000)`, `(1784,3041)`, `(1761,3051)` | Chuỗi nhiệm vụ đặc thù nội thành, sòng bạc `input_number`, Ăn mày `Skill 400`, vật thể môn phái & quái gắn script |
| **Stage 5 — 6 Portal Liên Bản Đồ (`Lv 80`)** | `(1648,3028)`, `(2210,3172)`, `(1554,3736)`, `(1940,3871)`, `(1124,3240)`, `(2089,2473)`, `(1725,3100)` | Bước qua toàn bộ `6/6` portal ngoại cảnh và quay về tâm thành |

---

## 4. Ma trận Nhiệm vụ, Học Kỹ năng & Chức năng Liên phái

| Mã / Tên cơ chế | NPC / Vật thể tham gia | Biến `Task` & Vật phẩm Ground Truth | Chuỗi chuyển trạng thái kiểm chứng |
| :--- | :--- | :--- | :--- |
| **Thiên Nhẫn Thư Tín Bạch Công Tử (`Task 123`)** | Bạch Công Tử `(1659,3065)` | `Task 123`: `20 -> 30` (`Lv >= 20`); `Thư của Đường Bất Nhiễm` `(4,379)` -> `Thư hồi âm của Bạch Công Tử` `(4,380)` | Kiểm chứng chặn `Lv 1` (`Lv < 20`) -> tại `Lv 80` giao Thư của Đường Bất Nhiễm nhận Thư hồi âm (`Task 123 = 30`) |
| **Dịch Trạm Đưa Thư (`Task 12`) & Quốc Chiến** | Dịch trạm dịch quan, Nội các thượng thư `(1785,3041)`, Thần tài Bách Nhân Lôi Đài `(1762,3051)` | `Task 12`, Quốc Chiến Tống–Kim, Lôi Đài | Đối thoại kiểm chứng đầy đủ Dịch quan, Nội các thượng thư, Hoàng Bảo Câu và Bách Nhân Lôi Đài |
| **Kiếp Phú Tế Bần (`Skill 400`) & Sòng Bạc** | Ăn mày `(1634,3134)` (`汴京_乞丐.lua`), Chủ sòng bạc | `Task 16`, `AskClientForNumber` (`0x82`) | Bố thí Ăn mày và đặt cược xúc xắc `input_number = 10` tại Chủ sòng bạc |

---

## 5. Dự báo Sai lệch (`Legacy-vs-Reborn Gap Forecast`)

1. **Độ phủ Resolver & Script Thành Thị (Wave 2A Parity)**:
   - Toàn bộ script NPC chức năng dùng chung (`MoneychangerDialogScript`, `TownTeleporterDialogScript`, `CourierOfficialDialogScript`, `MapSignboardObjectScript` `citybulletin.lua`), 15 NPC chế tạo/quy đổi Quảng trường Tương Dương, 13 NPC Sự kiện Tháng (`sukien_nam`), Thần bí Thương Nhân / Thiết Tượng Lâm An, chuỗi Tôn Uyển (`Map 11`), Du Tương Tân (`Map 11`), Bạch Công Tử (`Map 37`) và 3 hàng kẹo Thiên Nhẫn 150 (`Map 176`) đã được ánh xạ và khóa kiểm thử trong `SevenCitiesFullParityTests.cs`.
   - Menu `Chủ tiệm tạp hóa` thành thị trên Legacy gọi `store_sel_extend()` trong `global_zahuodian.lua`, chèn 2 dòng sự kiện (`"Mua Kim thạch"` `Sale(165)` ở `optionIndex = 0` và `"Mua thiệp chúc Tết"` `Sale(148)` ở `optionIndex = 1`) trước `"Giao dịch/yes"` (`optionIndex = 2` -> `Sale(8)`) — cần lưu ý thứ tự nút khi đối chiếu gói tin `Say` 1-1 trên WireParityProxy.
2. **Tuyến Thuyền Phu (`wharf.txt`) & Nhiệm vụ Phụ Liên Bản Đồ**:
   - Các tuyến thuyền thành thị (`CurWharf`) và một số NPC nhiệm vụ thế giới/nhánh phụ sâu (`yandibaozang_main.lua` Viêm Đế Bảo Tàng, `gongnv_npc.lua` Chưởng Đăng Cung Nữ thuộc phạm vi phó bản) cần đảm bảo đồng bộ đầy đủ menu khi chạy E2E đối chiếu Wire.
3. **Cấu hình Gói Zero-Sim (`MINIMAL_TEST_MAPS`)**:
   - Bản đồ chính `Map 37` (`Biện Kinh Phủ`) đã có mặt trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`).
   - Các bản đồ ngoại vi `[38, 41, 319]` hiện có `inMinWorld = False` trong `MINIMAL_TEST_MAPS` của `pack_legacy_profiles.py`; trước khi chạy Live E2E `T=0` qua các portal này, cần mở thêm các ID đích tương ứng vào `MINIMAL_TEST_MAPS` và đóng gói lại `jxser-v1.tar.gz` (các portal nối sang `[45, 103, 100]` đã sẵn sàng `inMinWorld = True`).

---

## 6. `Open Gaps` & Trạng thái Kiểm toán Tĩnh

- **Kiểm toán tĩnh (`audit_map_scenario.py audit --strict`)**: **`[PASS]` 100%**
  - `TotalSteps`: **210 bước**
  - `DialogNPCs`: **81/81 (`100%`)**
  - `MapObjects`: **14/14 (`100%`)**
  - `Traps`: **10/10 (`100%`)**
  - `ScriptedMonsterGroups`: **0/0 (`100%`)**
  - `Terrain / Sequence / State & Economy Branch Gaps`: **`0`**
- **Khóa kiểm thử tự động**: Đã đăng ký vào `WireParityScenarioAndPathfinderTests.cs` (kiểm chứng đồng thời tính hợp lệ địa hình `Region_S` + `Region_C` + `TrapGrid` và cổng `audit_map_scenario.py --strict`).
