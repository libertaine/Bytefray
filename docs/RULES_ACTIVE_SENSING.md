# Bytefray Active Sensing Rules (`bytefray-rules-6-alpha1`)

This document is the authoritative, implementation-verified specification of **Active Sensing (Alpha)** (`bytefray-rules-6-alpha1`), the supported gameplay ruleset in Bytefray 6.0 Alpha.

Every mechanic below is verified directly against the current engine implementation (`battle_engine.ruleset_policy`, `battle_engine.process_runtime`, `battle_engine.placement`, `battle_engine.scheduler`, `battle_engine.scoring`, `battle_engine.python_runtime`, and `battle_engine.tournament_service`).

> **Scope note:** Historical rulesets (including Classic `bytefray-rules-4` and earlier `bytefray-rules-1` / `bytefray-rules-2` specifications) are archived separately and are no longer executable in Bytefray 6.0 Alpha. See [COMPATIBILITY.md](COMPATIBILITY.md) for historical artifact readability.

---

## 1. Match Overview and Objectives

Active Sensing is a deterministic, partial-information arena competition between Python agents implementing [Agent API v2](AGENT_API_V2.md).

Each entrant controls one or more **processes** moving around a circular memory ring and defending an 8-cell **core**. Passive enemy detection is disabled: an agent never receives free enemy coordinates and must spend actions (`SENSE` and `READ`) to locate opponents, disrupt enemy processes (`WRITE` on enemy anchors), repair its own core, and capture the opponent's core.

You win a match by either:

1. **Core capture (elimination):** Overwriting all 8 cells of the opponent's core so the opponent owns zero of its own core cells at the end of a tick (or forcing an opponent forfeit).
2. **Higher score at the tick limit:** If two or more entrants survive until `max_ticks`, the living entrant with the highest score wins.

---

## 2. Arena Geometry

The arena is a **1-dimensional circular ring** of $A$ memory cells indexed `0` through `A - 1`.

```text
               0   1   2   3 ...
            .---------------------.
        A-1 |                     |  4
        A-2 |   Circular Ring     |  5
            |     (A cells)       |
            '---------------------'
              ... A/2+1  A/2  A/2-1
```

- **Address wrapping:** Every arena address wraps modulo $A$: `addr % A`.
- **Circular distance:** The shortest distance between cells `a` and `b` is:
  ```python
  delta = abs(a - b) % A
  dist = min(delta, A - delta)
  ```
  The maximum circular distance between any two cells on a ring of size $A$ is $\lfloor A / 2 \rfloor$.
- **Cell state:** Each cell holds:
  - an 8-bit unsigned integer **value** (`0..255`, initialized to `0`), and
  - an **owner** (`entrant_id` string or `None`, initialized to `None`).

---

## 3. Core Placement and Core Capture

### Core structure and seeding

Each entrant owns a fixed, contiguous 8-cell **core** (`CORE_SIZE = 8`):

```text
core_cells = [core_base, (core_base + 1) % A, ..., (core_base + 7) % A]
```

Before tick 1 begins (at tick 0), the engine seeds all 8 cells of each entrant's core with the beacon byte `0xCE` (`206`) and sets their owner to that entrant.

### Seeded core placement

When start addresses are not explicitly supplied, Active Sensing uses deterministic **seeded placement** (`core_placement = "seeded"`):

- Minimum circular separation between any two core bases is `min(64, A // entrant_count)` (64 cells for all 2-entrant arenas of 128 cells or larger).
- Candidate base addresses are drawn from a platform-independent SHA-256 counter stream keyed on `(seed, arena_size, entrant_count, separation, seat, attempt)` (up to 64 attempts per seat, falling back deterministically to evenly spaced seats if infeasible).
- Direct `bytefray run` invocations may override start addresses via `--a-start`, `--b-start`, and `--c-start`; the engine rejects overlapping cores before tick 0.

### Core capture

