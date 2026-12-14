"""End-to-End Map Convergence Workflow (`wf_map_convergence.py`).

Executes via Antigravity `run_workflow`:
  run_workflow(
      ScriptPath="d:/Projects/jx-reborn/workbench/.agents/workflows/wf_map_convergence.py",
      Description="Converge Map 53 to Zero Parity Drift",
      Args={"map_id": 53, "max_fix_iterations": 3, "reuse_existing_clean_run": False}
  )

Orchestrates isolated Worker Agents through 5 mechanical gates:
  Phase 1: Ground-Truth Set-Cover Survey & `audit_map_scenario.py --strict` Gate.
  Phase 2: Clean `T=0` Live `WireParityProxy` Dual-Run (or verified clean baseline check).
  Phase 3: Root-Cause Finding Clustering & Mechanical `RED` Test Authoring (`active_phase=red`).
  Phase 4: Clean-Room Pack/Engine Porting & Mechanical `GREEN` Gate (`active_phase=green`).
  Phase 5: `L3A+` WireCapture Regression + `parity_ledger.py verify-and-lock` (`zero_drift_locked`).
"""

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

raw_args = globals().get("args") or {}
map_id = int(raw_args.get("map_id", 53))
max_fix_iterations = int(raw_args.get("max_fix_iterations", 3))
reuse_existing_clean_run = bool(raw_args.get("reuse_existing_clean_run", False))
allow_benign_warnings = bool(raw_args.get("allow_benign_warnings", True))
dry_run_gates_only = bool(raw_args.get("dry_run_gates_only", False))
enable_preflight_gate = bool(raw_args.get("enable_preflight_gate", True))
enable_slice_inner_loop = bool(raw_args.get("enable_slice_inner_loop", True))
enable_parallel_cluster_diagnosis = bool(raw_args.get("enable_parallel_cluster_diagnosis", True))
max_slice_ratio = float(raw_args.get("max_slice_ratio", 0.40))
worker_timeout_sec = int(raw_args.get("worker_timeout_sec", 600))
parent_conv_id = str(globals().get("CONVERSATION_ID") or "")


def resolve_eco_root() -> Path:
    for ws in globals().get("WORKSPACES") or ():
        p = Path(ws).resolve()
        if (p.parent / "workbench").is_dir() and (p.parent / "server").is_dir():
            return p.parent
        if (p / "workbench").is_dir() and (p / "server").is_dir():
            return p
    cwd = Path.cwd().resolve()
    for anc in (cwd, *cwd.parents):
        if (anc / "workbench").is_dir() and (anc / "server").is_dir():
            return anc
    raise RuntimeError("Could not locate jx-reborn ecosystem root.")


ROOT = resolve_eco_root()
WORKBENCH = ROOT / "workbench"
SERVER = ROOT / "server"
PACK = ROOT / "pack-tieudaotu"
PY = sys.executable

AUDIT_MAP_PY = WORKBENCH / ".agents" / "skills" / "khao-sat-ban-do" / "scripts" / "audit_map_scenario.py"
PREFLIGHT_PACK_PY = WORKBENCH / "qa" / "scripts" / "preflight_map_pack.py"
AUDIT_FEAT_PY = WORKBENCH / "qa" / "scripts" / "audit_feature_parity.py"
TDD_GATE_PY = WORKBENCH / "qa" / "scripts" / "verify_tdd_gate.py"
LEDGER_PY = WORKBENCH / "qa" / "scripts" / "parity_ledger.py"
TDD_LOCK_DIR = WORKBENCH / "artifacts" / "tdd-locks"
ACTIVE_PHASE_FILE = TDD_LOCK_DIR / "active_phase.json"


def run_cmd(cmd: list[str], cwd: Path | None = None) -> tuple[int, str]:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd or ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    combined = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode, combined


