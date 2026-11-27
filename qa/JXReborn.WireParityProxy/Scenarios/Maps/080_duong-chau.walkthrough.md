# Khảo Sát Toàn Diện Bản Đồ 080 — Dương Châu Phủ (`legacy-server/bin/` 100% Ground Truth)

Tài liệu đặc tả khảo sát đầu-cuối đồng bộ 1-1 với kịch bản tự động [080_duong-chau.scenario.json](./080_duong-chau.scenario.json), được kiểm toán định lượng bằng [audit_map_scenario.py](../../../../.agents/skills/khao-sat-ban-do/scripts/audit_map_scenario.py) đạt **`[PASS]` 100% độ phủ thực thể & nhánh trạng thái**.

---

## 1. Thông tin Bản đồ & Kiểm kê Thực thể Ground Truth

- **Map ID**: `80` (`Dương Châu Phủ` — Đô hội thương cảng vùng Trung Nguyên Nam, nơi quy tụ 9 NPC Sự kiện Tháng (Tháng 1–8 & 8/3), Phạt Ác Sứ / Thưởng Thiện Sứ, kết nối Đạo Hương Thôn, Cái Bang và Thục Cương Sơn)
- **Đường dẫn nhị phân (`maplist.ini`)**: `中原南区\扬州` (`Regions: X = 82..127, Y = 86..109`)
- **Điểm hồi sinh (`revivepos.ini`)**:
  - `RevPos = 34` (tọa độ hồi sinh `(1758, 3030)`, Mps `(56256, 96960)`)
  - `RevPos = 35` (tọa độ hồi sinh `(1716, 3233)`, Mps `(54912, 103456)`)
  - `RevPos = 36` (tọa độ hồi sinh `(1864, 3036)`, Mps `(59648, 97152)`)
  - `RevPos = 37` (tọa độ hồi sinh `(1618, 3182)`, Mps `(51776, 101824)`)
  - `RevPos = 38` (tọa độ hồi sinh `(1657, 3025)`, Mps `(53024, 96800)`)
  - `RevPos = 39` (tọa độ hồi sinh `(1908, 2845)`, Mps `(61056, 91040)`)
  - `RevPos = 40` (tọa độ hồi sinh `(1676, 3000)`, Mps `(53632, 96000)`)
- **Trạm xe & Bến thuyền (`station.txt`, `wharf.txt`, `wharfprice.txt`)**:
  - `CurStation = 6` (`Xa phu` gọi `CityStationCommon` — cho phép sử dụng ngay từ `Lv 1`, hỗ trợ đi các thành thị/thôn trấn đã qua, Đảo Tẩy Tủy, Hoa Sơn Cảnh Kỹ Trường `Map 2` và Nhiệm vụ Tín Sứ `Map 387..389`).
  - `CurWharf = 6`: Thuyền Phu bến Dương Châu (1343, 3363 — CurWharf = 6, yêu cầu Lv >= 5).
- **Tổng kiểm kê thực thể Runtime Active trên Legacy Oracle (`v1`)**:
  - **Dialog NPCs (`Kind == 3`)**: **105/105** (`79` tĩnh trong `Region_S.dat` + `24` từ `autoexec.lua` + `2` từ `wlls_autoexec.lua`; loại trừ `1` spawner sự kiện Trung Thu không kích hoạt).
  - **Map Objects (`OBJ_SECTION`)**: **11/11** (`5` Bảo rương `OpenBox() + SetRevPos(...)`, các bảng cáo thị Công Thành Chiến `citybulletin.lua`, bảng xếp hạng `ShowLadder(3, 1, 2, 3)`, cột lộ tiêu và vật thể nhiệm vụ môn phái).
  - **Traps / Portals (`TRAP_SECTION`)**: **7/7** (`4` cổng thành đổi `FightMode` song hướng `0 <-> 1` kèm `AddStation(6)` + `3` portal liên bản đồ: `Trap 608617060` -> `Map 92` (`inMinWorld=True`), `Trap 2783550788` -> `Map 115` (`inMinWorld=True`), `Trap 3804166787` -> `Map 101` (`inMinWorld=True`)).
  - **Scripted Monsters (`OnDeath`)**: **0/0 nhóm** (thành thị không có mộc nhân/quái gắn script tĩnh trong `Region_S`).
  - **Ambient Monsters ngoại thành**: `952` cá thể (`Heo rừng` x154, `Linh Miêu` x122, `Nhím` x499, `Gấu` x177).

---

## 2. Chuẩn bị Nhân vật & Lộ trình Mốc Cấp độ / Trạng thái

1. **Mốc `Lv 1` (`T=0` tạo nhân vật tại `nativePlaceId = 53`, dịch chuyển sang `Map 80`, `FightMode = 0`)**:
   - Kiểm chứng toàn bộ các vật thể tĩnh phi thu thập (`Bảo rương`, `Bảng cáo thị Công Thành`, `Bảng xếp hạng ShowLadder`, `Bia đá / Lộ tiêu`), luôn đóng thoại sạch bằng `close_dialog`.
   - Kiểm chứng nhánh chặn cấp độ thấp trên toàn bộ **2 NPC có điều kiện cấp độ**: `Dã Tẩu` `(1744,2966)` (`Lv >= 10`), `Thuyền Phu` `(1343,3363)` (`Lv >= 5`), đồng thời xác nhận `Xa phu` thành thị mở menu bình thường ở `Lv 1`.
   - Xác nhận các cổng thành thị đều ở trạng thái phi chiến đấu chuẩn bị kiểm tra song hướng.