Core capture is evaluated **once per tick**, after all action slots for that tick have executed and before alive/territory scoring and termination checks (`capture_hold_ticks = 1`):

- An entrant is **core-captured** (`alive = False`, `termination_reason = "core_captured"`) if it owns **0 of its 8 core cells** at end-of-tick evaluation.
- **Last-cell survival:** If an entrant owns even **1** of its 8 core cells at the end of the tick (including a cell repaired during that tick), it survives.
- **Kill attribution:** The engine replays that tick's writes in exact execution order against pre-tick core ownership. Whichever entrant's `WRITE` reduced the victim's intact core count from `1` to `0` receives kill credit (`kills += 1`, plus `weights.kill`, default `+5.0` points).

> **Worked example — mid-tick breach and repair:**
> Suppose Entrant B's core is at `[33..40]`. On tick 12, Entrant A overwrites cells `33..40` during passes 1–3, leaving B with `0/8` intact cells mid-tick. During pass 4 of tick 12, B's defender writes cell `33` back to owner B. At end-of-tick capture evaluation, B owns `1/8` core cells and **survives**.

---

## 4. Process Declarations

Before tick 0, each agent's `declare_processes()` method returns a non-empty `list[ProcessDeclaration]`.

| Field | Contract |
| --- | --- |
| `id` | Non-empty `str`, unique within the entrant. |
| `reach` | Integer (`int`, not `bool`) in `[1, arena_size - 1]`. |
| `share` | Finite non-negative `int` or `float` (`>= 0`). All shares must sum to `1.0` (within `abs_tol=1e-12`), with at least one positive share. |

- **Spawn location:** Every process starts at its entrant's `own_core_base` (core cell 0, `initial_anchor_placement = "core_base"`).
- **Multi-process coordination:** All processes belonging to the same entrant share one Python `AgentV2` instance in memory and may coordinate through instance attributes. Separate entrants never share Python state.
- **Arena-size portability tip:** Because `declare_processes()` runs after `reset(context)`, size `reach` using `context.arena_size` (for example `min(128, context.arena_size - 1)`) so your agent remains valid across 256-, 512-, and 1,024-cell arenas.

---

## 5. Reach Contract

Each process has a circular action radius equal to its declared `self_reach`. An action targeting `target_addr = operand % A` is **in reach** if and only if:

```text
circular_distance(self_anchor, target_addr) <= self_reach
```

Reach governs `READ`, `WRITE`, and `SENSE`. (`MOVE` does not use reach; it uses the fixed movement stride.)

### Current reach contract (explicitly documented)

Under `bytefray-rules-6-alpha1`:

- Valid declared reach is any integer in **`1 <= reach <= arena_size - 1`**.
- There is **no upper cap below `arena_size - 1`**, **no action-budget cost**, and **no score or disruption penalty** tied to declaring a larger `reach`.
- Because maximum circular distance on a ring of size $A$ is $\lfloor A / 2 \rfloor$, any process declaring `reach >= A // 2` can target every cell on the ring without moving.
- Declaring `reach <= 0` or `reach >= arena_size` fails pre-match declaration validation (`agent_process_declaration_invalid`).
- Long reach can remove the need to move before acting on a distant contact. The process still spends a slot to gather a contact, and the sensed window stays the same size.

> **Note:** Official teaching starters use bounded reaches (such as `32` or `128`) to illustrate local movement and sensing patterns; competitive agents are free to use any legal reach in `[1, arena_size - 1]`.

---

## 6. Instruction Quotas and Share Redistribution