def set_tdd_phase(phase_name: str | None, role_name: str | None = None) -> None:
    TDD_LOCK_DIR.mkdir(parents=True, exist_ok=True)
    if phase_name is None:
        if ACTIVE_PHASE_FILE.exists():
            ACTIVE_PHASE_FILE.unlink()
    else:
        payload = {"phase": phase_name}
        if role_name:
            payload["role"] = role_name
        if parent_conv_id:
            payload["excluded_conversation_ids"] = [parent_conv_id]
        ACTIVE_PHASE_FILE.write_text(json.dumps(payload), encoding="utf-8")


def find_map_scenario(mid: int) -> Path | None:
    maps_dir = WORKBENCH / "qa" / "JXReborn.WireParityProxy" / "Scenarios" / "Maps"
    matches = sorted(maps_dir.glob(f"{mid:03d}_*.scenario.json"))
    return matches[0] if matches else None


def load_map_inventory_lines(mid: int) -> list[tuple[int, int, str]]:
    _, inv_text = run_cmd([PY, str(AUDIT_MAP_PY), "inventory", "--map", str(mid)])
    pts: list[tuple[int, int, str]] = []
    for ln in inv_text.splitlines():
        m = re.search(r"\((\d+)\s*,\s*(\d+)\)", ln)
        if m:
            pts.append((int(m.group(1)), int(m.group(2)), ln.strip()))
    return pts


def format_step_filter(step_numbers: list[int]) -> str:
    """Compress sorted 1-based step numbers into compact CLI ranges (e.g. '3,175-178,204')."""
    ordered = sorted({int(n) for n in step_numbers if int(n) > 0})
    if not ordered:
        return ""
    ranges: list[str] = []
    start = prev = ordered[0]
    for n in ordered[1:]:
        if n == prev + 1:
            prev = n
        else:
            ranges.append(f"{start}-{prev}" if prev > start else str(start))
            start = prev = n
    ranges.append(f"{start}-{prev}" if prev > start else str(start))
    return ",".join(ranges)


def analyze_run_findings(run_dir: Path, mid: int = 0) -> dict:
    report_path = run_dir / "scenario-report.json"
    if not report_path.is_file():
        return {"valid": False, "reason": f"Missing {report_path}"}

    rep = json.loads(report_path.read_text(encoding="utf-8-sig"))
    step_failures = int(rep.get("StepFailures", -1))
    proto_violations = int(rep.get("ProtocolViolations", -1))
    crit_findings = int(rep.get("CriticalFindings", -1))
    warn_findings = int(rep.get("WarningFindings", 0))
    passed_steps = int(rep.get("PassedSteps", 0))
    total_steps = int(rep.get("TotalSteps", 0))
    is_partial_slice = bool(rep.get("IsPartialSliceRun", False))

    clusters: dict[str, dict] = {}
    findings_files = sorted(run_dir.rglob("findings.jsonl"))
    for ff in findings_files:
        for line in ff.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip():
                continue
            f = json.loads(line)
            sev = str(f.get("severity") if "severity" in f else f.get("Severity", ""))
            field_path = str(f.get("fieldPath") if "fieldPath" in f else f.get("FieldPath", ""))
            cat = str(f.get("category") if "category" in f else f.get("Category", ""))
            # Actionable = Critical findings, or non-benign Dialog/Shop/EntityTranslation semantic mismatches
            is_critical = sev in ("Critical", "2")
            is_benign_variance = field_path.endswith(".RandomPool") or field_path.endswith(".AmbientCombatVariance")
            is_semantic_logic = (not is_benign_variance) and any(
                field_path.startswith(pref)
                for pref in ("Dialog.", "C2S.EntityTranslation", "Shop.", "Player.MapId", "Player.Level")
            )
            if not (is_critical or is_semantic_logic):
                continue

            ckey = str(f.get("clusterKey") or f.get("ClusterKey") or f"{cat}::{field_path}")
            if ckey not in clusters:
                clusters[ckey] = {
                    "cluster_key": ckey,
                    "severity": sev,
                    "field_path": field_path,
                    "count": 0,
                    "sample_step_index": f.get("stepIndex", f.get("StepIndex")),
                    "sample_step_name": f.get("stepName", f.get("StepName")),
                    "legacy_value": f.get("legacyValue", f.get("LegacyValue")),
                    "reborn_value": f.get("rebornValue", f.get("RebornValue")),
                    "repro": f.get("repro", f.get("Repro")),
                }
            clusters[ckey]["count"] += 1

    step_results = rep.get("StepResults", [])
    failed_steps = [
        s for s in step_results if str(s.get("Status", "")).upper() != "OK"
    ]
    failing_scenario_steps = sorted({
        int(s.get("StepNumber", 0))
        for s in step_results
        if int(s.get("StepNumber", 0)) > 0
        and (int(s.get("CriticalFindingsCount", 0)) > 0 or str(s.get("Status", "")).upper() != "OK")
    })

    sorted_clusters = sorted(clusters.values(), key=lambda c: (-c["count"], c["cluster_key"]))
    if sorted_clusters and mid > 0:
        inv_pts = load_map_inventory_lines(mid)
        for cl in sorted_clusters[:12]:
            repro = cl.get("repro") or {}
            ppos = repro.get("playerPos") if isinstance(repro, dict) else None
            if isinstance(ppos, list) and len(ppos) == 2 and inv_pts:
                tx, ty = int(ppos[0]) // 32, int(ppos[1]) // 32
                ranked = sorted(inv_pts, key=lambda it: (it[0] - tx) ** 2 + (it[1] - ty) ** 2)[:5]
                cl["player_tile"] = [tx, ty]
                cl["nearest_ground_truth_entities"] = [r[2] for r in ranked]
    return {
        "valid": True,
        "report_path": str(report_path),
        "is_partial_slice": is_partial_slice,
        "total_steps": total_steps,
        "passed_steps": passed_steps,
        "step_failures": step_failures,
        "protocol_violations": proto_violations,
        "critical_findings": crit_findings,
        "warning_findings": warn_findings,
        "failing_scenario_steps": failing_scenario_steps,
        "slice_filter": format_step_filter(failing_scenario_steps),
        "failed_steps": failed_steps[:5],
        "actionable_clusters": sorted_clusters[:12],
    }