2. **Kiểm chứng Song Hướng Cổng Thành (`0 <-> 1`)**:
   - Bước qua từng cổng trong tổng số **4/4 cổng thành** theo đủ **2 chiều**: từ nội thành ra ngoại thành (`FightMode 0 -> 1`) và từ ngoại thành trở vào nội thành (`FightMode 1 -> 0`).
3. **Mốc `Lv 80` + `500.000 lượng` + `Hàng Long Bất Vũ (ID 14, Lv 5)`**:
   - Quét phủ `100%` (`105/105`) Dialog NPCs thông qua **29 tâm phủ Greedy Disk Set-Cover + 2-opt TSP** nằm trọn trong biên `3x3 Region AOI`, kết hợp `interact_npc` tường minh theo tọa độ cho toàn bộ `Xa phu`, `Thuyền Phu` và các NPC có cổng cấp độ ở trạng thái đã mở khóa (`Unlocked`).
   - Thực thi **Giao dịch Wire Thực**: mở `Chủ tiệm tạp hóa` (`store_sel_extend()` -> `optionIndex = 2` `"Giao dịch"` -> `Sale(5)`) mua vật phẩm thật bằng `buy_shop_item` (`0x5D`), và mở `Bảo rương 1` gửi/rút thật `500 lượng` bằng `store_money` (`0x73`).
   - Thực thi chuỗi nhiệm vụ đặc thù của `Dương Châu Phủ`, thu thập vật thể nhiệm vụ nội bản đồ (không đi tắt GM) và bước qua toàn bộ **3/3 portal liên bản đồ**.

---

## 3. Lộ trình Khảo sát Từng Phân khu & Tâm phủ Set-Cover

| Phân khu | Tâm `gm_teleport` sạch (`srvObs=0, cliObs=0, trapId=0`) | Phạm vi & Thực thể kiểm chứng |
| :--- | :--- | :--- |
| **Stage 1 — Vật Thể & Cổng Chặn `Lv 1`** | `(1661,2983)`, `(1755,3007)`, `(1667,3009)`, `(1761,3011)`, `(1857,3030)`, `(1867,3036)`, `(1457,3086)`, `(1627,3176)` *(+6 tâm sạch)* | Toàn bộ Map Objects tĩnh (Rương, Cáo thị, Bia đá, Lộ tiêu) + 2 NPC chặn cấp `Lv 1` + `Xa phu` `Lv 1` |
| **Stage 2 — 4 Cổng Thành Song Hướng (`0 <-> 1`)** | `(1743,3255)`, `(1745,3260)`, `(1575,3234)`, `(1572,3238)`, `(1649,2998)`, `(1646,2994)`, `(1874,3020)`, `(1877,3016)` | Kiểm chứng đủ chiều xuất thành (`0 -> 1`) và nhập thành (`1 -> 0`) trên toàn bộ 4/4 cổng thành |
| **Stage 3 — Set-Cover 105 NPC & Thương Mại (`Lv 80`)** | **Hub #01..#29**: #01`(1766,3031)`, #02`(1714,3040)`, #03`(1654,3002)`, #04`(1699,2963)`, #05`(1738,2972)`, #06`(1754,2939)`, #07`(1706,2830)`, #08`(2003,2876)`, #09`(1860,3038)`, #10`(1787,3061)` .. #29`(1383,3428)` | Phủ `105/105` Dialog NPCs (`3x3 Region AOI`), mở khóa toàn bộ `Xa phu` / `Thuyền Phu` / `Dã Tẩu`, mua thật tại `Sale(5)` (`0x5D`) & gửi/rút `500 lượng` tại Rương (`0x73`) |
| **Stage 4 — Nhiệm Vụ Thành Thị, Vật Thể Thu Thập & Chiến Đấu** | `(1739,3155)`, `(1601,3076)`, `(1705,2830)`, `(1805,3145)`, `(1788,3171)`, `(1773,3030)`, `(1676,2999)` | Chuỗi nhiệm vụ đặc thù nội thành, sòng bạc `input_number`, Ăn mày `Skill 400`, vật thể môn phái & quái gắn script |
| **Stage 5 — 3 Portal Liên Bản Đồ (`Lv 80`)** | `(1524,2898)`, `(1957,2815)`, `(1439,3077)`, `(1757,3030)` | Bước qua toàn bộ `3/3` portal ngoại cảnh và quay về tâm thành |

---

## 4. Ma trận Nhiệm vụ, Học Kỹ năng & Chức năng Liên phái

