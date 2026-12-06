# Bytefray 6.0.0-alpha.5 Compatibility Record

Generated from [BYTEFRAY_6_0_0_ALPHA_5_COMPATIBILITY.json](BYTEFRAY_6_0_0_ALPHA_5_COMPATIBILITY.json) by `tools/release_compatibility.py`.

<!-- BEGIN GENERATED: tools/release_compatibility.py -->
| Component | Declaration |
| --- | --- |
| Status | **released** — Experimental GitHub prerelease (Windows build 6.0.0.1050) — maintenance and reliability release with published Bytefray Spectator 0.1.0-alpha.3 bundled. Active Sensing and Agent API v2 retain their existing identities. Automated Windows, WSL2 and hosted CI qualification passed, and the owner accepted all 13 Windows lifecycle and hands-on criteria. Native Ubuntu desktop/GPU/audio/timing qualification remains deferred. Alpha 4 provides rollback. |
| Application | Bytefray 6.0.0-alpha.5 (Python package `6.0.0a5`, tag `v6.0.0-alpha.5`); previous release 6.0.0-alpha.4; Python 3.11, 3.12, 3.13, 3.14 |
| Default Ruleset | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) |
| Offered Rulesets | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) — experimental, the only Ruleset; used when no Ruleset is chosen |
| Research Rulesets | 14, selectable only by `bytefray agents evaluate --ruleset <exact id>` or the Python API. Research reproduction only. Not a product feature; no stability or compatibility promise. |
| Historical Rulesets (readable, not executable) | `bytefray-rules-1`, `bytefray-rules-2`, `bytefray-rules-2-alpha1`, `bytefray-rules-2-alpha11`, `bytefray-rules-3-alpha1`, `bytefray-rules-4`, `bytefray-rules-4-alpha1`, `bytefray-rules-4-alpha2` |
| Agent API | v2 executable; v1 retired from execution; manifest capabilities v1 (`sense`) |
| Replay format | `battle2.replay` writes 4; reads 2, 3, 4 |
| Result format | `battle2.result` writes 2; reads 1, 2 |
| Trace format | `bytefray.agent_trace` writes 2; reads 1, 2 |
| Other persisted formats | `bytefray.evaluation` writes 7 (identity 7); `battle2.tournament` writes 1; `bytefray.agent_package` writes 1 |
| Spectator application | Bytefray Spectator 0.1.0-alpha.3: Published standalone companion (v0.1.0-alpha.3) adding the adaptive Broadcast Squad Roster (all processes shown at full row size for squads up to 7, compact rows up to 12, +N MORE beyond 12), tactical action verbs, three-tick activity trails, and hover/pin arena highlighting.. Source `libertaine/Bytefray-Spectator` `release/0.1.0-alpha.3` `90592c0`; Windows build `bytefray-spectator.exe` SHA-256 `73e06bd667dd9999bbe51e4f0339edde50f636c895762d875fc0b4b2ba737911` (Godot 4.7.2.stable). Pinned by `tools/spectator_companion.json` and bundled in `<install>\bin\bytefray-spectator\` by the Windows installer. `BYTEFRAY_SPECTATOR` overrides it or turns Spectator off. Source and wheel installs on Windows or Linux can download the standalone Spectator 0.1.0-alpha.3 executable and place it in `<data root>/spectator/`, set `BYTEFRAY_SPECTATOR`, or put `bytefray-spectator` on `PATH` |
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
| Windows 11 AMD64 | Primary Windows 11 AMD64 target. Windows build 6.0.0.1050 uses the same AppId and data folder for in-place upgrades from Alpha 1–4. Classic 5.0.0 has a separate installation and data root. Owner-confirmed Windows acceptance passed for clean install, Alpha 4 upgrade and data preservation, Classic side-by-side, repair, uninstall, CLI/Designer workflows and bundled Spectator launch. Use the session-local PATH line or the full executable path (INSTALL.md). | Published Spectator 0.1.0-alpha.3 (90592c0, tag v0.1.0-alpha.3) bundled unchanged from Alpha 4. Owner-confirmed Alpha 5 acceptance passed for bundled Spectator launch into Arena Broadcast; automated Windows and WSL2 checks verified exported presentation playback and the cue bank. Earlier Alpha 4 hands-on acceptance covered the unchanged binary's adaptive Squad Roster, hover and pinned highlighting, perspective switching and File > Open. |
| Linux x86_64 | Headless-first wheel. Wheel, CLI, and evaluation contracts verified on hosted Linux CI and clean wheel installs. | Published Linux x86_64 evaluation companion (0.1.0-alpha.3, d929f99). Native Ubuntu desktop, GPU, audio and timing qualification remains deferred. |
| macOS | Not qualified. | Not built or qualified. |
| Windows ARM64 | Not supported (AMD64 packaging only). | Not built. |

**Known limitations**

- Bytefray bundles ten official Active Sensing sample agents: the teaching starters Window Scout, Watchful Keeper and Roaming Reacquirer; the practice opponent Practice Hunter; and the competitive samples Mirage Weaver, Pyre Berserker, Lattice Architect, Kudzu, Mirage and Riposte. Window Scout's untouched Alpha 1–3 copies automatically refresh to the fixed fallback implementation on first run; edited copies are preserved.
- Exact recorded reproduction requires both archived agent revisions and matching identity evidence, parameters and result. Historical replays remain viewable when available. Python agent execution is not sandboxed.
- `bytefray agents evaluate` under Active Sensing supports the three standard tournament arena sizes (256, 512 default, and 1024 cells) and rejects unsupported sizes fail-closed. `bytefray run`, `bytefray agents test`, and `bytefray tournament` accept any Active Sensing arena larger than 64 cells.
- Result files (`result.json`) identify entrants by physical slot IDs (`"A"`, `"B"`) in `bytefray run` and `bytefray agents test`, and by agent discovery IDs (such as `"v6_practice_hunter"`) in `bytefray tournament`. Both map cleanly through the `entrants` array; normalizing this identifier convention across commands is deferred to a future schema revision to preserve compatibility.
- Headless replay (`bytefray replay --renderer headless`) renders recorded `replay.jsonl` state (arena header, per-tick scores, write counts, process state, kills, forfeits, and termination reason). Its core health and `CORE_BREACH`/`CORE_RECOVER` lines are derived from each entrant's recorded tick-0 core seeding and the recorded ownership changes, including cores that wrap past the end of the arena. `SENSE` queries and delayed receipts are recorded only in `trace.jsonl` (`bytefray agents inspect`), not in `replay.jsonl`.
- A MOVE's trace record and its Broadcast frame keep the requested operand; the engine moves by the effective displacement (clamped to ±64 cells under Active Sensing, then wrapped). Spectator export verifies the resulting position, so for a request beyond ±64 it confirms only the direction.
- Five Spectator export status codes (source_unavailable, unsupported_ruleset, unsupported_roster, output_unsafe and presentation_invalid) still show Designer's generic Spectator Unavailable message.
- MAINT-X3 (reported Practice Hunter `hunter` and `keeper` process labels persisting on other matches' playfields) remains open as non-reproduced.
- Spectator 0.1.0-alpha.3's Broadcast arena process highlighting is mouse-driven (hover to highlight, click to pin); keyboard navigation and squads larger than 7 processes (checked synthetically) carry the limitations recorded in Spectator 0.1.0-alpha.3's release notes.
- A historical Windows Qt COM diagnostic (0x8001010d) remains a known nonblocking platform observation with an unresolved cause.
- Active Sensing (Alpha) is the only executable product Ruleset. Classic (`bytefray-rules-4`) is retired: a request for it is rejected as retired, never remapped. Bytefray 5.0.0 remains the historical stable release and 5.1.0-alpha.1 is the last alpha that executed Classic.
- Active Sensing requires an arena larger than 64 cells.
- Bytefray Spectator presents only completed two-entrant (A, B) matches; every other match opens in the Pygame viewer.
- The Microsoft Visual C++ runtime redistribution grant under Visual Studio Community 2026 18.11.1 expires on January 13, 2027 at 17:00 UTC. Renewal remains unverified.

**Unsupported**

- New Classic (`bytefray-rules-4`) matches, development tests, evaluations or tournaments.
- Executing Agent API v1 agents, VM/blob agents or Redcode/pMARS warriors; their recorded artifacts stay readable.
- New matches under the historical Rulesets listed as readable but not executable. The 14 research Rulesets remain executable via `bytefray agents evaluate --ruleset` for archival research reproduction only.
- Spectator for three-entrant matches, tournaments or Replay History launches.
<!-- END GENERATED -->
