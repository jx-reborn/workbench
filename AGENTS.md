# AGENTS.md — `workbench` (Parity Harness v2.0)

Private lab and **control tower** of the JX Reborn ecosystem: reverse-engineering references, the
Lua → C# `ScriptMigrator`, the live `WireParityProxy`, headless `game.exe` tests, the parity ledger,
the double-blind TDD gates, and the multi-agent workflows. Goal: `server` + `pack-tieudaotu` behave
like `legacy-server` for a real `game.exe`. This file is a router.

## Ecosystem map (`d:\Projects\jx-reborn\`)

| Repo | Role | Touch from here? |
| :--- | :--- | :--- |
| `server` | Clean-room engine | Yes, via convergence workflows (clean-room rules apply) |
| `pack-tieudaotu` | Content pack: `data/` JSON + C# scripts | Yes |
| `legacy-server` | ELF ground truth + `discovery/` C++ (8,563 items done) | Read-only (except `discovery/`) |
| `legacy-client` | PE ground truth + headless driver + `discovery/` | Read-only (except `discovery/`) |
| `swarm` / `client` | Separate products | No |

`server`, `pack-tieudaotu`, `swarm` load this repo's skills/agents through their `.agents/skills.json`
and `.agents/plugins.json`. The `PreToolUse` guard `qa/scripts/pre_tool_parity_guard.py` is wired
into `workbench`, `server`, and `pack-tieudaotu`.

## Clock-in

1. `git status --short`, `git log --oneline -5` (here and in `server`, `pack-tieudaotu` if you will edit them).
2. `python qa/scripts/parity_ledger.py status` — then look for items stuck in `in_tdd_fix` first.
3. Run the offline baseline below. **Red baseline → fix it before new work.**
4. Take one ledger item (`parity_ledger.py next --limit 1 --json`) and work only on it.

## Verification commands

```powershell
dotnet build JXReborn.Workbench.slnx -c Release
dotnet test tests/JXReborn.Workbench.ParityTests -c Release --no-build     # offline W01..W12 wire replay
dotnet test tests/JXReborn.ScriptMigrator.Tests  -c Release --no-build
dotnet test qa/JXReborn.WireParityProxy.Tests    -c Release --no-build
python qa/scripts/parity_ledger.py status
# Needs local artifacts (headless client, key table) or Docker — not for every session:
dotnet test qa/JXReborn.ClientDriver.Tests --filter "Category=Headless"
powershell -File qa/scripts/run-parity.ps1 -Mode Live|Record|Replay
```

The 4 gates that lock an item (`docs/parity-harness-workflows-plan.md` §3): static completeness
(`audit_map_scenario.py`, `audit_feature_parity.py`) → 18-Hz/bit determinism (L1/L2) → offline
`WireCaptures` replay (L3A+) → live `T=0` dual run (L3B). Only `parity_ledger.py verify-and-lock`
may set `zero_drift_locked`; never edit the ledger JSON by hand.

## Hard constraints

1. **Immutable judges**: never hand-edit `*.capture.json`, `*.oracle.json`, `WireParityProxy/Diffing/*`,
   map `*.scenario.json`, or `qa/scripts/audit_*.py` during a fix. Re-record via `run-parity.ps1 -Mode Record`.
2. **Clean-room boundary**: binary addresses and legacy file names stay in `legacy-*/discovery/` and here,
   never in `server/src/`.
3. **Double-blind**: RED = tests only (`jx-blind-qa`), GREEN = `src/`/`data/` only (`jx-blind-coder`);
   holdout tests live outside the repo during GREEN; failure feedback is redacted.
4. **Ground-truth tests** per `.agents/rules/ground-truth-testing.md`.
5. **Containers**: only `legacy-oracle-test` may be stopped/removed; Oracle ports `15622`/`16666` are a
   mutex — never run two live dual-runs at once.
6. **Compiler first** for repetitive Lua: extend `tools/JXReborn.ScriptMigrator`, do not hand-port
   hundreds of scripts; gate with `verify-equivalence --strict`.

## Routing table

| Need | Read |
| :--- | :--- |
| Overall harness design, gates, roadmap | `docs/parity-harness-workflows-plan.md` |
| Live / record / replay standard | `docs/differential-parity-standard.md` |
| Lua corpus migration (7,078 scripts) | `docs/lua-script-migration-master-plan.md` |
| Journeys J01–J28 | `docs/parity-journeys-backlog.md` |
| Wave survey & gap forecasts | `docs/surveys/` |
| GM test token | `docs/testing-gm-token-guide.md` |
| Proxy usage & MCP tools | `qa/JXReborn.WireParityProxy/GUIDE.md` |
| QA harness, env vars `LEGACY_*` | `qa/README.md` |
| Workflows (map, mechanic, journey, campaign, Lua wave) | `.agents/workflows/README.md` |
| Specialist subagents | `.agents/plugins/jx-parity-army/agents/` |
| Domain skills | `.agents/skills/*/SKILL.md` |

## Clock-out

- [ ] Builds and offline tests green in every repo you touched (`server` architecture gate included).
- [ ] Ledger advanced only through `parity_ledger.py`; no stale `active_phase.json` left in `artifacts/tdd-locks/`.
- [ ] No orphan holdout vaults, scratch files, or running proxies you started.
- [ ] Atomic Conventional Commits in each touched repo; no push unless asked.
