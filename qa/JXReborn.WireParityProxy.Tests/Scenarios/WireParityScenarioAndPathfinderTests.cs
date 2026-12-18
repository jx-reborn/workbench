using System.Diagnostics;
using System.Text.Json;
using JXReborn.ClientDriver;
using JXReborn.GameAssets.WorldMaps;
using JXReborn.WireParityProxy.Navigation;
using JXReborn.WireParityProxy.Scenarios;
using Xunit;

namespace JXReborn.WireParityProxy.Tests.Scenarios;

public sealed class WireParityScenarioAndPathfinderTests
{
    static WireParityScenarioAndPathfinderTests()
    {
        if (Environment.GetEnvironmentVariable("JXREBORN_SERVER_ROOT") is { Length: > 0 } serverRoot)
        {
            string candidateWorkbench = Path.GetFullPath(Path.Combine(serverRoot, "..", "workbench"));
            if (Directory.Exists(candidateWorkbench) &&
                !Directory.GetCurrentDirectory().StartsWith(candidateWorkbench, StringComparison.OrdinalIgnoreCase))
            {
                Directory.SetCurrentDirectory(candidateWorkbench);
            }
        }
    }

    [Fact]
    public void WireParityScenario_JsonRoundTrip_ShouldPreserveGroundTruthStepFields()
    {
        var scenario = new WireParityScenario(
            Name: "TuongDuongNhaMonSmoke",
            MapId: 78,
            Description: "Khu A Nha Mon smoke anchored at legacy-server Ground Truth",
            Account: "gm_td_01",
            Password: "123456",
            RoleName: "SurveyHero78",
            NativePlaceId: 78,
            AutoExportFailingCaptures: true,
            Steps:
            [
                new WireScenarioStep(
                    Name: "InteractGuard1",
                    Type: "interact_npc",
                    Region: "Khu A",
                    MapId: 78,
                    TileX: 1593,
                    TileY: 3206,
                    NpcName: "Vệ binh Nha môn 1",
                    TemplateId: 51,
                    MaxRadiusTiles: 6),
                new WireScenarioStep(
                    Name: "StepMap79Portal",
                    Type: "step_trap",
                    Region: "Khu F",
                    MapId: 78,
                    TrapId: 3721490225u,
                    ExpectedMapId: 79,
                    ExpectedFightMode: 1)
            ]);

        string json = JsonSerializer.Serialize(scenario);
        WireParityScenario? roundTripped = JsonSerializer.Deserialize<WireParityScenario>(json);

        Assert.NotNull(roundTripped);
        Assert.Equal((ushort)78, roundTripped.MapId);
        Assert.NotNull(roundTripped.Steps);
        Assert.Equal(2, roundTripped.Steps.Count);
        Assert.Equal(3721490225u, roundTripped.Steps[1].TrapId);
        Assert.Equal(1593, roundTripped.Steps[0].TileX);
    }

