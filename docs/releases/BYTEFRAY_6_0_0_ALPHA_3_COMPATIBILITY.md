# Bytefray 6.0.0-alpha.3 — Component Compatibility

**Status: experimental prerelease.** Windows build 6.0.0.1030 bundles ten official
Active Sensing sample agents and the unchanged Spectator 0.1.0-alpha.2 from
public commit
[9ac26a0](https://github.com/libertaine/Bytefray-Spectator/commit/9ac26a018b8a5a66087d58f139f4b54b7eb70678).
The Ruleset, Agent API and file formats are unchanged from 6.0.0-alpha.2. The
release build provenance records the Windows Sandbox and Ubuntu 24.04 WSL2
results. The owner deferred native Ubuntu desktop, GPU, audio and timing qualification and
application-level human acceptance. Alpha 2 is the rollback release.

The authoritative record is
[`BYTEFRAY_6_0_0_ALPHA_3_COMPATIBILITY.json`](BYTEFRAY_6_0_0_ALPHA_3_COMPATIBILITY.json).
`tools/release_compatibility.py` checks every claim in it the code can confirm
and generates the summary below;
`engine/tests/test_release_compatibility_record.py` runs that check. Edit the
JSON, then run:

```bash
python tools/release_compatibility.py docs/releases/BYTEFRAY_6_0_0_ALPHA_3_COMPATIBILITY.json --write
```

## Summary

<!-- BEGIN GENERATED: tools/release_compatibility.py -->
| Component | Declaration |
| --- | --- |
| Status | **released** — Experimental GitHub prerelease with ten official Active Sensing sample agents and the unchanged Spectator 0.1.0-alpha.2. The release assets record Windows Sandbox and Ubuntu 24.04 WSL2 qualification. Native Ubuntu desktop/GPU/audio/timing and hands-on acceptance are owner-deferred. Active Sensing is the sole supported Ruleset; Alpha 2 provides rollback. |
| Application | Bytefray 6.0.0-alpha.3 (Python package `6.0.0a3`, tag `v6.0.0-alpha.3`); previous release 6.0.0-alpha.2; Python 3.11, 3.12, 3.13, 3.14 |
| Default Ruleset | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| Offered Rulesets | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) — experimental, the only Ruleset; used when no Ruleset is chosen |
| Research Rulesets | 14, selectable only by `bytefray agents evaluate --ruleset <exact id>` or the Python API. Research reproduction only. Not a product feature; no stability or compatibility promise. |
| Historical Rulesets (readable, not executable) | `bytefray-rules-1`, `bytefray-rules-2`, `bytefray-rules-2-alpha1`, `bytefray-rules-2-alpha11`, `bytefray-rules-3-alpha1`, `bytefray-rules-4`, `bytefray-rules-4-alpha1`, `bytefray-rules-4-alpha2` |
| Agent API | v2 executable; v1 retired from execution; manifest capabilities v1 (`sense`) |
| Replay format | `battle2.replay` writes 4; reads 2, 3, 4 |
| Result format | `battle2.result` writes 2; reads 1, 2 |
| Trace format | `bytefray.agent_trace` writes 2; reads 1, 2 |
| Other persisted formats | `bytefray.evaluation` writes 7 (identity 7); `battle2.tournament` writes 1; `bytefray.agent_package` writes 1 |
| Spectator application | Bytefray Spectator 0.1.0-alpha.2: Experimental companion with Arena Broadcast, Tactical Feedback and Agent A playback-speed and startup isolation corrections. Bundled unchanged from Bytefray 6.0.0-alpha.2. Source `libertaine/Bytefray-Spectator` `main` `9ac26a0`; Windows build `bytefray-spectator.exe` SHA-256 `943f8ed71e23623db92dcf43469751e05e6515796fd2a80daea603c69e1928d6` (Godot 4.7.2.stable). Pinned by `tools/spectator_companion.json` and bundled in `<install>\bin\bytefray-spectator\` by the Windows installer. `BYTEFRAY_SPECTATOR` overrides it or turns Spectator off. Source and wheel installs find Spectator through `BYTEFRAY_SPECTATOR`, `<data root>/spectator/` or `bytefray-spectator` on `PATH` |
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
| Windows 11 AMD64 | Primary Windows 11 AMD64 target. The original Windows build 6.0.0.1030 was used for installed Windows Sandbox qualification, including in-place upgrades from Alpha 1 and Alpha 2. | Spectator 0.1.0-alpha.2 (9ac26a0) bundled unchanged. Application-level human acceptance is deferred. |
| Linux x86_64 | Headless-first wheel. Wheel and companion integration exercised on Ubuntu 24.04 WSL2 and hosted Ubuntu CI. | Linux x86_64 evaluation companion, unchanged from Alpha 2. Native Ubuntu desktop, GPU, audio and timing qualification is deferred. |
| macOS | Not qualified. | Not built or qualified. |
| Windows ARM64 | Not supported (AMD64 packaging only). | Not built. |

**Known limitations**

- Bytefray bundles ten official Active Sensing sample agents: the teaching starters Window Scout, Watchful Keeper and Roaming Reacquirer; the practice opponent Practice Hunter; and the competitive samples Mirage Weaver, Pyre Berserker, Lattice Architect, Kudzu, Mirage and Riposte. A data folder that already has a folder with one of these IDs keeps it unless it is an untouched older bundled copy; the first run then lists it among "edited copies" even when the user created it. The V4 and V5 starters are not installed; copies already in a data folder are left alone.
- Spectator 0.1.0-alpha.2's Broadcast Squad Roster lists at most three processes per entrant, with no count of the rest: Mirage shows three of five and Kudzu three of seven. The other processes still appear on the arena ring and in the exported presentation, and the Agent A perspective lists every process of the entrant it follows. This is a display limit, not lost match data.
- A MOVE's trace record and its Broadcast frame keep the requested operand; the engine moves by the effective displacement (clamped to ±64 cells under Active Sensing, then wrapped). Spectator export verifies the resulting position, so for a request beyond ±64 it confirms only the direction.
- Five Spectator export status codes (source_unavailable, unsupported_ruleset, unsupported_roster, output_unsafe and presentation_invalid) still show Designer's generic Spectator Unavailable message.
- MAINT-X3 (reported Practice Hunter `hunter` and `keeper` process labels persisting on other matches' playfields) is open. It did not reproduce: the released viewer showed each loaded presentation's own labels in eleven captures.
- Agent A validates its complete record and the shared manifest. Warm reload timing may reflect teardown of the prior presentation, and first entry into Broadcast includes preparation. The accepted Alpha 2 timing limitations carry forward unchanged.
- A historical Windows Qt COM diagnostic (0x8001010d) remains a known nonblocking platform observation with an unresolved cause.
- Active Sensing (Alpha) is the only Ruleset. Classic (`bytefray-rules-4`) is retired: a request for it is rejected as retired, never remapped. Bytefray 5.1.0-alpha.1 still runs Classic.
- Active Sensing requires an arena larger than 64 cells.
- Bytefray Spectator presents only completed two-entrant (A, B) matches; every other match opens in the Pygame viewer.
- The Pygame viewer's passive Director, Fight Night and perspective modes apply only to historical and research replays; Active Sensing replays use the Agent A, Agent B and Omniscient views.

**Unsupported**

- New Classic (`bytefray-rules-4`) matches, development tests, evaluations or tournaments.
- Executing Agent API v1 agents, VM/blob agents or Redcode/pMARS warriors; their recorded artifacts stay readable.
- New matches under the historical Rulesets listed as readable but not executable. The two retired research Rulesets remain executable for research reproduction only.
- Spectator for three-entrant matches, tournaments or Replay History launches.
<!-- END GENERATED -->
