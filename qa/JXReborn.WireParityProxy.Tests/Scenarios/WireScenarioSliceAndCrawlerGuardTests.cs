using System.Text.Json;
using JXReborn.WireParityProxy.Scenarios;
using Xunit;

namespace JXReborn.WireParityProxy.Tests.Scenarios;

/// <summary>
/// Ground-Truth unit tests for dependency-preserving step-slice execution (<c>--only-steps</c>)
/// and stochastic/state-mutating branch guards in <see cref="WireNpcDialogCrawler"/>.
/// </summary>
public sealed class WireScenarioSliceAndCrawlerGuardTests
{
    [Fact]
    public void BuildEffectiveStepIndices_OnRealMap078BeggarSlice_ShouldPreserveLoginGmSetupAndNearestTeleportAnchorOnly()
    {
        string scenarioPath = ResolveMapScenarioPath("078_tuong-duong.scenario.json");
        WireParityScenario scenario = JsonSerializer.Deserialize<WireParityScenario>(File.ReadAllText(scenarioPath))
            ?? throw new InvalidDataException($"Failed to parse {scenarioPath}.");
        IReadOnlyList<WireScenarioStep> steps = scenario.Steps ?? [];
        Assert.True(steps.Count >= 230, $"Expected real Map 078 scenario (>= 230 steps), got {steps.Count}.");

        // Ground Truth Map 078 steps 175..178:
        //   175 = TeleportSkill400Beggar_1610_3339 (gm_teleport)
        //   176 = InteractSkill400BeggarAlms (interact_npc)
        //   177 = SelectDonateAlmsToBeggar (select_dialog)
        //   178 = CloseSkill400Beggar (close_dialog)
        var targetSteps = new HashSet<int> { 176, 177, 178 };
        (IReadOnlyList<int> indices, bool isPartial) = WireScenarioRunner.BuildEffectiveStepIndices(steps, targetSteps);

        Assert.True(isPartial);
        Assert.NotEmpty(indices);
        Assert.True(indices.Count < 30, $"Expected fast slice (< 30 steps out of {steps.Count}), got {indices.Count}.");

        // Must preserve login (index 0), nearest gm_teleport (index 174), and requested steps (175, 176, 177)
        Assert.Contains(0, indices);
        Assert.Contains(174, indices);
        Assert.Contains(175, indices);
        Assert.Contains(176, indices);
        Assert.Contains(177, indices);

        // Must preserve earlier GM state-priming steps (e.g. gm_set_level / gm_set_money) while skipping crawl_region_npcs
        Assert.Contains(indices, idx => string.Equals(steps[idx].Type, "gm_set_level", StringComparison.OrdinalIgnoreCase));
        Assert.Contains(indices, idx => string.Equals(steps[idx].Type, "gm_set_money", StringComparison.OrdinalIgnoreCase));
        Assert.DoesNotContain(indices, idx => string.Equals(steps[idx].Type, "crawl_region_npcs", StringComparison.OrdinalIgnoreCase));

        // Indices must stay strictly ascending with no duplicates
        Assert.Equal(indices.Distinct().OrderBy(static i => i).ToArray(), indices.ToArray());
    }

    [Fact]
    public void BuildEffectiveStepIndices_WhenOnlyStepsNullOrEmpty_ShouldReturnAllStepsAsFullRun()
    {
        string scenarioPath = ResolveMapScenarioPath("078_tuong-duong.scenario.json");
        WireParityScenario scenario = JsonSerializer.Deserialize<WireParityScenario>(File.ReadAllText(scenarioPath))
            ?? throw new InvalidDataException($"Failed to parse {scenarioPath}.");
        IReadOnlyList<WireScenarioStep> steps = scenario.Steps ?? [];
        Assert.NotEmpty(steps);

        (IReadOnlyList<int> indices, bool isPartial) = WireScenarioRunner.BuildEffectiveStepIndices(steps, null);

        Assert.False(isPartial);
        Assert.Equal(steps.Count, indices.Count);
        Assert.Equal(Enumerable.Range(0, steps.Count).ToArray(), indices.ToArray());
    }

    [Theory]
    [InlineData("Cho ngươi 200ngân lượng.", false)]
    [InlineData("Đặt cược", false)]
    [InlineData("Mua vật phẩm", false)]
    [InlineData("Nâng cấp Vô Danh lên Càn Khôn", false)]
    [InlineData("Học kỹ năng", false)]
    [InlineData("Truyền tống đến Biện Kinh", false)]
    [InlineData("Kết thúc đối thoại", false)]
    [InlineData("Hỏi thăm tin tức trong thành", true)]
    [InlineData("Nghe kể chuyện giang hồ", true)]
    public void IsSafeAmbientBranchOption_WithRealLegacyBeggarAndCityOptions_ShouldBlockMutatingAndStochasticBranches(
        string optionText,
        bool expectedSafe)
    {
        // Ground Truth: 汴京_乞丐.lua ("Cho ngươi 200ngân lượng.") triggers random() Skill 400 + Task 16 + -200 money,
        // causing 5/13 wasted live convergence iterations on Map 078 when clicked by crawl_region_npcs.
        bool actual = WireNpcDialogCrawler.IsSafeAmbientBranchOption(optionText);
        Assert.Equal(expectedSafe, actual);
    }

    [Fact]
    public void BuildSessionNpcVisitKey_AcrossOverlappingSetCoverHubs_ShouldDeduplicateSameNpcWithinTileBucket()
    {
        // Ground Truth Map 078: Beggar at MPS (51504, 106832) vs slight patrol/jitter (51512, 106840)
        string keyA = WireNpcDialogCrawler.BuildSessionNpcVisitKey(78, "Ăn mày  ", 51504, 106832);
        string keyB = WireNpcDialogCrawler.BuildSessionNpcVisitKey(78, "ăn mày", 51512, 106840);
        string keyOtherPos = WireNpcDialogCrawler.BuildSessionNpcVisitKey(78, "Ăn mày", 48256, 100416);

        Assert.Equal(keyA, keyB);
        Assert.NotEqual(keyA, keyOtherPos);
    }

    private static string ResolveMapScenarioPath(string fileName, [System.Runtime.CompilerServices.CallerFilePath] string callerPath = "")
    {
        foreach (string start in new[] { Path.GetDirectoryName(callerPath) ?? string.Empty, AppContext.BaseDirectory, Directory.GetCurrentDirectory() })
        {
            if (string.IsNullOrWhiteSpace(start))
            {
                continue;
            }

            DirectoryInfo? dir = new(start);
            while (dir is not null)
            {
                string candidate = Path.Combine(
                    dir.FullName,
                    "qa",
                    "JXReborn.WireParityProxy",
                    "Scenarios",
                    "Maps",
                    fileName);
                if (File.Exists(candidate))
                {
                    return candidate;
                }

                string fromEco = Path.Combine(
                    dir.FullName,
                    "workbench",
                    "qa",
                    "JXReborn.WireParityProxy",
                    "Scenarios",
                    "Maps",
                    fileName);
                if (File.Exists(fromEco))
                {
                    return fromEco;
                }

                dir = dir.Parent;
            }
        }

        throw new FileNotFoundException($"Could not locate {fileName}.");
    }
}
