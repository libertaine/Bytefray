# Bytefray — AGENT-R0-N: Creative Combat Personalities Report

**Date:** 2026-11-29  
**Research Branch:** `research/agent-r0-neon` (isolated worktree from tag `v6.0.0-alpha.2`, commit `c27bd53`)  
**Engine & Ruleset Baseline:** Bytefray `6.0.0-alpha.2` · Active Sensing (`bytefray-rules-6-alpha1`)  
**Spectator Baseline:** Bytefray Spectator `0.1.0-alpha.2` (`libertaine/Bytefray-Spectator` `9ac26a018b8a5a66087d58f139f4b54b7eb70678`)  
**Status:** Complete & committed on isolated research branch — **awaiting human Spectator evaluation and owner approval before any production integration.**

---

## Executive Summary

Under Bytefray `6.0.0-alpha.2`, the Active Sensing ruleset (`bytefray-rules-6-alpha1`) and Bytefray Spectator (`0.1.0-alpha.2`) are mature enough to showcase radically different combat personalities rather than variations on a single search-and-destroy loop. Currently, the bundled roster ships three single-mechanic teaching starters (`v6_window_scout`, `v6_watchful_keeper`, `v6_roaming_reacquirer`) and one general-purpose sparring opponent (`v6_practice_hunter`).

This research designs, implements, tests, and experimentally qualifies **three original, mechanistically distinct Active Sensing combat personalities** without modifying the engine, ruleset, existing starter agents, frozen research artifacts, or Spectator:

1. **Mirage Weaver (`v6_mirage_weaver`) — Phantom & Decoy Trickster:** Exploits Active Sensing's anonymous `SENSE` fog of war by weaving gleaming 8-cell `0xCE` fake-core mirages far from home, hiding its defender on distant shadow perches (`±44..±54` cells off-core), and launching wide flicker-step ambushes with Guard-Lock disruption and decoy flank convergence.
2. **Pyre Berserker (`v6_pyre_berserker`) — All-In Twin-Jaw Blitz:** Commits 100% of its `Q=8` action budget to two symmetrical shock strikers (`fury_lance` and `rage_blade`), abandoning its own core on tick 1 (`0.00` core recoveries across 120 competitive games) to clamp onto prey from opposing flanks with an un-stunnable 8-action/tick double-hammer siege that turns enemy disruption against itself via engine quota redistribution.
3. **Lattice Architect (`v6_lattice_architect`) — Territorial Web & Coordinated Siege:** Plays matches in two theatrical acts—first constructing a glowing citadel curtain and twin clockwise/counter-clockwise geometric pylon wings while sweeping a `±48`-cell counter-battery perimeter, then pivoting into a synchronized Spotter (`lattice_probe`) + Artillery (`siege_lance`) annexation siege with emergency Citadel Lockdown comebacks.

### Key Experimental Highlights (822 Structured Matches + 10 Verified Spectator Packages)

- **Higher Entertainment Than the Official Sparring Baseline:** Across 240 paired-seat 512-cell competitive matches, all three new candidates outperform `v6_practice_hunter` (`54.73` mean composite entertainment score): **Mirage Weaver ranks #1 (`78.03`)**, **Lattice Architect ranks #2 (`77.25`)**, and **Pyre Berserker ranks #3 (`59.20`)**.
- **Emergent Non-Transitive Rock-Paper-Scissors:** No single agent dominates every matchup or arena size. On the standard 512-cell ring:
  - `Pyre Berserker` beats `Practice Hunter` (`67.5%` vs `25.0%`, plus `3` simultaneous double-KOs),
  - `Practice Hunter` beats `Lattice Architect` (`67.5%` vs `30.0%`), and
  - `Lattice Architect` beats `Pyre Berserker` (`87.5%` vs `10.0%`).
  On the compact 256-cell ring, `Mirage Weaver` edges `Pyre Berserker` (`45.0%` vs `40.0%`), `Pyre Berserker` splits evenly with `Lattice Architect` (`50.0%` vs `50.0%`), and `Lattice Architect` controls `Mirage Weaver` (`85.0%` vs `15.0%`).
- **Dramatic Comebacks, Photo Finishes, & Double-KOs:** `Lattice Architect` achieves a `54.2%` base-race rate and `25.8%` photo-finish rate with `0.0%` stagnation on 512-cell matches; `Mirage Weaver` averages `18.06` unique anchors and `30.43` off-core `0xCE` decoy writes per match; `Pyre Berserker` produces `25.0%` photo-finishes and `4` simultaneous mutual annihilations (`all_agents_dead`) in 512-cell play.
- **Candid Limitation Found & Documented:** On symmetric antipodal starts (`opposite_256` on 512 arena), `v6_mirage_weaver` vs `v6_pyre_berserker` enters an extended mid-ring disruption/decoy chasing loop (`11/20` matches reaching `tick_limit`, averaging `300.65` disruptions). This is documented in full along with a targeted fix candidate for post-review iteration.
- **Full Technical Qualification:** All 3 candidates pass `bytefray agents validate`, `bytefray agents test`, `34/34` dedicated automated tests (`engine/tests/test_agent_r0_neon_candidates.py`), byte-identical replay determinism, Ruff, Mypy, and `10/10` end-to-end `bytefray-spectator.exe --check` validations.

---

## 1. Phase 1 — Battlefield & Presentation Baseline

### 1.1 Active Sensing (`bytefray-rules-6-alpha1`) Combat Physics

Reviewing `engine/src/battle_engine/ruleset_policy.py`, `process_runtime.py`, `agent_api.py`, `scoring.py`, and `docs/AGENT_API_V2.md` establishes the exact mechanical constraints that govern entertaining play under `6.0.0-alpha.2`:

| Mechanic | Exact `bytefray-rules-6-alpha1` Rule | Tactical & Entertainment Implication |
| :--- | :--- | :--- |
| **Action Budget** | `Q = 8` actions/tick split across `1..4` declared processes by `share`. | Splitting into 2–3 specialized roles enables simultaneous deception, defense, and flanking—unlike single-unit scripts. |
| **Active Sensing** | Passive detection is disabled (`detection_radius = None`). `SENSE(target)` within `reach` reports all live enemy anchors `p` with circular distance `d(p, target) <= 27` (`ACTIVE_SENSING_HALF_WIDTH = 27`, a **55-cell window**). | `SENSE` reveals **anonymous addresses only**—never process IDs, roles, or core coordinates. This makes decoy positioning, off-core perches, and flicker-stepping mechanically meaningful. |
| **Movement & Reach** | `MOVE(delta)` steps up to `±64` cells; `READ`/`WRITE`/`SENSE` operate within declared process `reach` (clamped `< arena/2`). | Long reach (`64..96`) creates sniper standoffs and counter-battery coverage; full-stride `±64` leaps enable dramatic retreats and pincer encirclements. |
| **Disruption (`D=1`)** | Any `WRITE` landing directly on a live enemy process anchor cancels that process's actions for the next tick (`last_callback_tick` gap `>= 2`). | Critically, the engine **redistributes a disrupted process's quota slots to surviving undisrupted teammates on the same tick**! Multi-striker teams become naturally resistant to single-target stuns. |
| **Core Victory (`K=8`)** | Each agent owns an 8-cell contiguous core (`own_core_base .. +7`). Losing all 8 cells simultaneously eliminates the agent (`last_agent_standing` or simultaneous `all_agents_dead`). | Because `v6_practice_hunter` hammers cores from standoff 64 with 6 actions/tick (`0.75` share), passive 2-action `READ→WRITE` wardens collapse (`1 repair/tick` vs `6 hits/tick`). Viable defense requires **hiding the core**, **wide counter-battery disruption**, or **Lockdown Refresh** bursts. |
| **Observation Hygiene** | Strict `MatchContextV2` + `ObservationV2`. No hidden enemy state, no `context.seed` placement peeking, no external I/O, deterministic `context.rng`. | All intelligence must flow strictly from delivered `previous_sense_anchors`, `previous_read_owner`/`value`, `previous_action_applied`, and callback-gap disruption inference. |