    [Fact]
    public void ProxyMapPathfinder_OnRealMaps53And78_ShouldFindObstacleAndTrapFreeWaypoints()
    {
        IMapCatalog? mapCatalog = ProxyMapCatalogLoader.TryGetDefault();
        Assert.NotNull(mapCatalog);
        using ProxyClientPakObstacleReader? pakObstacles = ProxyClientPakObstacleReader.TryOpenFromTemplate();
        Assert.NotNull(pakObstacles);

        // Map 53: Town Center (1626, 3178) -> Ngo Than Y (51150, 102713) & North Gate trap (2476324320)
        IReadOnlyList<(int MpsX, int MpsY)> balangWaypoints = ProxyMapPathfinder.FindWaypointsNearPosition(
            mapCatalog,
            mapId: 53,
            startMpsX: 1626 * 32,
            startMpsY: 3178 * 32,
            targetMpsX: 51150,
            targetMpsY: 102713,
            stopRadiusCells: 2,
            clientPakObstacles: pakObstacles);
        Assert.NotEmpty(balangWaypoints);
        foreach ((int wx, int wy) in balangWaypoints)
        {
            Assert.Equal(0, mapCatalog.GetCellObstacle(53, wx, wy) & 0x0F);
            Assert.Equal(0, pakObstacles.GetCellObstacle(53, wx, wy));
            Assert.Equal(0u, mapCatalog.GetCellTrapId(53, wx, wy));
        }

        IReadOnlyList<(int MpsX, int MpsY)> balangNorthTrap = ProxyMapPathfinder.FindWaypointsToTrap(
            mapCatalog,
            mapId: 53,
            startMpsX: 1626 * 32,
            startMpsY: 3178 * 32,
            targetTrapId: 2476324320u,
            clientPakObstacles: pakObstacles);
        Assert.True(balangNorthTrap.Count >= 2);
        Assert.Equal(2476324320u, mapCatalog.GetCellTrapId(53, balangNorthTrap[^1].MpsX, balangNorthTrap[^1].MpsY));

        // Map 78: Nha Mon RevPos 29 (1577, 3238) -> Guard 1 (1593, 3206) & Secret Tunnel portal (3721490225)
        IReadOnlyList<(int MpsX, int MpsY)> tuongDuongWaypoints = ProxyMapPathfinder.FindWaypointsNearPosition(
            mapCatalog,
            mapId: 78,
            startMpsX: 1577 * 32,
            startMpsY: 3238 * 32,
            targetMpsX: 1593 * 32,
            targetMpsY: 3206 * 32,
            stopRadiusCells: 2,
            clientPakObstacles: pakObstacles);
        Assert.NotEmpty(tuongDuongWaypoints);
        foreach ((int wx, int wy) in tuongDuongWaypoints)
        {
            Assert.Equal(0, mapCatalog.GetCellObstacle(78, wx, wy) & 0x0F);
            Assert.Equal(0, pakObstacles.GetCellObstacle(78, wx, wy));
            Assert.Equal(0u, mapCatalog.GetCellTrapId(78, wx, wy));
        }

        IReadOnlyList<(int MpsX, int MpsY)> secretTunnelWaypoints = ProxyMapPathfinder.FindWaypointsToTrap(
            mapCatalog,
            mapId: 78,
            startMpsX: 1593 * 32,
            startMpsY: 3206 * 32,
            targetTrapId: 3721490225u,
            clientPakObstacles: pakObstacles);
        Assert.True(secretTunnelWaypoints.Count >= 2);
        Assert.Equal(3721490225u, mapCatalog.GetCellTrapId(78, secretTunnelWaypoints[^1].MpsX, secretTunnelWaypoints[^1].MpsY));
    }

    [Fact]
    public void BuiltInMapSurveyScenarios_ForMaps53And78_ShouldExistAndMatchGroundTruthBounds()
    {
        IMapCatalog? mapCatalog = ProxyMapCatalogLoader.TryGetDefault();
        Assert.NotNull(mapCatalog);
        using ProxyClientPakObstacleReader? pakObstacles = ProxyClientPakObstacleReader.TryOpenFromTemplate();
        Assert.NotNull(pakObstacles);

        string mapsScenarioDir = FindScenarioMapsDirectory();
        var supportedStepTypes = new HashSet<string>(StringComparer.OrdinalIgnoreCase)
        {
            "login",
            "gm_teleport",
            "resync_if_drifted",
            "gm_set_level",
            "gm_set_money",
            "gm_set_camp",
            "gm_learn_skill",
            "gm_join_faction",
            "gm_set_fight_mode",
            "gm_set_task",
            "gm_grant_item",
            "gm_clear_bag",
            "walk_to",
            "step_trap",
            "interact_npc",
            "attack_npc",
            "click_object",
            "select_dialog",
            "confirm_talk",
            "close_dialog",
            "input_number",
            "buy_shop_item",
            "repair_item",
            "store_money",
            "box_operate",
            "crawl_region_npcs"
        };

        var jsonOptions = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };

        foreach ((string fileName, ushort expectedMapId, int minSteps) in new (string, ushort, int)[]
        {
            ("001_phuong-tuong.scenario.json", 1, 150),
            ("011_thanh-do.scenario.json", 11, 180),
            ("020_giang-tan-thon.scenario.json", 20, 40),
            ("037_bien-kinh.scenario.json", 37, 180),
            ("053_ba-lang-huyen.scenario.json", 53, 25),
            ("054_nam-nhac-tran.scenario.json", 54, 40),
            ("078_tuong-duong.scenario.json", 78, 200),
            ("080_duong-chau.scenario.json", 80, 150),
            ("099_vinh-lac-tran.scenario.json", 99, 40),
            ("100_chu-tien-tran.scenario.json", 100, 40),
            ("101_dao-huong-thon.scenario.json", 101, 40),
            ("121_long-mon-tran.scenario.json", 121, 40),
            ("153_thach-co-tran.scenario.json", 153, 40),
            ("162_dai-ly.scenario.json", 162, 150),
            ("174_long-tuyen-thon.scenario.json", 174, 40),
            ("176_lam-an.scenario.json", 176, 170)
        })
        {
            string fullPath = Path.Combine(mapsScenarioDir, fileName);
            Assert.True(File.Exists(fullPath), $"Missing built-in Ground-Truth scenario file '{fullPath}'.");

            WireParityScenario? scenario = JsonSerializer.Deserialize<WireParityScenario>(
                File.ReadAllBytes(fullPath),
                jsonOptions);
            Assert.NotNull(scenario);
            Assert.Equal(expectedMapId, scenario.MapId);
            Assert.NotNull(scenario.Steps);
            Assert.True(
                scenario.Steps.Count >= minSteps,
                $"Expected at least {minSteps} steps in '{fileName}', got {scenario.Steps.Count}.");
            Assert.Equal("login", scenario.Steps[0].Type);

            foreach (WireScenarioStep step in scenario.Steps)
            {
                Assert.False(string.IsNullOrWhiteSpace(step.Name));
                Assert.Contains(step.Type, supportedStepTypes);

                ushort stepMapId = checked((ushort)(step.MapId ?? scenario.MapId));
                Assert.True(
                    mapCatalog.TryGetMapDescriptor(stepMapId, out MapDescriptor? descriptor) && descriptor is not null,
                    $"Step '{step.Name}' references unloaded map {stepMapId}.");

                if (step.TileX is { } tx && step.TileY is { } ty)
                {
                    int rx = tx / 16;
                    int ry = ty / 32;
                    Assert.True(
                        mapCatalog.TryGetRegionObstacleGrid(stepMapId, rx, ry, out _),
                        $"Step '{step.Name}' coord ({tx},{ty}) region ({rx},{ry}) is outside loaded regions for map {stepMapId}.");

                    if (string.Equals(step.Type, "gm_teleport", StringComparison.OrdinalIgnoreCase))
                    {
                        int mpsX = (tx * 32) + 16;
                        int mpsY = (ty * 32) + 16;
                        Assert.Equal(0, mapCatalog.GetCellObstacle(stepMapId, mpsX, mpsY) & 0x0F);
                        Assert.Equal(0, pakObstacles.GetCellObstacle(stepMapId, mpsX, mpsY));
                        Assert.Equal(0u, mapCatalog.GetCellTrapId(stepMapId, mpsX, mpsY));
                    }
                }

                if (step.MpsX is { } mx && step.MpsY is { } my)
                {
                    int rx = (mx / 32) / 16;
                    int ry = (my / 32) / 32;
                    Assert.True(
                        mapCatalog.TryGetRegionObstacleGrid(stepMapId, rx, ry, out _),
                        $"Step '{step.Name}' mps ({mx},{my}) region ({rx},{ry}) is outside loaded regions for map {stepMapId}.");
                }

                if (step.TrapId is { } trapId && trapId != 0)
                {
                    Assert.True(
                        MapContainsTrap(mapCatalog, stepMapId, descriptor, trapId),
                        $"Step '{step.Name}' trapId {trapId} was not found in real map {stepMapId} RegionTrapGrids.");
                }
            }
        }
    }

    private static string FindScenarioMapsDirectory()
    {
        foreach (string seed in new[] { AppContext.BaseDirectory, Directory.GetCurrentDirectory() })
        {
            DirectoryInfo? dir = new(seed);
            for (int depth = 0; depth < 8 && dir is not null; depth++, dir = dir.Parent)
            {
                string candidate = Path.Combine(dir.FullName, "qa", "JXReborn.WireParityProxy", "Scenarios", "Maps");
                if (Directory.Exists(candidate) || File.Exists(Path.Combine(dir.FullName, "qa", "JXReborn.WireParityProxy", "JXReborn.WireParityProxy.csproj")))
                {
                    return candidate;
                }

                string nested = Path.Combine(dir.FullName, "workbench", "qa", "JXReborn.WireParityProxy", "Scenarios", "Maps");
                if (File.Exists(Path.Combine(dir.FullName, "workbench", "qa", "JXReborn.WireParityProxy", "JXReborn.WireParityProxy.csproj")))
                {
                    return nested;
                }
            }
        }

        throw new DirectoryNotFoundException("Could not locate workbench/qa/JXReborn.WireParityProxy/Scenarios/Maps.");
    }

    private static bool MapContainsTrap(IMapCatalog mapCatalog, ushort mapId, MapDescriptor descriptor, uint trapId)
    {
        for (int rx = descriptor.RegionBeginX; rx < descriptor.RegionBeginX + descriptor.RegionWidth; rx++)
        {
            for (int ry = descriptor.RegionBeginY; ry < descriptor.RegionBeginY + descriptor.RegionHeight; ry++)
            {
                if (!mapCatalog.TryGetRegionTrapGrid(mapId, rx, ry, out RegionTrapGrid? trapGrid) || trapGrid is null)
                {
                    continue;
                }

                for (int cx = 0; cx < 16; cx++)
                {
                    for (int cy = 0; cy < 32; cy++)
                    {
                        if (trapGrid.GetTrapId(cx, cy) == trapId)
                        {
                            return true;
                        }
                    }
                }
            }
        }

        return false;
    }

    [Fact]
    public void FindWaypointsNearPosition_Map53TieuNguWaterEdgeWithRadiusFallback_ShouldReachWalkableShoreWithinDialogRange()
    {
        IMapCatalog? mapCatalog = ProxyMapCatalogLoader.TryGetDefault();
        Assert.NotNull(mapCatalog);
        using ProxyClientPakObstacleReader? pakObstacles = ProxyClientPakObstacleReader.TryOpenFromTemplate();
        Assert.NotNull(pakObstacles);

        // Ground Truth: NPC 'Tieu Ngu' (id=362) sits at water edge (52464, 102834) tile (1639,3213)
        // where r=2 is enclosed by water, while nearest shore (1636,3216) is walkable within DialogRadiusCells=4.
        IReadOnlyList<(int MpsX, int MpsY)> waypoints = ProxyMapPathfinder.FindWaypointsNearPosition(
            mapCatalog,
            mapId: 53,
            startMpsX: 1628 * 32,
            startMpsY: 3213 * 32,
            targetMpsX: 52464,
            targetMpsY: 102834,
            stopRadiusCells: 2,
            clientPakObstacles: pakObstacles,
            maxFallbackRadiusCells: 4);

        Assert.NotEmpty(waypoints);
        (int endX, int endY) = waypoints[^1];
        Assert.Equal(0, mapCatalog.GetCellObstacle(53, endX, endY) & 0x0F);
        Assert.Equal(0, pakObstacles.GetCellObstacle(53, endX, endY));

        double distMps = Math.Sqrt(Math.Pow(endX - 52464, 2) + Math.Pow(endY - 102834, 2));
        Assert.True(distMps <= 160.0, $"Expected shoreline stop within DialogNpc server range (<=160 Mps), got {distMps:F1} Mps at ({endX / 32},{endY / 32}).");
    }

    [Fact]
    public void ResolveShopBuyGridCell_WhenGmTokenOccupiesOriginCell_ShouldReturnNonCollidingEquipRoomSlot()
    {
        // Ground Truth: magicscript.txt L4780 Cam nang Tan Thu (6, 1, 4258) is 1x1 in EquipRoom (place=3, gridX=0, gridY=0)
        InventoryItemSnapshot gmToken = new(
            ArrayIndex: 1,
            ServerItemId: 1001u,
            Place: 3,
            GridX: 0,
            GridY: 0,
            Genre: 6,
            DetailType: 1,
            ParticularType: 4258,
            Level: 1,
            Series: 0,
            Width: 1,
            Height: 1,
            CurDurability: -1,
            MaxDurability: -1,
            StackCount: 1,
            NameTcvn3Hex: "43616D");

        (int gridX, int gridY) = WireScenarioRunner.ResolveShopBuyGridCell([gmToken], requiredWidth: 2, requiredHeight: 3);

        Assert.InRange(gridX, 0, 4);
        Assert.InRange(gridY, 0, 3);
        bool overlapsGmToken = gridX <= 0 && (gridX + 2) > 0 && gridY <= 0 && (gridY + 3) > 0;
        Assert.False(overlapsGmToken, $"Selected shop buy slot ({gridX},{gridY}) collides with GM Token (6,1,4258) at (0,0).");
    }

    [Fact]
    public void BuiltInMapSurveyScenario_BaLangHuyenMap53_ShouldPassStrictGroundTruthCoverageAudit()
    {
        string mapsScenarioDir = FindScenarioMapsDirectory();
        string scenarioPath = Path.Combine(mapsScenarioDir, "053_ba-lang-huyen.scenario.json");
        Assert.True(File.Exists(scenarioPath), $"Missing scenario file: {scenarioPath}");

        DirectoryInfo? workbenchRoot = new(mapsScenarioDir);
        while (workbenchRoot is not null && !File.Exists(Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py")))
        {
            workbenchRoot = workbenchRoot.Parent;
        }

        Assert.NotNull(workbenchRoot);
        string auditScript = Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py");

        var psi = new ProcessStartInfo("python", $"\"{auditScript}\" audit --scenario \"{scenarioPath}\" --strict --json")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        using Process proc = Process.Start(psi)!;
        string stdout = proc.StandardOutput.ReadToEnd();
        string stderr = proc.StandardError.ReadToEnd();
        proc.WaitForExit();

        Assert.False(string.IsNullOrWhiteSpace(stdout), $"Auditor produced empty output. STDERR:\n{stderr}");
        using JsonDocument doc = JsonDocument.Parse(stdout);
        JsonElement root = doc.RootElement;

        Assert.True(
            proc.ExitCode == 0 && root.GetProperty("passed").GetBoolean(),
            $"Ba Lang Huyen scenario failed strict 100% Ground-Truth coverage audit:\n{stdout}\n{stderr}");

        JsonElement counts = root.GetProperty("counts");
        Assert.Equal(39, counts.GetProperty("dialogNpcsTotal").GetInt32());
        Assert.Equal(39, counts.GetProperty("dialogNpcsCovered").GetInt32());
        Assert.Equal(11, counts.GetProperty("objectsTotal").GetInt32());
        Assert.Equal(11, counts.GetProperty("objectsCovered").GetInt32());
        Assert.Equal(8, counts.GetProperty("trapsTotal").GetInt32());
        Assert.Equal(8, counts.GetProperty("trapsCovered").GetInt32());
        Assert.Equal(3, counts.GetProperty("scriptedMonsterGroupsTotal").GetInt32());
        Assert.Equal(3, counts.GetProperty("scriptedMonsterGroupsCovered").GetInt32());
    }

    [Fact]
    public void BuiltInMapSurveyScenario_NamNhacTranMap54_ShouldPassStrictGroundTruthCoverageAudit()
    {
        string mapsScenarioDir = FindScenarioMapsDirectory();
        string scenarioPath = Path.Combine(mapsScenarioDir, "054_nam-nhac-tran.scenario.json");
        Assert.True(File.Exists(scenarioPath), $"Missing scenario file: {scenarioPath}");

        DirectoryInfo? workbenchRoot = new(mapsScenarioDir);
        while (workbenchRoot is not null && !File.Exists(Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py")))
        {
            workbenchRoot = workbenchRoot.Parent;
        }

        Assert.NotNull(workbenchRoot);
        string auditScript = Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py");

        var psi = new ProcessStartInfo("python", $"\"{auditScript}\" audit --scenario \"{scenarioPath}\" --strict --json")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        using Process proc = Process.Start(psi)!;
        string stdout = proc.StandardOutput.ReadToEnd();
        string stderr = proc.StandardError.ReadToEnd();
        proc.WaitForExit();

        Assert.False(string.IsNullOrWhiteSpace(stdout), $"Auditor produced empty output. STDERR:\n{stderr}");
        using JsonDocument doc = JsonDocument.Parse(stdout);
        JsonElement root = doc.RootElement;

        Assert.True(
            proc.ExitCode == 0 && root.GetProperty("passed").GetBoolean(),
            $"Nam Nhac Tran scenario failed strict 100% Ground-Truth coverage audit:\n{stdout}\n{stderr}");

        JsonElement counts = root.GetProperty("counts");
        Assert.Equal(20, counts.GetProperty("dialogNpcsTotal").GetInt32());
        Assert.Equal(20, counts.GetProperty("dialogNpcsCovered").GetInt32());
        Assert.Equal(10, counts.GetProperty("objectsTotal").GetInt32());
        Assert.Equal(10, counts.GetProperty("objectsCovered").GetInt32());
        Assert.Equal(5, counts.GetProperty("trapsTotal").GetInt32());
        Assert.Equal(5, counts.GetProperty("trapsCovered").GetInt32());
    }

    [Fact]
    public void DaoHuongThonScenario_WhenAuditedStrictlyAgainstLegacyGroundTruth_ShouldHave100PercentCoverage()
    {
        string mapsScenarioDir = FindScenarioMapsDirectory();
        string scenarioPath = Path.Combine(mapsScenarioDir, "101_dao-huong-thon.scenario.json");
        Assert.True(File.Exists(scenarioPath), $"Missing scenario file: {scenarioPath}");

        DirectoryInfo? workbenchRoot = new(mapsScenarioDir);
        while (workbenchRoot is not null && !File.Exists(Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py")))
        {
            workbenchRoot = workbenchRoot.Parent;
        }

        Assert.NotNull(workbenchRoot);
        string auditScript = Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py");

        var psi = new ProcessStartInfo("python", $"\"{auditScript}\" audit --scenario \"{scenarioPath}\" --strict --json")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        using Process proc = Process.Start(psi)!;
        string stdout = proc.StandardOutput.ReadToEnd();
        string stderr = proc.StandardError.ReadToEnd();
        proc.WaitForExit();

        Assert.False(string.IsNullOrWhiteSpace(stdout), $"Auditor produced empty output. STDERR:\n{stderr}");
        using JsonDocument doc = JsonDocument.Parse(stdout);
        JsonElement root = doc.RootElement;

        Assert.True(
            proc.ExitCode == 0 && root.GetProperty("passed").GetBoolean(),
            $"Dao Huong Thon scenario failed strict 100% Ground-Truth coverage audit:\n{stdout}\n{stderr}");

        JsonElement counts = root.GetProperty("counts");
        Assert.Equal(38, counts.GetProperty("dialogNpcsTotal").GetInt32());
        Assert.Equal(38, counts.GetProperty("dialogNpcsCovered").GetInt32());
        Assert.Equal(6, counts.GetProperty("objectsTotal").GetInt32());
        Assert.Equal(6, counts.GetProperty("objectsCovered").GetInt32());
        Assert.Equal(12, counts.GetProperty("trapsTotal").GetInt32());
        Assert.Equal(12, counts.GetProperty("trapsCovered").GetInt32());
        Assert.Equal(3, counts.GetProperty("scriptedMonsterGroupsTotal").GetInt32());
        Assert.Equal(3, counts.GetProperty("scriptedMonsterGroupsCovered").GetInt32());
    }

    [Fact]
    public void ShouldUseShortLocalWalkForGmTeleport_OnMap101CrossWallAndTownSquarePairs_ShouldRejectDetoursAndAllowOpenSquare()
    {
        IMapCatalog? mapCatalog = ProxyMapCatalogLoader.TryGetDefault();
        Assert.NotNull(mapCatalog);
        using ProxyClientPakObstacleReader? pakObstacles = ProxyClientPakObstacleReader.TryOpenFromTemplate();
        Assert.NotNull(pakObstacles);

        // 1. Cross-wall Step 11 (1587,3246 inside Nam Mon -> 1566,3269 outside Nam Mon): 350-tile detour must NOT walk around village walls!
        Assert.False(WireScenarioRunner.ShouldUseShortLocalWalkForGmTeleport(
            currentMapId: 101,
            currentMpsX: (1587 * 32) + 16,
            currentMpsY: (3246 * 32) + 16,
            currentFightMode: 0,
            mapId: 101,
            tileX: 1566,
            tileY: 3269,
            mapCatalog: mapCatalog,
            clientPakObstacles: pakObstacles));

        // 2. Wilderness Step 115 Hub8 (1617,3279) -> Hub9 (1672,3295) outside village (> 52 tiles): must NOT walk across wilderness!
        Assert.False(WireScenarioRunner.ShouldUseShortLocalWalkForGmTeleport(
            currentMapId: 101,
            currentMpsX: (1617 * 32) + 16,
            currentMpsY: (3279 * 32) + 16,
            currentFightMode: 1,
            mapId: 101,
            tileX: 1672,
            tileY: 3295,
            mapCatalog: mapCatalog,
            clientPakObstacles: pakObstacles));

        // 3. Unobstructed same/adjacent-region hops on Map 101 (Steps 2, 39, 60, 72, 208) must walk directly so Legacy NewWorld same-3x3-region silent SetPos is avoided:
        (int FromX, int FromY, int Fight, int ToX, int ToY)[] directLocalWalkPairs =
        [
            (1689, 3153, 0, 1682, 3133), // Step 2: spawn -> StorageBox1
            (1909, 3198, 0, 1915, 3216), // Step 39: Signpost2 -> DuongChau portal
            (1793, 3175, 0, 1799, 3194), // Step 60: East1Gate -> East2Gate
            (1759, 3237, 0, 1729, 3275), // Step 72: East3Gate -> East4Gate
            (1650, 2963, 1, 1665, 2958), // Step 208: Wooden Stake -> Vo Su (FightMode=1)
        ];
        Assert.NotEmpty(directLocalWalkPairs);
        foreach (var pair in directLocalWalkPairs)
        {
            Assert.True(
                WireScenarioRunner.ShouldUseShortLocalWalkForGmTeleport(
                    currentMapId: 101,
                    currentMpsX: (pair.FromX * 32) + 16,
                    currentMpsY: (pair.FromY * 32) + 16,
                    currentFightMode: pair.Fight,
                    mapId: 101,
                    tileX: pair.ToX,
                    tileY: pair.ToY,
                    mapCatalog: mapCatalog,
                    clientPakObstacles: pakObstacles),
                $"Expected unobstructed local walk from ({pair.FromX},{pair.FromY})[fight={pair.Fight}] to ({pair.ToX},{pair.ToY}) to be accepted.");
        }
    }

    [Fact]
    public void BuiltInMapSurveyScenario_GiangTanThonMap20_ShouldPassStrictGroundTruthCoverageAudit()
    {
        string mapsScenarioDir = FindScenarioMapsDirectory();
        string scenarioPath = Path.Combine(mapsScenarioDir, "020_giang-tan-thon.scenario.json");
        Assert.True(File.Exists(scenarioPath), $"Missing scenario file: {scenarioPath}");

        DirectoryInfo? workbenchRoot = new(mapsScenarioDir);
        while (workbenchRoot is not null && !File.Exists(Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py")))
        {
            workbenchRoot = workbenchRoot.Parent;
        }

        Assert.NotNull(workbenchRoot);
        string auditScript = Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py");

        var psi = new ProcessStartInfo("python", $"\"{auditScript}\" audit --scenario \"{scenarioPath}\" --strict --json")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        using Process proc = Process.Start(psi)!;
        string stdout = proc.StandardOutput.ReadToEnd();
        string stderr = proc.StandardError.ReadToEnd();
        proc.WaitForExit();

        Assert.False(string.IsNullOrWhiteSpace(stdout), $"Auditor produced empty output. STDERR:\n{stderr}");
        using JsonDocument doc = JsonDocument.Parse(stdout);
        JsonElement root = doc.RootElement;

        Assert.True(
            proc.ExitCode == 0 && root.GetProperty("passed").GetBoolean(),
            $"Giang Tan Thon scenario failed strict 100% Ground-Truth coverage audit:\n{stdout}\n{stderr}");

        JsonElement counts = root.GetProperty("counts");
        Assert.Equal(35, counts.GetProperty("dialogNpcsTotal").GetInt32());
        Assert.Equal(35, counts.GetProperty("dialogNpcsCovered").GetInt32());
        Assert.Equal(12, counts.GetProperty("objectsTotal").GetInt32());
        Assert.Equal(12, counts.GetProperty("objectsCovered").GetInt32());
        Assert.Equal(8, counts.GetProperty("trapsTotal").GetInt32());
        Assert.Equal(8, counts.GetProperty("trapsCovered").GetInt32());
        Assert.Equal(3, counts.GetProperty("scriptedMonsterGroupsTotal").GetInt32());
        Assert.Equal(3, counts.GetProperty("scriptedMonsterGroupsCovered").GetInt32());
    }

    [Theory]
    [InlineData("001_phuong-tuong", 1, 76, 15, 7, 0)]
    [InlineData("011_thanh-do", 11, 84, 24, 11, 1)]
    [InlineData("037_bien-kinh", 37, 81, 14, 10, 0)]
    [InlineData("078_tuong-duong", 78, 94, 25, 9, 0)]
    [InlineData("080_duong-chau", 80, 105, 11, 7, 0)]
    [InlineData("162_dai-ly", 162, 84, 13, 8, 0)]
    [InlineData("176_lam-an", 176, 126, 6, 7, 0)]
    public void BuiltInMajorCitySurveyScenarios_WhenAuditedStrictlyAgainstLegacyGroundTruth_ShouldPassWith100PercentCoverage(
        string slug,
        int expectedMapId,
        int expectedDialogNpcs,
        int expectedObjects,
        int expectedTraps,
        int expectedScriptedMonsters)
    {
        string mapsScenarioDir = FindScenarioMapsDirectory();
        string scenarioPath = Path.Combine(mapsScenarioDir, $"{slug}.scenario.json");
        string walkthroughPath = Path.Combine(mapsScenarioDir, $"{slug}.walkthrough.md");
        Assert.True(File.Exists(scenarioPath), $"Missing scenario file: {scenarioPath}");
        Assert.True(File.Exists(walkthroughPath), $"Missing synchronized walkthrough file: {walkthroughPath}");

        DirectoryInfo? workbenchRoot = new(mapsScenarioDir);
        while (workbenchRoot is not null && !File.Exists(Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py")))
        {
            workbenchRoot = workbenchRoot.Parent;
        }

        Assert.NotNull(workbenchRoot);
        string auditScript = Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py");

        var psi = new ProcessStartInfo("python", $"\"{auditScript}\" audit --scenario \"{scenarioPath}\" --strict --json")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        using Process proc = Process.Start(psi)!;
        string stdout = proc.StandardOutput.ReadToEnd();
        string stderr = proc.StandardError.ReadToEnd();
        proc.WaitForExit();

        Assert.False(string.IsNullOrWhiteSpace(stdout), $"Auditor produced empty output for '{slug}'. STDERR:\n{stderr}");
        using JsonDocument doc = JsonDocument.Parse(stdout);
        JsonElement root = doc.RootElement;

        Assert.True(
            proc.ExitCode == 0 && root.GetProperty("passed").GetBoolean(),
            $"Major city scenario '{slug}' failed strict 100% Ground-Truth coverage audit:\n{stdout}\n{stderr}");
        Assert.Equal(expectedMapId, root.GetProperty("mapId").GetInt32());

        JsonElement counts = root.GetProperty("counts");
        Assert.Equal(expectedDialogNpcs, counts.GetProperty("dialogNpcsTotal").GetInt32());
        Assert.Equal(expectedDialogNpcs, counts.GetProperty("dialogNpcsCovered").GetInt32());
        Assert.Equal(expectedObjects, counts.GetProperty("objectsTotal").GetInt32());
        Assert.Equal(expectedObjects, counts.GetProperty("objectsCovered").GetInt32());
        Assert.Equal(expectedTraps, counts.GetProperty("trapsTotal").GetInt32());
        Assert.Equal(expectedTraps, counts.GetProperty("trapsCovered").GetInt32());
        Assert.Equal(expectedScriptedMonsters, counts.GetProperty("scriptedMonsterGroupsTotal").GetInt32());
        Assert.Equal(expectedScriptedMonsters, counts.GetProperty("scriptedMonsterGroupsCovered").GetInt32());
        Assert.Empty(root.GetProperty("semanticErrors").EnumerateArray());
    }

    [Fact]
    public void MapScenarioAuditor_WhenEventItemOrPortalFightModeContradictsLegacyLua_ShouldFailStrictAudit()
    {
        string mapsScenarioDir = FindScenarioMapsDirectory();
        string scenarioPath = Path.Combine(mapsScenarioDir, "037_bien-kinh.scenario.json");
        Assert.True(File.Exists(scenarioPath), $"Missing scenario file: {scenarioPath}");

        DirectoryInfo? workbenchRoot = new(mapsScenarioDir);
        while (workbenchRoot is not null && !File.Exists(Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py")))
        {
            workbenchRoot = workbenchRoot.Parent;
        }

        Assert.NotNull(workbenchRoot);
        string auditScript = Path.Combine(workbenchRoot.FullName, ".agents", "skills", "khao-sat-ban-do", "scripts", "audit_map_scenario.py");

        string mutatedJson = File.ReadAllText(scenarioPath)
            .Replace("\"detailType\": 379", "\"detailType\": 381", StringComparison.Ordinal)
            .Replace("\"trapId\": 1869786836,\r\n      \"expectedMapId\": 100,\r\n      \"expectedFightMode\": 1", "\"trapId\": 1869786836,\r\n      \"expectedMapId\": 100,\r\n      \"expectedFightMode\": 0", StringComparison.Ordinal)
            .Replace("\"trapId\": 1869786836,\n      \"expectedMapId\": 100,\n      \"expectedFightMode\": 1", "\"trapId\": 1869786836,\n      \"expectedMapId\": 100,\n      \"expectedFightMode\": 0", StringComparison.Ordinal);

        string tempScenario = Path.Combine(Path.GetTempPath(), $"bien-kinh-semantic-neg-{Guid.NewGuid():N}.scenario.json");
        try
        {
            File.WriteAllText(tempScenario, mutatedJson);

            var psi = new ProcessStartInfo("python", $"\"{auditScript}\" audit --scenario \"{tempScenario}\" --strict --json")
            {
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false,
                CreateNoWindow = true
            };
            using Process proc = Process.Start(psi)!;
            string stdout = proc.StandardOutput.ReadToEnd();
            string stderr = proc.StandardError.ReadToEnd();
            proc.WaitForExit();

            Assert.False(string.IsNullOrWhiteSpace(stdout), $"Auditor produced empty output. STDERR:\n{stderr}");
            using JsonDocument doc = JsonDocument.Parse(stdout);
            JsonElement root = doc.RootElement;

            Assert.Equal(1, proc.ExitCode);
            Assert.False(root.GetProperty("passed").GetBoolean());

            List<string> semanticErrors = root.GetProperty("semanticErrors")
                .EnumerateArray()
                .Select(e => e.GetString() ?? string.Empty)
                .ToList();
            Assert.Contains(semanticErrors, e => e.Contains("(4, 381)", StringComparison.Ordinal));
            Assert.Contains(semanticErrors, e => e.Contains("1869786836", StringComparison.Ordinal) && e.Contains("SetFightState(1)", StringComparison.Ordinal));
        }
        finally
        {
            if (File.Exists(tempScenario))
            {
                File.Delete(tempScenario);
            }
        }
    }
}