| Mã / Tên cơ chế | NPC / Vật thể tham gia | Biến `Task` & Vật phẩm Ground Truth | Chuỗi chuyển trạng thái kiểm chứng |
| :--- | :--- | :--- | :--- |
| **9 NPC Lễ Hội Quanh Năm (`sukien_nam` Tháng 1–8 & 8/3)** | Thần Tài, Nguyệt Lão, Sứ Giả 8/3, Chị Gái Gói Hoa, Vua Hùng, Cô Giao Liên, Quản Trò Sinh Nhật, Người đẹp dân hoa, Bậc Thầy Chạy Đua | Cổng tháng `GetLocalDate("%m")` | Tương tác kiểm chứng toàn bộ cụm 9 NPC sự kiện tháng quanh Nha Môn Dương Châu |
| **Cái Bang & Chính/Tà Thế Giới (`Task 8`, `1054`, `1058`)** | Triệu Đà Chủ `(1706,2830)`, Tuý bán tiên `(1732,3028)`, Trương Tuấn `(1608,3151)`, Phạt Ác Sứ `(1806,3145)`, Thưởng Thiện Sứ `(1788,3172)` | `Task 8`, `Task 1074`, `Task 1054` | Kiểm chứng nhánh Cái Bang, sứ giả Thưởng Thiện / Phạt Ác và Dịch trạm Dương Châu |
| **Kiếp Phú Tế Bần (`Skill 400`) & Sòng Bạc** | Ăn mày `(1600,3075)` (`汴京_乞丐.lua`), Chủ sòng bạc | `Task 16`, `AskClientForNumber` (`0x82`) | Bố thí Ăn mày và đặt cược `input_number = 10` tại Chủ sòng bạc Dương Châu |

---

## 5. Dự báo Sai lệch (`Legacy-vs-Reborn Gap Forecast`)

1. **Độ phủ Resolver & Script Thành Thị (Wave 2A Parity)**:
   - Toàn bộ script NPC chức năng dùng chung (`MoneychangerDialogScript`, `TownTeleporterDialogScript`, `CourierOfficialDialogScript`, `MapSignboardObjectScript` `citybulletin.lua`), 15 NPC chế tạo/quy đổi Quảng trường Tương Dương, 13 NPC Sự kiện Tháng (`sukien_nam`), Thần bí Thương Nhân / Thiết Tượng Lâm An, chuỗi Tôn Uyển (`Map 11`), Du Tương Tân (`Map 11`), Bạch Công Tử (`Map 37`) và 3 hàng kẹo Thiên Nhẫn 150 (`Map 176`) đã được ánh xạ và khóa kiểm thử trong `SevenCitiesFullParityTests.cs`.
   - Menu `Chủ tiệm tạp hóa` thành thị trên Legacy gọi `store_sel_extend()` trong `global_zahuodian.lua`, chèn 2 dòng sự kiện (`"Mua Kim thạch"` `Sale(165)` ở `optionIndex = 0` và `"Mua thiệp chúc Tết"` `Sale(148)` ở `optionIndex = 1`) trước `"Giao dịch/yes"` (`optionIndex = 2` -> `Sale(5)`) — cần lưu ý thứ tự nút khi đối chiếu gói tin `Say` 1-1 trên WireParityProxy.
2. **Tuyến Thuyền Phu (`wharf.txt`) & Nhiệm vụ Phụ Liên Bản Đồ**:
   - Các tuyến thuyền thành thị (`CurWharf`) và một số NPC nhiệm vụ thế giới/nhánh phụ sâu (`yandibaozang_main.lua` Viêm Đế Bảo Tàng, `gongnv_npc.lua` Chưởng Đăng Cung Nữ thuộc phạm vi phó bản) cần đảm bảo đồng bộ đầy đủ menu khi chạy E2E đối chiếu Wire.
3. **Cấu hình Gói Zero-Sim (`MINIMAL_TEST_MAPS`)**:
   - Bản đồ chính `Map 80` (`Dương Châu Phủ`) đã có mặt trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`).
   - Toàn bộ `3/3` bản đồ đích của portal ngoại cảnh (`[92, 115, 101]`) đều đã nằm sẵn trong `MINIMAL_TEST_MAPS` (`inMinWorld = True`), sẵn sàng chạy Live E2E `T=0` ngay lập tức.

---

## 6. `Open Gaps` & Trạng thái Kiểm toán Tĩnh

- **Kiểm toán tĩnh (`audit_map_scenario.py audit --strict`)**: **`[PASS]` 100%**
  - `TotalSteps`: **183 bước**
  - `DialogNPCs`: **105/105 (`100%`)**
  - `MapObjects`: **11/11 (`100%`)**
  - `Traps`: **7/7 (`100%`)**
  - `ScriptedMonsterGroups`: **0/0 (`100%`)**
  - `Terrain / Sequence / State & Economy Branch Gaps`: **`0`**
- **Khóa kiểm thử tự động**: Đã đăng ký vào `WireParityScenarioAndPathfinderTests.cs` (kiểm chứng đồng thời tính hợp lệ địa hình `Region_S` + `Region_C` + `TrapGrid` và cổng `audit_map_scenario.py --strict`).