### 1.2 Existing Sample Roster & The Entertainment Gap

| Bundled Starter (`STARTER_AGENT_NAMES`) | Role | Behavioral Summary |
| :--- | :--- | :--- |
| `v6_window_scout` | Teaching starter | Single-process `SENSE` sweep + contact pursuit. |
| `v6_watchful_keeper` | Teaching starter | Stationary core auditor/repairer + short-range threat response. |
| `v6_roaming_reacquirer` | Teaching starter | Mobile core-seeker that reacquires lost sensing tracks. |
| `v6_practice_hunter` | Practice opponent | 2-process (`hunter` 75% R128, `keeper` 25% R32) efficient search-and-siege sparring partner; median 6-tick battles, low mobility (`2.88` unique anchors). |

**The Gap:** None of the four bundled agents exploits **information warfare / decoy cores**, **high-risk twin-flank blitzes**, or **multi-act territorial empire-building and counter-battery sieges**. Matches against `v6_practice_hunter` are crisp but brief (`median 6.0` ticks, `mean 11.52` ticks) with minimal spatial storytelling.

### 1.3 Discovery, Manifest & Spectator Readability Conventions

- **Runtime Catalog Discovery:** Placing candidates under `agents/<name>/` allows automatic discovery by `battle_engine.agents.discover_agents`, `app.services.agent_catalog.AgentCatalog`, `bytefray agents validate`, `bytefray agents test`, and Agent Designer—without modifying `STARTER_AGENT_NAMES` or failing `test_check_wheel.py`.
- **Drop-In Starter Compatibility:** All three `agent.yaml` manifests are formatted as **strict JSON** (valid YAML 1.2) matching `battle_engine.starters._validate_starter`, declare `capabilities: {"version": 1, "required": ["sense"]}`, and include 3 tuned presets where `standard` matches schema defaults.
- **Organic Spectator `0.1.0-alpha.2` Readability (Zero Spectator Dependencies):** Inspecting `Bytefray-Spectator/scripts/broadcast_telemetry.gd` confirms that Spectator assigns distinct vessel silhouettes purely from standard English role keywords in process IDs (`scout`/`probe` → recon chevron, `blade`/`lance` → twin-fin striker spearhead, `warden` → hexagonal shield) and strips leading `v6_` prefixes into clean broadcast callsigns (`MIRAGE WEAVER`, `PYRE BERSERKER`, `LATTICE ARCHITECT`). Choosing evocative unit names makes each squad instantly legible in Spectator without a single Spectator-specific import or hook.

---

## 2. Phase 2 & 3 — Candidate Agent Designs & Tactical Summaries

### 2.1 Architectural Comparison Matrix

| Dimension | `v6_mirage_weaver` | `v6_pyre_berserker` | `v6_lattice_architect` |
| :--- | :--- | :--- | :--- |
| **Display Name** | Mirage Weaver (Phantom Decoy) | Pyre Berserker (Twin-Jaw Blitz) | Lattice Architect (Territorial Siege) |
| **Archetype** | Phantom / Information Warfare | Berserker / High-Risk Blitz | Architect / Territorial Siege |
| **Unit Roster (Share / Reach / Spectator Icon)** | `decoy_scout` (25% / R48 / Recon)<br>`phantom_blade` (50% / R80 / Striker)<br>`veil_warden` (25% / R64 / Warden) | `fury_lance` (50% / R84 / Striker)<br>`rage_blade` (50% / R84 / Striker) | `citadel_warden` (25% / R72 / Warden)<br>`lattice_probe` (37.5% / R64 / Recon)<br>`siege_lance` (37.5% / R96 / Striker) |
| **Home Core Defense** | **Hidden Shadow Perches (`±44..±54`)** + Phantom Lockdown + Counter-Disrupt | **Zero Garrison (`0.00` recoveries)** — pure base-race lethality | **Armored Bastion (`-16..+30`)** + Wide `±48` Counter-Battery + Lockdown + Lance Recall |
| **Signature Mechanic** | Contiguous `0xCE` fake-core mirages, flicker-step angle blinking, Shadow-Snap ambush | Opposite-arc tick-1 lunge, Blood Target double-flank, un-stunnable 8-action/tick double-hammer | Twin geometric pylon wings + citadel curtain → Act II Spotter + Artillery Core Annexation |
| **Configurable Parameters** | `flicker_cadence` (3), `mirage_cluster_size` (8), `veil_scan_interval` (4) | `flank_standoff` (22), `disrupt_cadence` (5), `warpath_marks` (`true`) | `rib_width` (5), `curtain_radius` (18), `citadel_scan_interval` (4) |
| **Presets** | `standard`, `hyper_flicker`, `grand_illusion` | `standard`, `all_out_blitz`, `shock_and_disrupt` | `standard`, `grand_citadel`, `expeditionary` |
| **Spectator Signature** | Flashing phantom islands, darting chevrons, blinking strikers, hidden core baiting | Two crimson-tempo spearheads exploding apart then slamming shut like jaws | Symmetrical glowing rib-cage empire expanding across the ring before coordinated siege |

---

### 2.2 Candidate 1: Mirage Weaver (`v6_mirage_weaver`)

