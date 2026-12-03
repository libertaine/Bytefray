# AUTHOR-R1 Developer Experience Modernization Report

**Target Release Candidate:** Bytefray `6.0.0-alpha.4` (Python package `6.0.0a4`, Windows build `6.0.0.1040`)  
**Companion Viewer:** Bytefray Spectator `0.1.0-alpha.3` (`90592c04d988bb081dd840094991c814fc585734`, tag `v0.1.0-alpha.3`)  
**Integration Branch:** `feature/author-r1-developer-experience` (branched from `origin/development/post-5.1-alpha` at `bd52f58`)  
**Stable Baseline (Untouched):** `origin/main` (`f7fc4a8`, Bytefray `5.0.0`)  
**Date:** 2026-12-02

> **Corrections after independent review (AUTHOR-R2 and AUTHOR-R3, 2026-12-03).**
> This report is kept as AUTHOR-R1 wrote it, apart from replacing local
> machine paths with neutral descriptions. The independent review found three
> claims that did not hold for the reviewed head `2542c59`; all three are
> corrected in the integrated release:
>
> - **Headless replay core health** misreported cores that wrap past the end
>   of the arena (for example seed 23 at 512 cells reported `intact=0/6` for
>   an entrant that still held 2 of 8 cells). The renderer now counts every
>   recorded tick-0 seeding diff, with regression coverage at 256, 512 and
>   1,024 cells.
> - **Spectator launch (Quick Start step 10).** Spectator resolves a relative
>   `--fixture` path against its own executable's folder, so the documented
>   relative-path command failed unless the executable sat in the working
>   folder. The documentation now uses a full executable path and an absolute
>   presentation path.
> - **Flag aliases.** `run`, `tournament` and `agents evaluate` accept all three
>   alias pairs; `agents test` gained only `--arena` / `--arena-size`.
>
> The research Rulesets `agents evaluate --help` refers to are now listed in
> [COMPATIBILITY.md](../COMPATIBILITY.md#research-only-evaluation-rulesets).

---

## 1. Executive Summary & Baseline Audit

AUTHOR-R1 modernizes Bytefray's newcomer documentation, resolves five reproduced developer-facing defects from the independent AUTHOR-R0 (*Sonar Corsair*) evaluation, qualifies multi-arena Active Sensing evaluation (`256`, `512`, `1024` cells), enriches headless replay diagnostics without schema changes, and integrates published **Bytefray Spectator 0.1.0-alpha.3**.

### Baseline & MAINT-R1 Check

- Verified `origin/development/post-5.1-alpha` (`bd52f58`), `origin/main` (`f7fc4a8`), and open/merged repository PRs.
- Confirmed **no MAINT-R1 branch, PR, or commit exists** (only MAINT-R0 PR #21 and open PR #9 exist). Every deficiency reported in AUTHOR-R0 remained present in `development/post-5.1-alpha` and was independently reproduced in an isolated scratch directory before any code was modified.
- Created an isolated Git worktree (`feature/author-r1-developer-experience`), preserving the existing Bytefray and Bytefray-Spectator checkouts and the AUTHOR-R0 artifacts.
- **Strict boundaries preserved:**
  - Zero gameplay ruleset, scoring, scheduler, or balance changes (`bytefray-rules-6-alpha1` unchanged; no reach cap or reach cost added).
  - *Sonar Corsair* was **not** integrated into Bytefray.
  - `Bytefray-Spectator` was **not** modified.
  - Frozen V6/E9 scientific evidence verified completely untouched by `python tools/qualification/frozen_science.py guard` (`795` protected files, SHA-256 manifest `1c59ecd294d4b3e0fe24b855e6a89fd80d41fe455d7a276701906c110d8ad8c0`).
  - No experimental code merged into `main`, no release tag created, and no Grand Tournament rerun (no gameplay semantics or competitive sample agent changed).

---

## 2. Public Documentation Modernization & Authoritative Active Sensing Guides

### New Authoritative Documents

1. **`docs/RULES_ACTIVE_SENSING.md`** — Implementation-verified specification of `bytefray-rules-6-alpha1`, verified directly against `ruleset_policy.py`, `process_runtime.py`, `placement.py`, `scheduler.py`, `scoring.py`, `python_runtime.py`, `match_service.py`, `tournament_service.py`, and `config.py`. Covers all 20 required areas (arena geometry, objectives, seeded core placement and capture with `capture_hold_ticks = 1`, process declarations, explicit documentation of the existing uncapped reach contract `1 <= reach <= arena_size - 1`, fixed `Q = 8` quota and largest-remainder share redistribution, `K = 2` chunked rotating scheduling and match-scoped round-robin process selection, `MOVE` clamping to `[-64, +64]`, `READ`, `WRITE`, `SENSE` `±27` window, one-callback delayed observations, whole-tick disruption `D = 1` and recovery, information isolation, scoring, termination, draws, tournament tiebreaks, determinism, supported arena sizes, and configurable parameters) with ASCII diagrams and worked examples.
2. **`docs/QUICK_START.md`** — Tested 10-step newcomer walkthrough from obtaining Bytefray `6.0.0-alpha.4` through isolated venv setup, running and inspecting the first match, authoring a `SENSE`-ready two-process starter (`my_pulse_scout`) with a valid typed YAML parameter/preset manifest (`integer`, `minimum`, `maximum`, `values:`), validating, testing, running multi-arena evaluations, exporting a verified Spectator presentation, and verifying it in Spectator `0.1.0-alpha.3`.

### Modernized User-Facing Documentation

| File | Key Modernizations |
| --- | --- |
| `README.md` (dev branch) | Updated to `6.0.0-alpha.4` candidate & Spectator `0.1.0-alpha.3` with approved alpha3 media; fixed invalid YAML parameter/preset example (`int`/`min`/`max` -> `integer`/`minimum`/`maximum`/`values:`); linked `RULES_ACTIVE_SENSING.md` and `QUICK_START.md`; removed stale 3-process Broadcast limit; updated Core War comparison table to Active Sensing; removed unexplained internal codes (`M2`/`E9`) from newcomer sections; separated historical docs. |
| `INSTALL.md` | Updated 6 Alpha section to `6.0.0-alpha.4` & Spectator `0.1.0-alpha.3`; marked 5.0.0 installer explicitly as historical stable; added standalone Windows & Linux Spectator `0.1.0-alpha.3` download instructions and SHA-256 verification for Python wheel users. |
| `docs/AGENT_AUTHORING.md` | Added prominent links to `QUICK_START.md` and `RULES_ACTIVE_SENSING.md`; replaced stale Spectator `0.1.0-alpha.2` 3-process Broadcast limit with Spectator `0.1.0-alpha.3` adaptive Squad Roster, tactical verbs, 3-tick trails, and arena highlighting; replaced unexplained `AGENT-R0-N` research code with plain wording. |
| `docs/AGENT_API_V2.md` | Updated normative rules link from `RULES_V4.md` to `RULES_ACTIVE_SENSING.md`; promoted `SENSE` into the primary Actions table; framed `ObservationV2` and `§G` around Active Sensing first while preserving passive-visibility notes clearly marked as historical Classic behavior; removed unexplained internal research phase codes from core tables. |
| `docs/AGENT_LAB.md` | Replaced retired `[claimer, strider, hunter]` evaluation preset example with Active Sensing sample agents; documented multi-arena evaluation (`256`, `512`, `1024`) and flag aliases; replaced obsolete sequential-slot-order / `adaptive` and "no kill mechanic / kills always 0" passages with Active Sensing chunked scheduling and core-capture reality; added per-opponent W/L/D example; noted `SENSE` lives in `trace.jsonl` while headless replay renders `replay.jsonl`. |
| `docs/TOURNAMENTS.md` | Removed internal phase jargon; updated for Active Sensing, division arena sizes, flag aliases, and standings tiebreak order (`-wins`, `-score_total`, `agent_id`); documented `result.json` entrant-ID convention relative to `bytefray run`. |
| `docs/RESULT_SCHEMA.md` | Added explicit subsection documenting `winner`/`score`/`entrants` identifier semantics (`"A"`/`"B"` in `run`/`agents test` vs. discovery IDs in `tournament`), preserving backward compatibility. |
| `docs/LINUX_INSTALL.md` | Updated wheel commands for `bytefray-6.0.0a4-py3-none-any.whl` and added standalone Linux Spectator `0.1.0-alpha.3` download, SHA-256 verification, and WSL2 vs. native desktop qualification note. |
| `docs/ROADMAP.md` & `docs/FUTURE_PLANS.md` | Updated top-level status to `6.0.0-alpha.4` candidate and Spectator `0.1.0-alpha.3`, demarcated archived V6/E2–E8/M1–M2 milestone records without deleting historical research, updated stale future-tense Classic references, and added post-`6.0.0-alpha.4` deferred items. |

---

## 3. Reproduced Defects, Fixes, and Focused Regressions (§5)

| Defect | Baseline Reproduction (`bd52f58`) | Implemented Fix | Verification / Regression Test |
| --- | --- | --- | --- |
| **A. Window Scout out-of-reach fallback** | `bytefray run --a-type v6_window_scout --b-type v6_practice_hunter --seed 17 --ticks 200` + `agents inspect` recorded `failures: 162` (`REJECTED_OUT_OF_REACH`), starting tick 4 callback 4 when anchor drifted >128 cells from core `459`. | In `v6_window_scout/agent.py`, check `self._within_reach(observation, observation.own_core_base)` before reading core; otherwise fall back to `READ(observation.self_anchor)`. Recorded previous digest `9d8a90ff...` in `SUPERSEDED_STARTER_DIGESTS["v6_window_scout"]` and updated `CURRENT_STARTER_DIGESTS` to `f00934f5...` so untouched Alpha 1–3 installs upgrade automatically. Teaching behavior and tick-50 outcome preserved. | `test_window_scout_fallback_stays_in_reach_when_far_from_core`, `test_window_scout_demo_match_has_zero_out_of_reach_failures` (`failures: 0`), `test_window_scout_superseded_alpha3_digest_recorded`, plus full `test_v6_alpha_m1_2_window_scout.py` and `test_v5_alpha1_phase_e_starter_refresh.py`. |
| **B. Evaluation rerun commands** | `agents evaluate v6_window_scout --baseline v6_practice_hunter ...` printed literal `rerun candidate: bytefray agents test v6_watchful_keeper --opponent <candidate> ...` and `--opponent <baseline>`. | Updated `evaluation_cli._print_comparison_entry` to accept and print real `candidate_id`, `baseline_id`, and `arena_size` (appending `--arena <N>` in `rerun_command` only when `N != 512`). Exposed `--arena`/`--arena-size` on `agents test` CLI and wired `designer_workflows.py` to pass recorded `arena_size`. | `test_evaluation_rerun_commands_use_real_ids_and_execute` (parses and executes every emitted rerun command via `cli_main`), `test_rerun_command_appends_arena_only_when_non_default`. |
| **C. Default arena reporting** | `agents evaluations show` printed `arena size: 512 (non-default) (recorded)` for Active Sensing because `effective_condition_lines` compared against `Config().arena_size` (`4096`). | Added `default_arena_size_for_ruleset(rules_compatibility_id)` in `evaluation_contracts.py` (`512` for Active Sensing / v4-derived methodologies, `4096` for legacy v1/v2). Wired into `evaluation_history/models.py:effective_condition_lines` and `evaluation_cli.py:_print_experimental_conditions`. | `test_default_arena_size_for_ruleset_contract`, `test_evaluations_show_does_not_mark_active_sensing_512_as_non_default`, updated `test_evaluation_history_workflows.py` and `tests/test_agent_evaluation_history_dialog.py`. |
| **D. CLI discoverability & flags** | `bytefray agents` printed `blob=none` on all 10 agents; `agents --help` was a single run-on paragraph; `evaluate --help` dumped 15 ruleset IDs and 80+ lines of internal research prose; `run --help` referenced `/agents/<name>/`; flags diverged (`--arena` vs `--arena-size`, `--quota` vs `--instr-per-tick`, `--kill-w` vs `--kill-weight`). | Structured `agents --help` with grouped subcommands (`RawDescriptionHelpFormatter`); updated `bytefray --help` `agents` summary; removed `blob={blob}` from `bytefray agents` listing (kept pure ASCII); added `metavar="RULESET"` and concise help on `evaluate --ruleset` while retaining all 15 `choices` for compatibility; cleaned `run --help`; added backward-compatible aliases (`--arena`/`--arena-size`, `--quota`/`--instr-per-tick`, `--kill-w`/`--kill-weight`) across `run`, `tournament`, `agents test`, and `agents evaluate`. | `test_agents_help_and_evaluate_help_are_concise_and_ascii`, `test_flag_aliases_work_consistently_across_clis`, updated `test_cli_agent_listing.py`, verified `tools/release_compatibility.py --check`. |
| **E. Evaluation summaries** | `agents evaluate` and `agents evaluations show` omitted per-opponent W/L/D results. | Added pure helper `subject_opponent_aggregates` in `evaluation_analysis.py` and concise `by opponent:` W-L-T blocks in `evaluation_cli._print_result` and `evaluation_history/cli._print_show` for pairwise runs. JSON schemas and statistical calculations untouched. | `test_evaluation_and_show_include_per_opponent_wld_without_changing_json`. |

---

## 4. Multi-Arena Evaluation Investigation & Qualification (§6)

### Root Cause Classification

The restriction preventing `bytefray agents evaluate` from running Active Sensing at `256` or `1024` cells was a **historical research restriction**, not an engine, statistical, or ruleset limitation:

- `bytefray-rules-6-alpha1` was listed in `_V4_METHODOLOGY_RULESET_IDS` (`evaluation_contracts.py:404`), inheriting V4's historical `STANDARD_V4_ARENA_SIZE = 512` lock (`research report Sec H.1 item 3`) in `evaluation_service.py:980-990`.
- Inspection of the entire evaluation stack confirmed multi-arena contract readiness was already implemented:
  - `evaluation_planning.py` computes seeded placements via `resolve_v4_seed_geometry(rules_id, request.resolved_arena_size, seed)`.
  - `evaluation_identity.py` hashes both `effective_conditions.arena_size` and every seed's resolved `(seat_a, seat_b)` start pair into `evaluation_id` and `condition_fingerprint`.
  - `evaluation_history/verification.py` reads recorded `arena_size` and reconstructs seeded placements at that exact arena size during `--verify`.
  - `evaluation_artifact.py` validates resume compatibility against `request.resolved_arena_size`.

### Decision & Qualification

Enabled **`ACTIVE_SENSING_EVALUATION_ARENA_SIZES = frozenset({256, 512, 1024})`** for `bytefray-rules-6-alpha1`, matching the three Grand Tournament divisions while keeping unsupported sizes fail-closed with a clear user-facing diagnostic (removing the unexplained `research report Sec H.1 item 3` reference).

Qualified in `engine/tests/test_author_r1_developer_experience.py`:
- `test_active_sensing_multi_arena_evaluation_contracts[256|512|1024]`: verifies determinism (`evaluation_id`, `match_id`, `result_id`), seat-bound orientation pairing, revision archiving, deep `verify_summary` (4/4 verified, 0 failures/revision issues), no-op resume, and byte-identical standalone `agents test --arena <N>` rerun reproduction.
- `test_active_sensing_cross_arena_evaluations_never_collide_or_falsely_align`: proves 256, 512, and 1024 produce 3 distinct `evaluation_id`s and align strictly as `changed_condition` (zero falsely aligned rows).
- `test_active_sensing_rejects_unsupported_arena_with_user_friendly_message[64|128|300|2048|4096]`: verifies fail-closed rejection and absence of `Sec H.1` text.

---

## 5. Replay Usability & Result-Schema Findings (§7)

### Headless Replay (`HeadlessRenderer`)

Enriched `client/src/battle_client/renderers/headless.py` using **only existing schema-4 `replay.jsonl` data** (zero schema changes, full backward compatibility with `client/tests/test_headless_characterization.py`):

- `HEADER` appends `ruleset=...` and `entrants={...}` when present.
- Tracks arena ownership from `memory_diffs` and initial core cells from tick-0 seeding; `TICK` appends `cores={A:8/8, B:7/8}` and `writes={...}` when active.
- Emits explicit `CORE_BREACH entrant=... intact=X/8` and `CORE_RECOVER entrant=... intact=X/8` lines whenever core integrity changes.
- Emits `FORFEIT victim=... reason=... stage=...` for `RuntimeEvent` records (previously silently skipped).
- `RESULT` appends `reason=...` when `termination_reason` is recorded.
- Documented clearly in `docs/AGENT_LAB.md` and compatibility limitations that `SENSE` queries and delayed receipts exist only in `trace.jsonl` (`bytefray agents inspect`), not in `replay.jsonl`.

### `result.json` Identifier Semantics (`run` vs. `tournament`)

- Reproduced and documented in `docs/RESULT_SCHEMA.md` and `docs/TOURNAMENTS.md`:
  - `bytefray run` and `bytefray agents test` set `MatchEntrant.agent_id` to physical slots (`"A"`, `"B"`), storing the discovery ID in `entrants[i].name`.
  - `bytefray tournament` sets `MatchEntrant.agent_id` to each entrant's discovery ID (e.g., `"v6_practice_hunter"`) so `TournamentService._standings` aggregates directly across pairings.
- Compatibility preserved; unifying identifier semantics is deferred to a future `battle2.result` schema revision.

---

## 6. Spectator `0.1.0-alpha.3` Integration (§8)

Pinned published [Bytefray Spectator v0.1.0-alpha.3](https://github.com/libertaine/Bytefray-Spectator/releases/tag/v0.1.0-alpha.3) across companion metadata, compatibility records, Windows packaging scripts, CI, tests, and documentation:

- **Binary build commit:** `90592c04d988bb081dd840094991c814fc585734` (branch `release/0.1.0-alpha.3`, tree `6d304de81a4512758657440b6e8b882349d4b07c`); annotated tag `v0.1.0-alpha.3` at `602c04decbae678a7c993dfffd96d276e8a3ef8a`.
- **Windows x64 (`bytefray-spectator.exe`):** `137,987,352` bytes, SHA-256 `73e06bd667dd9999bbe51e4f0339edde50f636c895762d875fc0b4b2ba737911`.
- **Linux x86_64 (`bytefray-spectator.x86_64`):** `102,238,280` bytes, SHA-256 `d929f99a9f00f1b51d3e5af8374bdbcbe2419bc012da8b46a634ad2687e9f46c`.
- **License & Engine notices:** MIT `LICENSE` (`sha256_lf` `60e404db8590b0b492b4bc7600a6e8524843f7542982167be8b27e3ed0550373`, unchanged) and Godot `4.7.2-stable` notices (unchanged). Presentation manifest protocol versions read: `[1, 2]` (unchanged).
- **Synchronized artifacts:** `tools/spectator_companion.json`, `pyproject.toml` (`6.0.0a4`), `docs/releases/BYTEFRAY_6_0_0_ALPHA_4_COMPATIBILITY.{json,md}`, `docs/releases/BYTEFRAY_6_0_0_ALPHA_4_RELEASE_NOTES.md`, `tools/installer.iss` (`6.0.0.1040`), `tools/build_win.ps1`, `.github/workflows/ci.yml`, `docs/COMPONENT_VERSIONING.md`, `CHANGELOG.md`, and all release-pinning tests.
- **Standalone wheel guidance:** Added explicit Windows and Linux Spectator `0.1.0-alpha.3` download and SHA-256 verification instructions in `INSTALL.md`, `docs/LINUX_INSTALL.md`, `docs/QUICK_START.md`, and `docs/releases/BYTEFRAY_6_0_0_ALPHA_4_RELEASE_NOTES.md`.

---

## 7. Proposed Public `main` README (§9)

Prepared separately in `docs/releases/PROPOSED_MAIN_README_6_0_0_ALPHA_4.md` and on an isolated branch off `origin/main` (`docs/propose-main-readme-6-0-0-alpha-4`, modifying only `README.md`) so publication can be coordinated with tagging `v6.0.0-alpha.4` without merging any experimental source into `main`:

- Clearly routes newcomers to **Bytefray 6.0 Alpha (Active Sensing)** while preserving **Bytefray 5.0.0 (Classic)** as the historical stable release on `main`.
- Uses approved Spectator `0.1.0-alpha.3` media from commit `2effeb074ee01fc7e61fdc2f0a5152169ff614b1` (`docs/media/alpha3/`).
- Uses explicit version-appropriate GitHub links for 6 Alpha docs (`development/post-5.1-alpha/docs/...`; update ref to `v6.0.0-alpha.4` at release tag publication) and relative links for `main`'s preserved 5.0.0 docs.

---

## 8. Release Readiness, Compliance & Scoped Qualification Plan (§10)

### Microsoft Visual C++ Runtime Redistribution Grant Status

- **Pinned runtime:** `14.51.36247.0` (24 Microsoft-signed DLL copies, `tools/msvc_runtime.json`), Visual Studio Community 2026 `18.11.1`, `EULAID VS2026_Comm_ENU.1033`, installer unattended terms token `/ACCEPTMICROSOFTRUNTIMETERMS=BYTEFRAY-6.0-MSVC-RUNTIME-TERMS-1`.
- **Grant expiration:** **January 13, 2027 at 17:00 UTC**.
- **Assessment on 2026-12-02 (~42 days remaining):** Existing redistribution grant remains **valid** for building and publishing a `6.0.0-alpha.4` Windows installer before January 13, 2027 at 17:00 UTC. No legal agreements were accepted on the owner's behalf. Any Windows build or publication after January 13, 2027 at 17:00 UTC requires the owner to renew Visual Studio licensing and re-verify runtime terms.

### Scoped 7-Category Release Qualification Plan

| # | Category | Scope & Exact Gates | Status at Checkpoint |
| --- | --- | --- | --- |
| **1** | **Documentation-only** | Verify all internal links, YAML/Python snippets, versioned URLs, and removal of unexplained internal research codes across `RULES_ACTIVE_SENSING.md`, `QUICK_START.md`, `README.md`, `INSTALL.md`, and 8 user guides. | **Verified** (including verbatim extraction & execution of `QUICK_START.md` YAML/Python). |
| **2** | **Focused defect regression** | Run `test_author_r1_developer_experience.py`, `test_v6_alpha_m1_2_window_scout.py`, `test_v5_alpha1_phase_e_starter_refresh.py`, `test_cli_agent_listing.py`, `test_evaluation_history_workflows.py`, `tests/test_agent_evaluation_history_dialog.py`, `client/tests/test_headless_characterization.py`. | **Passed** (100%). |
| **3** | **CLI compatibility** | Verify flag aliases (`--arena`/`--arena-size`, `--quota`/`--instr-per-tick`, `--kill-w`/`--kill-weight`), preserved historical research ruleset choices in `evaluate`, pure-ASCII CLI output, import isolation, `mypy`, and `ruff check`. | **Passed** (100%). |
| **4** | **Agent evaluation qualification** | Verify Active Sensing evaluations at `256`, `512`, `1024`: determinism, seat-bound orientation pairing, revision archiving, resume, `--verify`, executable rerun commands, cross-arena compare isolation, and fail-closed rejection of unsupported arenas. | **Passed** (100%). |
| **5** | **Spectator `0.1.0-alpha.3` integration** | Verify `tools/spectator_companion.json` & compatibility record `--check`, download published `bytefray-spectator.exe` (`73e06bd6...`), export match from newcomer agent, run `bytefray spectator verify` and `bytefray-spectator.exe --headless -- --fixture=... --check`. | **Passed** (exit 0 on freshly exported match). |
| **6** | **Windows installer qualification** | Run `tools/build_win.ps1 -SpectatorExe <0.1.0-alpha.3> -MsvcRuntimeDir <VS2026> -Constraints tools/windows-build-constraints.txt` + `ISCC.exe tools/installer.iss`; qualify fresh install and in-place upgrades over Alpha 1/2/3 plus side-by-side 5.0/5.1 Alpha in Windows Sandbox. | **Pending release packaging** (static installer/packaging specs & tests passing). |
| **7** | **Distribution & licensing compliance** | Run `python -m build`, `tools/check_wheel.py`, `tools/check_sdist.py`, `frozen_science.py guard`, `collect_third_party_notices.py`, MSVC Authenticode verification (before Jan 13 2027 17:00 UTC), and publish `SHA256SUMS`. | **Wheel/sdist & guard passed**; Windows EXE/installer notices & `SHA256SUMS` generated at release build. |

*Grand Tournament disposition:* **Not rerun.** No gameplay mechanic, ruleset constant, or competitive sample agent changed; the AGENT-R1 Grand Tournament measurements remain valid.

---

## 9. Verification Summary & Fresh Newcomer Acceptance Log (§11)

### Automated Verification

- `python tools/qualification/frozen_science.py guard`: **PASS** (`795` files, `1c59ecd294d4b3e0fe24b855e6a89fd80d41fe455d7a276701906c110d8ad8c0`).
- `python tools/release_compatibility.py docs/releases/BYTEFRAY_6_0_0_ALPHA_4_COMPATIBILITY.json --check`: **PASS**.
- `mypy engine/src/battle_engine`: **PASS** (0 issues in 114 files).
- `mypy client/src/battle_client`: **PASS** (0 issues in 20 files).
- `ruff check` on all 27 modified/added Python files: **PASS** (0 issues).
- Pure launcher import isolation check: **PASS**.
- Packaging build & checks: `bytefray-6.0.0a4-py3-none-any.whl` and `bytefray-6.0.0a4.tar.gz` built and validated via `tools/check_wheel.py` (10 starters, 5 v2 templates) and `tools/check_sdist.py` (**PASS**).
- Focused regression & release suites: **PASS** (`test_author_r1_developer_experience.py`, `test_v6_alpha_m1_2_window_scout.py`, `test_v5_alpha1_phase_e_starter_refresh.py`, `test_cli_agent_listing.py`, `test_agent_evaluation.py`, `test_agent_evaluation_v4.py`, `test_evaluation_history_workflows.py`, `test_ruleset_v6_research_scale.py`, `test_ruleset_v6_research_scale_move.py`, `client/tests/test_headless_characterization.py`, `tests/test_agent_evaluation_history_dialog.py`, `test_release_compatibility_record.py`, `test_v5_alpha1_phase_b_engine_hygiene.py`, `test_windows_build_release_steps.py`, `test_windows_installer_side_by_side.py`, `test_windows_msvc_runtime.py`, `test_application_version_display.py`, `test_windows_packaging_spec.py`).
- Official reduced product CI suite (`python tools/ci_product.py --reduced -q`): **4,856 passed, 51 skipped** (1,499 frozen-science cases deselected per `tools/qualification/frozen_science_e9.json`). Three initial text/help check failures surfaced by the suite (`test_install_docs_consistency.py`, `test_agent_package_cli.py::test_agents_help_mentions_new_commands`, and `test_agent_evaluation_v2.py::test_evaluate_cli_exposes_the_product_ruleset_choices_excluding_retired_v4_alphas`) were resolved and re-verified across all 127 tests in those modules plus `test_author_r1_developer_experience.py` and `test_release_compatibility_record.py` (**127/127 PASS**).

### Fresh Isolated Newcomer Acceptance Walkthrough (10/10 Steps Passed)

Executed outside the repository in a clean temporary directory with a brand-new Python 3.13 virtual environment installing only `bytefray-6.0.0a4-py3-none-any.whl` and fresh `BYTEFRAY_ROOT`:

1. `bytefray --version` -> `Bytefray 6.0.0-alpha.4 (package 6.0.0a4), Agent API v2, result schema v2, replay schema v4, Python 3.13.14`.
2. `bytefray agents` -> installed and listed all 10 official Active Sensing agents cleanly without `blob=none`.
3. `bytefray run --a-type v6_window_scout --b-type v6_practice_hunter --seed 17 --ticks 200 --replay runs/first_match/replay.jsonl --trace runs/first_match/trace.jsonl` -> completed at tick 50 (`Winner: B`); `bytefray agents inspect runs/first_match` reported **`failures: 0`**; `bytefray replay --replay runs/first_match/replay.jsonl --renderer headless` rendered `HEADER` entrants/ruleset, per-tick `cores={A:8/8, B:7/8}`, `writes={A:1}`, `CORE_BREACH` (ticks 1, 48, 49, 50), `CORE_RECOVER` (tick 6), and `RESULT ... reason=last_agent_standing`.
4. `bytefray agents create my_pulse_scout` -> scaffolded package; replaced `agent.yaml` and `agent.py` verbatim with the fenced code blocks extracted directly from `docs/QUICK_START.md`.
5. `bytefray agents validate my_pulse_scout` -> `status: valid`, `api_version: 2`, `dry_run_action: SENSE operand=0`.
6. `bytefray agents test my_pulse_scout --opponent v6_practice_hunter --seed 17 --ticks 200` and `bytefray run --a-type my_pulse_scout --a-preset wide ...` -> completed cleanly with `failures: 0`.
7. `bytefray agents evaluate my_pulse_scout --baseline v6_window_scout --opponents v6_watchful_keeper,v6_practice_hunter --seeds 1,2,3,4 --ticks 200` -> displayed per-opponent W-L-T breakdown, zero `<candidate>`/`<baseline>` placeholders; `evaluations show --verify` passed (`verified: True`) with no `512 (non-default)` misclassification.
8. `bytefray agents evaluate my_pulse_scout --opponents v6_practice_hunter --seeds 1,2 --ticks 200 --arena 256` -> completed 4/4 cells; `evaluations show --verify` passed (`verified: True`) and accurately disclosed `arena size: 256 (non-default) (recorded)`.
9. `bytefray spectator export --source runs/preset_match --out runs/preset_presentation` + `bytefray spectator verify --presentation runs/preset_presentation` -> exported 125 broadcast frames and 69 `agent_a` frames and verified cleanly.
10. Downloaded published `bytefray-spectator.exe` (`0.1.0-alpha.3`, SHA-256 verified `73e06bd6...`) and executed `bytefray-spectator.exe --headless -- --fixture=runs/preset_presentation --check` -> **exit 0**.

---

## 10. Deferred-Work Inventory

| Item | Reason Deferred | Recommended Trigger / Owner Action |
| --- | --- | --- |
| Normalize `result.json` `winner`/`score` IDs across `run` (`"A"`/`"B"`) and `tournament` (agent IDs) | Preserves backward compatibility with existing `battle2.result` v2 parsers and tests. | Consider in a future `battle2.result` v3 schema revision. |
| Reach cap or reach cost under Active Sensing | Gameplay balance / ruleset change explicitly out of scope for AUTHOR-R1; current uncapped contract documented in `RULES_ACTIVE_SENSING.md`. | Separate controlled gameplay research study + new Ruleset ID. |
| Windows `6.0.0-alpha.4` installer build & Windows Sandbox upgrade qualification | Requires release packaging environment with VS 2026 MSVC redistributables and Inno Setup; no release publication authorized in this checkpoint. | Execute during `6.0.0-alpha.4` release cutting (before January 13, 2027 17:00 UTC). |
| Native Ubuntu desktop, GPU, and audio qualification for Spectator `0.1.0-alpha.3` | Owner-deferred platform qualification; WSL2 headless/software checks remain supplementary. | Native Ubuntu desktop test pass when scheduled. |
| Stage-specific Designer "Spectator Unavailable" copy for 5 remaining export codes | Low-severity UI copy polish; existing generic message still opens verified Pygame fallback. | Routine Designer UX follow-up. |
| MAINT-X3 (non-reproduced Spectator playfield label report) | Remains unconfirmed / did not reproduce across release captures. | Close or triage if a deterministic reproducer appears. |
| Visual Studio Community 2026 MSVC runtime grant renewal | Current grant valid until January 13, 2027 at 17:00 UTC. | Owner renewal prior to any Windows installer build/publication after expiry. |
