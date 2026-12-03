# Bytefray Roadmap

This document records Bytefray's execution sequence, active engineering focus,
and milestone status. It establishes what has already shipped, what is currently
under active development in the V6 program, what is immediately upcoming, and
what remains longer-term research.

See [README.md](../README.md) for the user-facing product overview,
[CHANGELOG.md](../CHANGELOG.md) for release-by-release change notes,
[ARCHITECTURE.md](../ARCHITECTURE.md) for the structural component map,
and [FUTURE_PLANS.md](FUTURE_PLANS.md) for catalogued future ideas and research questions.

## Execution Status Overview

| Boundary | Version / Identity | Status | Description |
|---|---|---|---|
| **Current Experimental Preview** | `6.0.0-alpha.4` (`6.0.0a4`) | **Published** (2026-12-03, tag `v6.0.0-alpha.4`; GitHub prerelease) | Developer experience modernization: authoritative [Active Sensing Rules](RULES_ACTIVE_SENSING.md), tested [Quick Start](QUICK_START.md), five developer-facing defect fixes, multi-arena Active Sensing evaluation (`256`/`512`/`1024`), enriched headless replay, modernized public documentation, and bundled **Bytefray Spectator `0.1.0-alpha.3`**. Upgrades Alpha 1–3 in place. |
| **Completed Cycle** | Developer-experience cycle AUTHOR-R0 – AUTHOR-R3 and the `6.0.0-alpha.4` release | **Complete** | Research and implementation (AUTHOR-R0/R1), independent review (AUTHOR-R2), remediation and release-candidate qualification (AUTHOR-R3), owner hands-on acceptance and publication with the Windows CLI `PATH` documentation correction. |
| **Maintenance Backlog** | Agent Designer **Test in Agent Lab** arena size | **Confirmed, open** | Test in Agent Lab reproduces a 256- or 1,024-cell evaluation case at 512 cells; the printed CLI rerun command keeps `--arena` and is the documented workaround ([6.0.0-alpha.4 release notes](releases/BYTEFRAY_6_0_0_ALPHA_4_RELEASE_NOTES.md#qualification-and-limitations)). MAINT-X3 (Spectator labels) remains open and unreproduced. |
| **Published 6 Alpha Previews** | `6.0.0-alpha.1` – `6.0.0-alpha.3` | **Published** (`v6.0.0-alpha.3` is the rollback release for Alpha 4) | Active Sensing preview series introducing ten official sample agents (`6.0.0-alpha.3`), Arena Broadcast & tactical feedback (`6.0.0-alpha.2`), and Active Sensing standalone debut (`6.0.0-alpha.1`). |
| **Companion Viewer** | Bytefray Spectator `0.1.0-alpha.3` | **Published** (`v0.1.0-alpha.3`, pinned for 6.0.0-alpha.4) | Standalone Godot viewer adding the adaptive Broadcast Squad Roster (full rows up to 7 processes, compact up to 12, `+N MORE` beyond), tactical action verbs, three-tick activity trails, and hover/pin arena process highlighting. |
| **Active Product Ruleset** | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) | **Only Executable Product Ruleset** | Partial-information spatial multi-process ruleset with paid `SENSE`, delayed anonymous observations, `Q=8`, `K=2` chunked rotating scheduling, and 8-cell core capture. See [RULES_ACTIVE_SENSING.md](RULES_ACTIVE_SENSING.md). |
| **Historical Classic Preview** | `5.1.0-alpha.1` (`5.1.0a1`) | **Published (Historical)** | Last release executing the retired Classic ruleset (`bytefray-rules-4`); installs side by side with 6 Alpha. |
| **Historical Stable Release** | `5.0.0` | **Published (Stable, Classic)** | Stable product release atop Classic (`bytefray-rules-4`) and Agent API v2 on the `main` branch. |

> **Historical Program Archive Below:** The sections below preserve the detailed engineering history of the V6 architecture modernization, repository diet, controlled gameplay studies (E2–E8), and M1/M2 milestones for provenance and auditability. For current user documentation, start with [README.md](../README.md), [QUICK_START.md](QUICK_START.md), and [RULES_ACTIVE_SENSING.md](RULES_ACTIVE_SENSING.md).

### Archived Detailed Research & Milestone Status (V6 / E2–E9 / M1–M2)

| Boundary | Version / Identity | Status | Description |
|---|---|---|---|
| **Current Stable Release** | `5.0.0` | **Released** (2026-09-15) | Shipped stable product line atop `bytefray-rules-4` and Agent API v2. |
| **Active Development Line** | V6 program (`v6-research` lineage) | **In Progress** | Alpha 1 product expansion after accepted M1; research and release authority remain separate. "V6" names the program and branch, not an application version ([component versioning policy](COMPONENT_VERSIONING.md)). |
| **Product Ruleset** | Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) | **Only supported Ruleset** | Classic (`bytefray-rules-4`) was retired from execution after 5.1.0-alpha.1 ([retirement record](releases/CLASSIC_RULESET_RETIREMENT.md)); omitted-ruleset requests now mean Active Sensing. The first release after this break needs a version designation from the project lead ([§4.1](COMPONENT_VERSIONING.md)). |
| **Current Development Milestone** | M2 — Alpha 1 Expansion | **In progress — M2-2 CLOSED; M2-3, M2-4 and M2-5 accepted; M2-6 deferred to 5.2** | Active by the [October 15 lead decision](v6/V6_PROJECT_DIRECTION_DECISION_20261015.md) under accepted [Scope Revision 03](v6/V6_ALPHA_M2_SCOPE_CONTRACT_03.md). [M2-2 Watchful Keeper](v6/V6_ALPHA_M2_2_CLOSURE_01.md), [M2-3 Roaming Reacquirer](v6/V6_ALPHA_M2_3_CLOSURE_01.md) and [M2-4 Replay and Usability](v6/V6_ALPHA_M2_4_CLOSURE_01.md) are technically accepted with conditions. [M2-5 technical and platform qualification](v6/V6_ALPHA_M2_5_CLOSURE_01.md) is accepted — PASS WITH CONDITIONS — on Windows, Linux WSL2/WSLg X11 and an Ubuntu Wayland session through XWayland; native Ubuntu on Xorg is not qualified. M2-6 human comprehension evaluation is deferred to Bytefray 5.2. Not a release authorization. |
| **Accepted Product Milestone** | M1 — Verified Sensing Exchange | **Technically accepted / CLOSED** | [Final acceptance](v6/V6_ALPHA_M1_FINAL_ACCEPTANCE_01.md) consolidates Windows AMD64 and Linux X11/Xvfb qualification. Broader Alpha 1 remains incomplete; Active Sensing (Alpha) (`bytefray-rules-6-alpha1`) remains experimental. |
| **Completed Research** | E8 — Explicit Active Sensing | **Completed** | Sealed [result](research/v6/V6_E8_RESULTS.md): YES / `R8-PRESERVES`; candidate for further design, promotion false. Primary H8-ADAPT NEITHER; Requirement C NOT ESTABLISHED. |
| **Deferred Research** | Original E9 and potential successor | **OPERATIONALLY BLOCKED / deferred** | Original scientific execution LOCKED; G consumed exactly once at T2; Requirement C NOT ESTABLISHED. Successor-feasibility recommendation accepted as CONDITIONAL DESIGN-ONLY GO; no further E9 successor design, implementation or study creation authorized. |
| **Published Preview** | Bytefray `5.1.0-alpha.1` (package `5.1.0a1`) | **Published (tag `v5.1.0-alpha.1`); last release with Classic; recovery baseline** | Separate from ruleset identity, M2 acceptance and the Bytefray-Spectator companion project. The lead accepted the component identity reset and its [versioning policy](COMPONENT_VERSIONING.md) on 2026-10-18 and authorized Windows installer creation and qualification on 2026-10-20. The application version is now `5.1.0a1`, and the [compatibility record](releases/BYTEFRAY_5_1_0_ALPHA_1_COMPATIBILITY.md) is a **candidate**. The installer bundles Bytefray Spectator `0.1.0-alpha.1` and installs per user, beside Bytefray 5.0 ([release notes](releases/BYTEFRAY_5_1_0_ALPHA_1_RELEASE_NOTES.md), [qualification report](releases/5_1_ALPHA1_WINDOWS_INSTALLER_QUALIFICATION.md)). The feature freeze continues; pushing, tagging and publishing each need separate approval. |
| **Completed Research** | E6 — Priced Sensing | **Completed** | The full frozen matrix (11,520 matches) ran and was analyzed under analysis freeze `v6-e6-freeze-v2-275057e27725` (structural matrix `v6-e6-matrix-v2-7de29a4a6954`, execution matrix `v6-e6-exec-v1-62b88ba3ddb4`). The frozen analysis ran with the seeds hidden; the seed list was then revealed, and every E6-D clause passed, D-6 included. Registered verdicts: E6-H1T supported (no fixed best response to every opponent under priced sensing, in 1000 of 1000 resamples); E6-H1C refuted (SPLIT is universal under the parent); E6-H2 supported (less information wins against at least one opponent); E6-H0 neither; E6-H3 refuted; PF-4 raised. **Registered interpretation: `R-CREATES`**, qualified by E6-H2: priced sensing creates an opponent-dependent choice of how to allocate actions, an information/action tradeoff rather than a discovery tax. **Registered disposition: REJECT as a gameplay candidate**, because KC-5 fires (a new seat artifact in the PACED–ADAPT pairing). The research lead reads E6 as strategically successful but product-unsuitable in its current form. The λ = 1 companion reproduces the strategic findings without the seat artifact. The sensing × disruption follow-up is **closed by post-hoc audit; no E7 experiment was run** ([audit](research/v6/V6_E6_POST_HOC_FACTORIAL_AUDIT.md)). Research-only. See [results](research/v6/V6_E6_PRICED_SENSING_RESULTS.md), [registration](research/v6/V6_E6_PRICED_SENSING_PREREGISTRATION.md) and [implementation plan](research/v6/V6_E6_PRICED_SENSING_IMPLEMENTATION_PLAN.md). |
| **Completed Research** | E2 — Multi-Tick Capture Hold | **Completed** | The full frozen matrix (15,360 matches) ran and was analyzed under analysis freeze `v6-e2-freeze-v2-db6458596d82`. Result: K = 2 breaks the canonical forced line but mainly converts it into one-tick delay, scheduler-phase-locked recovery stalemates, zero-core wins and one new mirror seat inversion; it does not by itself create sufficient strategic opponent-dependence. Disposition: useful but insufficient, research-only. See [results](research/v6/V6_E2_CAPTURE_HOLD_RESULTS.md). |
| **Completed Research** | E3 — Slot-Limited Disruption | **Completed** | The full frozen matrix (19,456 matches) ran and was analyzed under analysis freeze `v6-e3-freeze-v1-506811e78ad8`. Registered verdicts: D2, D3, D6 and D9 supported; D0, D4, D5 and D7 refuted; D1 and D8 neither (median two-sided parity dependence 0.714). **No pre-registered interpretation row applies.** Descriptively, slot-limited disruption removes whole-tick first-mover exclusivity and most seat determination but leaves a moderate, last-mover-leaning order dependence: a successful causal intervention, not a complete gameplay solution; research-only. See [results](research/v6/V6_E3_SLOT_LIMITED_DISRUPTION_RESULTS.md) and [experiment freeze](research/v6/V6_E3_EXPERIMENT_FREEZE.md). |
| **Completed Research** | E4 — Mirrored Pass Order | **Completed** | The full frozen matrix (15,232 matches) ran. It was measured under analysis freeze `v6-e4-freeze-v1-101a941f5e30` and interpreted under `v6-e4-freeze-v3-80f21d822542`, whose two interpretation-only amendments were registered blind, before any treatment data existed. Registered verdicts: H1, H3 and H4 supported; H0, H5, H6 and H8 refuted; H2 and H7 neither (2 of 18 multi-pass matchups, one pairing in both orientations, follow the final chunk, one matchup above the frozen ≤ 1/10 refutation threshold); D9′ holds. **No pre-registered interpretation row applies.** Descriptively, mirrored pass order largely neutralized multi-pass response-order concentration while leaving opening-pass anchor/core-0 contests largely unchanged: a strong two-mechanism pattern, not a registered conclusion; research-only. See [results](research/v6/V6_E4_MIRRORED_PASS_ORDER_RESULTS.md), [experiment freeze](research/v6/V6_E4_EXPERIMENT_FREEZE.md), [analysis freeze v2](research/v6/V6_E4_ANALYSIS_FREEZE_V2.md), [analysis freeze v3](research/v6/V6_E4_ANALYSIS_FREEZE_V3.md). |
| **Completed Research** | E5 — Anchor/Core-0 Separation | **Completed** | The full frozen matrix (7,168 matches) ran and was analyzed under analysis freeze `v6-e5-freeze-v1-5ba12be258c8`, and every hard-stop gate passed, including the E5-D decoupling gate and D9. Separation removed the dual-purpose spawn-anchor/core-0 write. The directed second-mover base privilege persisted in 13 of 17 sweep-backed units (E5-H2 supported; E5-H1 neither, 4/17), while all 15 anchor-only contests neutralized. **Registered interpretation: `R-H2-PRIME`.** Co-location is not necessary for the privilege in a supermajority of explicit core contests, with four named exceptions; combined with E4, this supports the second response in the opening exchange as the remaining mechanism. Separation also substantially reduced capture resolution: 190 of 320 F1 captures were lost and none gained, tick-limit endings rose from 1,024 to 1,214 (PF-2 and PF-3 raised), and only 64 of 1,344 outcomes changed. So `before_core` is not currently a candidate V6 gameplay rule; research-only. The anchor/core forensic line, and with it the E2–E5 forensic capture/order/placement line, is closed. See [results](research/v6/V6_E5_ANCHOR_CORE_SEPARATION_RESULTS.md) and [experiment freeze](research/v6/V6_E5_EXPERIMENT_FREEZE.md). |

## Terminology

Status words below are used consistently throughout this document:

- **Shipped / Completed** — implemented, qualified, and released in a tagged release or merged milestone.
- **Active / In Progress** — currently underway on the active development line.
- **Planned** — explicitly scoped for the immediate or next sequential phase.
- **Candidate** — concrete, plausible design with demonstrable merit, but no assigned release; prioritised when usage or evidence justifies it.
- **Exploratory** — a design direction being thought through; not yet validated against empirical evidence, and the shape described could change substantially.
- **Research** — requires hypothesis-driven investigation (data, prototypes, or both) before anyone could responsibly commit to a design.
- **Retired** — removed from active execution registration while preserving historical-artifact compatibility.

---

## Current V6 Program — Alpha 1 Expansion

**Status: Active development.** Bytefray 5.0.0 is the current stable release.
Active development is on the `v6-research` branch lineage. M1 is accepted and
CLOSED; M2 is the active milestone, with its M2-2 Watchful Keeper slice
technically accepted and CLOSED, its M2-3 Roaming Reacquirer and M2-4
Replay and Usability implementations accepted, and its M2-5 technical and
platform qualification accepted with conditions. M2-6 human evaluation is
deferred to Bytefray 5.2. Further E9 work is deferred, and
each later M2
slice requires its own approval. The V6
program began with the theme:

> **“Bytefray goes on a diet and a makeover.”**

V6's initial repository, architecture and runtime modernization established the
foundation for the later controlled gameplay studies and experimental Alpha 1
sensing work. Its guiding operational rule remains:

> **Delete before refactoring; refactor before redesigning; measure before
> changing gameplay.**

### V6 Objectives and Program Principles

1. **Retire obsolete execution paths:** Migrate the runtime toward a streamlined
   architecture with **one active agent contract (Agent API v2)** and **one
   active baseline ruleset (`bytefray-rules-4`)**, retiring historical execution
   runtimes (VM/bytecode execution, Agent API v1 execution) that are no longer
   needed for ongoing agent development.