- **Files:** [`agents/v6_mirage_weaver/agent.py`](agents/v6_mirage_weaver/agent.py) · [`agents/v6_mirage_weaver/agent.yaml`](agents/v6_mirage_weaver/agent.yaml)
- **Combat Philosophy:** Active Sensing hides who is who and where cores sit. Mirage Weaver turns that opacity into an active illusion engine—manufacturing fake cores to waste enemy tempo while concealing its real core behind an off-center shadow warden.
- **Tactical Architecture:**
  - **`decoy_scout` (25%, R48):** Vaults away from home on tick 1 (`±64`), claims distant empty sectors, and paints contiguous 8-cell `0xCE` (matching the engine's core marker byte!) "mirage cores" while pinging radar sweeps. If an enemy approaches or fires at an illusion, `decoy_scout` vanishes with a full-stride leap to a new sector and broadcasts the pursuer's anchor to `phantom_blade`. Once `phantom_blade` locks a real enemy core, `decoy_scout` executes a **Shadow-Snap Ambush**, warping to the opposite flank to snipe defenders and pile onto the enemy core.
  - **`phantom_blade` (50%, R80):** Sweeps the opposite hemisphere with stride-7 probes (falling back to gap-free stride-8 sweeps against roamers). Upon locking an enemy core, it alternates **Guard-Lock disruption** (silencing nearby defenders at tick start using a 2-tick expiring `pinned_guard` track) with **Flicker-Step strikes**—firing `flicker_cadence` shots (`3` default) before blinking across wide firing angles (`-54, +54, -36, +36, -62, +62`) to dodge counter-battery.
  - **`veil_warden` (25%, R64):** Immediately vacates `own_core_base` to distant shadow perches (`-44, +48, -50, +54`)—far enough that enemies probing around the warden find empty space, yet still within `64` reach of all 8 core cells. When breached, it drops into **Phantom Lockdown** (rapid multi-cell core refresh + intruder `SENSE`/disruption) before hopping to the opposite shadow perch.
- **Strengths:** Highest overall Spectator entertainment (`78.03`), extreme spatial mobility (`18.06` unique anchors/match), dramatic core recoveries (`1.82` avg; up to `11` in a single upset), strong performance on 256-cell rings vs Pyre Berserker (`45%` vs `40%`) and 1024-cell giant rings vs Practice Hunter (`40%`) and Lattice Architect (capable of upsetting a 156-cell empire untouched!).
- **Honest Weaknesses:** Lowest headline 512-cell win rate (`20.8%`) because `25%` of its quota is invested in theater (`decoy_scout`) rather than raw DPS; Lattice Architect's systematic gap-free stride-8 territory sweeps eventually uncover the real core despite illusions (`7.5%` on 512); symmetric `opposite_256` starts vs Pyre Berserker can trap `decoy_scout` and the berserkers in a high-disruption stalemate.

---

### 2.3 Candidate 2: Pyre Berserker (`v6_pyre_berserker`)

- **Files:** [`agents/v6_pyre_berserker/agent.py`](agents/v6_pyre_berserker/agent.py) · [`agents/v6_pyre_berserker/agent.yaml`](agents/v6_pyre_berserker/agent.yaml)
- **Combat Philosophy:** Why spend actions guarding an 8-cell core when two symmetrical strikers operating at 100% offensive allocation can erase the enemy core before a fortress comes online?
- **Tactical Architecture:**
  - **Twin-Arc Blitz (`fury_lance` 50% R84, `rage_blade` 50% R84):** On tick 1, both spearheads abandon `own_core_base` in opposite directions (`+64` and `-64`), chaining forward `SENSE` pulses with `±64` lunges and optional scorched `0xFB` warpath marks (`warpath_marks`).
  - **Blood Target Convergence & Split-Jaw Anti-Roamer Mode:** The instant either striker senses a contact or reads an enemy cell, both jaws snap to opposing flanks (`-flank_standoff` and `+flank_standoff`, default `±22`) to triangulate the core. If the opponent kites away from its core (`empty_roams >= 2`), the jaws automatically **split**: `fury_lance` chases contacts while `rage_blade` executes an uninterrupted gap-free stride-8 ring hunt.
  - **Un-stunnable 8-Action/Tick Double-Hammer Siege:** Once locked on a real core, `fury_lance` writes ascending (`0 → 7`) while `rage_blade` writes descending (`7 → 0`) from separate flanking anchors, with periodic `disrupt_cadence` defender sweeps and recoil jitter on disruption. If an enemy defender stuns one jaw, **Active Sensing quota redistribution funnels all 8 actions/tick to its undisrupted twin**, keeping siege DPS relentless.
  - **Decoy Scorch Escape:** Periodic verification `READ`s detect uncontested fake cores (`verify_clean >= 2` without resistance), scorching those addresses and vaulting away so the berserkers break out of simple decoys.
- **Strengths:** Crushes the official sparring partner `v6_practice_hunter` across every arena size (**`67.5%` on 512, `70.0%` on 256, `80.0%` on 1024**!), dominates `v6_mirage_weaver` on 512 (`62.5%` vs `20.0%`), delivers electrifying razor-thin photo finishes (`25.0%` rate) and simultaneous double-KOs (`4` in 512 play), and is immediately readable in Spectator within 2 ticks.
- **Honest Weaknesses:** **True glass cannon (`0.00` core recoveries across 120 games).** Any opponent with wide counter-battery that survives the first frenzy—especially `v6_lattice_architect` (`10.0%` on 512, `5.0%` on 1024)—turns Pyre's unguarded core into a fatal liability. Very short median match length vs Practice Hunter (`6.0` ticks).

---

### 2.4 Candidate 3: Lattice Architect (`v6_lattice_architect`)

- **Files:** [`agents/v6_lattice_architect/agent.py`](agents/v6_lattice_architect/agent.py) · [`agents/v6_lattice_architect/agent.yaml`](agents/v6_lattice_architect/agent.yaml)
- **Combat Philosophy:** Treat the memory ring as architecture. Claim legible geometric territory, defend home with wide counter-battery rather than sitting passively on the core, and convert territorial sightings into a coordinated combined-arms siege.
- **Tactical Architecture:**
  - **Act I — Imperial Infrastructure:**
    - `citadel_warden` (25%, R72) holds armored off-core bastion posts (`-16, +24, -22, +30`), audits core integrity, sweeps a **±48-cell counter-battery watch arc** (`0, +48, -48, +24, -24`) to disrupt approaching siegers before they finish a volley, paints a glowing `curtain_radius` (`18` default) citadel perimeter when calm, and enters **Citadel Lockdown** (rapid core refresh + counter-snipes) on any breach.
    - `lattice_probe` (37.5%, R64) and `siege_lance` (37.5%, R96) expand in **mirror clockwise and counter-clockwise arcs** in 32-cell steps, painting luminous `rib_width`-cell (`5` default) geometric pylon ribs interspersed with gap-free stride-8 `READ` surveys and forward `SENSE` fans.
  - **Act II — Spotter + Artillery Coordinated Siege:**
    - The instant either surveyor verifies an enemy stronghold, `lattice_probe` transitions to **Spotter** (pinning and stunning defenders around the target with `SENSE` + precision disruption `WRITE`s) while `siege_lance` closes to standoff artillery range (`reach 96`) for interleaved Core Annexation (`0, 4, 1, 5, 2, 6, 3, 7`), with decoy-scorch escape if an island proves uncontested.
    - **Emergency Citadel Recall:** If `citadel_warden` enters Lockdown under heavy assault before an enemy stronghold is locked, `siege_lance` recalls home to counter-disrupt the intruder and salvage the citadel.
- **Strengths:** Highest competitive win rate (`70.0%` across 120 competitive 512-cell matches; #1 in the official 7-agent tournament), **#2 Entertainment (`77.25`)** with the **highest base-race (`54.2%`), photo-finish (`25.8%`), comeback (`68` wins), and core-recovery (`2.23`/match) rates** of any agent, **`0.0%` stagnation across all 120 competitive 512-cell games**, and unmistakable visual beauty in Spectator (`51.62` avg peak territory, reaching `127–156` cells in long epics).
- **Honest Weaknesses:** Vulnerable to fast direct-core snipers that catch it during Act I expansion before its counter-battery stabilizes—specifically `v6_practice_hunter` (`30.0%` vs `67.5%` on 512, `15.0%` vs `85.0%` on 256); noticeable seat-order sensitivity on 512 (`80.0%` as Seat A vs `60.0%` as Seat B) because moving first accelerates the opening counter-battery and pylon survey cycle; rare `tick_limit` finishes against non-aggressive teaching starters (`2/10` vs Window Scout and Roaming Reacquirer, though Architect still wins on territory score).

---

## 3. Automated Qualification Tests & Quality Checks

All three agents are covered by [`engine/tests/test_agent_r0_neon_candidates.py`](engine/tests/test_agent_r0_neon_candidates.py) (**34 tests**, executing in ~2.4s):

| Test Suite Section | Count | What Is Verified |
| :--- | :---: | :--- |
| **1. Discovery, Manifest & Presets** | 6 | Runtime discovery via `discover_agents` + `AgentCatalog`, strict JSON `agent.yaml`, `capabilities.required == ["sense"]`, ruleset preflight pass/fail, `standard` preset equals defaults, official `validate_agent`. |
| **2. Information Hygiene & API Safety** | 6 | AST import audit (forbids `os`, `sys`, `subprocess`, `pathlib`, `socket`, `time`, `inspect`, `battle_client`, etc.), zero references to `context.seed` / `seeded_seat_starts` / module-level `random.*` / any agent name, safe non-`SENSE` execution when `sensing_window=None`. |
| **3. Determinism & Multi-Arena Execution** | 15 | SHA-256 byte-identical `replay.jsonl` determinism across repeated runs; zero-forfeit execution across `256`, `512`, and `1024` arenas; zero-forfeit execution across all 9 presets (`3 × 3`). |
| **4. Observable Behavioral Personalities** | 3 | `v6_mirage_weaver` vacates core to shadow perches, paints `>= 8` off-core `0xCE` mirage cells, and repositions `phantom_blade`; `v6_pyre_berserker` vaults both jaws in opposite directions off core on tick 1 and captures stationary keeper; `v6_lattice_architect` builds `>= 30` peak territory while defending off-core. |
| **5. Spectator Export & Scope Guards** | 4 | Full `export_presentation` + `verify_presentation(require_current_exporter=True)` with `schema_version == 2` and `agent_view_allowlist_checked == True`; byte-for-byte digest check confirming all 4 bundled `STARTER_AGENT_NAMES` remain completely unmodified. |

Additional baseline and repository verification run on this branch:
- `bytefray agents validate` & `bytefray agents test` — **PASS** for all 3 candidates.
- `ruff check` on all 3 agents, `test_agent_r0_neon_candidates.py`, and `agent_r0_neon/run_evaluation.py` — **0 issues**.
- `mypy engine/src/battle_engine` and `mypy client/src/battle_client` — **0 issues**.
- Regression & qualification test suites (`engine/tests/test_agent_r0_neon_candidates.py`, `test_starter_agents.py`, `test_frozen_science_boundary.py`, `test_check_wheel.py`, `test_v5_alpha1_phase_e_starter_refresh.py`, plus full `client/tests` including `test_spectator_export.py`) — **all passing, 0 failures** (verified pre-commit).

---

## 4. Phase 4 — Experimental Evaluation & Tournament Results

All experiments were executed reproducibly via [`agent_r0_neon/run_evaluation.py`](agent_r0_neon/run_evaluation.py) with machine-readable artifacts persisted in:
- [`agent_r0_neon/tournament_results/official_7agent_round_robin/tournament.json`](agent_r0_neon/tournament_results/official_7agent_round_robin/tournament.json)
- [`agent_r0_neon/tournament_results/evaluation_summary.json`](agent_r0_neon/tournament_results/evaluation_summary.json)

> **Note on the Diagnostic Entertainment Metric (`ent`):** To surface candidate showcase replays across 822 matches without cherry-picking by win rate, `run_evaluation.py` computes a transparent analytical heuristic (`0..~160`): decisive outcome (`+22`), engaging match duration (`15..140t: +20`, `8..14t: +10`, `141..220t: +12`, extreme: `+2`), base-race ticks (`min(25, race * 4.5)`), core recoveries (`min(18, rec * 1.8)`), lead changes (`min(16, leads * 5.0)`), disruptions (`min(15, dis * 2.0)`), comeback win (`+14`), photo finish (`+12`), simultaneous double-KO (`+10`), mobility (`min(10, anchors * 0.25)`), minus stagnation penalty (`-min(20, max(0, max_stagnant - 12) * 0.8)`). This metric was used strictly for analysis and replay curation, never as an agent optimization objective.

### 4.1 Official 7-Agent `TournamentService` Round-Robin (2 Rounds, 42 Matches, 512 Arena, Seed 2026)

| Rank | Agent | Role | Played | Wins | Losses | Ties | Total Score |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | **`v6_lattice_architect`** | **Candidate** | 12 | **10** | 2 | 0 | 1167.0 |
| **2** | `v6_practice_hunter` | Existing Practice | 12 | **10** | 2 | 0 | 130.0 |
| **3** | **`v6_mirage_weaver`** | **Candidate** | 12 | **7** | 3 | 2 | 803.0 |
| **4** | **`v6_pyre_berserker`** | **Candidate** | 12 | **7** | 4 | 1 | 663.0 |
| 5 | `v6_watchful_keeper` | Existing Teaching | 12 | 0 | 7 | 5 | 1451.0 |
| 6 | `v6_window_scout` | Existing Teaching | 12 | 0 | 8 | 4 | 1166.0 |
| 7 | `v6_roaming_reacquirer` | Existing Teaching | 12 | 0 | 8 | 4 | 1162.0 |

All `42/42` official `TournamentService` matches completed with `0` errors or forfeits. All three candidates cleanly separate above the three teaching starters and form a competitive four-way top tier alongside `v6_practice_hunter`.

### 4.2 Paired-Seat 20-Seed Competitive Matrix (512 Arena, 40 Matches/Pair, 240 Total)

Each pair played 20 seeds in **both** `A vs B` and `B vs A` seat orientations to eliminate first-mover bias:

| Matchup (`Agent 1` vs `Agent 2`) | W1 – W2 – Tie | Win% (`1` / `2`) | Ticks (Min / Med / Mean / Max) | Terminations | Comebacks | Photo Finishes | Base-Race Matches | Avg Leads | Avg Rec | Avg Dis | Avg Ent |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `v6_mirage_weaver` vs `v6_lattice_architect` | 3 – 37 – 0 | 7.5% / 92.5% | 9 / 42.0 / 54.0 / 209 | 40 KO | 35 | 6 | 21 | 1.82 | 6.67 | 29.85 | **105.09** |
| `v6_pyre_berserker` vs `v6_lattice_architect` | 4 – 35 – 1 | 10.0% / 87.5% | 5 / 14.0 / 18.2 / 46 | 39 KO, 1 DKO | 28 | 19 | 29 | 0.80 | 0.85 | 12.57 | **79.36** |
| `v6_mirage_weaver` vs `v6_practice_hunter` | 14 – 26 – 0 | 35.0% / 65.0% | 2 / 11.0 / 20.3 / 75 | 40 KO | 21 | 6 | 23 | 0.88 | 5.47 | 13.43 | **73.83** |
| `v6_mirage_weaver` vs `v6_pyre_berserker` | 8 – 25 – 7 | 20.0% / 62.5% | 5 / 16.0 / 63.8 / 250 | 32 KO, 8 TL | 8 | 6 | 8 | 0.25 | 0.47 | 114.00 | 55.17 |
| `v6_lattice_architect` vs `v6_practice_hunter` | 12 – 27 – 1 | 30.0% / 67.5% | 2 / 6.0 / 7.1 / 22 | 39 KO, 1 DKO | 16 | 6 | 15 | 0.40 | 1.02 | 1.85 | 47.29 |
| `v6_pyre_berserker` vs `v6_practice_hunter` | 27 – 10 – 3 | 67.5% / 25.0% | 2 / 6.0 / 7.1 / 11 | 37 KO, 3 DKO | 8 | 5 | 11 | 0.10 | 0.07 | 3.05 | 43.06 |

*(KO = `last_agent_standing`, DKO = simultaneous `all_agents_dead`, TL = `tick_limit` at 250.)*

### 4.3 Per-Agent Behavioral Profiles (512 Arena, 120 Competitive Matches Each)

| Agent | Win% (W–L–T) | Seat A / B Win% | Med / Mean Ticks | Peak Terr | Core Recov | Unique Anchors | Off-Core `0xCE` | Comeback Wins | Photo Finish% | Base Race% | Stagnant% | **Avg Ent** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v6_mirage_weaver`** | 20.8% (25–88–7) | 23.3% / 18.3% | 16.0 / 46.0 | 31.2 | 1.82 | **18.06** | **30.43** | 15 | 15.0% | 43.3% | 6.7% | **78.03** |
| **`v6_lattice_architect`** | **70.0%** (84–34–2) | 80.0% / 60.0% | 14.0 / 26.4 | **51.6** | **2.23** | 14.50 | 0.00 | **68** | **25.8%** | **54.2%** | **0.0%** | **77.25** |
| **`v6_pyre_berserker`** | 46.7% (56–53–11) | 53.3% / 40.0% | 10.0 / 29.7 | 17.6 | **0.00** | 7.33 | 0.00 | 11 | 25.0% | 40.0% | 6.7% | **59.20** |
| `v6_practice_hunter` | 52.5% (63–53–4) | 58.3% / 46.7% | 6.0 / 11.5 | 20.8 | 0.82 | 2.88 | 0.00 | 22 | 14.2% | 40.8% | 0.0% | 54.73 |

Look at how starkly the telemetry confirms **three genuinely non-overlapping combat fingerprints**:
- `v6_mirage_weaver`: **only** agent painting `0xCE` illusions (`30.43` writes/match) and highest mobility (`18.06` anchors vs Hunter's `2.88`).
- `v6_lattice_architect`: **2.5×** larger peak territory (`51.6` cells), highest core recovery (`2.23`), highest base-race (`54.2%`) and comeback rate (`68` wins), zero stagnation.
- `v6_pyre_berserker`: **strictly `0.00` core recoveries** across 120 matches—true zero-defense blitz commitment—yet still wins `46.7%` overall and `67.5%` against `v6_practice_hunter`.

### 4.4 Teaching-Starter Qualification Matrix (512 Arena, 10 Seeds Each, 90 Total)

| Candidate | vs `v6_window_scout` | vs `v6_watchful_keeper` | vs `v6_roaming_reacquirer` |
| :--- | :--- | :--- | :--- |
| **`v6_mirage_weaver`** | **10–0–0** (10 KO, med 21.5t) | **10–0–0** (10 KO, med 82.5t, 68.1 avg dis) | **10–0–0** (10 KO, med 22.0t) |
| **`v6_pyre_berserker`** | **9–0–1** (9 KO, 1 TL, med 7.0t) | **10–0–0** (10 KO, med 11.0t) | **10–0–0** (10 KO, med 22.0t) |
| **`v6_lattice_architect`** | **10–0–0** (8 KO, 2 TL, med 24.5t) | **10–0–0** (10 KO, med 21.5t) | **10–0–0** (8 KO, 2 TL, med 16.0t) |

All three candidates defeat `v6_watchful_keeper` **10/10 by decisive elimination** (proving each can break a dedicated core-repairing defender) and never lose a single game to any teaching starter (`89–0–1`).

### 4.5 Cross-Arena Scaling (256, 512, 1024 Cells — 240 Additional Paired Matches)

| Matchup | **256 Arena** (`W1–W2–T`, Med Ticks, Ent) | **512 Arena** (`W1–W2–T`, Med Ticks, Ent) | **1024 Arena** (`W1–W2–T`, Med Ticks, Ent) |
| :--- | :--- | :--- | :--- |
| `Mirage` vs `Pyre` | **9–8–3** (45% / 40%, 19.0t, `51.45`) | 8–25–7 (20% / 62.5%, 16.0t, `55.17`) | 8–10–2 (40% / 50%, 24.5t, `55.83`) |
| `Mirage` vs `Architect` | 3–17–0 (15% / 85%, 16.5t, `95.92`) | 3–37–0 (7.5% / 92.5%, 42.0t, `105.09`) | 2–16–2 (10% / 80%, 53.5t, **`106.01`**, 2 DKO!) |
| `Pyre` vs `Architect` | **10–10–0** (50% / 50%, 10.0t, `70.74`) | 4–35–1 (10% / 87.5%, 14.0t, `79.36`) | 1–19–0 (5% / 95%, 37.5t, **`103.26`**) |
| `Mirage` vs `Hunter` | 6–14–0 (30% / 70%, 6.5t, `77.44`) | 14–26–0 (35% / 65%, 11.0t, `73.83`) | **8–12–0** (40% / 60%, 17.5t, **`88.66`**) |
| `Pyre` vs `Hunter` | **14–5–1** (70% / 25%, 5.0t, `47.52`) | **27–10–3** (67.5% / 25%, 6.0t, `43.06`) | **16–4–0** (80% / 20%, 7.5t, `41.08`) |
| `Architect` vs `Hunter` | 3–17–0 (15% / 85%, 5.0t, `43.09`) | 12–27–1 (30% / 67.5%, 6.0t, `47.29`) | 6–14–0 (30% / 70%, 20.0t, `59.83`) |

**Strategic Arena Insights:**
- **256-Cell Knife-Fight Ring:** Tighter geometry turbocharges `Pyre Berserker` vs `Lattice Architect` (`50%–50%` split!) because Pyre reaches the Citadel before its curtain completes, while `Mirage Weaver` turns the tables on `Pyre Berserker` (`45%` vs `40%`) because shadow perches cover half the arena!
- **1024-Cell Grand Ring:** Space amplifies every multi-act design. `Mirage vs Architect` (`106.01` ent, `2.70` lead changes, `7.15` recoveries, `2` simultaneous double-KOs), `Pyre vs Architect` (`103.26` ent, `16/20` base races, `11/20` photo finishes), and `Mirage vs Hunter` (`88.66` ent, `40%` Mirage upset rate) all become rich strategic sagas!

### 4.6 Explicit Starting-Separation Study (512 Arena, 180 Paired Matches)

| Separation | `Mirage` vs `Pyre` | `Mirage` vs `Architect` | `Pyre` vs `Architect` |
| :--- | :--- | :--- | :--- |
| **`close_64`** (Adjacent) | **8–6–6** (6 TL, med 25.5t, `43.75`) | 0–20–0 (19 KO, 1 TL, med 18.5t, `87.46`) | 0–20–0 (20 KO, med 9.5t, `60.89`) |
| **`mid_144`** (Medium) | 4–14–2 (2 TL, med 7.5t, `42.59`) | 2–18–0 (20 KO, med 20.5t, **`103.03`**) | 5–15–0 (20 KO, med 15.0t, `85.88`, 14 photo!) |
| **`opposite_256`** (Antipodal) | 5–4–11 (**11 TL**, 1 DKO, **`300.65` avg dis**, `54.30`) | 3–17–0 (20 KO, med 42.0t, **`111.09`**, **10.45 rec!**) | 2–18–0 (20 KO, med 29.0t, **`95.98`**, 14 photo!) |

This sweep uncovered our single most important behavioral flaw: when `v6_mirage_weaver` and `v6_pyre_berserker` spawn exact opposites (`256` cells apart), `decoy_scout` and both berserkers collide at the ring's midpoint and can lock into a mutual disruption / mirage-chase orbit (`11/20` `tick_limit`, `300.65` avg disruptions). Conversely, `opposite_256` turns `Mirage vs Architect` (`111.09` ent, `20/20` comeback wins, `10.45` avg recoveries!) and `Pyre vs Architect` (`95.98` ent, `14/20` photo finishes!) into peak theater.

### 4.7 Thematic Preset Rematches (512 Arena, 10 Seeds Each, 30 Total)

| Matchup & Presets | W1 – W2 – Tie | Med / Mean Ticks | Terminations | Key Behavioral Shift vs `standard` |
| :--- | :---: | :---: | :--- | :--- |
| `Mirage (hyper_flicker)` vs `Pyre (all_out_blitz)` | 2 – 7 – 1 | 17.5 / 24.9 | 9 KO, **1 DKO**, **0 TL** | Dropping warpath marks + faster flicker breaks the stalemate completely (`0` timeouts, `6.8` avg dis vs `114.0`!) and raises ent `55.17 → 62.40`. |
| `Mirage (grand_illusion)` vs `Architect (expeditionary)` | 2 – 8 – 0 | 54.0 / 70.1 | 9 KO, 1 TL | Oversized 10-cell illusions lift Mirage win rate `7.5% → 20%`, pushing `10/10` comeback wins and `9.0` avg recoveries (`102.49` ent). |
| `Pyre (shock_and_disrupt)` vs `Architect (grand_citadel)` | 1 – 9 – 0 | 9.5 / 14.5 | 10 KO | Wider 28-cell fortress curtain shuts down Pyre's blitz cleanly (`90%` Architect) with `6/10` base races and `4/10` photo finishes (`76.49` ent). |

---

## 5. Multi-Dimensional Qualitative Evaluation

1. **Tactical Variety:** High. No two candidates share a defense model, search geometry, or win condition—combining fake-core deception (`0xCE`), off-core shadow perches, zero-garrison double-flank blitzes, geometric rib empires, and Spotter+Artillery combined arms.
2. **Battle Pacing:** Balanced across three distinct tempos—Pyre Berserker supplies explosive 5–21 tick sprints, Lattice Architect supplies structured 14–85 tick two-act campaigns, and Mirage Weaver stretches fights into suspenseful 16–91 tick cat-and-mouse chases.
3. **Initiative:** Initiative changes hands meaningfully. Pyre seizes tick-1 initiative through raw speed, Mirage steals initiative mid-match by pulling enemies off-axis toward illusions, and Architect reclaims initiative late through Lockdown survival and counter-annexation.
4. **Surprises & Reversals:** Across 240 competitive 512-cell matches, `116` matches (`48.3%`) feature comeback wins, `48` (`20.0%`) end in photo finishes (`<= 3` surviving core cells or double-KO), and `5` end in simultaneous mutual annihilation (`all_agents_dead`). Showcases `#01`, `#05`, `#06`, `#08`, and `#09` all feature genuine multi-tick reversals from `1/8` core or massive territory deficits.
5. **Readability of Behavior in Spectator:** High in both Broadcast and Agent A views. Unit silhouettes cleanly differentiate chevrons (`decoy_scout`, `lattice_probe`), twin-fin spearheads (`phantom_blade`, `fury_lance`, `rage_blade`, `siege_lance`), and shields (`veil_warden`, `citadel_warden`). In `Broadcast`, Lattice Architect's symmetrical glowing ribs, Mirage Weaver's glowing fake-core islands, and Pyre Berserker's twin opposite trails tell the story even with the inspector hidden. In `Agent A` view, watching Mirage Weaver bait an opponent from behind the fog of war is genuinely eye-opening.
6. **Recognizable Agent Personality:** Immediately recognizable within 3–5 ticks without reading names—if two spearheads explode opposite ways leaving an empty core, it is Pyre Berserker; if glowing spaced ribs radiate symmetrically from a fortified citadel, it is Lattice Architect; if a shield slides 48 cells off-core while a chevron paints a distant 8-cell island, it is Mirage Weaver.
7. **Susceptibility to Repetitive or Stagnant Behavior (Candid Assessment):**
   - `v6_lattice_architect` exhibits **`0.0%` stagnation** in all 120 competitive 512-cell games (and `2/10` score-won `tick_limit` finishes only against passive teaching starters).
   - `v6_mirage_weaver` vs `v6_pyre_berserker` exhibits a **real localized stagnation pocket** (`8/40` `tick_limit` on random 512 starts; `11/20` on antipodal `opposite_256` starts) when `decoy_scout` repeatedly rebuilds mid-ring decoys while both berserkers loop on disruption/re-contact. Notably, the `hyper_flicker` vs `all_out_blitz` preset rematch produced `0/10` timeouts, pointing directly to a clean future fix (adding a post-disruption decoy relocation cooldown).
8. **Ability to Recover from Setbacks:**
   - **Lattice Architect:** Elite recovery (`2.23` avg core recoveries; rebounds from `1/8` to `8/8` core against `v6_practice_hunter` in Showcase `#08` and survives at `1/8` core in Showcase `#05`).
   - **Mirage Weaver:** Surprisingly resilient (`1.82` avg core recoveries; rebounds from `1/8` core against `v6_pyre_berserker` in Showcase `#01` with `11` recoveries and from `1/8` to `8/8` against `v6_practice_hunter` in Showcase `#06`).
   - **Pyre Berserker:** Intentionally **zero** defensive recovery (`0.00` recoveries)—its only "recovery" from an early core breach is out-racing the opponent to zero in a frantic base race (Showcase `#02`, `#03`, `#10`). That deliberate asymmetry creates dramatic tension.

---

## 6. Curated Spectator Replay Packages & Viewing Instructions

Ten representative battles—including **compelling losses for every candidate**, cross-arena play (`512` and `1024`), matchups against `v6_practice_hunter`, and a **simultaneous double-KO**—have been exported in canonical Bytefray Spectator `schema_version: 2` format under `agent_r0_neon/replays/`. Every single package passed both `battle_client.spectator_export.verify_presentation(..., require_current_exporter=True)` and standalone `bytefray-spectator.exe --check` (`10/10 PASS`).

### 6.1 Showcase Catalogue (`agent_r0_neon/replays/`)

| # | Package Folder (`agent_r0_neon/replays/...`) | Matchup (`Seat A` vs `Seat B`) | Arena / Seed | Winner (`End Core A/B`) | Ticks | Highlights & Why Watch | Broadcast / A Frames | `--check` |
| :-: | :--- | :--- | :---: | :--- | :-: | :--- | :---: | :-: |
| **01** | `01_mirage_ambushes_berserker` | `Mirage Weaver` vs `Pyre Berserker` | 512 / 427 | **Mirage** (`2/0`) | 40 | **★ Must-Watch (Interesting Pyre Loss):** Mirage drops to `1/8` core, executes **11 recoveries**, paints `55` `0xCE` mirages, `9` base-race ticks, `4` lead changes (`ent=148.5`). | 1321 / 681 | PASS |
| **02** | `02_berserker_overwhelms_mirage` | `Mirage Weaver` vs `Pyre Berserker` | 512 / 67 | **Pyre** (`0/4`) | 21 | **Interesting Mirage Loss:** Mirage breaches Pyre first at tick 13, but Pyre's twin jaws collapse for a comeback base-race crush (`4` race ticks, `ent=102.5`). | 682 / 358 | PASS |
| **03** | `03_berserker_cracks_citadel` | `Pyre Berserker` vs `Lattice Architect` | 512 / 11 | **Pyre** (`2/0`) | 5 | **Interesting Architect Loss:** Lightning 5-tick blitz cracks the Citadel before Act I finishes; Pyre survives at `2/8` core (`ent=62.25`). | 166 / 86 | PASS |
| **04** | `04_citadel_holds_and_counters_berserker` | `Lattice Architect` vs `Pyre Berserker` | 512 / 53 | **Architect** (`3/0`) | 38 | **Interesting Pyre Loss:** Pyre breaches Architect at tick 8; Citadel holds with `4` recoveries, builds `82` territory, and finishes at `3/8` core (`ent=121.7`). | 1235 / 647 | PASS |
| **05** | `05_empire_vs_illusions` | `Mirage Weaver` vs `Lattice Architect` | 512 / 1 | **Architect** (`0/1`) | 85 | **★ Must-Watch (Interesting Mirage Loss):** Crown-jewel epic! **127-cell empire** vs **85 `0xCE` mirages**, **18 total recoveries**, **15 base-race ticks**, **5 lead changes**, Architect survives at **`1/8` core** (`ent=152.0`). | 2806 / 1446 | PASS |
| **06** | `06_mirage_outsmarts_practice_hunter` | `Practice Hunter` vs `Mirage Weaver` | 512 / 89 | **Mirage** (`0/8`) | 75 | **★ Must-Watch (vs Official Starter):** Mirage plunges to `1/8` core at tick 5, disrupts Practice Hunter **41 times**, recovers back to **`8/8`**, and flips `5` lead changes (`ent=139.75`). | 2396 / 1196 | PASS |
| **07** | `07_berserker_vs_practice_hunter_fireworks` | `Practice Hunter` vs `Pyre Berserker` | 512 / 131 | **Hunter** (`1/0`) | 6 | **Interesting Pyre Loss:** Pyre hits first at tick 4; Practice Hunter clings to **`1/8` core** to steal a razor-thin sprint (`ent=72.0`). | 199 / 103 | PASS |
| **08** | `08_architect_turns_back_practice_hunter` | `Lattice Architect` vs `Practice Hunter` | 512 / 67 | **Architect** (`8/0`) | 21 | **Citadel Comeback vs Official Starter:** Hunter drops Architect to **`1/8` core** at tick 6; Lockdown + counter-battery restores Architect to **`8/8`** and annexes Hunter (`ent=94.6`). | 694 / 358 | PASS |
| **09** | `09_grand_ring_1024_mirage_upsets_empire` | `Mirage Weaver` vs `Lattice Architect` | 1024 / 7 | **Mirage** (`8/0`) | 91 | **★ Must-Watch (Interesting Architect Loss, 1024 Ring):** Architect builds a **156-cell empire** with **13 recoveries**, yet Mirage's `60` decoys and hidden shadow perches keep Mirage untouched at **`8/8`** until breaking the Citadel at tick 91 (`ent=101.0`). | 3004 / 1548 | PASS |
| **10** | `10_double_ko_berserker_vs_hunter` | `Pyre Berserker` vs `Practice Hunter` | 512 / 427 | **Tie / Double-KO** (`0/0`) | 9 | **Mutual Annihilation:** Pyre breaches Hunter at tick 7 and both cores detonate simultaneously on tick 9 (`all_agents_dead`, `13.0 vs 13.0`, `ent=72.5`). | 298 / 154 | PASS |

### 6.2 Recommended First-Watch Playlist (Start Here!)

If you only have 5 minutes to evaluate the personalities in **Bytefray Spectator**, watch these four in order:
1. **`05_empire_vs_illusions`** — Best single showcase of Bytefray's visual storytelling: symmetric glowing Architect ribs vs flickering Mirage islands, 18 recoveries, 15 base-race ticks, 1/8-core photo finish.
2. **`01_mirage_ambushes_berserker`** — Pure archetype clash: Pyre's twin jaws versus Mirage's illusions and 11-recovery survival from 1/8 core. (Try pressing **`Tab`** mid-replay to inspect Mirage Weaver's fog-of-war `Agent A` perspective!)
3. **`09_grand_ring_1024_mirage_upsets_empire`** — Proof that creative stealth can topple a 156-cell empire on a 1024-cell ring without taking a single scratch.
4. **`10_double_ko_berserker_vs_hunter`** (then **`03_berserker_cracks_citadel`**) — Instant 9-tick and 5-tick adrenaline shots showing Pyre Berserker's high-risk identity.

### 6.3 Simple Instructions for Viewing in Bytefray Spectator

#### Option A — One-Command Launch in Windows Bytefray Spectator (Fastest)

From PowerShell inside the repository root (assuming Bytefray 6 Alpha is installed in the default per-user path):

```powershell
$spectator = "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray-spectator\bytefray-spectator.exe"

# Watch the crown-jewel 85-tick Mirage vs Architect epic in Broadcast view:
& $spectator -- --fixture="$PWD\agent_r0_neon\replays\05_empire_vs_illusions\presentation" --perspective=broadcast --play

# Watch Mirage Weaver's 1/8-core comeback against Pyre Berserker (switch Broadcast / Agent A with Tab):
& $spectator -- --fixture="$PWD\agent_r0_neon\replays\01_mirage_ambushes_berserker\presentation" --perspective=broadcast --play

# Watch the 1024-cell Grand Ring upset directly from Mirage Weaver's fog-of-war Agent A perspective:
& $spectator -- --fixture="$PWD\agent_r0_neon\replays\09_grand_ring_1024_mirage_upsets_empire\presentation" --perspective=agent_a --play

# Watch Pyre Berserker vs Practice Hunter simultaneous double-KO:
& $spectator -- --fixture="$PWD\agent_r0_neon\replays\10_double_ko_berserker_vs_hunter\presentation" --perspective=broadcast --play
```

*(On Linux with the evaluation binary, replace `$spectator` with `./bytefray-spectator.x86_64`, or from a `Bytefray-Spectator` source checkout use `godot --path <spectator_repo> -- --fixture=...`.)*

#### Option B — Open Directly Inside Spectator GUI

1. Launch **Bytefray Spectator**.
2. Press **`Ctrl+O`** (**File → Open Presentation**) and select any `agent_r0_neon/replays/<slug>/presentation` folder—or simply drag-and-drop that `presentation` folder (or its `manifest.json`) onto the Spectator window.
3. Press **`Space`** to play.

#### Handy Spectator Controls

| Key / Control | Action |
| :--- | :--- |
| **`Space`** | Play / Pause (auto-paces at `2 ticks/s` for matches `<= 60` ticks, `5 ticks/s` above `60` ticks) |
| **`Tab`** | Switch between **Broadcast** (omniscient arena view) and **Agent A** (strict delivered fog-of-war view) |
| **`I`** | Toggle Technical Inspector overlay |
| **`Left` / `Right`** | Step one recorded sub-tick frame back / forward |
| **`Shift+Left` / `Shift+Right`** | Step one full tick back / forward |
| **`-` / `+`** | Decrease / increase playback speed (`1` to `200` ticks/s) |
| **`Home` / `End`** | Restart / jump to recorded end |

#### Option C — Verify Integrity or Play Fallback Replay in CLI

```powershell
# Re-verify any presentation package using Bytefray's built-in verifier:
bytefray spectator verify --presentation agent_r0_neon\replays\05_empire_vs_illusions\presentation --source agent_r0_neon\replays\05_empire_vs_illusions\source

# Or inspect the raw source replay via the fallback Pygame or headless CLI renderer:
bytefray replay --replay agent_r0_neon\replays\05_empire_vs_illusions\source\replay.jsonl --renderer pygame
bytefray replay --replay agent_r0_neon\replays\10_double_ko_berserker_vs_hunter\source\replay.jsonl --renderer headless
```

---

## 7. Dual Rankings & Official Sample Roster Recommendations

### 7.1 Ranking by Entertainment Potential (Primary Goal of AGENT-R0-N)

| Entertainment Rank | Candidate | Avg Ent (512) | Why It Ranks Here |
| :---: | :--- | :---: | :--- |
| **#1** | **Mirage Weaver (`v6_mirage_weaver`)** | **78.03** | **Most creative & distinctly "Active Sensing" spectacle.** No other agent exploits anonymous `SENSE` fog-of-war to fabricate `0xCE` decoy islands and fight from hidden shadow perches. Generates the two highest-scoring replays in the entire suite (`152.0` vs Architect, `148.5` vs Pyre, `139.75` vs Practice Hunter), teaches human viewers how Active Sensing deception works, and remains exhilarating even when losing (`20.8%` win rate proves entertainment ≠ dominance). |
| **#2** | **Lattice Architect (`v6_lattice_architect`)** | **77.25** | **Best overall Spectator drama & visual architecture.** Transforms the ring into a glowing symmetrical fortress (`51.6` avg peak territory) and turns matches into two-act narratives with `54.2%` base races, `25.8%` photo finishes, `68` comeback wins, and `0.0%` stagnation. Consistently makes *every* opponent look better in Spectator. |
| **#3** | **Pyre Berserker (`v6_pyre_berserker`)** | **59.20** | **Best adrenaline foil & pacing contrast.** Its zero-defense twin-jaw blitz creates instant readability, hilarious 5-tick Citadel cracks, and `4` simultaneous double-KOs against `v6_practice_hunter`. Ranks #3 solely because its shortest blitzes (`6.0` median ticks vs Hunter) resolve quickly and its antipodal loop vs Mirage needs one small polish tweak. |

### 7.2 Ranking by Competitive Capability

| Competitive Rank | Candidate | 512 Win% (vs Comp) | Official 7-Agent Rank | Competitive Summary |
| :---: | :--- | :---: | :---: | :--- |
| **#1** | **Lattice Architect (`v6_lattice_architect`)** | **70.0%** | **#1** (`10–2–0`) | Dominant against Mirage (`92.5%`) and Pyre (`87.5%`), sweeps all teaching starters, scales cleanly to `1024` (`95%` vs Pyre, `80%` vs Mirage). Vulnerable mainly to `v6_practice_hunter`'s fast standoff siege (`30%`). |
| **#2** | **Pyre Berserker (`v6_pyre_berserker`)** | **46.7%** | **#4** (`7–4–1`) | **The `v6_practice_hunter` slayer** (`67.5%` on 512, `70%` on 256, `80%` on 1024!) and strong vs Mirage (`62.5%` on 512). Held back only by its hard counter in Lattice Architect (`10%` on 512). |
| **#3** | **Mirage Weaver (`v6_mirage_weaver`)** | **20.8%** | **#3** (`7–3–2`) | Underdog trickster that steals `35–40%` off `v6_practice_hunter`, beats `Pyre Berserker` on 256 (`45%` vs `40%`), and sweeps all 3 teaching starters (`30–0–0`), while trading raw DPS for theater. |

*(For reference, `v6_practice_hunter` sits at `52.5%` competitive 512 win rate, `#2` in the 7-agent tournament (`10–2–0`), and `54.73` mean entertainment.)*

### 7.3 Recommendations for the Official Sample Roster

1. **Primary Recommendation — Promote All Three as a "Combat Personalities" Trio (Post Human Review):**
   Together with `v6_practice_hunter`, these three agents form a **complete, non-transitive four-archetype sparring ecosystem** (Trickster, Blitz Glass-Cannon, Territorial Fortress, and Balanced Hunter). Every archetype beats at least one peer, showcases a distinct Active Sensing capability (`0xCE` decoys, quota-redistribution double-hammer, wide counter-battery + geometric territory), and gives Agent Designer users three wildly different templates to clone, tweak via presets, and watch in Spectator.
2. **If Promoting Only Two Candidates First:**
   - **Pick `v6_lattice_architect` + `v6_mirage_weaver`** for maximum Spectator storytelling and mechanical breadth (their matchup alone averages `105.09` entertainment on 512 and `106.01` on 1024, with `0%` stagnation and unforgettable visual contrast).
3. **Recommended Pre-Production Polish (Only After Owner Approval):**
   - **Break the Antipodal Mirage-vs-Pyre Disruption Loop:** Add a short post-disruption relocation cooldown to `v6_mirage_weaver`'s `decoy_scout` (or escalate `v6_pyre_berserker` into split-jaw ring hunt after `N` consecutive mid-ring disruptions) to eliminate the `11/20` `opposite_256` `tick_limit` stall without diluting either personality.
   - **Verify Human Spectator Pacing & Audio Balance:** Watch Showcases `#01`, `#05`, `#06`, `#09`, and `#10` in the live Godot window to confirm sound-cue density during high-disruption exchanges (`#06` has `41` disruptions) feels exciting rather than fatiguing.
   - **Standard Production Integration Steps (Deferred):** Upon owner sign-off, copy approved agents into `engine/src/battle_engine/data/starter_agents/`, register in `STARTER_AGENT_NAMES` and `CURRENT_STARTER_DIGESTS` in `starters.py`, and update wheel packaging tests (`test_check_wheel.py`).

---

## 8. Scope & Provenance Checklist

- [x] Rooted cleanly at published `v6.0.0-alpha.2` (`c27bd53`) on isolated branch `research/agent-r0-neon`.
- [x] Zero changes to engine, Active Sensing ruleset, existing starter agents, frozen research files, or Bytefray Spectator.
- [x] Zero opponent-name hardcoding, zero privileged info, zero Spectator dependencies, deterministic `context.rng` usage.
- [x] Three implemented candidate agents (`agents/v6_mirage_weaver/`, `agents/v6_pyre_berserker/`, `agents/v6_lattice_architect/`).
- [x] 34 automated qualification tests (`engine/tests/test_agent_r0_neon_candidates.py`).
- [x] Official 7-agent tournament (`tournament.json`) + 822-match multi-arena/separation/preset dataset (`evaluation_summary.json`).
- [x] 10 curated Spectator-compatible replay packages (`agent_r0_neon/replays/01..10/`, all `10/10` verified by `bytefray-spectator.exe --check`).
- [x] No merge, no version bump, no release, and no production starter integration performed.