# ============================================================================
# Phase 1: Ground-Truth Survey & Static Set-Cover Audit Gate
# ============================================================================
phase(f"Phase 1: Map {map_id:03d} Static Set-Cover Gate")
scenario_path = find_map_scenario(map_id)

if scenario_path is None:
    log(f"No existing scenario for Map {map_id:03d}; invoking Surveyor Agent...")
    _, inv_out = run_cmd([PY, str(AUDIT_MAP_PY), "inventory", "--map", str(map_id)])
    _, cov_out = run_cmd([PY, str(AUDIT_MAP_PY), "plan-cover", "--map", str(map_id), "--radius", "26"])

    survey_res = await agent(
        prompt=(
            f"Read and strictly follow `d:/Projects/jx-reborn/workbench/.agents/skills/khao-sat-ban-do/SKILL.md`.\n"
            f"Author the full Ground-Truth walkthrough Markdown and `.scenario.json` for Map {map_id} under "
            f"`d:/Projects/jx-reborn/workbench/qa/JXReborn.WireParityProxy/Scenarios/Maps/`.\n"
            f"Run `audit_map_scenario.py audit --strict` and register the map in `WireParityScenarioAndPathfinderTests.cs`.\n\n"
            f"Pre-computed Inventory:\n{inv_out[:12000]}\n\nPre-computed Set-Cover:\n{cov_out[:6000]}"
        ),
        schema={
            "type": "object",
            "properties": {
                "scenario_path": {"type": "string"},
                "walkthrough_path": {"type": "string"},
            },
            "required": ["scenario_path", "walkthrough_path"],
        },
        role=f"Map {map_id:03d} Surveyor",
    )
    scenario_path = Path(survey_res["scenario_path"]).resolve()