- **Fixed entrant quota:** Every live entrant receives **`Q = 8` action slots per tick** under the Active Sensing process runtime (`instr_per_tick = 8`). Passing any other quota to an Active Sensing match fails pre-match configuration validation (`match_configuration_invalid`).
- **Exact rational partitioning:** Declared process shares are converted to exact rational `Fraction` weights. Before each action slot, the engine computes per-process tick limits across currently **eligible (non-disrupted)** processes using **proportional largest remainders**:
  1. Each eligible process $p$ starts with $\lfloor Q \cdot w_p / W_{\text{eligible}} \rfloor$ slots.
  2. Any leftover slots are awarded one each in descending order of exact remainder $(Q \cdot w_p) \bmod W_{\text{eligible}}$, breaking ties deterministically by ascending `process_id`.
- **Dynamic redistribution on disruption:** When one process is disrupted, its share is immediately excluded from $W_{\text{eligible}}$ and redistributed to eligible siblings for the remainder of that tick. If **all** processes of an entrant are disrupted, the entrant forfeits its remaining action slots for that tick.

> **Worked example — quota redistribution:**
> An entrant declares `hunter` (`share=0.75`) and `keeper` (`share=0.25`) at `Q=8`.
> - Normally: `hunter` gets `6` actions/tick, `keeper` gets `2` actions/tick.
> - If `hunter` is disrupted after taking 2 actions on tick 5, `keeper` becomes the sole eligible process and its effective limit rises to `8` for tick 5 (so `keeper` can take the remaining slots on tick 5).

---

## 7. Scheduling and Action Order

Active Sensing uses **chunked, rotating-start scheduling** (`scheduler_mode = "chunked"`, `chunk_size = 2`, `rotate_start = True`, `pass_order = "forward"`):

- Each tick has $\lceil 8 / 2 \rceil = 4$ passes. In each pass, each live entrant executes a chunk of **2 consecutive action slots**.
- On tick $t$ (1-indexed), the entrant order rotates cyclically by `(t - 1) % N`:

```text
2 entrants (A, B), Q = 8, chunk_size = 2:

Odd ticks  (1, 3, 5, ...):  A A | B B | A A | B B | A A | B B | A A | B B
Even ticks (2, 4, 6, ...):  B B | A A | B B | A A | B B | A A | B B | A A
                            '--Pass 1-' '--Pass 2-' '--Pass 3-' '--Pass 4-'
```

### Intra-entrant process selection (`round_robin`)

When an entrant receives an action slot, the engine chooses which of its processes acts using a **match-scoped round-robin cursor**:

1. The cursor starts at index `0` at the beginning of the match and **does not reset** at tick boundaries.
2. Scanning cyclically from `cursor` through `declare_processes()` order, the engine picks the first eligible (non-disrupted) process whose actions taken this tick are still below its effective quota.
3. Upon selection, `cursor` advances to `(selected_index + 1) % process_count`.
4. If no process is eligible (e.g., all disrupted), the slot is skipped and `cursor` does not move.

### End-of-tick order of operations

Every tick executes in this exact order:

1. Reset per-tick `cpu_used` counters and snapshot pre-tick core ownership.
2. Execute all 4 scheduled passes of `chunk_size = 2` actions.
3. Run **core-capture evaluation** (`apply_core_capture`, awarding kill bonuses and marking captured entrants `alive = False`).
4. Record tick statistics.
5. Award **alive score** (`+weights.alive` to living entrants) and **territory score** (`+ (owned_cells // territory_bucket) * weights.territory`).
6. Publish tick snapshot to `replay.jsonl`.
7. Evaluate **termination** (`alive_count <= 1` or `tick == max_ticks`).

---

## 8. Actions

Every `act(observation)` callback must return one `AgentAction(kind, operand, value=None)` with `kind: ActionKindV2`. Returning an invalid type, invalid value, raising an uncaught exception, or exceeding the supervision timeout immediately **forfeits** the entrant.