2. **Preserve complete historical readability:** Every retired identity and
   format (Ruleset 1, Ruleset 2, retired research alphas, Redcode results, VM
   replays) remains 100% readable, indexable, and replayable in Replay History
   and the Replay Viewer. Only creating *new* matches under retired identities is
   removed.
3. **Retire obsolete tooling and external dependencies:** Remove legacy build
   scripts and historical execution runtimes (Redcode/pMARS) that add maintenance
   burden without serving the core Bytefray Python agent platform.
4. **Repository diet and context efficiency:** Archive closed research, delete
   stale tests and abandoned CI triggers, and untangle oversized modules to
   reduce repository weight and LLM/developer context overhead.
5. **Protect stable gameplay controls with frozen characterizations:** Before
   retiring any prerelease or research ruleset, prove that retained controls
   faithfully reproduce historical behavior using frozen-golden characterization
   tests rather than live multi-ruleset comparisons.
6. **Bound gameplay development:** Alpha 1 expansion uses its adopted sensing
   mechanics. Further speculative combat/simulation changes and E9 successor work
   require separate scope decisions; M2 imports no new mechanic or research gate.

### Completed V6 Milestones

* **Phase 0 — Baseline Charter:** Frozen baseline at `v5.0.0` on `v6-research`,
  verifying 3,687 canonical tests passing, toolchain versions (Python 3.10–3.14),
  and recording the initial research questions
  ([`docs/research/v6/V6_PHASE0_BASELINE.md`](research/v6/V6_PHASE0_BASELINE.md)).
* **Phase 1 — Repository Diet Audit:** Comprehensive, evidence-grounded audit
  across 13 areas (ruleset identities, documentation, dead code, tests, examples,
  assets, packaging), establishing verified LOC and file baselines
  ([`docs/research/v6/V6_PHASE1_REPOSITORY_DIET_AUDIT.md`](research/v6/V6_PHASE1_REPOSITORY_DIET_AUDIT.md)).
* **Phase 2A — Organization and Quick Cleanups:**
  * **Phase 2A.1:** Relocated closed V4 (31 files) and V5 (48 files) research
    into `docs/archive/v4/` and `docs/archive/v5/`.
  * **Phase 2A.2 & 2A.3:** Removed dead exploratory test
    (`test_v4_stage6_observation.py`) and purged stale CI push triggers on
    abandoned branch names.
* **Phase 2B — Cleanup and Retirement Program:**
  * **Phase 2B.1 — Starter-Agent Runtime Integrity:** Hardened starter-agent
    bootstrap logic to verify file contents rather than directory presence
    ([`docs/research/v6/V6_PHASE2B1_STARTER_RUNTIME_INTEGRITY.md`](research/v6/V6_PHASE2B1_STARTER_RUNTIME_INTEGRITY.md)).
  * **Phase 2B.2 & 2B.3 — Tournament Pipeline Disposition & Removal:** Retired
    and removed the bit-rotted root-level `tournament/` build harness, which was
    superseded by the supported CLI/GUI tournament engine
    ([`docs/research/v6/V6_PHASE2B2_TOURNAMENT_DISPOSITION.md`](research/v6/V6_PHASE2B2_TOURNAMENT_DISPOSITION.md),
    [`docs/research/v6/V6_PHASE2B3_TOURNAMENT_REMOVAL.md`](research/v6/V6_PHASE2B3_TOURNAMENT_REMOVAL.md)).
  * **Phase 2B.4 — `warriors/` Disposition Research:** Audited the unreferenced
    root `warriors/` Redcode corpus
    ([`docs/research/v6/V6_PHASE2B4_WARRIORS_DISPOSITION.md`](research/v6/V6_PHASE2B4_WARRIORS_DISPOSITION.md)).
  * **Phase 2B.5 & 2B.6 — Redcode and pMARS Retirement:** Retired Redcode
    warrior execution and external pMARS invocation from CLI options, runtime
    dispatch, and installer packaging; historical `redcode94` results remain
    readable in Replay History
    ([`docs/research/v6/V6_PHASE2B5_REDCODE_PMARS_RETIREMENT_AUDIT.md`](research/v6/V6_PHASE2B5_REDCODE_PMARS_RETIREMENT_AUDIT.md),
    [`docs/research/v6/V6_PHASE2B6_REDCODE_PMARS_RETIREMENT.md`](research/v6/V6_PHASE2B6_REDCODE_PMARS_RETIREMENT.md)).
  * **Phase 2B.7 & 2B.8 — Legacy Ruleset Retirement Audit:** Analyzed the 8
    registered ruleset identities and partitioned their retirement into three
    scopes: Scope A (closed research), Scope B (V4 alphas), Scope C (API v1 / VM)
    ([`docs/research/v6/V6_PHASE2B7_RULESET3_ALPHA1_DISPOSITION.md`](research/v6/V6_PHASE2B7_RULESET3_ALPHA1_DISPOSITION.md),
    [`docs/research/v6/V6_PHASE2B8_LEGACY_RULESET_RETIREMENT_AUDIT.md`](research/v6/V6_PHASE2B8_LEGACY_RULESET_RETIREMENT_AUDIT.md)).
  * **Phase 2B.9 — Scope A Ruleset Retirement:** Retired closed research
    identities `bytefray-rules-2-alpha1`, `bytefray-rules-2-alpha11`, and
    `bytefray-rules-3-alpha1` from executable registration. Preserved Ruleset 2
    promotion equivalence as a golden characterization; historical artifacts
    remain fully readable
    ([`docs/research/v6/V6_PHASE2B9_SCOPE_A_RULESET_RETIREMENT.md`](research/v6/V6_PHASE2B9_SCOPE_A_RULESET_RETIREMENT.md)).
  * **Phase 2B.10 — Scope B V4 Alpha Retirement:** Retired prerelease identities
    `bytefray-rules-4-alpha1` and `bytefray-rules-4-alpha2` from executable
    registration. Preserved stable Ruleset 4 equivalence as a frozen golden
    characterization (`test_v4_stable_ruleset_equivalence.py`). `bytefray-rules-4`
    remains the sole executable V4 control
    ([`docs/research/v6/V6_PHASE2B10_SCOPE_B_V4_ALPHA_RETIREMENT.md`](research/v6/V6_PHASE2B10_SCOPE_B_V4_ALPHA_RETIREMENT.md)).
  * **Phase 2B.11 — Agent API v1 / VM Runtime Retirement Audit:** Completed
    comprehensive research audit for Scope C. Proved that narrowing the
    executable registry to `bytefray-rules-4` leaves all historical artifact
    readers, decoders, and replay viewers intact. Identified four mandatory
    blockers (CLI default agents, scaffold API default, preset ruleset list,
    omitted-ruleset resolution) and outlined the phased retirement strategy
    ([`docs/research/v6/V6_PHASE2B11_API_V1_VM_RETIREMENT_AUDIT.md`](research/v6/V6_PHASE2B11_API_V1_VM_RETIREMENT_AUDIT.md)).
  * **Phase 2B.12 — Scope C Implementation:** Retired `bytefray-rules-1` and
    `bytefray-rules-2` from executable registration along with VM/blob and
    Agent API v1 execution, leaving `bytefray-rules-4` as the sole executable
    gameplay control. Closed by **Phase 2 Final Qualification**, which
    remediated a historical-fixture integrity defect found during initial
    qualification and reached a **QUALIFIED** verdict on the remediated tree
    ([`docs/research/v6/V6_PHASE2_FINAL_QUALIFICATION.md`](research/v6/V6_PHASE2_FINAL_QUALIFICATION.md)).