code, audit_out = run_cmd([PY, str(AUDIT_MAP_PY), "audit", "--scenario", str(scenario_path), "--strict"])
if code != 0:
    log(f"Static scenario audit failed; invoking Scenario Repair Agent:\n{audit_out}")
    await agent(
        prompt=(
            f"Fix scenario `{scenario_path}` so `audit_map_scenario.py audit --strict` passes with 100% Ground-Truth coverage.\n"
            f"Audit failure output:\n{audit_out}"
        ),
        schema={"type": "string"},
        role=f"Map {map_id:03d} Scenario Auditor Fix",
    )
    code, audit_out = run_cmd([PY, str(AUDIT_MAP_PY), "audit", "--scenario", str(scenario_path), "--strict"])
    if code != 0:
        raise RuntimeError(f"Gate 1 FAILED: audit_map_scenario.py --strict still failing:\n{audit_out}")

log(f"[Gate 1 PASS] {scenario_path.name} passed strict 100% entity & branch coverage audit.")


# ============================================================================
# Phase 1.5: Offline Gate 1.5 — Static Map Pack Pre-Flight Parity (< 10s, 0 Docker)
# ============================================================================
if enable_preflight_gate and PREFLIGHT_PACK_PY.is_file():
    phase(f"Phase 1.5: Offline Map {map_id:03d} Pack Pre-Flight Gate")
    pf_code, pf_out = run_cmd([PY, str(PREFLIGHT_PACK_PY), "--map", str(map_id), "--strict", "--json"])
    if pf_code != 0 and not dry_run_gates_only:
        log(f"[Gate 1.5] Detected static pack-tieudaotu gaps for Map {map_id:03d}; running Pre-Flight Batch Pack Fix...")
        await asyncio.wait_for(
            agent(
                prompt=(
                    f"Fix ALL static Content Pack gaps reported by `preflight_map_pack.py` for Map {map_id:03d}.\n"
                    f"- Scope strictly to `pack-tieudaotu/data/` and `pack-tieudaotu/src/` (do NOT modify `server/src/`).\n"
                    f"- Read exact Legacy Ground Truth from `legacy-server/bin/` for each missing NPC/object/script/UI mismatch.\n"
                    f"- Every new C# script must carry verified `[LegacySource(path, sha256)]` matching `legacy-server/bin/`.\n"
                    f"- Rebuild `pack-tieudaotu` via `JXReborn.PackCompiler` and ensure `JXReborn.Packs.TieuDaoTu.Tests` pass.\n\n"
                    f"Preflight JSON Report:\n{pf_out[:16000]}"
                ),
                schema={"type": "string"},
                role=f"Map {map_id:03d} Pre-Flight Pack Fixer",
            ),
            timeout=worker_timeout_sec,
        )
        pf_code, pf_out = run_cmd([PY, str(PREFLIGHT_PACK_PY), "--map", str(map_id), "--strict", "--json"])
        if pf_code != 0:
            log(f"[Gate 1.5 WARN] Some static preflight gaps remain before Live Run:\n{pf_out[:2000]}")
        else:
            log(f"[Gate 1.5 PASS] Map {map_id:03d} static pack-tieudaotu gaps closed offline before Live Run.")
    elif pf_code == 0:
        log(f"[Gate 1.5 PASS] Map {map_id:03d} pack-tieudaotu static spawns, scripts, and UI modes verified offline.")


# ============================================================================
# Phase 2..4: Two-Tier Live T=0 Dual-Run (Fast Slice Inner Loop + Full Gate 4)
# ============================================================================
latest_analysis = None
runs_root = WORKBENCH / "artifacts" / "scenario-runs" / f"{map_id:03d}"
scenario_doc = json.loads(scenario_path.read_text(encoding="utf-8-sig"))
scenario_total_steps = len(scenario_doc.get("steps") or scenario_doc.get("Steps") or [])