| Action | Syntax | Reach Checked? | Effect |
| --- | --- | --- | --- |
| `MOVE` | `AgentAction(ActionKindV2.MOVE, operand=delta)` | No | Moves anchor by `clamp(delta, -64, +64)` modulo $A$. |
| `READ` | `AgentAction(ActionKindV2.READ, operand=addr)` | Yes | Reads byte value and owner of `addr % A`; delivered on next callback. |
| `WRITE` | `AgentAction(ActionKindV2.WRITE, operand=addr, value=byte)` | Yes | Writes `byte & 0xFF` to `addr % A`, claims ownership, disrupts enemy anchors at that cell. |
| `SENSE` | `AgentAction(ActionKindV2.SENSE, operand=addr)` | Yes | Samples enemy anchor positions within `±27` cells of `addr % A`; delivered on next callback. |

### `MOVE` behavior and clamping

- `operand` is a signed integer displacement (positive moves forward around the ring, negative moves backward; `0` is a legal no-op wait).
- Under Active Sensing (`movement_stride = "fixed_64"`, `movement_displacement = "literal"`), every `MOVE` operand is **clamped to `[-64, +64]`** regardless of arena size (even at 256 or 1,024 cells):
  ```python
  clamped = max(-64, min(64, operand))
  new_anchor = (self_anchor + clamped) % arena_size
  ```
- `MOVE` always succeeds (`previous_action_applied = True`), never modifies arena memory, and never disrupts any process.
- Note: `trace.jsonl` records the requested `operand`, while the world updates `anchor` by the clamped displacement.

### `READ`

- Target cell: `target = operand % arena_size`.
- If `circular_distance(self_anchor, target) > self_reach`: the action is refused (`REJECTED_OUT_OF_REACH`, `previous_action_applied = False`, `previous_read_value = None`, `previous_read_owner = None`). The slot is consumed, and the entrant is **not** forfeited.
- If in reach: reads the current byte (`0..255`) and owner (`entrant_id` or `None`) at `target`, delivering them on this process's next callback.

### `WRITE`

- Target cell: `target = operand % arena_size`; value: `value & 0xFF` (`value` must be an `int`, not `bool` or `None`).
- Reach-checked identically to `READ`; out-of-reach writes are discarded cleanly (`REJECTED_OUT_OF_REACH`) without forfeit.
- When in reach:
  1. Sets `arena[target] = value & 0xFF` and `owner[target] = self_entrant_id`.
  2. Increments the entrant's `mem_writes` count.
  3. **Disrupts** every process of every *other live* entrant whose current anchor is at `target`.

### `SENSE`

- **Manifest compatibility:** An agent that depends on `SENSE` can declare `sense` in `agent.yaml` so preflight can reject a ruleset that lacks it:
  ```json
  "capabilities": { "version": 1, "required": ["sense"] }
  ```
  Active Sensing makes `SENSE` available to all agents and sets `context.sensing_window` to `27`.
- Target cell: `target = operand % arena_size`.
- Reach-checked identically to `READ` and `WRITE`:
  - Out of reach → refused (`REJECTED_OUT_OF_REACH`), `previous_action_applied = False`, `previous_sense_anchors = None`.
  - In reach → samples all distinct anchor addresses of **other live entrants' processes** with:
    ```text
    circular_distance(enemy_anchor, target) <= 27
    ```
    This is a **55-cell inclusive window** (`target - 27` through `target + 27`, wrapped modulo $A$).
- **Exact sampling properties:**
  - Sampled at the exact instant `SENSE` executes.
  - Returns an ascending `tuple[int, ...]` of unique anonymous addresses (`()` if no enemy anchors are in the window).
  - Co-located enemy processes collapse to one address; enemy entrant IDs and process IDs are never exposed.
  - **Disrupted enemy processes are still detected** by `SENSE`.
  - Friendly processes and dead entrants are never included.
  - Sensed opponents receive no notification that they were scanned.

---

## 9. Delayed Observations

All action outcomes are **per-process** and **one-callback delayed**. When process `P` executes an action on callback $k$, its outcome arrives on process `P`'s next eligible callback $k + 1$ inside `ObservationV2`:

```text
Callback k (process P):    returns SENSE(100)
Engine executes now:       samples enemy anchors within [73..127] -> (112,)
... other passes / ticks may run; P might even be disrupted ...
Callback k+1 (process P):  receives observation.previous_action_applied == True
                                    observation.previous_sense_anchors == (112,)
```

Key guarantees:

- `previous_sense_anchors` is a `tuple[int, ...]` when process `P`'s immediately preceding action was an applied `SENSE`, and `None` if `P`'s previous action was a refused `SENSE` or a non-`SENSE` action.
- `previous_read_value` and `previous_read_owner` reflect only an applied `READ` from process `P`'s immediately preceding callback (otherwise `None`).
- On a process's very first callback of the match, `last_callback_tick == 0`, `previous_action_tick == 0`, `previous_action_applied == False`, and all previous-result fields are `None`.
- One process never receives another friendly process's `previous_read_*` or `previous_sense_anchors` through `ObservationV2` (though processes of the same entrant may share state via `self` attributes).

---

## 10. Disruption and Recovery

When an enemy `WRITE` lands on cell `target`, every live enemy process whose current anchor equals `target` is **disrupted**:

- **Duration (`disruption_duration = 1`, `disruption_slot_limit = None`):** The hit process is marked `disrupted_until_tick = current_tick + 1`. It is suppressed for the **remainder of the current tick** and automatically recovers at the beginning of the **next tick**.
- **Effect while disrupted:** The process cannot be chosen to act for the rest of the tick, and its remaining quota share is redistributed to its eligible sibling processes. Disrupting one attacker can give another attacker more actions in that tick.
- **Friendly immunity:** Writing on a cell occupied by one of your own processes never disrupts your own process.
- **Stacking:** Multiple hits on the same tick keep `disrupted_until_tick = current_tick + 1` (disruption does not stack across future ticks).
- **Visibility:** A disrupted process retains its anchor position and can still be detected by an enemy `SENSE`.

---

## 11. Information Isolation

Active Sensing enforces strict partial information:

- `observation.visible_enemy_anchor_addresses` is **always `()`** on every callback (`sensing_mode = "active"`).
- Agents receive only `MatchContextV2` (their own `agent_id`, derived per-entrant seed, `arena_size`, `tick_limit`, isolated `rng`, resolved `parameters`, and `sensing_window = 27`) and their own per-callback `ObservationV2`.
- Agents do **not** receive opponent core coordinates, opponent process lists/reaches/shares, global memory arrays, opponent scores, or other entrants' random streams.
- Agents must not reach outside `ObservationV2` and `MatchContextV2` (for example by inspecting global state, environment variables, or engine internals).

---

## 12. Scoring

Scores start at `0` for every entrant and accumulate each tick using `Config.weights`:

| Component | Default Weight | When Awarded |
| --- | --- | --- |
| **Kill (Core Capture)** | `kill = 5.0` | Immediately during end-of-tick `apply_core_capture` to the entrant whose `WRITE` took the victim's final core cell. |
| **Alive** | `alive = 1.0` | At end of each tick (after core capture) to every entrant with `alive == True`. |
| **Territory** | `territory = 1.0` per `territory_bucket = 64` cells | At end of each tick: `(owned_cells // territory_bucket) * territory`. |

> **Worked example — tick scoring:**
> On tick 20, Entrant A is alive, owns `135` arena cells, and captures Entrant B's final core cell during tick 20.
> At default weights (`alive=1.0`, `kill=5.0`, `territory=1.0`, `territory_bucket=64`):
> - Capture kill bonus: `+5.0`
> - Alive bonus: `+1.0`
> - Territory bonus: `(135 // 64) * 1.0 = 2 * 1.0 = +2.0`
> - Total points gained on tick 20: **`+8.0`**.

---

## 13. Termination, Draws, and Tournament Tiebreaks

### Match termination

A match terminates at the end of tick `t` as soon as either condition holds:

- `alive_count <= 1`:
  - `1` entrant alive → `termination_reason = "last_agent_standing"`
  - `0` entrants alive (e.g., mutual simultaneous capture or forfeit on the same tick) → `termination_reason = "all_agents_dead"`
- `t == max_ticks` with `>= 2` entrants alive → `termination_reason = "tick_limit"`

### Winner resolution and draws

Under the Active Sensing process runtime:

1. **Single survivor (`len(living) == 1`):** That living entrant wins outright, regardless of score.
2. **Zero survivors (`len(living) == 0`):** The match is a draw (`winner = "tie"`).
3. **Tick limit reached (`len(living) >= 2`):** The living entrant with the highest score wins. If two or more living entrants are tied for the highest score, the match is a draw (`winner = "tie"`).

### Tournament standings and tiebreaks

In `bytefray tournament`, round-robin standings sort entrants by:

1. **Most match wins** (descending)
2. **Highest cumulative score total** across all tournament matches (descending)
3. **Lexicographical `agent_id`** (ascending, deterministic final tiebreak)

Ties are tracked separately in `ties` and do not award fractional wins.

---

## 14. Determinism

Active Sensing matches are **deterministic and cross-platform reproducible**:

- Seeded core placements use a SHA-256 counter stream (never Python version-dependent `random.randrange`).
- Each entrant receives an independent, seed-derived `random.Random` instance in `context.rng`.
- Process quota remainder ties break by ascending `process_id`.
- Evaluation matrices (`bytefray agents evaluate`) pair `candidate_first` and `opponent_first` over identical seat-bound seeded coordinates so seat-order bias is measured rather than averaged away.

Agents must use `context.rng` (never wall-clock time, `id()`, unordered set iteration, or global `random`) to remain deterministic.

---

## 15. Supported Arena Sizes and Configurable Match Parameters

### Arena sizes

| Surface | Default Arena | Supported Arenas under Active Sensing |
| --- | --- | --- |
| `bytefray run` | `512` | Any integer `>= 65` (engine requires `arena_size > 2 * 32 = 64` and non-overlapping 8-cell cores). |
| `bytefray agents test` | `512` | Any integer `>= 65` (pass `--arena <N>` or `--arena-size <N>`). |
| `bytefray tournament` | `512` | Any integer `>= 65` (standard divisions: `256`, `512`, `1024`). |
| `bytefray agents evaluate` | `512` | **`256`, `512` (default), or `1024`** cells. Other sizes fail closed to preserve division comparability. |

### Configurable match parameters

| Parameter | CLI Flag(s) | Default | Active Sensing Notes |
| --- | --- | --- | --- |
| Seed | `--seed` | `1337` (`run`/`tournament`/`test`), `1..8` (`evaluate`) | Drives seeded placement and derived agent RNGs. |
| Tick budget | `--ticks` | `3000` (`run`/`tournament`), `200` (`test`/`evaluate`) | Positive integer. |
| Arena size | `--arena` / `--arena-size` | `512` | See table above. |
| Action quota | `--quota` / `--instr-per-tick` | `8` | Fixed at `8` under Active Sensing (`!= 8` is rejected). |
| Kill weight | `--kill-w` / `--kill-weight` | `5.0` | Points awarded per attributed core capture. |
| Alive weight | `--alive-w` | `1.0` | Points awarded per tick alive (`run`/`tournament`). |
| Territory weight | `--territory-w` | `1.0` | Points per territory bucket per tick (`run`/`tournament`). |
| Territory bucket | `--territory-bucket` | `64` | Cells required per territory scoring bucket (`run`/`tournament`). |
| Explicit starts | `--a-start`, `--b-start`, `--c-start` | Seeded | Direct `bytefray run` only; cores must not overlap. |
| Agent parameters / presets | `--a-param`, `--a-preset`, `--b-param`, `--b-preset` | Manifest defaults | Typed per-agent parameters declared in `agent.yaml` (`bytefray run`). |