* **Phase 3 — Architecture & Context-Locality Review (3A-3L): Complete.**
  Decomposed the 5,258-line `agent_evaluation.py` monolith (identified as the
  primary context-locality hotspot by Phase 2's own handoff) into eight
  single-responsibility modules — `evaluation_contracts`,
  `evaluation_analysis`, `evaluation_identity`, `evaluation_planning`,
  `evaluation_cell_execution`, `evaluation_worker`, `evaluation_artifact`,
  `evaluation_service`, and `evaluation_cli` — behind a permanent, 263-line
  compatibility facade, verified behavior-preserving at every step by
  differential testing against the pre-extraction implementation. Two known
  behavioral defects (scheduler-override identity collision; preflight/run
  double freeze) remain open, tracked as strict `xfail` guards, not fixed by
  this program. `ARCHITECTURE.md` was synchronized with the resulting
  architecture as part of the same review
  ([`docs/research/v6/V6_PHASE3_ARCHITECTURE_CONTEXT_LOCALITY_REVIEW.md`](research/v6/V6_PHASE3_ARCHITECTURE_CONTEXT_LOCALITY_REVIEW.md)).

* **Phase 4A — Gameplay Research Methodology Design: Complete.**
  Established the scientific framework, benchmark controls (`V6-Bench-8`),
  metrics hierarchy, operational stagnation criteria, and staged experimental
  roadmap for investigating spatial scaling and non-transitive counterplay
  ([`docs/research/v6/V6_PHASE4_GAMEPLAY_RESEARCH_METHODOLOGY.md`](research/v6/V6_PHASE4_GAMEPLAY_RESEARCH_METHODOLOGY.md)).
* **Phase 4B — Raw Arena-Scaling Study: Complete.** Registered
  `bytefray-rules-6-research-scale`, an explicit variable-arena research
  Ruleset live-verified behaviorally identical to `bytefray-rules-4` at 512
  cells (448/448 matches byte-identical, full V6-Bench-8 field, all seeds,
  both orientations), then ran the full 2,240-match raw-scaling sweep
  (512 → 65,536 cells, all other gameplay mechanics unchanged). Findings:
  the aggregate competitive hierarchy is scale-robust (Spearman ρ ≥ 0.95
  against the 512-cell baseline throughout), but individual matchups can
  invert completely, territorial-expansion archetypes collapse under
  arena-size-normalized scoring, and uncapped global reach remains close to
  scale-immune. No runtime gameplay code changed after the sweep began
  ([`docs/research/v6/V6_PHASE4B_ARENA_SCALING_STUDY.md`](research/v6/V6_PHASE4B_ARENA_SCALING_STUDY.md)).
* **Phase 4C — Movement Normalization Study: Complete.** Registered
  `bytefray-rules-6-research-scale-move`, an explicit movement-normalized research
  Ruleset that dynamically scales allowed displacement bound
  $\text{max\_move\_delta}(A) = \max(64, \lfloor A/8 \rfloor)$ while holding every
  other gameplay mechanic and evaluation parameter fixed. Live-verified behaviorally
  identical to the Phase 4B control at 512 cells (448/448 matches byte-identical,
  0 mismatches). Ran the full 2,240-match sweep across the five standard arenas
  (512 → 65,536 cells) over the frozen `V6-Bench-8` benchmark field with 0 source
  drift. Key finding: ruleset-level movement stride normalization provides
  environmental headroom, but is completely inert for legacy agents authored with
  internal clamping to 64 cells or reach $\le 1$; observed gameplay deltas across
  all 2,240 matches were exactly 0.0, establishing that spatial scalability cannot
  be solved by passive environmental headroom alone without agent adaptation or
  multiplicative scaling
  ([`docs/research/v6/V6_PHASE4C_MOVEMENT_NORMALIZATION_STUDY.md`](research/v6/V6_PHASE4C_MOVEMENT_NORMALIZATION_STUDY.md)).
* **Phase 4D — Proportional Movement Semantics Study: Complete.** Registered
  `bytefray-rules-6-research-scale-move-proportional`, an explicit research
  Ruleset interpreting MOVE operands proportionally to arena scale ($\text{actual\_delta} = \text{sgn}(op) \lfloor |op| \times A / 512 \rfloor$) while holding all agent code, scoring, reach, placement, action budget, and tick horizon ($T=1000$) completely frozen. Live-verified behaviorally identical to Phase 4B control at 512 cells (448/448 matches byte-identical, 0 mismatches). Ran the full 2,240-match sweep across the five standard arenas (512 → 65,536 cells) over the frozen `V6-Bench-8` field with 0 source drift. Key findings: proportional movement displacement does not restore scale-invariance; instead, it induces discrete sublattice tunneling (49.6% never-contact rate at $A=65536$), causes timeouts to surge to 66.7% (+27.7%), triggers catastrophic overshoot dyspraxia in precision combat agents (Scout Striker collapses by -38.4%), and artificially elevates area-claim agents (Claimer surges by +21.4% to #2 rank)
  ([`docs/research/v6/V6_PHASE4D_PROPORTIONAL_MOVEMENT_STUDY.md`](research/v6/V6_PHASE4D_PROPORTIONAL_MOVEMENT_STUDY.md)).

* **Phase 4E — Territory Scoring Invariance Characterization: Complete.** Proved that territory scoring in Bytefray is discrete-integer bucket division ($\lfloor \text{cells} / 64 \rfloor$) and is inherently independent of arena size, refuting prior hypotheses of scoring percentage dilution ([`docs/research/v6/V6_PHASE4E_TERRITORY_SCORING_STUDY.md`](research/v6/V6_PHASE4E_TERRITORY_SCORING_STUDY.md)).
* **Phase 4 Line Closure & V6 Research-Integrity Remediation: Completed.** Two independent reviews confirmed stable V4 contains a deterministic tick-1 Seat-A forced core capture under competent global-reach play, which was the actual unacknowledged driver of global probe lethality. The arena-scaling and movement research line is closed. All benchmark fixtures are now tracked, non-testing tests repaired, provenance recorded, evaluation alignment reporting and partial scheduler overrides fixed, and misleading metrics ($\sigma^2_{\text{opp}}$) retired.

### Completed Gameplay Research — Historical Sequence

The following records retain the completed E2–E6 sequence and its historical
questions and findings. They are not the current execution queue; the status
overview and current milestone section below govern present priorities.

- **E2 — Multi-Tick Capture Hold (Completed):** A controlled single-variable experiment on the tick-1 Seat-A forced capture. The research Ruleset `bytefray-rules-6-research-capture-hold-k2` differs from its `bytefray-rules-6-research-scale` control only in `capture_hold_ticks = 2`: an entrant is core-captured only after its core has owned zero cells at two consecutive end-of-tick evaluations. The question is open: does delaying fatal capture by one qualifying tick create meaningful opponent-dependent response, or does it merely turn the original forced line into delay, scheduler-locked draws, or another seat pathology? The design review's exploratory probe already points to a mixed result, and a clean negative result is an acceptable outcome ([design review](research/v6/V6_E2_CAPTURE_HOLD_DESIGN_REVIEW.md), [registration](research/v6/V6_E2_CAPTURE_HOLD_REGISTRATION.md)). The Ruleset is implemented and qualified. The research fixtures and mirror twins, the replay-derived capture analyzer, and the harness remediation HD-1 to HD-7 are in place, and the matrix, hypotheses and C-V4/C-RS control gate are frozen ([experiment freeze](research/v6/V6_E2_EXPERIMENT_FREEZE.md)). Matrix execution was halted before the treatment condition: both controls ran and the full C-V4/C-RS control gate passed, but the frozen capture analyzer cannot process replays whose seeded core wraps the arena boundary, so the matrix halted before T-E2 ([execution halt](research/v6/V6_E2_MATRIX_EXECUTION_HALT.md)). The analyzer was then repaired, requalified on the preserved control corpus alone (all 10,240 control replays clean, gate reconfirmed), and the analysis re-frozen as `v6-e2-freeze-v2-db6458596d82` under the unchanged matrix id ([analysis freeze v2](research/v6/V6_E2_ANALYSIS_FREEZE_V2.md)). T-E2 then ran under that freeze, and the full matrix was analyzed with the frozen tooling ([results](research/v6/V6_E2_CAPTURE_HOLD_RESULTS.md)). K = 2 breaks the single-location sniper's forced win over disrupt-first defenders (H1 supported). But every outcome change is one of three kinds: a one-tick delay; a recovery stalemate phase-locked to the scheduler's first-mover rotation; or the guarded painter's reversal of its losses to single-location attackers, won at zero core. Pairing-level seat determination is unchanged, and the guarded-painter mirror becomes Seat-B-determined. The only opponent dependence created is a deterministic draw-mediated pattern (H2 partially supported). E2 is recorded as useful but insufficient and remains research-only; no mechanic is added inside E2, and the next single-variable question is registered separately.
- **E3 — Slot-Limited Disruption (Completed):** The next single-variable question. Under whole-tick disruption, one write to an entrant's anchor makes its processes there unable to act or sense for the rest of the tick, and E2 showed each tick then going to whoever moves first. E3 changes only how long a disruptive hit suppresses its victim: `RulesetPolicy.disruption_slot_limit = 1` suppresses the hit processes for their entrant's next action offer only, still within the tick. Trigger and scope are unchanged. The primary treatment, `bytefray-rules-6-research-capture-hold-k2-disruption-slot1`, differs from E2 only in that field; the companion, `bytefray-rules-6-research-disruption-slot1`, differs from `bytefray-rules-6-research-scale` only in that field. The question is whether bounding disruption this way removes whole-tick denial and the first-mover-takes-all tick without adding a mechanic. Both Rulesets are implemented and qualified, research-only, with a pre-change byte-identity freeze of their parents. The E3 research tooling is built and qualified: the `e3_jam_sniper` diagnostic fixture and its twin, and an action/parity analyzer that reuses capture analyzer v2 unchanged. The D0–D9 pre-registration, the matrix `v6-e3-matrix-v1-634132ec3c15` (F1, F2, F2-P, F4; 19,456 matches across four conditions) and the analysis freeze `v6-e3-freeze-v1-506811e78ad8` are frozen. The C-E2 and C-RS controls have been run: they reproduce the preserved E2 parent corpora byte for byte in every F1 and F2 cell, and the analyzer, the D9 real-fixture gate and the control populations are qualified on control data only. Both treatments then ran under that freeze and passed every hard-stop gate, including 0 captures of the repair and disrupt guards under T-E3 (D9). Registered verdicts: D2, D3, D6 and D9 supported; D0, D4, D5 and D7 refuted; D1 and D8 neither (median two-sided parity dependence 0.714). **No pre-registered interpretation row applies.** Descriptively, slot-limited disruption removes whole-tick first-mover exclusivity and most seat determination but leaves a moderate, last-mover-leaning order dependence: a successful causal intervention, not a complete gameplay solution; research-only. The next question is whether the residual order dependence comes from the scheduler's last-action position or from end-of-tick evaluation; it will be registered separately ([results](research/v6/V6_E3_SLOT_LIMITED_DISRUPTION_RESULTS.md), [experiment freeze](research/v6/V6_E3_EXPERIMENT_FREEZE.md), [registration](research/v6/V6_E3_SLOT_LIMITED_DISRUPTION_REGISTRATION.md)). The [design review](research/v6/V6_E3_SLOT_LIMITED_DISRUPTION_DESIGN_REVIEW.md), E3's semantic authority, was preserved verbatim after the implementation commits, because it had not been available to the implementing session. The implementation was then reconciled against it, with no conflicts.
- **E4 — Mirrored Pass Order (Completed):** E3 left open whether its residual order dependence comes from the scheduler's last-action position or from end-of-tick evaluation. The E4 design review found the two cannot be separated: within the equal-quota, rotation-preserving scheduler family, changing the in-tick order is the same as moving the tick boundary, and every evaluation-timing change is a new capture-strictness rule. It reframes the residual as a question of which entrant responds last in each pass, and where in the pass structure a contest sits. E4 changes only that: `RulesetPolicy.scheduler_pass_order = "mirrored"` reverses the entrant order in the second half of each tick's passes, so the chunk owners run `F L F L | L F L F` instead of `F L F L F L F L`. Quota, chunk size, rotation, capture, K, λ, scoring and the replay schema are unchanged. The primary treatment, `bytefray-rules-6-research-capture-hold-k2-disruption-slot1-mirrored-passes`, differs from E3's primary only in that field; the companion, `bytefray-rules-6-research-disruption-slot1-mirrored-passes`, differs from E3's companion only in that field. The research question is: **does balancing pass-level response order neutralize the multi-pass residual while leaving opening-pass anchor contests unchanged?** It is not a promised improvement, and a null result is reachable. Both Rulesets are implemented and qualified, research-only, with a byte-identity freeze of both parents committed before any scheduler change. The E4 research tooling is built and qualified: an analyzer that adds the first-mover core advantage (FMA), the final-chunk-owner share (FPS), matchup-level transition classes and seat metrics while reusing capture analyzer v2 and E3's action/parity analyzer unchanged, and an a-priori contest-class table derived from source roles. The E4-H0–H8 and D9′ pre-registration, the matrix `v6-e4-matrix-v1-fc29d575dd25` (F1, F2, F2-P, F4; 15,232 matches across four conditions) and the analysis freeze `v6-e4-freeze-v1-101a941f5e30` are frozen. The C-E4 and C-E4K1 controls have been run: they reproduce the preserved E3 T-E3 and T-E3K1 corpora byte for byte in all 7,616 cells, their control-against-control census is 100% unchanged, and the analyzer, the G.4′ manipulation gate, the D9′ real-fixture gate and the control populations are qualified on control data only. Pre-treatment finding P-1 was then closed, still blind to treatment, by an interpretation-only amendment: pre-registration v2 lets "H0" take precedence over "¬H1 ∧ H3" and stops H3 alone from being read as a causal mechanism, under analysis freeze `v6-e4-freeze-v2-68d262a0dbd1`, which pins freeze v1 unchanged. A second blind amendment, pre-registration v3 under analysis freeze `v6-e4-freeze-v3-80f21d822542`, gives "H2" precedence over the standalone "¬H1 ∧ H3" interpretation and reports a combined statement when H2 and H3 are both supported. Both treatments then ran from a clean commit holding freeze v3 and passed every hard-stop gate, including 0 captures of the repair and disrupt guards under T-E4 (D9′). Registered verdicts: H1, H3 and H4 supported; H0, H5, H6 and H8 refuted; H2 and H7 neither (2 of 18 multi-pass matchups, one pairing in both orientations, follow the final chunk, one matchup above the frozen ≤ 1/10 refutation threshold); D9′ holds. **No pre-registered interpretation row applies**, under all three interpretation layers. Descriptively, E4 produced a strong two-mechanism pattern: mirrored pass order largely neutralized multi-pass response-order concentration while leaving opening-pass anchor/core-0 contests largely unchanged. Those counts are census counts of mostly deterministic matchup characterizations, not rates. E4 is research-only. The next question, whether separating process anchor location from core cell 0 removes the opening-pass response privilege, will be registered separately ([results](research/v6/V6_E4_MIRRORED_PASS_ORDER_RESULTS.md), [experiment freeze](research/v6/V6_E4_EXPERIMENT_FREEZE.md), [analysis freeze v2](research/v6/V6_E4_ANALYSIS_FREEZE_V2.md), [analysis freeze v3](research/v6/V6_E4_ANALYSIS_FREEZE_V3.md), [design review](research/v6/V6_E4_ORDER_VS_EVALUATION_TIMING_DESIGN_REVIEW.md), [registration](research/v6/V6_E4_MIRRORED_PASS_ORDER_REGISTRATION.md)). The review's descriptive E3 erratum (the guarded-painter mirror went 19/13 by seed, not 20/12) and its mirror-methodology clarification are recorded as a dated addendum to the [E3 results](research/v6/V6_E3_SLOT_LIMITED_DISRUPTION_RESULTS.md); no E3 verdict changes.
- **E5 — Anchor/Core-0 Separation (Completed):** E4 left the opening-pass contests' second-mover privilege in place under mirrored later-pass order. Every Agent API v2 process spawns on its entrant's core cell 0, so one WRITE to a never-moved enemy anchor both disrupts the process and flips a core cell. The E5 design review (verdict REDESIGN) found that moving the anchor by an arbitrary offset also changes where the frozen research fixtures think the enemy core is. The corrected design (Revision 1) uses exactly `(core_base - 1) % arena_size`, the one offset at which that anchor-derived targeting is behaviorally inert, on a seven-fixture field, and scores each victim's core cell 0 by directed base parity (BP). E5 changes only that: `RulesetPolicy.initial_anchor_placement = "before_core"`. The core, its seeding and recorded `pc`, the scheduler, capture, K, λ, scoring and the replay schema are unchanged, and movement is unrestricted. The research question is: **is anchor/core-0 co-location necessary for the second mover's directed base privilege, where the base is also attacked explicitly?** It is not a promised improvement, and every registered reading, including "no row applies", is reachable. Both Rulesets are implemented and qualified, research-only, with a byte-identity freeze of both parents committed before any placement change. The research tooling (an E5 analyzer reusing capture analyzer v2, E3's action/parity analyzer and E4's cell metrics unchanged), the pre-registration, matrix `v6-e5-matrix-v1-ef7fa327ea81` and analysis freeze `v6-e5-freeze-v1-5ba12be258c8` are frozen. Both controls have been run and reproduce the preserved E4 control corpora cell for cell, and the tooling, the non-matrix manipulation gates and the control populations are qualified on control data only. Both treatments then ran from a clean commit holding the freeze and passed every hard-stop gate, including the E5-D decoupling gate and 0 captures of the repair and disrupt guards under T-E5 (D9). Registered verdicts: E5-H2 supported (13 of 17 sweep-backed units keep their base privilege); E5-H1 neither (4 of 17 neutralized); E5-H3 refuted (continuity only); E5-H4 and E5-H5 neither; pathology flags PF-2 (stasis) and PF-3 (new immunity) raised. **Registered interpretation: `R-H2-PRIME`.** Co-location is not necessary for the directed base privilege in a supermajority of sweep-backed contests, and four named exceptions remain (the min guard and the spread defender against the repair guard; the min guard and the sniper against the spread defender). Combined with E4, this supports the second response in the opening exchange as the remaining mechanism, and the anchor/core forensic line closes. Descriptively, all 15 anchor-only contests neutralized, and the K = 1 companion reproduced the census with the same four exceptions. Separation also changed how matches end far more than who wins: 190 of 320 F1 captures were lost and none gained, tick-limit endings rose from 1,024 to 1,214, and only 64 of 1,344 cells changed outcome, each a win becoming a tie. The SB counts are census counts of mostly deterministic unit characterizations, not rates. On these results, principally PF-2 and PF-3, the research lead does not recommend `before_core` for promotion into the V6 gameplay Ruleset. Both Rulesets remain research-only, and the E2–E5 forensic capture/order/placement line is closed. The research lead's stated next step is a cross-experiment synthesis of E2–E5, followed by a pivot to a mechanic that makes the choice between uses of an action (attack, defense, investment) strategic; neither is registered yet ([results](research/v6/V6_E5_ANCHOR_CORE_SEPARATION_RESULTS.md), [experiment freeze](research/v6/V6_E5_EXPERIMENT_FREEZE.md), [design review](research/v6/V6_E5_ANCHOR_CORE_SEPARATION_DESIGN_REVIEW.md), [Revision 1](research/v6/V6_E5_DESIGN_REVIEW_REVISION_1.md), [registration](research/v6/V6_E5_ANCHOR_CORE_SEPARATION_REGISTRATION.md)).
- **E6 — Priced Sensing (Completed):** The [E2–E5 synthesis](research/v6/V6_E2_E5_CROSS_EXPERIMENT_SYNTHESIS.md) closed the forensic line and pointed to a mechanic that makes the choice between uses of an action strategic. The Branch B scope review selected priced sensing, and the design review traced every information path, including a zero-action seed-inference bypass, closed by the seed-set blindness protocol. E6 changes one field: `RulesetPolicy.detection_radius = 32`. A process passively senses enemy anchors only within min(declared reach, 32) cells. READ and WRITE reach, capture, disruption, scheduling and the replay schema are unchanged. The research question is: **does priced sensing make the best allocation of actions depend on the opponent (a best-response map that is not constant, and less information sometimes winning), or does it act only as a discovery tax?** Every registered reading, including "no row applies", is reachable. Implemented through I-6:
  - two research Rulesets (`bytefray-rules-6-research-sensing-r32` on the research-scale control, and a λ = 1 companion on `bytefray-rules-6-research-disruption-slot1`), with a parent byte-identity freeze committed before any engine change;
  - the public `MatchContextV2.detection_radius`;
  - a nine-member matched family, with one policy source and opaque package IDs;
  - callback-level traces bound to every evaluated cell;
  - the analysis instrument, with D-1's independent visibility re-derivation;
  - the seed tooling;
  - [amendment 1](research/v6/V6_E6_AMENDMENT_1_FAMILY_CORRECTIONS.md), three corrections made before any seed existed. The corrections were found by engine-level behavior tests of the family against scripted opponents:
    - unverified core adoption only by the tick-1 first mover;
    - verification that the attacker's own disruption can no longer defeat;
    - a cyclic core cursor;
  - structural matrix `v6-e6-matrix-v2-7de29a4a6954` and analysis freeze `v6-e6-freeze-v2-275057e27725`, which supersede v1 (`v6-e6-matrix-v1-cd040eac42ef`, `v6-e6-freeze-v1-428033032ce2`).

  After the Checkpoint A review:
  - the seeds were generated once and committed only as a commitment (I-7);
  - the controls ran and qualified (Checkpoint B);
  - both treatments ran under the freeze, and the frozen analysis ran with the seeds still hidden;
  - the seed list was then revealed, and every E6-D clause passed, D-6 included.

  Registered verdicts: E6-H1T supported, E6-H1C refuted, E6-H2 supported, E6-H0 neither, E6-H3 refuted; PF-4 raised and KC-5 fires. **Registered interpretation: `R-CREATES`**, qualified by E6-H2 supported. Under the parent, SPLIT is a best response to every opponent. Under priced sensing no fixed policy is, and spending less on information beats spending more against at least one opponent: LURK over RUSH against EVADER, and PACED over RUSH head-to-head. **Registered disposition: REJECT as a gameplay candidate**, because a new seat artifact (the PACED–ADAPT pairing) fires KC-5.

  The research lead reads E6 as strategically successful but product-unsuitable in its current form. The λ = 1 companion reproduces the strategic findings but not the seat artifact. A post-hoc factorial audit of the frozen E6 corpus then found KC-5 to be a unit-level interaction, not a stable family-level sensing × disruption effect, so that follow-up is closed with no E7 experiment ([audit](research/v6/V6_E6_POST_HOC_FACTORIAL_AUDIT.md)). **E8 is the next available experiment number.** One seed value was inadvertently disclosed to the analyst after all execution and the original frozen analysis, before the formal reveal; it is recorded as a protocol limitation, not an E6-D failure. Both E6 Rulesets remain research-only ([results](research/v6/V6_E6_PRICED_SENSING_RESULTS.md), [scope review](research/v6/V6_BRANCH_B_ACTION_CHOICE_SCOPE_REVIEW.md), [design review](research/v6/V6_PRICED_SENSING_DESIGN_REVIEW.md), [pre-registration](research/v6/V6_E6_PRICED_SENSING_PREREGISTRATION.md), [implementation plan](research/v6/V6_E6_PRICED_SENSING_IMPLEMENTATION_PLAN.md)).

  The [post-E6 synthesis](research/v6/V6_E2_E6_CROSS_EXPERIMENT_SYNTHESIS.md) defines the design boundary for E8, including the distinction between priced-sensing research success and candidate success, the Branch A implications, and the constraints inherited from E6/E7.

### Current Milestone and Research Disposition

- **E8 is complete.** Its [sealed results](research/v6/V6_E8_RESULTS.md) support
  `R8-PRESERVES` in the registered ecology. Repeated information value does not
  establish beneficial within-match policy revision; primary H8-ADAPT is NEITHER,
  Requirement C is NOT ESTABLISHED, and promotion remains false.
- **E9 is operationally blocked and deferred.** The
  [original disposition](research/v6/V6_E9_V2_FINDING_DISPOSITION_10.md) preserves
  consumed G/T2, execution LOCKED and Requirement C NOT ESTABLISHED. The
  [October 15 decision](v6/V6_PROJECT_DIRECTION_DECISION_20261015.md) accepts the
  successor-feasibility assessment while authorizing no further successor design,
  implementation or new study. No terminal disposition or replacement authority
  is created. Alpha completion does not automatically resume E9.
- **M1 is technically accepted and CLOSED.** The
  [final acceptance](v6/V6_ALPHA_M1_FINAL_ACCEPTANCE_01.md) retains Windows/Linux
  evidence and limitations; its historic pending statements are not open gates.
- **M2 — Alpha 1 Expansion is the active milestone.** It targets Watchful
  Keeper, Roaming Reacquirer, understandable defensive/reacquisition scenarios,
  bounded Designer/replay usability and a real human-evaluation baseline. After
  the [M2 review](v6/V6_ALPHA_M2_DESIGN_REVIEW_02.md), the lead accepted
  [Scope Revision 03](v6/V6_ALPHA_M2_SCOPE_CONTRACT_03.md) and
  [Checkpoint B](v6/V6_ALPHA_M2_CHECKPOINT_B_01.md) with conditions.
  **M2-2 Watchful Keeper is technically accepted and CLOSED — PASS WITH
  CONDITIONS** ([closure](v6/V6_ALPHA_M2_2_CLOSURE_01.md)), qualified on Windows
  and on Linux WSL2/WSLg X11. Its carried conditions are an unresolved Linux
  replay End-key observation, overlapping replay sample-marker labels for M2-4,
  and platform/human-evaluation limits. **M2-3 Roaming Reacquirer is accepted —
  PASS WITH CONDITIONS** ([closure](v6/V6_ALPHA_M2_3_CLOSURE_01.md)), with
  both-seat native sequences on Windows and Linux WSL2/WSLg X11; its conditions
  add the M2-4 A/B viewer dependency and unrequalified external-viewer
  controls. **M2-4 Replay and Usability is accepted — PASS WITH CONDITIONS**
  ([closure](v6/V6_ALPHA_M2_4_CLOSURE_01.md)): an `A | B | Omni` selector with
  symmetric delivered views, a measured replay layout that corrects the
  overlapping sample-marker labels, and one shared sensing guide with two
  scenario cards. Its conditions are a replay load-time limitation and
  unassessed accessibility, both carried to M2-5, plus the earlier native
  obligations. **M2-5 technical and platform qualification is accepted — PASS
  WITH CONDITIONS** ([closure](v6/V6_ALPHA_M2_5_CLOSURE_01.md),
  [public summary](v6/V6_ALPHA_M2_5_PUBLIC_SUMMARY_01.md)) for the published
  `bb6c4b8` source. It covers Windows and Linux WSL2/WSLg X11 and, through a
  later native confirmation, an Ubuntu Wayland session using XWayland. Native
  Ubuntu on Xorg is not qualified. Its conditions include Windows replay
  loading of about 12.2 seconds, slow perspective switches, missing keyboard
  alternatives, WSLg focus assistance, unresolved historical Linux crash
  observations and no display-scale or accessibility certification. AC01–AC10
  and AC12 are technically supported. AC11 needs human evaluation, and **M2-6
  is deferred to Bytefray 5.2**; it has not run.

Stable V4 remains the default; Alpha 1 remains explicitly selected and
experimental. Broader Alpha 1 is incomplete. Bytefray 5.1 is a potential
application release without release authorization, under a continuing
feature freeze; Bytefray-Spectator remains a
separate companion project. Neither teaching demonstrations nor usability work
reinterpret sealed scientific results or establish Requirement C.

### Other V6 Follow-Ups — No New Authorization

* **Repository diet and modularity:** the `agent_evaluation.py` oversized-module
  concern Phase 1 identified is resolved by Phase 3 (above). The Phase 2
  handoff separately named `match_service.py`, the process-runtime modules,
  and `ruleset_policy.py` as further locality candidates; Phase 3 did not
  address them, and whether they warrant a future, separately authorized
  locality pass is undecided.
* **Documentation synchronization:** `ARCHITECTURE.md` is aligned with the
  post-v4/v5 architecture and the Phase 3 evaluation decomposition. Spectator/
  Fight Night and Replay History are documented in "Runtime components"
  above.

### Later Research Candidates (Post-Cleanup)

Speculative gameplay ideas remain catalogued in [`docs/FUTURE_PLANS.md`](FUTURE_PLANS.md)
and are deliberately **postponed** until cleanup and architecture stabilization
are complete:
* Single-entrant multi-process coordination beyond fixed rosters.
* Mid-match process replication and deployment economics.
* Agent lifecycle mechanics (mutation, evolution, and resource costs).
* Observable execution telemetry / intent semantics for defense.
* Partial observability / fog-of-war.
* Accessible domain-specific language (DSL) targeting Agent API v2.

---

## Shipped Milestone History (v0.10 through v5.0)

The sections below preserve Bytefray's shipped milestone roadmap from v0.10
through v5.0.0. They serve as historical provenance and architectural context,
not as upcoming commitments.


## v0.10.0 — Platform Stabilization / v1.0 Readiness

v0.10 is intentionally a stabilization release, not another broad feature
release. Its purpose is to answer one question: **is the existing Bytefray
platform ready to have its important contracts declared stable for the 1.x
series?** Concretely, that means:

### 1. Freeze the Bytefray 1.0 rules contract — closed

**Decided in v0.10 Phase 2** (see `docs/RULES.md`): `bytefray-rules-1`
(`battle_engine.rules.BYTEFRAY_RULESET_ID`) is now the first-class,
explicit gameplay-semantics compatibility identity — scoring, scheduling,
entrant orientation/order, arena behavior, observation, mortality/
termination, and winner determination — separate from schema/identity
versioning and from `bytefray.evaluation`'s narrower
`EVALUATION_RULES_COMPATIBILITY_ID`, which is now a derived alias of it
rather than an independently maintained value. A future gameplay change
can bump this identity honestly, without silently reinterpreting what an
older evaluation or replay actually measured.

### 2. Close remaining evaluation-methodology gaps — closed

**Decided in v0.10 Phase 3** (see `docs/COMPATIBILITY.md` and
`docs/RULES.md`): the standard Bytefray 1.0 evaluation contract is
orientation-aware and fixed-arena-alignment, and does **not** claim
translation/placement robustness. This was v0.9's one open
evaluation-methodology question — **translation / placement robustness**,
whether fixed absolute arena alignment creates a structural bias analogous
to the entrant-orientation bias v0.9 closed. v0.9's own dedicated study
found the evidence for gameplay-rule impact mixed (no rule change was
justified), confirmed that fixed-alignment claims about relative strategy
strength can be artifacts of translation phase, and found translation
directly usable for VM/native entrants today but **not implementable for
Python entrants** without new shared runtime work: either a new Agent API
surface exposing a per-match origin, or a transparent, engine-level
per-match address remapping applied at the arena boundary. Phase 3
independently re-verified both findings against the current (now Ruleset
v1/Agent API v1-frozen) source and ran a fresh, independent VM-entrant
study using the production placement mechanism (`MatchEntrant.start`),
which corroborated that relative placement is a real, sometimes large
effect (3 of 4 tested VM matchups flipped winner across placements) while
confirming no path to Python translation exists that avoids either an
incompatible Agent API v1 change (now explicitly off the table, Phase 2)
or the same substantial, separately-scoped runtime engineering v0.9 named
and declined to undertake inline. **Disposition: fixed alignment is the
standard 1.0 methodology; translation remains a documented, deliberately
deferred future capability** — `arena_alignment_mode` already exists as
its extension point, and no evaluation, Ruleset, or Agent API code changed
to reach this decision. See
`runs/research_v0.10/PHASE3_EVALUATION_METHODOLOGY.md` for the full
evidence trail (ignored research, not committed) and
`docs/COMPATIBILITY.md`'s "Experimental/unsupported boundaries" for the
durable, committed statement of what this means for
1.0.

### 3. Define stable versus unstable interfaces — closed

`docs/COMPATIBILITY.md` now documents Bytefray's independent compatibility
axes (project version, Agent API version, Ruleset identity, artifact schema
versions, evaluation methodology, agent revision identity, source
fingerprint versions) with a worked change-impact table, alongside a fully
frozen `docs/AGENT_API_V1.md` (including the literal deterministic
entrant-seed derivation algorithm, pinned by golden-vector regression
tests). The persisted result/replay schemas, `bytefray.evaluation`, agent
revision/provenance identity, and the rules-compatibility identifier from
item 1 are all covered.

### 4. Clarify supported product boundaries — closed

`docs/COMPATIBILITY.md`'s "Experimental/unsupported boundaries" section
names what v1.0's core product actually is — the Python Agent API, the
native Bytefray simulation, replay, tracing/inspection, evaluation,
history/provenance/revisions, and the supported CLI/Designer workflows —
and states plainly that Redcode/pMARS interoperability remains part of
Bytefray's story without blocking v1.0 on full Redcode authoring,
evaluation, provenance, or gameplay parity, none of which exist today.

### 5. Release qualification — closed

v0.10 Phase 5 ran a full release-readiness validation pass: clean Windows
installer and portable builds, Python wheel installation across Python
3.10–3.13, supported Linux/headless installation, existing data-root
compatibility, reading historical replay/evaluation artifacts, revision
verification, deterministic reproduction, and the full
install/upgrade/uninstall lifecycle (including preservation of modified
user data and restoration of prior machine environment values). The v0.10.0
release itself repeated the relevant parts of this pass against the final,
version-bumped build before tagging.

### 6. Polish the first-user workflow — closed

v0.10 Phase 5 fixed the concrete gaps found while walking
create → validate → test → inspect → modify → evaluate → compare → replay
from a clean install: added top-level `bytefray --version` (previously
missing entirely, with unrecognized arguments silently swallowed instead of
erroring), corrected `agents test`'s printed replay-inspection command to
one the CLI actually accepts, and fixed a writable-data-root
false-positive that misdirected a wheel install nested under an unrelated
Bytefray checkout to that checkout's own developer catalog instead of the
documented installed-platform default.

## Required pre-1.0 gate: branding/visual release integration

**Final Bytefray v1.0 must not ship before a dedicated branding/presentation
milestone lands.** This was identified as a required gate during v0.10
Phase 5 (release qualification) and is deliberately **not** part of v0.10
itself — v0.10 is a stabilization release with no branding-implementation
work in its scope. It is recorded here so the roadmap cannot be read as
"v0.10 stabilization complete → proceed straight to v1.0."

The gate covers, narrowly:

- production application/executable icons (the four PyInstaller
  applications (now `bytefray`, `bytefray-cli`, `bytefray-agent-designer`,
  and `bytefray-replay-viewer`) — **done**;
- Windows executable icon resources (`tools/*.spec`) — **done**;
- installer icon/branding (`tools/installer.iss`) — **done**
  (`SetupIconFile`/`UninstallDisplayIcon`; live installer-lifecycle smoke
  under an elevated session is still open, see below);
- the Agent Designer and Replay Viewer application icons specifically
  (`QApplication.setWindowIcon` / `pygame.display.set_icon`, resolved via
  `battle_engine.paths.get_branding_icon_path`) — **done**;
- a horizontal/project logo asset — **done** (in the README header);
- README/GitHub-page imagery and approximately two representative product
  screenshots — **done** (Agent Designer and Replay Viewer, under
  `docs/screenshots/`);
- repository/GitHub visual assets: badges — already present and unchanged;
  a dedicated social-preview image — **considered and deliberately
  deferred**. GitHub's automatic fallback preview is adequate for now, and
  a 1280×640 preview needs its own composition (the horizontal logo's
  3.7:1 aspect doesn't fill that canvas cleanly) plus a manual upload
  through repository Settings that no git-tracked change can perform —
  narrow enough to pick up later rather than block this gate on it;
- any other narrowly-justified release-facing visual integration — none
  identified.

The visual-asset and integration work above is functionally complete as of
`v1.0-rc1-branding`, and both `v1.0.0-rc1` and `v1.0.0-rc2` were published
(RC2 closed a small, UX-only correction found during real RC1 use: Agent
Designer's match selectors now surface an agent's runtime kind before the
existing mixed-VM/Python restriction would reject an invalid pairing,
rather than only after). Neither RC reopened the branding gate above or
changed the underlying mixed-runtime restriction itself — only its
presentation. RC-level qualification that was always out of this gate's
narrow scope — full installer lifecycle qualification, portable ZIP and
wheel qualification, a full RC-version test pass, and a final pre-tag
sweep that repaired seven pre-existing stale-test-debt GUI failures (see
the `pre-v1.0-gui-test-cleanup` merge) — completed against `v1.0.0-rc2`
before `v1.0.0` was tagged. **This gate is closed.**

**Recommended sequencing:** `v0.10.0` → `v1.0.0-rc1` (branding integration
happens here) → `v1.0.0`, rather than inserting a separate numbered
`v0.11.0` branding release. Rationale: branding is release-facing polish
for the 1.0 declaration, not a new capability in the sense every prior
minor version (0.1 through 0.10) has been — bundling it into the release
candidate keeps that convention intact, and an RC's own purpose is to be
what v1.0 will actually look and feel like, which is weaker if the RC ships
without the branding real users will see. It also avoids a full extra
tag/build/publish/changelog cycle for content that is presentation, not
architecture. If branding integration turns out to be larger or riskier
than expected once scoped, revisit this and consider a dedicated `v0.11.0`
instead — the RC can iterate (`-rc2`, `-rc3`, ...) either way before
`v1.0.0` is tagged.

## v1.0.0 — Stable Bytefray Platform

**Status: shipped.** `v1.0.0` is tagged and published; the criterion below
is recorded as the durable definition of what that declaration means for
the 1.x series, not a forward-looking aspiration.

v1.0 is a **stability and maturity milestone**, not "every planned feature
implemented." The release criterion is approximately:

> A Bytefray agent written against the documented 1.0 Agent API can be
> developed, tested, evaluated, reproduced, versioned, and replayed using a
> documented stable ruleset, and its persisted artifacts remain
> intelligible throughout the Bytefray 1.x series.

The intended development model: v0.10 discovers and fixes anything that
would make a 1.0 stability declaration premature. If no major architectural
problem is uncovered, v1.0 follows directly, without another broad
pre-1.0 feature cycle — v1.0 itself should ideally contain little or no new
architecture compared with the stabilized v0.10 platform, aside from the
required branding/visual integration gate above. A v0.11 feature
milestone is **not** created automatically after v1.0; what comes next is
drawn deliberately from [FUTURE_PLANS.md](FUTURE_PLANS.md) as usage and
evidence justify it, the same way milestones have been chosen throughout
Bytefray's history.

## v1.1.0 — Evaluation Insight & Designer Polish

**Status: shipped.** `v1.1.0` is tagged and published. Unlike
every milestone above, v1.1 is not a new capability so much as it is
*surfacing* one: `bytefray.evaluation`'s history/comparison layer
(`battle_engine.evaluation_history`, v0.7) and the agent-revision provenance
store (`battle_engine.agent_revisions`, v0.8) were already complete,
Qt-free, and fully tested — only ever reachable through the CLI
(`bytefray agents evaluations list/show/compare`, `bytefray agents
revisions list/show/restore`). Both feature specs recorded the Designer-side
gap explicitly rather than leaving it implicit (`docs/specs/
evaluation_history.md` §17, `docs/specs/agent_revision.md` §9). v1.1 closes
it:

- an **Evaluation History** browser in Agent Designer (**Tools → Evaluation
  History…**): discover, inspect, and optionally deep-verify past
  `agents evaluate` runs, including legacy schema-v1 artifacts, without
  leaving the GUI or reconstructing state from raw JSON;
- **comparability-first two-run comparison**: candidate/baseline/rules/
  methodology identity are checked and disclosed *before* any per-opponent
  improved/regressed/unchanged/inconclusive verdict is shown, so differing
  experimental conditions are never presented as a clean performance delta;
- **revision/provenance inspection**, including a capability the CLI itself
  doesn't have: a live check of whether an evaluation's archived agent
  revision still matches that agent's *current* on-disk source, or has
  drifted since the evaluation was run.

No Ruleset, Agent API, evaluation/result/replay-schema, or evaluation-
methodology change — this is additive Designer-layer code consuming
already-stable, already-versioned artifacts, verified directly (no
`engine/src`/`client/src` file was touched). Deliberately deferred out of
this slice: replay/Agent-Lab drill-down from a comparison row, revision
*restore* from the GUI (the store/restore primitives are read cleanly but
never written to), cross-evaluation trend charts, and any evaluation-history
indexing (the existing on-demand-scan performance profile, ~1.86s at 1,000
artifacts, was re-confirmed adequate and is not blocking). See
`CHANGELOG.md`'s Unreleased entry for the file-level summary.

## v1.2.0 — Portable Agent Packaging & Sharing

**Status: shipped.** `v1.2.0` is tagged and published.
`docs/FUTURE_PLANS.md`'s "Agent packaging / sharing" (Candidate) promoted
to this milestone: a Bytefray user can export an agent from one
installation into a self-describing portable `.bytefray-agent` file,
transfer it by any ordinary means, inspect it on the receiving end without
executing any of its code, and import it into another installation
without losing the provenance/compatibility information Bytefray already
knows about that agent. Not a centralized registry — the foundational
package format and local import/export workflow a future ecosystem could
build on.

Built entirely as a transport wrapper around one already-archived
`battle_engine.agent_revisions` revision (the content-addressed store
introduced in v0.8, `docs/specs/agent_revision.md`) rather than a second,
parallel packaging-specific content model — see
`docs/specs/agent_package.md` for the full design, including why this was
the right foundation and what packaging exposed that had previously only
ever mattered on one machine (the manifest-only `kind=builtin` starter
agents, whose "source" is actually supplied by the installation itself,
not their own directory — cleanly excluded from export rather than
producing a package that lies about being self-describing).

- `bytefray agents export`/`agents package show`/`agents import` — see
  `CHANGELOG.md`'s `[1.2.0]` entry for the full command reference.
- Introduces exactly one new, independent compatibility axis
  (`bytefray.agent_package` schema/version, currently 1) — no Ruleset,
  Agent API, or artifact-schema change; see `docs/COMPATIBILITY.md`.
- Adversarially tested against path traversal, absolute/UNC/Windows-
  drive-qualified paths, duplicate/case-colliding paths, symlink-mode ZIP
  entries, tampering, truncated/extra payload files, and oversized
  archives (`engine/tests/test_agent_package.py`), and qualified with a
  genuine (not simulated) cross-platform round trip: a package exported on
  Windows was imported, loaded, validated, and re-exported on real Linux,
  and the reverse, producing byte-identical `agent_revision_id` at every
  step.
- Deliberately out of scope for this milestone, per
  `docs/specs/agent_package.md`: an online registry, package signing/PKI,
  dependency installation from PyPI, arbitrary Python environment capture,
  container packaging, and any Designer/GUI integration (the engine/CLI
  workflow is this milestone's release-defining capability; a thin GUI
  wrapper over the same authoritative `agent_package` functions remains a
  well-justified, low-risk candidate for a later slice, following the same
  precedent v1.1 set for evaluation history/revision provenance).

## v1.3.0 — Designer Workflow Completion

**Status: shipped.** `v1.3.0` is tagged and published. Implementation,
independent technical qualification, and the user-completed manual GUI
qualification passed. The installer, four-application portable Windows build,
wheel, source archive, and published SHA-256 values were verified with embedded
1.3.0 identity. An install/uninstall lifecycle run was not performed on the
development workstation and was not a release blocker because the frozen
applications were already qualified and the installer compiled successfully;
that stronger state-mutating check belongs in Windows Sandbox or another
disposable Windows environment. Where
v1.1 surfaced evaluation history/revision provenance into Agent Designer and
v1.2 shipped a CLI-only portable agent-package format, v1.3 finishes
connecting Agent Designer to those already-shipped 1.x engine capabilities
so a normal user manages agents, packages, revisions, evaluations, replays,
and Agent Lab without repeatedly dropping to the CLI — plus a small set of
Windows packaging/build-qualification fixes found during that work. Not a
new gameplay or protocol release: the user-facing workflows primarily reuse
stable v1.1/v1.2 services. Independent qualification also required narrow
correctness hardening in `agent_package` and internal, non-serialized
comparison-row references; describing the entire milestone as an unmodified
thin layer would therefore be inaccurate.

- **Agent package integration in Designer**: "Export Agent…" (Agent
  Development tab), "Import Agent Package…" and "Inspect Agent Package…"
  (Tools menu) wrap the exact, authoritative v1.2 `battle_engine.
  agent_package` functions (`export_agent`/`inspect_package`/
  `import_package`) with no reimplemented validation, ZIP extraction, or
  compatibility logic. Selecting/inspecting a package never executes its
  code; import validates before placement, reports best-effort cleanup
  limitations honestly, and preserves the CLI's collision
  semantics (fail without mutation on genuinely different content,
  iterative explicit alternate-id retry, no-op on an identical revision,
  never an automatic rename). Refresh/selection uses the exact imported
  discovery id even when display names differ or collide, and package
  mutation is guarded while an agent-executing process is active.
- **Package qualification hardening**: the shared domain now bounds the raw
  archive/central directory before `ZipFile` allocation, then validates all
  ZIP metadata and compressed/uncompressed resource limits (including a
  narrow safely parsed `agent.yaml` cap) before decompression; rejects non-portable member names (including Windows
  ADS/device/trailing-dot-or-space hazards), special Unix entries, and
  duplicate/case/ancestor collisions on both read and export; cross-checks
  `package.json`'s compatibility and
  identity metadata against the verified
  archived payload, applies the same limits before export, and normalizes
  malformed compression/read failures to typed package errors. Inspection
  may parse manifest YAML as data but never imports, compiles, or executes
  packaged agent code. This changes validation only; schema-v1 package bytes
  and compatibility identity remain unchanged.
- **Evaluation-comparison-row drill-down**: "Test in Agent Lab"/"Open
  Replay" from a two-run comparison row, deferred explicitly by both
  `docs/specs/evaluation_history.md` §17 and v1.1's own changelog entry.
  Reuses the existing handlers/plumbing; internal left/right schedule ids
  resolve the exact orientation-specific cells without entering comparison
  JSON. The selected cell's own ticks, orientation, and artifact are carried
  through; changed-condition pairs require an explicit side choice, while
  ambiguous groups remain non-actionable. Side labels are neutral **Left
  (selected)**/**Right (comparison)** because picker order is not chronology.
- **Revision restore from Designer**: `RevisionBrowserDialog` gains an
  explicit **"Restore Files…"** action calling `agent_revisions.
  restore_revision`, the one capability `docs/specs/agent_revision.md` §9's
  v1.1 note left CLI-only. It keeps the CLI's safe separate default target
  and non-empty-target force gate, states that force leaves unrelated files
  in place, and requires an extra confirmation for any target inside or
  aliasing into the live `agents/` catalog. Restore is disabled while a
  Designer-owned subprocess is active, including for the remainder of a
  History session that launches an Agent Lab run. A successful live restore refreshes
  the catalog and invalidates stale validation/test evidence.
- **CLI/Designer presentation consistency**: `bytefray agents evaluations
  compare`'s human-readable output now discloses `ambiguous_duplicate_groups`,
  matching what the v1.1 Designer already showed. Its JSON contract is
  unchanged.
- **Windows packaging fixes**: `tools/agent_designer.spec`/`tools/
  replay_viewer.spec` now build the same onedir (thin-launcher-plus-loose-files)
  shape as `tools/bytefray.spec`/`tools/bytefray_cli.spec`, correcting a real,
  previously-shipped inconsistency (both specs previously baked every
  dependency into one fat `EXE` first). `tools/build_win.ps1`'s GUI smoke
  test now isolates its own `BYTEFRAY_ROOT`, waits for GUI-subsystem
  processes with `Start-Process -Wait -PassThru`, checks their actual exit
  codes, and fails closed if smoke roots cannot be removed. Build
  qualification also rejects runtime-generated `agents/` data inside any
  distributable application tree.

No Ruleset, Agent API, evaluation/result/replay-schema, agent-package-schema,
or agent-revision-identity change — see `docs/COMPATIBILITY.md`. See
`CHANGELOG.md`'s `[1.3.0]` entry for the full file-level summary.

## v1.4.0 — Platform Integrity & Scaling

**Status: shipped.** `v1.4.0` is tagged and published. This milestone cleans
and measures the stable 1.x platform without changing `bytefray-rules-1`:

- retire obsolete predecessor product/command/executable/data-root naming
  while preserving stable protocol identifiers and genuine history;
- remove only evidence-backed dead implementation and retain useful historical
  fixtures;
- establish a compact VM/Python Ruleset-v1 golden equivalence corpus before
  engine optimization;
- maintain authoritative ownership counts at the existing VM write boundary,
  eliminating duplicate full-arena territory scans in scoring/statistics;
- publish reproducible, non-CI scaling measurements and make replay-index work
  evidence-driven;
- qualify the already-existing homogeneous three-entrant VM/Python path without
  expanding pairwise tournament/evaluation methodology.

No Ruleset, Agent API, RNG, scheduler semantics, evaluation methodology,
artifact interpretation, package/revision identity, or gameplay change belongs
in v1.4. See [the audit](archive/v1/V1_4_PLATFORM_INTEGRITY.md) and
[scaling report](archive/v1/V1_4_SCALING.md).

The headless-suite total changed from 1241 to 1240 because 13 retired
predecessor-compatibility tests were removed while 12 new integrity and
Ruleset-v1 equivalence tests were added: a deliberate net reduction of one,
not a coverage regression. Release qualification re-ran the golden corpus
after the 1.4.0 identity bump and confirmed unchanged gameplay, identity,
state, statistics, and normalized replay content.

## v1.4.1 — Designer Agent-Selection Fix

**Status: shipped.** `v1.4.1` is tagged and published. This narrow patch fixes Simple and Advanced Designer
match launch when a selected agent's canonical discovery ID differs from its
display name. The shared combo contract remains ID-authoritative; Designer now
resolves that ID to the exact catalog row and accepts a display-name fallback
only when it is unambiguous. Realistic GUI coverage protects starter-shaped
IDs/displays, duplicate display names, and self-match through match-command
construction. No Ruleset, Agent API, replay/result/evaluation schema, package
schema, evaluation methodology, or gameplay behavior changed.

## v1.5.0 — Architecture Evolution Readiness

**Status: shipped.** `v1.5.0` is tagged and published. It rearranges
implementation behind the frozen Ruleset-v1 behavior: a Ruleset dispatch/
policy seam, clearer entrant identity versus execution-state separation, and
a scheduler abstraction. Under Ruleset v1 there is still exactly one
execution state per entrant, and the v1.4 equivalence corpus remained the
acceptance boundary throughout. No new gameplay, Agent API v2, multiprocess
entrant, replication, or resource semantics.

**Phase 1 (semantic reconstruction and invariant lock) is complete** on
`v1.5-development`: a full Ruleset-v1 semantic ownership map, tick-lifecycle
order, entrant-identity/execution-state field classification, deterministic-
identity dependency graph, golden-corpus coverage audit, and the durable v1.5
invariants later phases must preserve — see
[the Phase 1 baseline](archive/v1/V1_5_PHASE1_RULESET_V1_BASELINE.md). No architecture
changed in Phase 1; it added characterization coverage (Python-side scheduler
call-order tests, VM tick-lifecycle stage-order tests, and a supervised-vs-
unsupervised Python equivalence test) and is the acceptance boundary Phase 2's
Ruleset/policy dispatch work should qualify against, alongside the existing
v1.4 equivalence corpus.

**Phase 2 (scheduler abstraction) is complete** on `v1.5-development`: the
three duplicated Ruleset-v1 entrant scheduling loops (VM, unsupervised Python,
supervised Python) now share one implementation,
`battle_engine.scheduler.run_sequential_quota` — see
[the Phase 2 record](archive/v1/V1_5_PHASE2_SCHEDULER_ABSTRACTION.md). Tick lifecycle,
scoring, statistics, replay, VM-only kill attribution, termination resolution,
and every deterministic identity are unchanged; the v1.4/v1.5 Ruleset-v1
equivalence corpus shows zero golden differences. No Ruleset dispatch/registry
was introduced. This narrows what remains for a future Ruleset/policy-dispatch
phase to the dispatch seam and entrant-identity/execution-state separation
themselves, now sitting behind one shared scheduling implementation instead of
three.

**Phase 3 (Ruleset policy/dispatch seam) is complete** on `v1.5-development`:
a new `battle_engine.ruleset_policy` module pairs the frozen Ruleset-v1
identity with the Phase 2 shared scheduler behind one fail-closed resolver,
`resolve_ruleset_policy` — see
[the Phase 3 record](archive/v1/V1_5_PHASE3_RULESET_POLICY_DISPATCH.md). VM, unsupervised
Python, and supervised Python entrant scheduling now obtain
`run_sequential_quota` through that resolved policy instead of importing the
scheduler directly; runtime-kind (VM/Python) selection remains entirely
outside Ruleset policy. Only `bytefray-rules-1` resolves — any other Ruleset
ID, including the historical `evaluation-rules-1` artifact-provenance alias,
fails closed rather than silently executing as Ruleset v1. Scoring,
statistics, termination resolution, and winner resolution remain outside the
policy seam; the v1.4/v1.5 Ruleset-v1 equivalence corpus shows zero golden
differences.

**Phase 4 (termination policy centralization) is complete** on
`v1.5-development`: the three previously duplicated Ruleset-v1 match
termination decision/reason computations (VM, unsupervised Python,
supervised Python) now delegate to one implementation,
`RulesetPolicy.resolve_termination`, reached through the same Phase 3
dispatch seam already used for scheduling — see
[the Phase 4 record](archive/v1/V1_5_PHASE4_TERMINATION_POLICY.md). Each runtime still
decides *when* to check termination, at exactly the same tick-lifecycle
position as before; the policy only decides *what the answer is*, from
alive count, current tick, and the configured tick limit. Termination
precedence (alive-count-based reasons before the tick limit), exact reason
values/spelling, HALT/forfeit-only-affects-liveness semantics, and winner
resolution's runtime-specific ordering relative to termination are all
unchanged. Scoring, statistics, and winner resolution remain outside the
policy seam; the v1.4/v1.5 Ruleset-v1 equivalence corpus shows zero golden
differences.

**Phase 5 (entrant identity and execution-state separation) is complete**
on `v1.5-development`: a new `battle_engine.entrant_identity.
EntrantIdentity` type gives `match_service.MatchEntrant`, VM `agent_state.
Agent`, and `python_runtime.PythonEntrantState` one authoritative identity
object each, instead of independently storing `agent_id`/`name` as flat
fields duplicable within a class -- see
[the Phase 5 record](archive/v1/V1_5_PHASE5_ENTRANT_IDENTITY_EXECUTION_STATE.md). All
three classes keep their original names, public constructor signatures, and
read call sites unchanged via read-only `agent_id`/`name` compatibility
properties; `supervised_runtime.py`, `match.py`, `core.py`, `vm.py`,
`scoring.py`, `statistics.py`, and `telemetry.py` required zero source
changes. VM and Python execution states remain intentionally distinct
rather than unified behind a shared abstraction, Ruleset v1 continues to
create exactly one execution state per resolved entrant, and no persisted
schema, deterministic identity, entrant ordering, Python seed derivation,
or gameplay semantic changed; the v1.4/v1.5 Ruleset-v1 equivalence corpus
shows zero golden differences.

**Phase 6 (integrated architecture-equivalence qualification) is
complete** on `v1.5-development`: a qualification, not a refactor pass --
see [the Phase 6 record](archive/v1/V1_5_PHASE6_ARCHITECTURE_EQUIVALENCE.md). The
combined result of Phases 2-5 was directly verified equivalent to v1.4.1
Ruleset-v1 behavior, including running the golden corpus against the
actual v1.4.1 source tree (not merely against an unedited test file) and
confirming zero source diff since v1.4.1 in `vm.py`, `scoring.py`,
`statistics.py`, and `rules.py`. A repository-wide architecture-bypass
search found no independent scheduler/termination implementation, no
uncontrolled Ruleset resolution path, and no duplicated entrant-identity
storage. Native runtime qualification exercised real VM, unsupervised
Python, and supervised Python matches (2 and 3 entrants, non-default
scheduler quota) through both the CLI and a freshly built/installed wheel
in an isolated venv. The only production change this phase made was
correcting one stale comment; no test was added, changed, or removed. The
v1.5 architecture is qualified and frozen for release preparation.

## v1.6.0 — Evaluation Scale & Analysis

**Status: shipped.** `v1.6.0` is tagged and published. It adds bounded
local parallel evaluation, reusable evaluation presets, derived aggregate/
statistical analysis, and derived behavior-profile analytics, all fully
derived from existing evaluation artifacts with no change to Ruleset-v1,
Agent API v1, or any persisted schema. Phase 6's integrated qualification
(see below) found no release-blocking defect.

**Phase 0-1 (scale baseline) and Phase 2 (deterministic parallel
evaluation) are complete** on `v1.6-development` -- see
[V1_6_PHASE1_EVALUATION_SCALE_BASELINE.md](archive/v1/V1_6_PHASE1_EVALUATION_SCALE_BASELINE.md)
and
[V1_6_PHASE2_PARALLEL_EVALUATION.md](archive/v1/V1_6_PHASE2_PARALLEL_EVALUATION.md).
`bytefray agents evaluate --workers N` dispatches independent evaluation
cells across a bounded pool of long-lived subprocess workers; worker count
never affects `evaluation_id` or any per-cell result, only wall-clock
throughput.

**Phase 3 (reusable, reproducible evaluation presets) is complete** -- see
[V1_6_PHASE3_EVALUATION_PRESETS.md](archive/v1/V1_6_PHASE3_EVALUATION_PRESETS.md).
`bytefray agents evaluate --preset <name>` and
`bytefray agents evaluation-presets list|show|validate` let a hand-authored
`bytefray.evaluation_preset` YAML file supply default opponent/seed/ticks/
orientation values for an evaluation, with any explicit CLI flag always
overriding it; a preset is purely an input-construction convenience and
never enters `evaluation_id`'s hash or changes what an evaluation means.

**Phase 4 (aggregate & statistical analysis) is complete** -- see
[V1_6_PHASE4_EVALUATION_ANALYSIS.md](archive/v1/V1_6_PHASE4_EVALUATION_ANALYSIS.md).
Wilson-interval win-rate estimates and an exact paired candidate-vs-baseline
significance test (over discordant paired conditions, with explicit
by-opponent/by-orientation breakdowns) are now available from `agents
evaluate`, `evaluations show`/`compare`, and the Designer -- fully derived
from already-canonical evaluation data, no schema change, no ranking system.

**Phase 5 (behavior profile analytics) is complete** -- see
[V1_6_PHASE5_BEHAVIOR_ANALYSIS.md](archive/v1/V1_6_PHASE5_BEHAVIOR_ANALYSIS.md).
`agents evaluate`, `evaluations show`, and the Designer now show a
`behavior:` profile (survival, write activity, territory occupancy/
retention/spread, kill interaction) alongside Phase 4's outcome evidence,
kept structurally independent of it -- fully derived from each cell's
already-written `result.json`, no schema change, no clustering, no
composite score, no behavioral distance (deferred; see the phase record
for why).

**Phase 6 (integrated qualification) is complete** -- see
[V1_6_PHASE6_INTEGRATED_QUALIFICATION.md](archive/v1/V1_6_PHASE6_INTEGRATED_QUALIFICATION.md).
No release-blocking defect was found; two non-blocking findings (a
pre-existing `evaluations compare` fallback-grouping precision gap, and an
`evaluations show` wording inconsistency for an all-inconclusive-pairs
edge case) were disclosed rather than fixed, per the qualification
charter's scope discipline, and are queued for a future maintenance pass
rather than v1.6.0 itself.

**Deferred beyond v1.6.0, not yet committed:** evidence may still justify
larger experimental matrices and local replay indexing, if real workloads
still warrant it, plus the specific deferrals Phase 5 recorded
(replay-derived territory trajectory, write-concentration metrics,
behavioral distance) -- deliberately out of scope for Phase 5, per its own
governing prompt. Evaluation methodology and artifact compatibility must
remain explicit throughout.

## v2.0 Alpha Research — Complete

**Status: closed.** `v2.0.0-alpha.1` through `v2.0.0-alpha.11` are complete
on `v2.0-development` (`main` unchanged throughout). The alpha program
answered the principal gameplay question a first architecture/research pass
([V2_0_ALPHA_ARCHITECTURE.md](archive/v2/V2_0_ALPHA_ARCHITECTURE.md)) opened: whether a
Python-side "vulnerable core" mortality mechanic can check unrestricted
territorial expansion — close to dominant under current scoring since
v0.6.1 (see the `[0.6.1]` CHANGELOG entry) — without collapsing ordinary
play or creating a new universal strategy. Candidate semantics validated;
alpha research is now closed. See
[V2_0_ALPHA_RESEARCH_SUMMARY.md](archive/v2/V2_0_ALPHA_RESEARCH_SUMMARY.md) for the
durable synthesis of all eleven experiments, and each `V2_0_ALPHA<N>_*.md`
document for its own uncorrected evidence record. No `alpha.12` was created;
no further broad gameplay research reopens under this alpha sequence.

Major decisions this program produced, carried into beta as the starting
semantic contract (see [V2_0_BETA1_PLAN.md](archive/v2/V2_0_BETA1_PLAN.md)):

- **Vulnerable Core** (`CORE_SIZE = 8`, owns-zero capture, once-per-tick
  post-action check): validated as the candidate mechanic for Ruleset v2.
- **Core observability** (`CORE_BEACON_BYTE = 0xCE`, owner-maintained
  non-blank invariant): adopted as the candidate semantic that resolves
  alpha.10's information-asymmetry finding.
- **Territory maintenance/decay**: tested only as a contingency gate
  (alpha.11 Resolution B) and **not needed** — Resolution A passed, so the
  gate never opened; no decay mechanic exists anywhere in the codebase.
- **Scoring**: unchanged from Ruleset v1 in every weight and formula.
- **Scheduler**: retained, sequential and order-sensitive; order is an
  accepted competitive factor, and evaluation methodology must balance it.
- **Agent API v1**: retained; no Agent API v2 was needed for offense,
  reactive defense, or placement-agnostic reconnaissance anywhere in the
  program.
- **Core Tracker**: the candidate offensive reference benchmark (the
  placement-agnostic successor to the historical, now-fixture-only Core
  Seeker).
- **Multi-entrant execution**: validated as a supported engine capability
  (900+ 3-entrant matches with zero infrastructure failures), not yet a
  required product workflow.
- **Survivor-only winner eligibility** (alpha.4.1): retained — a dead
  entrant cannot win while any entrant survives.
- **Old Core Seeker**: retained as a historical characterization fixture,
  not removed.
- **Ruleset v1** (`bytefray-rules-1`): remains frozen and untouched
  throughout.

## v2.0.0-beta1 — Ruleset v2 Integration

**Status: shipped.** `v2.0.0-beta1` is tagged and published as a GitHub
prerelease. Converts the evidence-backed `bytefray-rules-2-alpha11` candidate into a
supported, compatibility-honest product ruleset. See
[V2_0_BETA1_PLAN.md](archive/v2/V2_0_BETA1_PLAN.md) for the full scope. Purpose:

- freeze the candidate gameplay semantics validated by alpha.11;
- establish the permanent `bytefray-rules-2` compatibility identity,
  distinct from every historical alpha identity — no aliasing;
- preserve Ruleset v1 and every historical alpha Ruleset identity unchanged
  and executable;
- integrate Ruleset v2 into supported execution/product boundaries;
- perform the one reference-agent cleanup alpha.11 disclosed and deferred
  (Core Tracker's self-core false-positive);
- begin first visible v2 presentation integration only after the semantic
  foundation above is complete.

Phases 1 (semantic identity), 2 (product execution integration), 3 (replay
v2 semantics), 4 (Replay Viewer HUD separation), and 5 (integrated
qualification across Windows/Linux, source/wheel/frozen builds, and
v1/v2/VM-rejection execution) are all complete on
`v2.0-beta1-development` — see
[V2_0_BETA1_PHASE5_INTEGRATED_QUALIFICATION.md](archive/v2/V2_0_BETA1_PHASE5_INTEGRATED_QUALIFICATION.md)
for the full qualification record and GO decision. Release preparation
qualified the wheel, source distribution, portable Windows build, and
Windows installer (full install/upgrade/uninstall lifecycle) against the
release-prep commit, and the `v2.0.0-beta1` tag/GitHub prerelease publish
the exact same commit. See the
[v2.0.0-beta1 release](https://github.com/libertaine/Bytefray/releases/tag/v2.0.0-beta1)
for the published assets and notes. Next planned milestone: **v2.0.0-beta2
— Evaluation & Multi-Entrant Methodology** (see below).

## v2.0.0-beta2 — Evaluation & Multi-Entrant Methodology

**Status: shipped.** `v2.0.0-beta2` is tagged and published as a GitHub
prerelease. Purpose: Ruleset-v2 evaluation methodology
(order/placement/seed balancing
per alpha.11's own requirements), scheduler/order balancing tooling,
multi-entrant evaluation/productization decisions, and core/capture metrics
as first-class evaluation outputs. See
[V2_0_BETA2_PLAN.md](archive/v2/V2_0_BETA2_PLAN.md) for the phase breakdown.

**Phase 1 (Ruleset-v2 1v1 evaluation methodology) is complete** — see
[V2_0_BETA2_PHASE1_EVALUATION_METHODOLOGY.md](archive/v2/V2_0_BETA2_PHASE1_EVALUATION_METHODOLOGY.md).
`agents evaluate` gains an explicit `--ruleset {bytefray-rules-1,
bytefray-rules-2}` selector; the historical v1 methodology is preserved
byte-for-byte when omitted. Permanent v2 methodology adds a standard,
mechanically-derived three-placement set, a standard five-seed default,
explicit scheduler-order disclosure, and capture/core evidence as a new
evaluation-output category kept structurally independent of win/loss/
score/behavior. Every gameplay-relevant dimension (Ruleset, order,
placement, seed, ticks) now enters canonical evaluation/schedule identity;
resume and comparison fail closed across any methodology change.

**Phase 2 (multi-entrant evaluation model) is complete** — see
[V2_0_BETA2_PHASE2_MULTI_ENTRANT_EVALUATION.md](archive/v2/V2_0_BETA2_PHASE2_MULTI_ENTRANT_EVALUATION.md).
A generic entrant/seat/permutation/layout model replaces 1v1-only
vocabulary where a true seat model is needed, without touching Phase 1's
pairwise identity path. Real 3-entrant evaluation ships through the
existing `agents evaluate --group` flag (reusing `candidate_id`/
`--opponents`/`--ruleset`/`--seeds` unchanged); winner semantics are fully
reused from the engine's own already-N-generic `resolve_winner`, never
reinvented. A third additive schema/identity version (6) covers group
artifacts, leaving v1 (4) and Phase 1's pairwise v2 (5) unchanged. A
genuine Phase 1 defect (a false `planned_identity_inconsistent` health
report on every 1v1-v2 artifact, caused by a stale evaluation-history
rehash check) was found and fixed during this phase's own characterization.
Multi-entrant behavior/capture aggregate analysis remains explicitly
deferred to Phase 3.

**Phase 3 (multi-entrant analysis & strategic metrics) is complete** — see
[V2_0_BETA2_PHASE3_MULTI_ENTRANT_ANALYSIS.md](archive/v2/V2_0_BETA2_PHASE3_MULTI_ENTRANT_ANALYSIS.md).
A new, entrant-symmetric analysis module (`evaluation_group_analysis.py`)
replaces the Phase 2 "deferred" placeholder in both the live CLI and
`evaluations show`: per-entrant outcome classification (winner/surviving-
non-winner/eliminated, never collapsed to a flat win/loss), score/
territory/kill metrics, capture attribution with a directed captor-to-
victim interaction matrix, and seat/layout/seed sensitivity — computed
with no candidate id as an input, so candidate-focused presentation is
provably a pure selection over an already-symmetric result. Two real
defects were found and fixed during this phase's own characterization: a
silently-fabricated "differential" for group cells (now `None`, never a
misleading number), and a capture-tick value that overstated when a
non-terminal capture happened at N >= 3 (now withheld rather than wrong,
with the underlying capture fact/attribution unaffected). Characterization
against three 3-entrant, 5-seed rosters directly re-examined Phase 2's own
"Core Tracker 2/54" finding, showing it reflected sample-size instability
rather than a fixed rate.

**Phase 4 (strategic characterization) is complete** — see
[V2_0_BETA2_PHASE4_STRATEGIC_CHARACTERIZATION.md](archive/v2/V2_0_BETA2_PHASE4_STRATEGIC_CHARACTERIZATION.md).
An 11-roster, 990-cell pre-registered corpus pointed Phase 3's analysis
instrument at real strategic questions. Headline finding: Claimer's
Phase-3 100%-win-rate result was matchup-specific, not universal — its
win rate ranges 36.7%-100% depending on roster composition, collapsing
whenever dedicated search-based offense (Core Tracker/Core Seeker) is
present, the same counter-strategy alpha.10/alpha.11 already established.
A real, reproducible kingmaking-like effect (a passive defender inheriting
33-46% of wins from a fight it never joins) and a real pairwise-vs-group
divergence (Core Tracker beats Claimer and Hunter individually but not
together) were both found and explained. A real, consistent global seat
bias (~18pp across the corpus, plausibly last-write-wins-driven) was
disclosed but does not overwhelm strategic differences and is already
neutralized per-entrant by the existing exhaustive-permutation
methodology. No engine/scheduler/scoring/agent code was changed.
**Strategic assessment: proceed with documented concerns** — no Ruleset
revision recommended before Beta2 qualification.

**Phase 4.1 (pre-qualification review remediation) is complete** — see
[V2_0_BETA2_PHASE4_1_PRE_QUALIFICATION_REMEDIATION.md](archive/v2/V2_0_BETA2_PHASE4_1_PRE_QUALIFICATION_REMEDIATION.md).
It closes five high-severity review findings, restores historical v1
schedule resume identity, documents the deliberate non-zero-start Python
match-identity transition, makes group verification/comparison/self-play
presentation truthful, and leaves stored v4/v5/v6 identity generations
unchanged.

**Phase 5 (integrated qualification) is complete** on
`v2.0-beta2-development` — see
[V2_0_BETA2_PHASE5_INTEGRATED_QUALIFICATION.md](archive/v2/V2_0_BETA2_PHASE5_INTEGRATED_QUALIFICATION.md).
Historical v1/v4, Ruleset-v2 pairwise/v5, and Ruleset-v2 group/v6
identity and resume passed; source-tree CLI/history and isolated-wheel
group workflows passed; N=3/N=4, self-play, verification, comparison, and
worker determinism passed; and the canonical qualification finished with
1,877 passed, 14 skipped, 2 deselected, clean Ruff, clean engine/client
mypy, and clean diff checks. No release blocker or strategic-corpus rerun
is required. Release preparation and publication qualified the wheel,
source distribution, portable Windows build, and Windows installer (full
install/upgrade/uninstall lifecycle) against release commit `b580ad2`; the
annotated `v2.0.0-beta2` tag and GitHub prerelease publish that exact commit.
See the
[v2.0.0-beta2 release](https://github.com/libertaine/Bytefray/releases/tag/v2.0.0-beta2)
for the published assets and notes.

## v2.0.0-beta3 — Workflow & Compatibility Stabilization

**Status: shipped.** `v2.0.0-beta3` is tagged and published as a GitHub
prerelease. The
[Beta3 product-presentation plan](archive/v2/V2_0_BETA3_PLAN.md) audits the shipped
Replay Viewer, Agent Designer, multi-entrant workflows, test seams, and GUI
resource packaging. Phase 2 now ships responsive detailed/compact entrant HUD
layouts, centered integer arena scaling that preserves ordinary requested
window dimensions, compact discoverable help, and stronger authoritative
terminal-state presentation. Phase 3 adds a compact square-icon identity
header, clearer native Quick Match hierarchy, and a real content-replacing
ready/log state whose matchup text follows the current authoritative selections.
Phase 4 adds explicit Pairwise/Group evaluation modes, a canonical
Ruleset-v2 roster/layout/seat-assignment preview, group-aware live and history
presentation, and safe drill-down capabilities without changing methodology or
artifacts. Phase 5 qualified the exact `2.0.0b3` source, wheel, frozen,
portable, installer, Beta2 upgrade, and historical-artifact release candidate.
The annotated tag publishes qualified release commit `401431b`; all five live
release assets were independently downloaded and verified hash-identical. See
the [v2.0.0-beta3 release](https://github.com/libertaine/Bytefray/releases/tag/v2.0.0-beta3)
for the published assets and notes. No gameplay, Agent API, schema, evaluation
identity, or methodology changed.

## v2.0.0-rc1 — Release Qualification

**Status: published qualification candidate.** `v2.0.0-rc1` was published as
a GitHub prerelease on August 24, 2026. RC1 freezes the exact integrated 2.0
product without new gameplay design: Ruleset-v2 direct Python play is the
recommended Designer default, Ruleset v1 remains the valid VM/blob and legacy
path, canonical Ruleset selection reaches result/replay artifacts, and Agent
Development adds read-only `agent.py`/`agent.yaml` inspection. The reorganized
README and current Windows screenshots present the same product.

The exact tagged commit `e4088d3f891d13a1668537dffa170427da475065`
passed 1,908/1,922 Windows headless tests (14 documented skips, two GUI tests
deselected), both separate GUI tests, and 1,917/1,922 Linux headless tests
(five documented skips, two GUI tests deselected), plus focused Designer,
Replay Viewer, historical-artifact, pairwise, and group workflows. Ruff and
both canonical mypy targets were clean. The wheel, source distribution,
portable Windows applications, frozen executables, and fresh/upgrade/uninstall
installer lifecycle all passed artifact-level smoke tests. Candidate and main
CI passed Python 3.10-3.13, Linux-wheel, and Windows frozen-build jobs; main also
passed the optional Linux Pygame/Designer GUI and reproducible Ubuntu pMARS
workflows. All five [published assets](https://github.com/libertaine/Bytefray/releases/tag/v2.0.0-rc1)
were independently downloaded and verified hash-identical. No RC2 milestone is
pre-created; another candidate remains evidence-driven only.

Additional beta releases beyond beta3/rc1 are evidence-driven only and are
not pre-planned.

## v2.0.0-rc2 — Corrected Release Qualification

**Status: published qualification candidate.** `v2.0.0-rc2` was published as
a GitHub prerelease on August 24, 2026. RC2 exists solely to correct RC1's
release-blocking default-placement defect: an omitted-start Ruleset-v2 direct
match (the documented default CLI/README style, and every Designer
Simple/Advanced/Development-Test path, none of which ever set a start
address) collapsed every entrant's vulnerable core onto address 0, letting
the last entrant seeded eliminate every earlier entrant before its first
action. Omitted Ruleset-v2 starts now resolve to a deterministic,
non-overlapping per-seat layout; explicit starts are preserved exactly; and
the engine fails closed before execution if a resolved Ruleset-v2 placement
still overlaps. Ruleset-v1 default placement, Ruleset-v2 gameplay semantics,
the Agent API, all schemas, and evaluation methodology are unchanged. This is
corrective product integration work, not a new gameplay design.

The exact tagged commit `e30cddd47380b18ca3a7770054ba896126ab0f87` passed the
full automated suite (1,936 passed, 14 skipped, 2 deselected) plus 195
GUI/display-backed tests, Ruff, and both canonical mypy targets clean on
Windows. The documented default `bytefray run` command, Agent Designer's
default Quick Match (via its real `RunConfig` → `build_engine_command` →
subprocess path), Development Test, a 3-entrant omitted-start match, explicit
same-address and arena-wraparound overlap rejection, and the Ruleset-v1
omitted-start control were each re-run directly against this candidate --
against the source tree, the installed wheel, and the frozen Windows
executables alike -- and matched their expected corrected/unchanged behavior.
Candidate-branch and main CI passed the Python 3.10-3.13 core matrix, the
Linux wheel build, and the Windows frozen-build job; main also passed the
optional Linux Pygame/Designer GUI and reproducible Ubuntu pMARS workflows.
The wheel, source distribution, portable Windows applications, and installer
all passed artifact-level smoke tests, including a full privileged
fresh-install/upgrade/uninstall lifecycle (`tools/smoke_after_install.ps1
-Lifecycle`) run interactively: installed application smoke, an upgrade
install over the prior RC2 install, and uninstall with user-data preservation
all passed. All five
[published assets](https://github.com/libertaine/Bytefray/releases/tag/v2.0.0-rc2)
were independently downloaded and verified hash-identical. RC3 is not
pre-planned; the expected next step is a short soak/real-use verification
period followed directly by `v2.0.0` final.

## v2.0.0 — Vulnerable Core

**Status: PUBLISHED.** `v2.0.0` was tagged and published as the stable
GitHub Release on August 24, 2026, promoting the qualified `v2.0.0-rc2`
candidate with no engine, UI, schema, or evaluation-methodology change.
Ruleset v2 (`bytefray-rules-2`) becomes a permanent, stable gameplay
identity alongside frozen Ruleset v1; status language across README,
`docs/RULES_V2.md`, and `docs/COMPATIBILITY.md` was updated from beta/RC to
stable, and package/installer version metadata was bumped to `2.0.0`.

The exact tagged commit `965d2f6bf756025a66240aa963681c2efa72130a` passed
the full automated suite (1,936 passed, 14 skipped, 2 deselected) plus 195
GUI/display-backed tests, Ruff, and both canonical mypy targets clean on
Windows — identical counts to the qualified RC2 candidate, confirming the
RC2→final delta was documentation/metadata only. The documented default
`bytefray run` command, a genuine 3-entrant omitted-start match, explicit
same-address/within-core/arena-wraparound overlap rejection, the Ruleset-v1
omitted-start control, Pairwise and Group evaluation, and Agent Designer/
Replay Viewer startup against a real v2 replay were each re-run directly
against this candidate. Candidate-branch and `main` CI passed the Python
3.10-3.13 core matrix, the Linux wheel build, the Windows frozen-build job,
the optional Linux Pygame/Designer GUI smoke, and the reproducible Ubuntu
pMARS workflow. The wheel, source distribution, and portable Windows ZIP
were each installed/extracted into a clean environment outside the source
tree and independently qualified. The full Windows installer lifecycle
passed, including a fresh install/reinstall/uninstall cycle, a real
RC2 → 2.0.0 upgrade in place, and a real v1.6.0 → 2.0.0 upgrade in place,
each preserving user-created agent data and correctly updating the reported
version. All five
[published assets](https://github.com/libertaine/Bytefray/releases/tag/v2.0.0)
were independently downloaded and verified hash-identical.

## v3 Ruleset Research — Closed

**Status: closed.** `v3-research-phase0` through `v3-research-closeout` are
complete on the `v3-research-closeout` branch lineage (`main` unchanged
throughout — the research branches were never merged). The program tested
whether the residual Ruleset-v2 strategic limitation Beta2 Phase 4
identified (dedicated search offense is the only effective counter to
blind expansion, in a narrow parameter region) could be resolved through
locality, offense/defense payoff rebalancing, or a new defensive-scoring
event. Its conclusion:

> **NO RULESET CHANGE CURRENTLY JUSTIFIED — V3 RESEARCH SHOULD CLOSE
> WITHOUT A NEW RULESET.**

Bounded locality was implemented behind an explicitly experimental,
non-stable Ruleset identity (`bytefray-rules-3-alpha1`) and rejected: it
made blind expansion the *dominant* core-capture mechanism instead of
checking it. Two successive defensive-scoring-event designs were
qualified against full-corpus evidence and both failed — the second
(a cross-tick "attack episode" event) came close, qualifying strongly at
the shipped default, but failed two robustness gates at a high, non-default
action budget for reasons independently diagnosed as a mixture of one
agent's implementation artifact and a genuine scheduler property. A
real, mechanically verified scheduler-topology effect was found and is
recorded as a research-methodology constraint, not a gameplay change.
`bytefray-rules-1` and `bytefray-rules-2` are unchanged by every phase of
this program; `AGENT_API_VERSION` was never bumped.

See [V3_RULESET_RESEARCH_SUMMARY.md](archive/v3/V3_RULESET_RESEARCH_SUMMARY.md) for
the navigable phase-by-phase index and
[V3_RESEARCH_CLOSEOUT.md](archive/v3/V3_RESEARCH_CLOSEOUT.md) for the full final
report.

## v3.0 — Product Development

**Status: PUBLISHED.** `v3.0.0` was tagged and merged to
`main` as a stable release. Bytefray
v3.0 is a **product** release
cycle, not a gameplay-semantic one: it proceeds on `bytefray-rules-2`
unchanged and focuses on presentation, agent creation, strategy analysis,
evaluation infrastructure, and distribution quality. See
[V3_PRODUCT_SCOPE.md](archive/v3/V3_PRODUCT_SCOPE.md) for the full product thesis,
compatibility freeze, phase plan, and non-goals, and
[V3_PHASE0_PRODUCT_SCOPE.md](archive/v3/V3_PHASE0_PRODUCT_SCOPE.md) for this cycle's
Phase 0 scope-freeze report.

**Phase 1 (presentation baseline & Replay Viewer branding parity) is
complete** — see
[V3_PHASE1_PRESENTATION_BASELINE.md](archive/v3/V3_PHASE1_PRESENTATION_BASELINE.md).
A baseline screenshot set across the Replay Viewer's HUD modes (detailed,
compact/5-entrant, narrow-window, terminal state) and Agent Designer's
ready/live states was captured against the real running applications, and
the Replay Viewer's header band now carries the same branding icon Agent
Designer's identity header already did, degrading silently if the shared
asset is ever unavailable. No HUD semantic, Ruleset, Agent API, or scoring
change.

**Phase 2 (agent creation & iteration workflow) is complete** — see
[V3_PHASE2_AGENT_CREATION_WORKFLOW.md](archive/v3/V3_PHASE2_AGENT_CREATION_WORKFLOW.md).
Scope was narrowed by explicit direction to six concrete priorities: a
second, self-contained "Annotated Example" scaffold template alongside the
original blank one (`bytefray agents create --template annotated`, and the
identical choice in Agent Designer's New Agent dialog) — deliberately not
a copy of a bundled starter's source, since `docs/specs/agent_scaffold.md`
already recorded why that would misrepresent a new agent's identity; a
Development-tab Reload affordance, wired into a new button and
automatically into Validate/Test, closing a read-only-preview staleness
gap that Validate/Test's own results were never actually subject to;
selectable (copyable) status/error text; a documented, evidence-based null
finding that the Designer's three broad panel-initialization exception
handlers are original defensive design, not a masked historical bug; and
real, driven before/after screenshots. Strategy-analysis presentation was
explicitly held out of scope for Phase 3. No Ruleset, Agent API, scoring,
or provenance change.

**Phase 3 (strategy analysis) is complete** — see
[V3_PHASE3_STRATEGY_ANALYSIS.md](archive/v3/V3_PHASE3_STRATEGY_ANALYSIS.md). Directed
at four questions a user should be able to answer after an evaluation
without cross-referencing separate CLI/GUI text — who won and how
convincingly, what each agent actually did, why a matchup may have favored
one side, and where to inspect the evidence — this phase audited Bytefray's
existing analytics first, then structured and surfaced that data: a
`--json` mode for `agents evaluate`, visual win-rate/confidence-interval
and behavior-profile widgets wired into both the live-run results dialog
and the evaluation-history dialog, and two disclosed v1.6 Phase 6 defects
resolved along the way. Explicitly excluded, by direction: any Elo/Glicko
or composite rating, clustering, and AI-generated strategic text. No
Ruleset, Agent API, scoring, scheduler, or artifact-schema change.

**Phase 4 (evaluation infrastructure) is complete** — see
[V3_PHASE4_EVALUATION_INFRASTRUCTURE.md](archive/v3/V3_PHASE4_EVALUATION_INFRASTRUCTURE.md).
Closed a real GUI/CLI parity gap rather than adding new evaluation
machinery: `EvaluationHistoryDialog` gained the CLI's existing
non-default-condition disclosure (arena size, action budget, kill weight,
experimental locality reach) and an "Open Evaluation Folder" action; the
Designer's Evaluate dialog gained the CLI's already-shipped `--workers`
worker-pool control (confirmed identity-inert — `evaluation_id`/
`schedule_id` are unaffected by worker count); and one GUI comparison state
that previously told the user to leave the GUI and run `evaluations show
--json` to locate a `schedule_id` now discloses that detail in place. No
evaluation-artifact delete/prune/archive capability was added — none exists
in this layer, and Phase 4 did not add one. No Ruleset, Agent API, or
schema change.

**Phase 5 (integration & distribution) qualification is complete** — see
[V3_PHASE5_INTEGRATION_DISTRIBUTION_ALPHA1.md](archive/v3/V3_PHASE5_INTEGRATION_DISTRIBUTION_ALPHA1.md).
Proves the composed Phase 0-4 product installs, launches, and runs the full
create → validate → test → evaluate → replay workflow from packaged
Windows and Python-wheel distributions, not just a source checkout — fixing
a real, previously-shipped packaging gap along the way (`tools/bytefray.spec`
and `tools/agent_designer.spec` bundled the original "blank" agent-scaffold
template but never the Phase 2 "Annotated Example" template, so the frozen
Windows builds silently lacked it). No gameplay, Ruleset, Agent API, or
scoring change; `bytefray-rules-2` ships unchanged as v3.0's active Ruleset.

**`v3.0.0-alpha2` (strategy examples & Ruleset clarity) is published** — see
[V3_ALPHA2_STRATEGY_EXAMPLES_RULESET_CLARITY.md](archive/v3/V3_ALPHA2_STRATEGY_EXAMPLES_RULESET_CLARITY.md).
Scope came from a read-only post-alpha1 product-content audit, not from a
new phase. Two bundled starters (`raider`, `sentinel`) now demonstrate
Ruleset v2's Vulnerable Core mechanic, which no existing starter engaged
with at all, derived as independently maintained product copies of frozen
research reference agents rather than as edits or re-exposures of the
benchmark artifacts. The Agent Designer's Python workflows now state and
select the Ruleset they use — Agent Development tests and pairwise
evaluation both previously inherited the CLI's Ruleset-v1 default silently
and now default to `bytefray-rules-2` — and `bytefray agents` listing marks
each entry `[Python]`/`[VM]`. The audit's rejection of a dedicated
`VM / Redcode` Designer tab was re-verified and honored. No gameplay,
Ruleset, Agent API, or schema change; the frozen v2 benchmark population
verifies with zero drift before and after.

**Phase 6 (release candidate qualification) is complete; `v3.0.0-rc1` is
published** — see
[V3_RC1_QUALIFICATION.md](archive/v3/V3_RC1_QUALIFICATION.md). v3.0 is treated as
feature-complete as of this phase: qualification re-ran the full test
suites, Ruff, both canonical mypy targets, and the frozen-benchmark
verification (9/9, zero drift, before and after), re-verified Ruleset v1/v2/
VM/Redcode compatibility with no semantic change, and rebuilt and
re-qualified the Windows installer, Windows portable ZIP, wheel, and sdist
at the `3.0.0rc1` identity. No new agent, gameplay mechanic, Ruleset
control, replay feature, evaluation metric, or Designer tab was added. Two
known, previously-disclosed gaps remain and are recorded rather than
fabricated: the installer's admin-elevated install/uninstall lifecycle
still needs a session with interactive UAC approval, and Linux GUI
(visible/input) qualification remains unexercised beyond the existing
headless Linux CI and Xvfb startup-smoke workflow — neither is treated as a
release blocker, consistent with alpha1/alpha2 precedent. RC1 stays on
`v3.0-development`; per prior Bytefray release precedent, it is not merged
to `main` until final `v3.0.0`.

**`v3.0.0-rc2` is published** — see
[V3_RC1_DEFAULT_RULESET_DEFECT.md](archive/v3/V3_RC1_DEFAULT_RULESET_DEFECT.md). Found
after RC1 was tagged: an omitted CLI `--ruleset` resolved to Ruleset v1 for
Python-only matches, while Agent Designer already defaulted to Ruleset v2 —
a new user got materially different gameplay (no vulnerable-core capture
available) from the same nominal CLI/GUI action. Corrected with a shared,
runtime-kind-aware resolver (`battle_engine.ruleset_policy.
resolve_omitted_ruleset_id`) that every product CLI entry point now calls;
explicit `--ruleset` selections, VM/blob convenience, mixed-runtime
rejection, Redcode/pMARS isolation, and evaluation/tournament resume safety
are all unchanged. No engine, gameplay-rules, or schema change. Full
default suite (2375 passed), GUI suite (226 passed), frozen benchmark (9/9,
zero drift), Ruff, and both canonical mypy gates all re-verified green; CI
green on the exact candidate commit; a frozen-executable Ruleset matrix and
a live evaluation/tournament resume-safety demonstration both passed. RC2
stayed on `v3.0-development`, not merged to `main`, until promoted below.

## v3.0.0 — Product and Presentation

**Status: PUBLISHED.** `v3.0.0` was tagged and published as the stable
GitHub Release on August 30, 2026, promoting the qualified `v3.0.0-rc2`
candidate to the stable 3.0 line with no engine, UI, schema, or
evaluation-methodology change since RC2 — a version/documentation-only
release. `bytefray-rules-2` becomes v3.0's permanent active gameplay
identity (unchanged since `v2.0.0`); Agent API v1, `bytefray-rules-1`/
VM-blob compatibility, and Redcode/pMARS external interoperability are all
unchanged.

The exact tagged commit `dbc38e79e1e9c1ac033d21cdb60f85edb8f042a1` passed CI
green (all six jobs: Python 3.10-3.13 core matrix, Linux wheel build,
Windows frozen-build) on `v3.0-development` before `v3.0-development` was
fast-forward merged into `main` at that identical commit — `main` had
received zero prior v3.0 commits, so the merge was a clean fast-forward
with no divergent history to reconcile. The wheel and sdist were rebuilt
and reinstalled into a clean venv (`bytefray --version` reports `Bytefray
3.0.0`) and validated with `tools/check_wheel.py`; the Windows frozen build
was rebuilt (`bytefray.exe --version` reports `3.0.0`) and re-passed the
full 10-check omitted/explicit Ruleset matrix against the frozen
executable, including the `raider`-vs-`claimer` core-capture reproduction;
the Windows installer and portable ZIP were rebuilt at `3.0.0`. All five
[published assets](https://github.com/libertaine/Bytefray/releases/tag/v3.0.0)
were independently downloaded and verified hash-identical to the locally
built artifacts. No RC2→3.0.0 software delta exists beyond version
metadata and documentation — RC2's own full qualification (default suite
2375 passed, GUI suite 226 passed, frozen benchmark 9/9 zero drift, Ruff
and both mypy gates clean) therefore applies unchanged to this release.

See [V3_RC1_QUALIFICATION.md](archive/v3/V3_RC1_QUALIFICATION.md) for the RC1
qualification record and [V3_RC1_DEFAULT_RULESET_DEFECT.md](archive/v3/V3_RC1_DEFAULT_RULESET_DEFECT.md)
for the RC2 defect fix and its own qualification pass — together they
cover the full v3.0.0 release. `v3.0.0-alpha1`, `v3.0.0-alpha2`,
`v3.0.0-rc1`, and `v3.0.0-rc2` remain published, immutable prereleases;
none was moved, retagged, or rewritten by this promotion.

## v4.0 — Product Development

**v4.0.0-alpha1** (the spatial multi-process update) published August 31,
2026 — see [V4_0_0_ALPHA1_RELEASE_REPORT.md](releases/V4_0_0_ALPHA1_RELEASE_REPORT.md).

### v4.0.0-alpha2 — Seeded Placement & Process Fairness

**Published September 1, 2026.** Adds a second v4 Ruleset
identity, `bytefray-rules-4-alpha2`, differing from `bytefray-rules-4-alpha1`
in exactly two gameplay semantics that the Phase 4 controlled gameplay study
(~36,000 matches) identified as accidental rather than designed:
seed-derived minimum-separated core placement (replacing the fixed
evenly-spread seat layout) and round-robin intra-entrant process selection
(replacing earliest-declared-process priority). Agent API v2, replay schema
4, `Q=8`, core size, reach legality, the `K=2` rotating entrant scheduler,
disruption, and quota redistribution are all unchanged; `bytefray-rules-4-alpha1`
remains unchanged and explicitly selectable everywhere a Ruleset can be
named.

### v4.0.0-alpha3 — Spectator Intelligence, Perspective Cam, & Fight Night

**Status: QUALIFIED, release candidate.** Adds the complete v4 spectator
presentation pipeline across the replay viewer and CLI:

* **Perspective Cam**: First-person entrant perspective replay mode (`V`/`P`
  cycle, `1`–`9` direct selection) rendering only what an entrant has a basis
  to know under Agent API v2 (own core base, own process anchors with reach
  radii, anonymous CURRENT gold radar contacts, and anonymous STALE ghosted
  contacts with tick age).
* **Perspective-Safe HUD**: Persistent opponent cards redact lifecycle state
  to `UNKNOWN` and core/score/territory/kills to `?` placeholders during live
  viewing, revealing canonical values at the match terminal tick. Reactive
  core-capture callouts suppress opponent-vs-opponent eliminations.
* **Spectator Director**: Deterministic dynamic playback pacing (`G` toggle)
  cruising through quiet exploration ticks and decelerating/holding during
  key combat events.
* **Fight Night Presentation**: Compact factual event ribbon (`N` toggle) in
  the arena letterbox gutter with 2-, 3-, and 4-entrant layouts.
* **Non-Intrusive Design**: Pure fallback to Broadcast mode when no trace is
  supplied; $O(1)$ per-frame playback via `PerspectiveCursor`; canonical
  simulation rulesets and Agent API v2 remain 100% frozen.
* **Candidate Phase 9 (Future/Exploratory)**: Color Commentator commentary
  generation (independent research built on top of the qualified spectator
  foundation).

### v4.0.0-alpha4 — Designer Spectator Integration

Focused distribution follow-up to alpha3. The published alpha3 assets were
built before the Designer wiring landed, so Simple/Advanced v4 matches did
not yet produce the trace that Perspective Cam, Spectator Director, and
Fight Night depend on. Alpha4 corrects that: v4 matches launched from the
Designer's Simple or Advanced tabs now automatically record a sibling
`trace.jsonl`, and `bytefray run --trace PATH` is available for explicit CLI
recording. No gameplay Ruleset, Agent API, replay schema, or trace schema
identity changed; historical Ruleset v1/v2 Designer matches remain
replay-only.

### v4.0.0-rc1 — Release Candidate

**Status: published prerelease; superseded by v4.0.0-rc2 below.** The first
v4.0 release candidate, published September 4, 2026 — see
[CHANGELOG.md](../CHANGELOG.md#400-rc1---2026-09-03) and the RC-path
qualification reports under [docs/archive/v4/](archive/v4/). Promotes
`bytefray-rules-4` to the permanent, stable v4 gameplay Ruleset (proven
equivalent to `bytefray-rules-4-alpha2` by a release-blocking
replay-equivalence corpus, not merely declared); an omitted `--ruleset` for
an Agent API v2 roster now resolves to it by default across every product
surface. Adds the seeded-placement evaluation methodology (schema 7,
`ruleset_v4_seeded_placements`). No new gameplay mechanic, Agent API
redesign, or replay schema bump over alpha4 — RC1 is packaging and
distribution qualification of already-qualified source, independently
qualified on both Windows and native-Wayland Linux. Historical
`bytefray-rules-4-alpha1`/`-alpha2` remain unchanged and explicitly
selectable.

### v4.0.0-rc2 — Release Candidate

**Status: published prerelease; superseded by v4.0.0 final below.** The second
v4.0 release candidate — see
[CHANGELOG.md](../CHANGELOG.md#400-rc2---2026-09-07) and the RC-path
qualification reports under [docs/archive/v4/](archive/v4/). Adds a
self-contained Linux binary distribution built and qualified on an official
Ubuntu 24.04 baseline (byte-for-byte verified, unrebuilt, on Ubuntu 26.04;
measured maximum requirement `GLIBC_2.38`), migrates the replay/GUI
dependency from classic Pygame to pygame-ce, formally qualifies Python
3.14, and bundles the `V4 Quorum` (Advanced Example) agent. No new gameplay
mechanic, Agent API redesign, Ruleset change, or replay schema bump over
RC1 — `bytefray-rules-4` remains unchanged.

## v4.0.0 — Spatial Multi-Process Platform & Spectator Intelligence

**Status: shipped September 8, 2026.** `v4.0.0` promotes the
qualified `v4.0.0-rc2` post-UX candidate to the stable 4.0 line with no
engine, schema, or evaluation-methodology change since RC2 — a version/
documentation-only release. `bytefray-rules-4` becomes v4.0's permanent
active gameplay identity (Agent API v2, movable process anchors, bounded
reach, seeded placement, round-robin process selection); the spectator
presentation pipeline (Perspective Cam, Spectator Director, Fight Night) is
fully integrated; Agent Designer provides Ruleset-first Advanced configuration
with two- or three-agent matches; and the distribution matrix includes
Windows AMD64 installer, portable ZIP, self-contained Linux archive (Ubuntu
24.04 baseline), and pure Python wheel/sdist supporting Python 3.10–3.14.
Agent API v1, Ruleset v1/v2 compatibility, and pMARS external interoperability
are all preserved.

See [V4_RC2_POST_UX_WINDOWS_QUALIFICATION.md](archive/v4/V4_RC2_POST_UX_WINDOWS_QUALIFICATION.md)
and [V4_RC2_POST_UX_LINUX_PACKAGED_QUALIFICATION.md](archive/v4/V4_RC2_POST_UX_LINUX_PACKAGED_QUALIFICATION.md)
for the candidate qualification records. `v4.0.0-alpha1` through `-alpha4`,
`v4.0.0-rc1`, and `v4.0.0-rc2` remain published, immutable prereleases; none
was moved, retagged, or rewritten by this promotion.

## v5.0.0 — Agent Authoring, Replay History & Desktop Experience

**Status: published September 15, 2026.** `v5.0.0` promotes the qualified
`5.0.0-rc1` candidate to the stable 5.0 release line with no gameplay, Agent API,
or wire-schema change since RC1. Bytefray 5.0 finalizes the agent-authoring,
parameterization, and desktop experience atop the immutable `bytefray-rules-4`
gameplay core and Agent API v2:

* **Global Replay History Subsystem:** Global Replay History browser
  (`History → Replay History…` in Agent Designer) powered by a lightweight
  SQLite discovery index (`battle_engine.replay_history`), providing automatic
  discovery of recorded match and evaluation replays, result indexing, real-time
  search/filtering, and direct Replay Viewer launch.
* **Complete Tournament UX Workflow:** End-to-end Configure → Run Tournament →
  See Results → Browse Matches → View Replay loop in Agent Designer, with atomic
  `tournament.json` checkpoints, full standings display, and per-match result
  and replay inspection.
* **Unified Result-Backed Replay Integrity Preflight:** Comprehensive validation
  applied consistently across Simple/Advanced matches, Development Test, Tournament
  History, and Evaluation drill-downs before launching the viewer.
* **Agent Authoring & Parameterization:** Multi-process agent parameterization,
  reusable starter agents (`v5_dual_team`), parameter validation in Designer,
  and exact normalized rational conversion for process share declarations
  (resolving floating-point share validation discrepancies).
* **Cross-Platform Quality & Polish:** Canonical replay newline normalization
  across Windows and Linux, verified native Linux Wayland display support,
  desktop accessibility baseline, and streamlined menu/command organization.

See [`docs/archive/v5/`](archive/v5/) for the complete V5 development, research,
and qualification archive, including
[`V5_0_0_PUBLICATION.md`](archive/v5/V5_0_0_PUBLICATION.md) and
[`V5_FINAL_ARTIFACT_REBUILD_AND_CROSS_PLATFORM_REQUALIFICATION.md`](archive/v5/V5_FINAL_ARTIFACT_REBUILD_AND_CROSS_PLATFORM_REQUALIFICATION.md).

## Historical planning note retained from earlier roadmaps

The paragraph below is retained as historical context from the early 1.0 era,
not as a current V6 commitment:

> Substantial work was intentionally kept out of the required v1.0 scope:
> accessible agent-authoring (a small, deterministic DSL compiling to the
> Agent API), richer evaluation and statistical analysis, evaluation
> performance/scaling, and deeper simulation/combat research (arena-size
> effects, multipronged/multi-process entrants, replication, and any future
> ruleset that would require its own compatibility identity separate from
> 1.0's).

Much of this early roadmap has since been realized across v1.x through v5.0
(e.g., parallel evaluation, evaluation presets, behavioral profiling, Ruleset 2
vulnerable core, Ruleset 4 multi-process platform, spectator replay pipeline,
and Replay History). For currently open candidates and long-range research
questions, see [FUTURE_PLANS.md](FUTURE_PLANS.md).