if reuse_existing_clean_run and runs_root.is_dir():
    for cand in sorted(runs_root.rglob("scenario-report.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        cand_analysis = analyze_run_findings(cand.parent, map_id)
        if (
            cand_analysis["valid"]
            and not cand_analysis.get("is_partial_slice", False)
            and cand_analysis["total_steps"] >= scenario_total_steps
            and cand_analysis["step_failures"] == 0
            and cand_analysis["protocol_violations"] == 0
            and cand_analysis["critical_findings"] == 0
            and not cand_analysis["actionable_clusters"]
        ):
            latest_analysis = cand_analysis
            log(f"Found verified zero-critical full run report: {cand}")
            break


def is_clean_run(analysis: dict, require_full: bool = True) -> bool:
    if not analysis.get("valid"):
        return False
    if require_full and (
        analysis.get("is_partial_slice", False)
        or (scenario_total_steps > 0 and analysis.get("total_steps", 0) < scenario_total_steps)
    ):
        return False
    return (
        analysis.get("step_failures") == 0
        and analysis.get("protocol_violations") == 0
        and analysis.get("critical_findings") == 0
        and not analysis.get("actionable_clusters")
    )


pc_proj = SERVER / "tools" / "JXReborn.PackCompiler" / "JXReborn.PackCompiler.csproj"
host_proj = SERVER / "src" / "JXReborn.Host" / "JXReborn.Host.csproj"
proxy_proj = WORKBENCH / "qa" / "JXReborn.WireParityProxy" / "JXReborn.WireParityProxy.csproj"


def rebuild_pack_and_host() -> None:
    pc_code, pc_out = run_cmd(["dotnet", "run", "--project", str(pc_proj), "--", "--pack", str(PACK)])
    if pc_code != 0:
        raise RuntimeError(f"PackCompiler rebuild failed:\n{pc_out}")
    hb_code, hb_out = run_cmd(["dotnet", "build", str(host_proj), "-c", "Debug", "--nologo", "-v", "q"])
    if hb_code != 0:
        hb_code, hb_out = run_cmd(["dotnet", "build", str(host_proj), "-c", "Debug-Standalone", "--nologo", "-v", "q"])
        if hb_code != 0:
            raise RuntimeError(f"Failed to build JXReborn.Host:\n{hb_out}")


def execute_live_proxy_run(run_dir: Path, step_filter: str | None = None, no_build: bool = False) -> dict:
    if run_dir.exists():
        shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir(parents=True, exist_ok=True)

    run_cmd(["wslc", "remove", "-f", "legacy-oracle-test"])
    run_cmd(["wslc", "volume", "remove", "legacy-oracle-test-v1"])

    proxy_cmd = ["dotnet", "run", "--project", str(proxy_proj)]
    if no_build:
        proxy_cmd.append("--no-build")
    proxy_cmd.extend([
        "--",
        "--standalone",
        "--headless",
        "--no-browser",
        "--report-dir",
        str(run_dir),
        "--scenario",
        str(scenario_path),
    ])
    if step_filter:
        proxy_cmd.extend(["--only-steps", step_filter])

    p_code, p_out = run_cmd(proxy_cmd, cwd=WORKBENCH)
    run_cmd(["wslc", "remove", "-f", "legacy-oracle-test"])
    run_cmd(["wslc", "volume", "remove", "legacy-oracle-test-v1"])

    analysis = analyze_run_findings(run_dir, map_id)
    if not analysis.get("valid"):
        raise RuntimeError(
            f"WireParityProxy failed to produce scenario-report.json (exit={p_code}):\n{p_out[-4000:]}"
        )
    return analysis


if not dry_run_gates_only and latest_analysis is None:
    rebuild_pack_and_host()
    pb_code, _ = run_cmd(["dotnet", "build", str(proxy_proj), "--nologo", "-v", "q"], cwd=WORKBENCH)
    proxy_prebuilt = pb_code == 0
    pending_slice_filter: str | None = None
    pending_slice_count = 0

    for iteration in range(1, max_fix_iterations + 1):
        use_slice = (
            iteration > 1
            and enable_slice_inner_loop
            and bool(pending_slice_filter)
            and scenario_total_steps > 0
            and (pending_slice_count / float(scenario_total_steps)) <= max_slice_ratio
        )

        if use_slice:
            phase(f"Phase 2 (Iter {iteration}): Fast Slice Verify Map {map_id:03d} (--only-steps {pending_slice_filter})")
            slice_dir = runs_root / f"wf-iter-{iteration}-slice"
            slice_analysis = execute_live_proxy_run(slice_dir, step_filter=pending_slice_filter, no_build=proxy_prebuilt)
            log(
                f"Iter {iteration} SLICE Result: steps={slice_analysis.get('passed_steps')}/{slice_analysis.get('total_steps')}, "
                f"stepFailures={slice_analysis.get('step_failures')}, crit={slice_analysis.get('critical_findings')}, "
                f"actionableClusters={len(slice_analysis.get('actionable_clusters', []))}"
            )
            if is_clean_run(slice_analysis, require_full=False):
                phase(f"Phase 2b (Iter {iteration}): Full Live T=0 Confirmation Run Map {map_id:03d}")
                confirm_dir = runs_root / f"wf-iter-{iteration}"
                latest_analysis = execute_live_proxy_run(confirm_dir, step_filter=None, no_build=proxy_prebuilt)
            else:
                latest_analysis = slice_analysis
        else:
            phase(f"Phase 2 (Iter {iteration}): Live T=0 Dual-Run Map {map_id:03d}")
            iter_dir = runs_root / f"wf-iter-{iteration}"
            latest_analysis = execute_live_proxy_run(iter_dir, step_filter=None, no_build=proxy_prebuilt)

        log(
            f"Iter {iteration} Result: partial={latest_analysis.get('is_partial_slice')}, "
            f"steps={latest_analysis.get('passed_steps')}/{latest_analysis.get('total_steps')}, "
            f"stepFailures={latest_analysis.get('step_failures')}, protoViolations={latest_analysis.get('protocol_violations')}, "
            f"crit={latest_analysis.get('critical_findings')}, actionableClusters={len(latest_analysis.get('actionable_clusters', []))}"
        )

        if is_clean_run(latest_analysis, require_full=True):
            log(f"[Gate 4 PASS] Map {map_id:03d} converged to 0 Critical / 0 Actionable Parity Findings!")
            break

        pending_slice_filter = latest_analysis.get("slice_filter") or None
        pending_slice_count = len(latest_analysis.get("failing_scenario_steps") or [])

        if iteration == max_fix_iterations:
            raise RuntimeError(
                f"Map {map_id:03d} did not converge within {max_fix_iterations} iterations. "
                f"Remaining clusters: {json.dumps(latest_analysis['actionable_clusters'], ensure_ascii=False)}"
            )

        # Optional Parallel Read-Only Ground-Truth Diagnosis Fan-Out across disjoint cluster slices
        parallel_dossiers: list[dict] = []
        clusters_list = latest_analysis.get("actionable_clusters") or []
        if enable_parallel_cluster_diagnosis and len(clusters_list) >= 2:
            phase(f"Phase 3a (Iter {iteration}): Parallel Ground-Truth Cluster Diagnosis ({len(clusters_list)} clusters)")
            batch_count = min(3, len(clusters_list))
            batches = [clusters_list[i::batch_count] for i in range(batch_count)]
            parallel_dossiers = await parallel(
                batches,
                lambda batch: agent(
                    prompt=(
                        f"STRICT READ-ONLY Ground-Truth Cluster Diagnosis for Map {map_id:03d} (do NOT edit any files).\n"
                        f"Inspect ONLY `legacy-server/bin/` and `legacy-server/discovery/` for the clusters below.\n"
                        f"Return exact Legacy `.lua` paths, expected `UiId`/prompts/options/rewards, and a Clean-Room spec summary.\n\n"
                        f"Cluster Batch:\n{json.dumps(batch, indent=2, ensure_ascii=False)}"
                    ),
                    schema={
                        "type": "object",
                        "properties": {
                            "legacy_lua_files": {"type": "array", "items": {"type": "string"}},
                            "clean_room_notes": {"type": "string"},
                        },
                        "required": ["legacy_lua_files", "clean_room_notes"],
                    },
                    role=f"Map {map_id:03d} GT Research (Iter {iteration})",
                    type_name="research",
                ),
            )

        # Phase 3: Mechanical RED Test Authoring
        phase(f"Phase 3 (Iter {iteration}): Mechanical RED Tests")
        snap_path = TDD_LOCK_DIR / f"map_{map_id:03d}_iter{iteration}_snap.json"
        red_lock_path = TDD_LOCK_DIR / f"map_{map_id:03d}_iter{iteration}_red.json"
        s_code, s_out = run_cmd([PY, str(TDD_GATE_PY), "snapshot", "--out", str(snap_path)])
        if s_code != 0:
            raise RuntimeError(f"TDD snapshot failed:\n{s_out}")

        vault_dir = Path(tempfile.gettempdir()) / f"jxr-holdout-vault-map{map_id:03d}-it{iteration}-{uuid.uuid4().hex}"
        try:
            set_tdd_phase("red", "blind_qa")
            dossier_section = (
                f"\nPre-Diagnosed Parallel Ground-Truth Dossiers:\n{json.dumps(parallel_dossiers, indent=2, ensure_ascii=False)}\n"
                if parallel_dossiers
                else ""
            )
            red_plan = await asyncio.wait_for(
                agent(
                    prompt=(
                        f"You are the BLIND QA Test Author (`role = blind_qa`) for Map {map_id:03d} parity convergence.\n"
                        f"- Do NOT read production implementation bodies (`src/`). Read only `legacy-server/bin/`, `legacy-server/discovery/`, and Public Contracts/Interfaces.\n"
                        f"- Stay surgical: cover ALL independent clusters below in one cohesive failing test suite (keep total tool turns <= 10 and call finish promptly).\n"
                        f"- Write new standalone Ground-Truth failing unit/simulation/pack test file(s) ONLY inside `tests/`.\n"
                        f"- Produce a detailed `clean_room_spec_for_coder` (containing zero `0x08...` addresses or `.cpp` names) so a Blind Coder can implement the fix without seeing `legacy-server/` or your tests.\n"
                        f"{dossier_section}\n"
                        f"Clusters & Failures:\n{json.dumps(latest_analysis, indent=2, ensure_ascii=False)}"
                    ),
                    schema={
                        "type": "object",
                        "properties": {
                            "root_cause_summary": {"type": "string"},
                            "clean_room_spec_for_coder": {"type": "string"},
                            "test_project": {"type": "string"},
                            "test_filter": {"type": "string"},
                            "legacy_lua_files": {"type": "array", "items": {"type": "string"}},
                            "target_prod_files": {"type": "array", "items": {"type": "string"}},
                        },
                        "required": [
                            "root_cause_summary",
                            "clean_room_spec_for_coder",
                            "test_project",
                            "test_filter",
                            "legacy_lua_files",
                            "target_prod_files",
                        ],
                    },
                    role=f"Map {map_id:03d} Blind QA (Iter {iteration})",
                    type_name="jx-blind-qa",
                ),
                timeout=worker_timeout_sec,
            )

            r_code, r_out = run_cmd([
                PY,
                str(TDD_GATE_PY),
                "check-red",
                "--snapshot",
                str(snap_path),
                "--project",
                red_plan["test_project"],
                "--filter",
                red_plan["test_filter"],
                "--save-red-lock",
                str(red_lock_path),
            ])
            if r_code != 0:
                raise RuntimeError(f"Mechanical RED Gate rejected worker output:\n{r_out}")
            log(f"[Mechanical RED Verified] {red_plan['test_filter']}")

            st_code, st_out = run_cmd([
                PY,
                str(TDD_GATE_PY),
                "stash-holdout",
                "--red-lock",
                str(red_lock_path),
                "--vault-dir",
                str(vault_dir),
            ])
            if st_code != 0:
                raise RuntimeError(f"Failed to stash holdout tests:\n{st_out}")

            # Phase 4: Double-Blind Clean-Room Port/Fix & Holdout Vault Evaluation
            phase(f"Phase 4 (Iter {iteration}): Double-Blind Coder & Holdout Vault Gate")
            set_tdd_phase("green", "blind_coder")
            fix_summary = await asyncio.wait_for(
                agent(
                    prompt=(
                        f"You are the BLIND Clean-Room Coder (`role = blind_coder`) for Map {map_id:03d}.\n"
                        f"- You have ZERO read/write access to `tests/`, `legacy-server/`, `*.capture.json`, or `WireParityProxy/Diffing/`.\n"
                        f"- Implement the complete Clean-Room solution strictly from the specification below.\n"
                        f"- If you edit `pack-tieudaotu/data/`, recompile `server.pack` via `JXReborn.PackCompiler`.\n\n"
                        f"Clean-Room Specification:\n{red_plan['clean_room_spec_for_coder']}\n"
                        f"Target Production Files: {json.dumps(red_plan['target_prod_files'])}"
                    ),
                    schema={"type": "string"},
                    role=f"Map {map_id:03d} Blind Coder (Iter {iteration})",
                    type_name="jx-blind-coder",
                ),
                timeout=worker_timeout_sec,
            )
            log(f"Blind Coder completed: {fix_summary}")

            set_tdd_phase(None)
            if red_plan["legacy_lua_files"] and red_plan["target_prod_files"]:
                af_cmd = [PY, str(AUDIT_FEAT_PY), "audit", "--strict"]
                for lf in red_plan["legacy_lua_files"]:
                    af_cmd.extend(["--lua", lf])
                for tf in red_plan["target_prod_files"]:
                    af_cmd.extend(["--target", tf])
                af_code, af_out = run_cmd(af_cmd)
                if af_code != 0:
                    raise RuntimeError(f"Feature Parity Static Gate FAILED:\n{af_out}")

            g_code, g_out = run_cmd([
                PY,
                str(TDD_GATE_PY),
                "evaluate-holdout",
                "--red-lock",
                str(red_lock_path),
                "--vault-dir",
                str(vault_dir),
                "--project",
                red_plan["test_project"],
                "--filter",
                red_plan["test_filter"],
                "--run-compliance",
            ])
            if g_code != 0:
                raise RuntimeError(f"Double-Blind Holdout GREEN Gate FAILED:\n{g_out}")
            log(f"[Double-Blind Holdout GREEN Verified] {red_plan['test_filter']} passed cleanly.")

            # Always rebuild `pack-tieudaotu/dist/server/` and `JXReborn.Host` before the next live run
            # so C# script, engine, and JSON data fixes take effect immediately.
            rebuild_pack_and_host()
            log("[PackCompiler + Host] Rebuilt server.pack, script layer DLL, and JXReborn.Host.")
        finally:
            set_tdd_phase(None)


# ============================================================================
# Phase 5: Global Regression Ratchet & Parity Master Ledger Lock
# ============================================================================
phase(f"Phase 5: Ratchet Verification & Ledger Lock (Map {map_id:03d})")

wc_proj = SERVER / "tests" / "JXReborn.Integration.Tests" / "JXReborn.Integration.Tests.csproj"
wc_code, wc_out = run_cmd(["dotnet", "test", str(wc_proj), "--nologo", "--filter", "FullyQualifiedName~WireCaptures"])
if wc_code != 0:
    raise RuntimeError(f"Gate 3 FAILED: Offline L3A+ WireCaptures regression broke:\n{wc_out}")
log("[Gate 3 PASS] Offline L3A+ WireCaptures suite passed 100%.")

if latest_analysis and latest_analysis.get("valid"):
    lock_cmd = [
        PY,
        str(LEDGER_PY),
        "verify-and-lock",
        "--domain",
        "maps_world",
        "--id",
        f"map_{map_id:03d}",
        "--scenario",
        str(scenario_path),
        "--scenario-report",
        latest_analysis["report_path"],
        "--test-project",
        "workbench/qa/JXReborn.WireParityProxy.Tests/JXReborn.WireParityProxy.Tests.csproj",
        "--test-filter",
        "FullyQualifiedName~WireParityScenarioAndPathfinderTests",
        "--run-tests",
    ]
    if allow_benign_warnings:
        lock_cmd.append("--allow-benign-warnings")

    l_code, l_out = run_cmd(lock_cmd)
    if l_code != 0:
        raise RuntimeError(f"Parity Ledger Lock REJECTED:\n{l_out}")
    log(f"[LOCKED] map_{map_id:03d} promoted to zero_drift_locked in parity_master_ledger.json!")
    print(l_out)
else:
    log("Dry-run gates completed (skipping live report lock).")
