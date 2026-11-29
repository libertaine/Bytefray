# Bytefray 6.0.0-alpha.2 — Component Compatibility

**Status: candidate.** This record describes the REL-R1 product integration
candidate for Bytefray `6.0.0-alpha.2` (Windows file version `6.0.0.1020`),
the successor to `6.0.0-alpha.1` on the 6 Alpha line. It upgrades the bundled
Bytefray Spectator companion to `0.1.0-alpha.2` built from the qualified public
merge [`9ac26a018b8a5a66087d58f139f4b54b7eb70678`](https://github.com/libertaine/Bytefray-Spectator/commit/9ac26a018b8a5a66087d58f139f4b54b7eb70678),
while preserving the Active Sensing (`bytefray-rules-6-alpha1`) Ruleset, engine
semantics, Agent API v2, persistence formats, Classic retirement, and
`6.0.0-alpha.1` as the published rollback baseline. REL-R2 technical and human
acceptance qualification (including actual packaged Windows/Ubuntu viewers and
native Ubuntu desktop/GPU execution) remains pending prior to publication.

The authoritative record is
[`BYTEFRAY_6_0_0_ALPHA_2_COMPATIBILITY.json`](BYTEFRAY_6_0_0_ALPHA_2_COMPATIBILITY.json).
`tools/release_compatibility.py` checks every claim in it the code can confirm
and generates the summary below;
`engine/tests/test_release_compatibility_record.py` runs that check. Edit the
JSON, then run:

```bash
python tools/release_compatibility.py docs/releases/BYTEFRAY_6_0_0_ALPHA_2_COMPATIBILITY.json --write
```

## Summary

<!-- BEGIN GENERATED: tools/release_compatibility.py -->
| Component | Declaration |
| --- | --- |
| Status | **candidate** — REL-R1 product integration candidate for Bytefray 6.0.0-alpha.2 (Windows build 6.0.0.1020), updating the bundled Bytefray Spectator companion to 0.1.0-alpha.2 built from qualified public merge 9ac26a018b8a5a66087d58f139f4b54b7eb70678 (R1-A Tactical Feedback, VIS-R2 Arena Broadcast, VIS-R1P performance optimizations, REL-R1-C playback-speed isolation, and REL-R1-C2 Agent A startup isolation). Active Sensing remains the sole product Ruleset; Classic remains retired; Alpha 1 (6.0.0-alpha.1) is preserved as the rollback baseline. REL-R2 technical and human acceptance qualification (including native Ubuntu desktop/GPU) remains pending before publication. |
| Application | Bytefray 6.0.0-alpha.2 (Python package `6.0.0a2`, tag `v6.0.0-alpha.2`); previous release 6.0.0-alpha.1; Python 3.11, 3.12, 3.13, 3.14 |
| Default Ruleset | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| Offered Rulesets | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) — experimental, the only Ruleset; used when no Ruleset is chosen |
| Research Rulesets | 14, selectable only by `bytefray agents evaluate --ruleset <exact id>` or the Python API. Research reproduction only. Not a product feature; no stability or compatibility promise. |
| Historical Rulesets (readable, not executable) | `bytefray-rules-1`, `bytefray-rules-2`, `bytefray-rules-2-alpha1`, `bytefray-rules-2-alpha11`, `bytefray-rules-3-alpha1`, `bytefray-rules-4`, `bytefray-rules-4-alpha1`, `bytefray-rules-4-alpha2` |
| Agent API | v2 executable; v1 retired from execution; manifest capabilities v1 (`sense`) |
| Replay format | `battle2.replay` writes 4; reads 2, 3, 4 |
| Result format | `battle2.result` writes 2; reads 1, 2 |
| Trace format | `bytefray.agent_trace` writes 2; reads 1, 2 |
| Other persisted formats | `bytefray.evaluation` writes 7 (identity 7); `battle2.tournament` writes 1; `bytefray.agent_package` writes 1 |
| Spectator application | Bytefray Spectator 0.1.0-alpha.2: REL-R1 candidate companion carrying R1-A Tactical Feedback, VIS-R2 Arena Broadcast, VIS-R1P performance optimizations, and REL-R1-C/C2 Agent A playback-speed and startup isolation. Source `libertaine/Bytefray-Spectator` `main` `9ac26a0`; Windows build `bytefray-spectator.exe` SHA-256 `943f8ed71e23623db92dcf43469751e05e6515796fd2a80daea603c69e1928d6` (Godot 4.7.2.stable). Pinned by `tools/spectator_companion.json` and bundled in `<install>\bin\bytefray-spectator\` by the Windows installer. `BYTEFRAY_SPECTATOR` overrides it or turns Spectator off. Source and wheel installs find Spectator through `BYTEFRAY_SPECTATOR`, `<data root>/spectator/` or `bytefray-spectator` on `PATH` |
| Spectator presentation protocol | `bytefray.spectator.manifest`: Bytefray writes 2, Spectator reads 1, 2; provenance `bytefray_match`; documents broadcast `bytefray.spectator.broadcast` v1, agent_a `bytefray.spectator.agent_view` v1 |
| Spectator match support | `bytefray-rules-6-alpha1` with entrants A, B; perspectives broadcast, agent_a |
| Designer viewer dispatch | Prefers Spectator: View Last Match, Development test replay, Evaluation replays. Always Pygame: Tournament results, Replay History, Advanced replay file browser |

| Surface | Rulesets offered for new matches |
| --- | --- |
| bytefray run | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| bytefray agents test | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| bytefray agents validate | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| bytefray agents evaluate | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| bytefray tournament | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| Designer Simple | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| Designer Advanced | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| Designer Development | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| Designer Evaluation | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |

| Platform | Bytefray | Spectator |
| --- | --- | --- |
| Windows 11 AMD64 | Primary target. REL-R1 integration candidate (Windows build 6.0.0.1020); full Windows Sandbox upgrade/install matrix and human acceptance are scheduled for REL-R2. | 0.1.0-alpha.2 (9ac26a0), bundled in Windows installer; packaged viewer qualification and human acceptance carry forward to REL-R2. |
| Linux x86_64 | Headless-first wheel. Ubuntu 24.04 wheel + companion integration exercised in REL-R1 (WSL2 checks are supplementary only); native Ubuntu desktop/GPU release qualification is scheduled for REL-R2. | 0.1.0-alpha.2 (9ac26a0) Linux x86_64 build exported and pinned for evaluation; native Ubuntu desktop/GPU qualification is required in REL-R2 before claiming native Linux GUI support. |
| macOS | Not qualified. | Not built or qualified. |
| Windows ARM64 | Not supported (AMD64 packaging only). | Not built. |

**Known limitations**

- Active Sensing (Alpha) is the only Ruleset. Classic (`bytefray-rules-4`) is retired: a request for it is rejected as retired, never remapped. Bytefray 5.1.0-alpha.1 still runs Classic.
- Active Sensing requires an arena larger than 64 cells.
- The bundled starter agents are the three Active Sensing starters (Window Scout, Watchful Keeper, Roaming Reacquirer). The V4 and V5 starters are no longer installed; copies already in a data folder are left alone and still run, but their passive contact finding never engages under Active Sensing.
- Bytefray Spectator presents only completed two-entrant (A, B) matches; every other match opens in the Pygame viewer.
- The Pygame viewer's passive Director, Fight Night and perspective modes apply only to historical and research replays; Active Sensing replays use the Agent A, Agent B and Omniscient views.

**Unsupported**

- New Classic (`bytefray-rules-4`) matches, development tests, evaluations or tournaments.
- Executing Agent API v1 agents, VM/blob agents or Redcode/pMARS warriors; their recorded artifacts stay readable.
- New matches under the historical Rulesets listed as readable but not executable. The two retired research Rulesets remain executable for research reproduction only.
- Spectator for three-entrant matches, tournaments or Replay History launches.
<!-- END GENERATED -->
