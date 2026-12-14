#!/usr/bin/env python3
"""Offline Pre-Flight Map Pack Parity Verifier (`preflight_map_pack.py` — Gate 1.5).

Compares 100% Legacy Ground Truth (`legacy-server/bin/` via `audit_map_scenario.load_map_ground_truth`)
directly against `pack-tieudaotu` (`data/maps/*.map.json`, `data/npcs/*.npcs.json`,
`data/dialogs/ambient-npcs.dialogs.json`, `TieuDaoTuExactScriptPathManifest.cs`, and `[LegacySource]` C# scripts)
in < 3 seconds with zero Docker and zero `game.exe`.

Catches static Content Pack parity gaps BEFORE launching a multi-minute Live T=0 Dual-Run:
  1. Missing DialogNpc / MapObject / Trap spawns (would cause `C2S.EntityTranslation` Criticals).
  2. Unported / unmapped Legacy `.lua` scripts (would cause missing `0x63` or synthetic fallback dialogs).
  3. Dialog modal mismatches (`Say`/`Talk` UI=0 vs `Describe`/`CreateTaskSay` UI=12) in `ambient-npcs.dialogs.json`.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

_WORKBENCH_ROOT = Path(__file__).resolve().parents[2]
_AUDIT_SCRIPTS_DIR = _WORKBENCH_ROOT / ".agents" / "skills" / "khao-sat-ban-do" / "scripts"
_EXPLORE_SCRIPTS_DIR = _WORKBENCH_ROOT / ".agents" / "skills" / "legacy-explore" / "scripts"
for _p in (str(_AUDIT_SCRIPTS_DIR), str(_EXPLORE_SCRIPTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import audit_map_scenario as ams  # type: ignore  # noqa: E402
import read_jx_file  # type: ignore  # noqa: E402

_LEGACY_SOURCE_RE = re.compile(r'\[LegacySource\s*\(\s*@?"([^"]+)"')
_MANIFEST_PATH_RE = re.compile(r'\[@?"(\\script\\[^"]+)"\]\s*=\s*"([^"]+)"')
_LUA_DESCRIBE_RE = re.compile(r"\b(?:Describe|CreateTaskSay)\s*\(")
_LUA_SAY_OR_TALK_RE = re.compile(r"\b(?:Say|Talk)\s*\(")
_LUA_COMMENT_RE = re.compile(r"--[^\r\n]*")
_CS_DESCRIBE_RE = re.compile(r"\b(?:ShowDescribe|DescribeAsync|DialogMode\.Describe)\b")
_CS_SAY_RE = re.compile(r"\b(?:ShowDialog|ShowSelect|ShowTalk|SayAsync|TalkAsync)\b")

# Verified against legacy-server/bin/server1/script/global/autoexec.lua:698 (`if (n_date <= 20200101)`):
# tab_zingplay_npc is permanently expired and never spawns on live T=0 Legacy servers after 2020-01-01.
_EXPIRED_AUTOEXEC_SCRIPTS = {
    r"\script\event\other\jxweb_npc\npc_jxweb.lua",
}


def normalize_script_path(path_str: str | None) -> str:
    if not path_str:
        return ""
    s = path_str.strip().replace("/", "\\").replace("\\\\", "\\")
    if s and not s.startswith("\\"):
        s = "\\" + s
    return s.lower()


def load_pack_script_index(pack_root: Path) -> dict[str, Any]:
    """Build exact script-path resolution index mirroring TieuDaoTuScriptCodeResolver."""
    src_root = pack_root / "src" / "JXReborn.Packs.TieuDaoTu"
    legacy_source_map: dict[str, str] = {}
    manifest_map: dict[str, str] = {}

    if src_root.is_dir():
        for cs_file in src_root.rglob("*.cs"):
            rel_cs = str(cs_file.relative_to(pack_root.parent)).replace("\\", "/")
            text = cs_file.read_text(encoding="utf-8-sig", errors="ignore")
            for m in _LEGACY_SOURCE_RE.finditer(text):
                norm = normalize_script_path(m.group(1))
                if norm:
                    legacy_source_map[norm] = rel_cs

        manifest_file = src_root / "Hosting" / "TieuDaoTuExactScriptPathManifest.cs"
        if manifest_file.is_file():
            m_text = manifest_file.read_text(encoding="utf-8-sig", errors="ignore")
            for m in _MANIFEST_PATH_RE.finditer(m_text):
                norm = normalize_script_path(m.group(1))
                if norm:
                    manifest_map[norm] = m.group(2)

    ambient_map: dict[str, dict[str, Any]] = {}
    ambient_file = pack_root / "data" / "dialogs" / "ambient-npcs.dialogs.json"
    if ambient_file.is_file():
        ambient_doc = json.loads(ambient_file.read_text(encoding="utf-8-sig"))
        for entry in ambient_doc.get("entries", []):
            for sp in entry.get("scriptPaths", []):
                norm = normalize_script_path(sp)
                if norm:
                    ambient_map[norm] = entry

    return {
        "legacy_source": legacy_source_map,
        "manifest": manifest_map,
        "ambient": ambient_map,
    }


def load_pack_map_entities(pack_root: Path, map_id: int) -> dict[str, Any]:
    maps_dir = pack_root / "data" / "maps"
    map_files = sorted(maps_dir.glob(f"{map_id:03d}_*.map.json")) if maps_dir.is_dir() else []
    if not map_files:
        map_files = sorted(maps_dir.glob(f"{map_id}_*.map.json")) if maps_dir.is_dir() else []

    map_file = map_files[0] if map_files else None
    npcs: list[dict[str, Any]] = []
    objects: list[dict[str, Any]] = []
    traps_by_id: dict[int, dict[str, Any]] = {}

    if map_file is not None:
        m_doc = json.loads(map_file.read_text(encoding="utf-8-sig"))
        for grp in m_doc.get("spawnGroups", []):
            kind = str(grp.get("entityKind", ""))
            sp_path = str(grp.get("scriptPath") or "")
            tpl_id = int(grp.get("npcTemplateId", -1))
            npc_code = str(grp.get("npcCode") or "")
            for sp in grp.get("spawns", []):
                npcs.append({
                    "source": "map.spawnGroups",
                    "entityKind": kind,
                    "npcTemplateId": tpl_id,
                    "name": str(sp.get("name") or grp.get("name") or npc_code),
                    "mpsX": int(sp.get("mpsX", 0)),
                    "mpsY": int(sp.get("mpsY", 0)),
                    "scriptPath": str(sp.get("scriptPath") or sp_path),
                })

        for obj in m_doc.get("mapObjects", []):
            objects.append({
                "objTemplateId": int(obj.get("objTemplateId", -1)),
                "mpsX": int(obj.get("mpsX", 0)),
                "mpsY": int(obj.get("mpsY", 0)),
                "scriptPath": str(obj.get("scriptPath") or ""),
            })

        for portal in m_doc.get("portals", []):
            tid = int(portal.get("trapId", 0))
            if tid:
                traps_by_id[tid] = portal

    for gname in ("global-spawns.npcs.json", "event-spawns.npcs.json"):
        gpath = pack_root / "data" / "npcs" / gname
        if not gpath.is_file():
            continue
        gdoc = json.loads(gpath.read_text(encoding="utf-8-sig"))
        for grp in gdoc.get("worldSpawnGroups", []):
            if grp.get("enabledByDefault") is False:
                continue
            kind = str(grp.get("entityKind", ""))
            sp_path = str(grp.get("scriptPath") or "")
            tpl_id = int(grp.get("npcTemplateId", -1))
            name = str(grp.get("name") or grp.get("npcCode") or "")
            for pl in grp.get("placements", []):
                if int(pl.get("mapId", -1)) == map_id:
                    npcs.append({
                        "source": gname,
                        "entityKind": kind,
                        "npcTemplateId": tpl_id,
                        "name": str(pl.get("name") or name),
                        "mpsX": int(pl.get("mpsX", 0)),
                        "mpsY": int(pl.get("mpsY", 0)),
                        "scriptPath": str(pl.get("scriptPath") or sp_path),
                    })

    return {
        "map_file": str(map_file.relative_to(pack_root.parent)).replace("\\", "/") if map_file else None,
        "npcs": npcs,
        "objects": objects,
        "traps_by_id": traps_by_id,
    }


def detect_lua_dialog_ui_mode(lua_path: Path | None) -> str | None:
    """Return 'describe' (UI=12), 'say' (UI=0), 'mixed', or None when ambiguous/dynamic."""
    if lua_path is None or not lua_path.is_file():
        return None
    try:
        text, _ = read_jx_file.decode_jx_bytes(lua_path.read_bytes())
    except Exception:
        return None
    stripped = _LUA_COMMENT_RE.sub("", text)
    has_describe = bool(_LUA_DESCRIBE_RE.search(stripped))
    has_say = bool(_LUA_SAY_OR_TALK_RE.search(stripped))
    if has_describe and has_say:
        return "mixed"
    if has_describe:
        return "describe"
    if has_say:
        return "say"
    return None


def _dist(x1: int, y1: int, x2: int, y2: int) -> float:
    return math.hypot(x2 - x1, y2 - y1)


def audit_map_pack_preflight(map_id: int, tolerance_mps: int = 96) -> dict[str, Any]:
    eco_root = ams.find_repo_root()
    server1_dir = ams.resolve_server1_dir()
    pack_root = eco_root / "pack-tieudaotu"

    gt = ams.load_map_ground_truth(map_id, server1_dir=server1_dir, client_dir=None)
    pack_entities = load_pack_map_entities(pack_root, map_id)
    script_idx = load_pack_script_index(pack_root)

    missing_npcs: list[dict[str, Any]] = []
    missing_objects: list[dict[str, Any]] = []
    missing_traps: list[dict[str, Any]] = []
    unported_scripts: list[dict[str, Any]] = []
    dialog_mode_mismatches: list[dict[str, Any]] = []

    seen_unported: set[str] = set()
    seen_mode_checked: set[str] = set()

    def is_script_bound(script_path: str) -> tuple[bool, str | None]:
        norm = normalize_script_path(script_path)
        if not norm:
            return True, None
        if norm in script_idx["legacy_source"]:
            return True, f"LegacySource:{script_idx['legacy_source'][norm]}"
        if norm in script_idx["manifest"]:
            return True, f"Manifest:{script_idx['manifest'][norm]}"
        if norm in script_idx["ambient"]:
            return True, f"AmbientDialog:{script_idx['ambient'][norm].get('code')}"
        return False, None

    def check_script_and_mode(entity_kind: str, display_name: str, script_path: str, mps_x: int, mps_y: int) -> None:
        norm = normalize_script_path(script_path)
        if not norm:
            return
        bound, target = is_script_bound(script_path)
        if not bound:
            if norm not in seen_unported:
                seen_unported.add(norm)
                unported_scripts.append({
                    "entity_kind": entity_kind,
                    "display_name": display_name,
                    "script_path": script_path,
                    "tile": [mps_x // 32, mps_y // 32],
                })
            return

        # Only check static ambient-npcs.dialogs.json UI mode when the script is NOT overridden by C# [LegacySource]/Manifest
        if norm in script_idx["ambient"] and norm not in script_idx["legacy_source"] and norm not in script_idx["manifest"]:
            if norm not in seen_mode_checked:
                seen_mode_checked.add(norm)
                entry = script_idx["ambient"][norm]
                pack_mode = str(entry.get("mode") or "say").strip().lower()
                lua_file = ams.resolve_script_on_disk(server1_dir, script_path)
                legacy_mode = detect_lua_dialog_ui_mode(lua_file)
                if legacy_mode == "describe" and pack_mode != "describe":
                    dialog_mode_mismatches.append({
                        "display_name": display_name,
                        "script_path": script_path,
                        "ambient_code": entry.get("code"),
                        "legacy_ui_mode": "describe (UI=12)",
                        "pack_ui_mode": f"{pack_mode} (UI=0)",
                    })
                elif legacy_mode == "say" and pack_mode == "describe":
                    dialog_mode_mismatches.append({
                        "display_name": display_name,
                        "script_path": script_path,
                        "ambient_code": entry.get("code"),
                        "legacy_ui_mode": "say/talk (UI=0)",
                        "pack_ui_mode": "describe (UI=12)",
                    })
        elif norm in script_idx["legacy_source"] and norm not in seen_mode_checked:
            seen_mode_checked.add(norm)
            cs_rel = script_idx["legacy_source"][norm]
            cs_path = eco_root / cs_rel
            if cs_path.is_file():
                cs_txt = cs_path.read_text(encoding="utf-8-sig", errors="ignore")
                lua_file = ams.resolve_script_on_disk(server1_dir, script_path)
                legacy_mode = detect_lua_dialog_ui_mode(lua_file)
                cs_desc = bool(_CS_DESCRIBE_RE.search(cs_txt))
                cs_say = bool(_CS_SAY_RE.search(cs_txt))
                if legacy_mode == "describe" and not cs_desc and cs_say:
                    dialog_mode_mismatches.append({
                        "display_name": display_name,
                        "script_path": script_path,
                        "target_cs": cs_rel,
                        "legacy_ui_mode": "describe (UI=12)",
                        "pack_ui_mode": "say/dialog (UI=0)",
                    })
                elif legacy_mode == "say" and cs_desc and not cs_say:
                    dialog_mode_mismatches.append({
                        "display_name": display_name,
                        "script_path": script_path,
                        "target_cs": cs_rel,
                        "legacy_ui_mode": "say/talk (UI=0)",
                        "pack_ui_mode": "describe (UI=12)",
                    })

    # 1. Dialog NPCs (Region_S + autoexec + addspreadernpc + wlls_autoexec)
    pack_npcs = pack_entities["npcs"]
    for npc in gt.dialog_npcs:
        if npc.source == "autoexec" and normalize_script_path(npc.script_path) in _EXPIRED_AUTOEXEC_SCRIPTS:
            continue
        matched = any(
            _dist(npc.mps_x, npc.mps_y, pn["mpsX"], pn["mpsY"]) <= tolerance_mps
            and (pn["entityKind"] in ("DialogNpc", "") or pn["npcTemplateId"] == npc.template_id)
            for pn in pack_npcs
        )
        if not matched:
            missing_npcs.append({
                "source": npc.source,
                "template_id": npc.template_id,
                "display_name": npc.display_name,
                "mps": [npc.mps_x, npc.mps_y],
                "tile": [npc.tile_x, npc.tile_y],
                "script_path": npc.script_path,
            })
        check_script_and_mode("DialogNpc", npc.display_name, npc.script_path, npc.mps_x, npc.mps_y)

    # 2. Scripted Monsters
    for mon in gt.scripted_monsters:
        check_script_and_mode("ScriptedMonster", mon.display_name, mon.script_path, mon.mps_x, mon.mps_y)

    # 3. Map Objects with scripts
    pack_objs = pack_entities["objects"]
    for obj in gt.objects:
        matched = any(
            _dist(obj.mps_x, obj.mps_y, po["mpsX"], po["mpsY"]) <= tolerance_mps
            for po in pack_objs
        )
        if not matched:
            missing_objects.append({
                "data_id": obj.data_id,
                "display_name": obj.display_name,
                "mps": [obj.mps_x, obj.mps_y],
                "tile": [obj.tile_x, obj.tile_y],
                "script_path": obj.script_path,
            })
        check_script_and_mode("MapObject", obj.display_name, obj.script_path, obj.mps_x, obj.mps_y)

    # 4. Traps / Portals
    pack_traps = pack_entities["traps_by_id"]
    for tr in gt.traps:
        portal = pack_traps.get(tr.trap_id)
        if portal is None:
            missing_traps.append({
                "trap_id": tr.trap_id,
                "sample_tile": list(tr.sample_tile),
                "cell_count": len(tr.cells),
                "script_path": tr.script_path,
            })
        else:
            action = str(portal.get("action") or "")
            if action == "customScript" and tr.script_path:
                sx, sy = tr.sample_tile
                check_script_and_mode("Trap", f"Trap#{tr.trap_id}", tr.script_path, sx * 32, sy * 32)

    total_gaps = (
        (1 if pack_entities["map_file"] is None else 0)
        + len(missing_npcs)
        + len(missing_objects)
        + len(missing_traps)
        + len(unported_scripts)
        + len(dialog_mode_mismatches)
    )

    return {
        "map_id": map_id,
        "map_name": gt.map_name,
        "pack_map_file": pack_entities["map_file"],
        "passed": total_gaps == 0,
        "total_gaps": total_gaps,
        "counts": {
            "gt_dialog_npcs": len(gt.dialog_npcs),
            "gt_objects": len(gt.objects),
            "gt_traps": len(gt.traps),
            "gt_scripted_monsters": len(gt.scripted_monsters),
            "missing_npcs": len(missing_npcs),
            "missing_objects": len(missing_objects),
            "missing_traps": len(missing_traps),
            "unported_scripts": len(unported_scripts),
            "dialog_mode_mismatches": len(dialog_mode_mismatches),
        },
        "missing_npcs": missing_npcs,
        "missing_objects": missing_objects,
        "missing_traps": missing_traps,
        "unported_scripts": unported_scripts,
        "dialog_mode_mismatches": dialog_mode_mismatches,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline Gate 1.5 Map Pack Pre-Flight Parity Verifier")
    parser.add_argument("--map", type=int, required=True, help="Target JX1 map ID (e.g. 53, 78, 1)")
    parser.add_argument("--tolerance-mps", type=int, default=96, help="Position matching tolerance in MPS (default 96)")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any static pack gap is found")
    parser.add_argument("--json", action="store_true", help="Print full JSON report")
    args = parser.parse_args(argv)

    result = audit_map_pack_preflight(args.map, tolerance_mps=args.tolerance_mps)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        c = result["counts"]
        status = "PASS" if result["passed"] else f"FAIL ({result['total_gaps']} gaps)"
        print(f"[PreflightMapPack] Map {args.map:03d} ({result['map_name']}) -> {status}")
        print(
            f"  GT Entities : DialogNPCs={c['gt_dialog_npcs']}, Objects={c['gt_objects']}, "
            f"Traps={c['gt_traps']}, ScriptedMonsters={c['gt_scripted_monsters']}"
        )
        print(
            f"  Pack Gaps   : missingNpcs={c['missing_npcs']}, missingObjects={c['missing_objects']}, "
            f"missingTraps={c['missing_traps']}, unportedScripts={c['unported_scripts']}, "
            f"dialogModeMismatches={c['dialog_mode_mismatches']}"
        )
        for label, key in (
            ("Missing NPC", "missing_npcs"),
            ("Missing Object", "missing_objects"),
            ("Missing Trap", "missing_traps"),
            ("Unported Script", "unported_scripts"),
            ("Dialog UI Mode Mismatch", "dialog_mode_mismatches"),
        ):
            items = result[key]
            for it in items[:10]:
                print(f"    - [{label}] {json.dumps(it, ensure_ascii=False)}")
            if len(items) > 10:
                print(f"    ... (+{len(items) - 10} more)")

    if args.strict and not result["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
