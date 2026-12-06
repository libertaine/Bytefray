# Agent Lab

Agent Lab is the second half of the agent-authoring feedback loop. Where
[AGENT_AUTHORING.md](AGENT_AUTHORING.md) covers **create → validate →
test**, this document covers **inspect → debug → modify → repeat**: seeing
exactly what your agent saw and decided at each call, finding where two
runs first behaved differently, and containing a callback that never
returns instead of hanging the tool. See
[docs/specs/agent_lab.md](specs/agent_lab.md) for the full design
rationale and architecture if you need it; this document is the
user-facing reference.

## Mental model

Every native match already writes a canonical `replay.jsonl` — what
actually happened in the arena, tick by tick. `bytefray agents
test`/`agents validate` additionally write an optional `trace.jsonl` —
what your agent was *shown* and what it *decided* at each `reset()`/
`act()` call that produced that replay.

```
replay.jsonl  -- match state: arena bytes, ownership, score, events
trace.jsonl   -- Agent API decisions: Observation in, AgentAction out (or a failure)
```

They answer different questions. "Did I win, when was a core breached or repaired, and how did score evolve?" is a replay question — use `bytefray replay --renderer headless` (or Pygame / Bytefray Spectator). "Why did my agent `SENSE` or `WRITE` that address on tick 37?" or "why was my action rejected?" is a trace question — use `bytefray agents inspect`. Note that `SENSE` queries and delayed receipts are recorded in `trace.jsonl`, not in `replay.jsonl`. Neither artifact replaces the other, and reading a trace never re-runs your agent's code.

## The commands

> **Before running `bytefray` commands:** with the Windows installer, run the session `PATH` line in [INSTALL.md](../INSTALL.md#use-the-bytefray-command-in-powershell) in each new PowerShell window. With the Python wheel, activate its virtual environment.

| Command | Question it answers | Runs agent code? |
|---|---|---|
| `agents validate` | Can the agent satisfy one Agent API lifecycle call? | Yes (one `reset`/`act`) |
| `agents test` | Can the agent play a short real match, and what happened? | Yes (a full development match) |
| `agents inspect <run-dir>` | What did this run's agent see/decide? | No — reads `trace.jsonl` only |
| `agents diverge <run-a> <run-b>` | Where did two runs first disagree? | No — reads two `trace.jsonl` files only |

`inspect`/`diverge` never execute agent code, need no timeout, and take a
plain filesystem path — either a run directory (they look for
`trace.jsonl` inside it) or a direct path to a trace file.

### Trace schemas

The trace header's `schema_version` decides how a file is read:

| Schema | Written by | Records |
|---|---|---|
| **2** | Every current match: `agents test`, `bytefray run --trace`, Designer development tests. Also `agents validate --trace-path`, without the `binding` record (see [Validation traces](#validation-traces)) | `header`, `reset`, `declaration`, `decision_v2`, `binding` (Agent API v2) |
| **1** | Traces kept from earlier releases, including `agents validate --trace-path` traces written before schema-2 validation traces | `header`, `reset`, `decision` (Agent API v1 shape) |

`inspect`, `diverge` and the Designer's Trace Inspector read both. Each
schema is parsed by its own reader and shown in its own format; a schema-2
decision is never converted into the schema-1 shape, and an existing
schema-1 file is never rewritten. Any other version is rejected with
`code: trace_schema_unsupported` (exit `2`).

### Validation traces

Validation uses declared defaults. Pass `--preset NAME` and repeat
`--param KEY=VALUE` to check a particular configuration, with overrides taking
precedence over preset values. Successful validation displays the effective
parameters delivered to `reset()`.

`bytefray agents validate <agent-id> --trace-path <file>` writes a
schema-2 trace of its dry run. Earlier releases wrote schema 1 here,
recasting the API v2 observation into API v1 fields such as `register_a`
and `alive` that the agent never saw. The change applies only to new
traces. Schema-1 validation traces you already have stay readable, and
`inspect` and `diverge` treat them exactly as before.

Validation does not run a match. It resets the agent once in a synthetic
context and makes one `act()` call, so its trace has a different shape
from a match trace:

| Record | In a validation trace |
|---|---|
| `header` | `agents: A=validate`. The entrant is the dry-run fixture in slot `A`, not a match entrant. Seed `1337`. |
| `reset` | The one `reset()` call. `sensing_window` is the window the dry-run context gave the agent: present (`27`) only when you pass `--ruleset bytefray-rules-6-alpha1` (the only Ruleset the CLI offers), otherwise absent. A failed reset carries its diagnostic. |
| `declaration` | One per process the agent declared, after the declarations pass the same checks a match applies. None if declaration fails. Schema 2 has no record for that failure, so `inspect` shows `failures: 0` for the trace; the command's own `stage: declaration` report is the diagnostic. |
| `decision_v2` | The single `act()` callback, for the first declared process only. `action` is the action that passed validation, or `none` if the callback failed (the diagnostic says why). `applied` is always `none`: nothing is applied to an arena. |
| `binding` | Never written. There is no match and no replay, so `inspect` prints `ruleset: not recorded (no binding record)` and `replay_binding: none`. |

The observation is generated by the validation harness, not by an arena.
These fields describe the first callback of a fresh entrant:
`current_tick: 1`, `last_callback_tick: 0`, `previous_action_tick: 0`,
`previous_action_applied: False`, `previous_read_value`/`previous_read_owner:
None` and `previous_sense_anchors` absent. `self_process_id` and
`self_reach` come from the agent's own first declaration. These fields are
fixed values that a real match computes differently:

- `self_anchor: 0` and `own_core_base: 0`. Active Sensing places each
  core from the match seed, and the Ruleset's spawn rule positions the
  process.
- `own_core_size: 8`, the core size every current match uses.
- `visible_enemy_anchor_addresses: []`. Validation has no opponent.

So a validation trace is not a short match trace. `diverge` compares two
schema-2 traces whatever produced them, so comparing a validation trace
with an `agents test` trace runs, but it reports a difference at callback 1.
Their observations differ, and a match records an `applied` result where
validation records none. Use `diverge` on two validation traces (repeated
runs of the same agent agree apart from timing), or on two match traces.
`diverge` compares only callbacks, not the header, `reset` or
`declaration` records. Two validation traces that differ only in
`sensing_window` (with and without `--ruleset`) or in a later declared
process can report `identical`. Check those with `inspect`.

## Inspecting one run

```bash
# Summary: schema, seed, ruleset, tick range, process/decision/reset counts, failures
bytefray agents inspect runs/agents_test/my_agent/<run-label>
```

For a current (schema-2) match:

```text
trace: <data_root>/runs/agents_test/my_agent/<run-label>/trace.jsonl
schema: bytefray.agent_trace v2
match_seed: 1337
supervised: True
agent_call_timeout: 5
agents: A=my_agent, B=v6_watchful_keeper
ruleset: bytefray-rules-6-alpha1
replay_binding: present (not verified; inspect does not read the replay)
  match_id: match_2d20efe4ba3f49ad57d97fb8
  replay_sha256: 7f77b98e89d5940f1dcbb9fc8a2bd909235453735b6f503c80db665034b89591
  entrant_identities: A, B
ticks: 1-5
decisions: 80
processes: 2
  A/main: reach=128 share=1
  B/main: reach=128 share=1
resets: 2
  reset A: sensing_window=27
  reset B: sensing_window=27
failures: 0
```

The Ruleset and replay identity come from the trace's final `binding`
record. `inspect` only reports them: it does not open `replay.jsonl`, so
it never claims the binding has been verified. A trace without a binding
record (for example, from a match that did not finish) is still
inspectable and says `replay_binding: none`.

```bash
# What both agents decided on exactly tick 37
bytefray agents inspect runs/agents_test/my_agent/<run-label> --tick 37

# Just my_agent's decisions in a window around tick 37
bytefray agents inspect runs/agents_test/my_agent/<run-label> --around 37 --window 5 --agent A

# Only one of my_agent's processes (schema 2)
bytefray agents inspect runs/agents_test/my_agent/<run-label> --tick 37 --agent A --process scout

# Only failures
bytefray agents inspect runs/agents_test/my_agent/<run-label> --failures
```

`--agent` matches the entrant id (`A`, `B`, ...). `--process` matches a
process id; process ids are local to an entrant, so combine it with
`--agent` when two entrants use the same name (both starters call theirs
`main`). `--process` on a schema-1 trace is an error
(`code: trace_option_unsupported`, exit `2`): schema-1 decisions have no
process identity.

### Schema-2 decisions (Active Sensing)

Each `decision_v2` record is one `act()` callback to one entrant process.
A process is usually called several times in a tick, so every block is
identified by **tick, entrant, process and callback number**: `callback: 2`
is that process's second callback in that tick, counted in trace order.

```text
tick: 3
agent: B
process: main
callback: 1
wall_time_ms: 0.125
  observation.current_tick: 3
  observation.last_callback_tick: 2
  observation.previous_action_tick: 2
  observation.self_process_id: main
  observation.self_anchor: 780
  observation.self_reach: 128
  observation.own_core_base: 780
  observation.own_core_size: 8
  observation.visible_enemy_anchor_addresses: []
  observation.previous_action_applied: True
  observation.previous_read_value: None
  observation.previous_read_owner: None
  observation.previous_sense_anchors: []
  action: read operand=784 value=None
  applied.status: APPLIED
  applied.normalized_address: 784
  applied.read_value: 206
  applied.read_owner: B
  applied.sensed_anchors: (absent)
```

- `observation.*` is the full `ObservationV2` the process received,
  including the previous READ's feedback (`previous_read_value`,
  `previous_read_owner`) and the visible enemy anchors.
- `action` is what the agent requested (`action: none` if it returned
  nothing usable); `applied.*` is what the engine did with it, starting
  with `applied.status` (`APPLIED`, `REJECTED_INVALID`,
  `REJECTED_OUT_OF_REACH`, `EXCEPTION`). A diagnostic, when present, follows
  as `diagnostic.code`/`stage`/`message`.
- The two sensing fields keep three different states apart, exactly as the
  trace file does:

  | Shown as | Meaning for `applied.sensed_anchors` | Meaning for `observation.previous_sense_anchors` |
  |---|---|---|
  | `(absent)` | Not a SENSE record | No SENSE reflection was due on this callback |
  | `None` | SENSE refused as out of reach | Reflection of a refused SENSE |
  | `[]` | SENSE applied and found nothing | Reflection of an empty SENSE |
  | `[12, 30]` | Anchors the SENSE found | Reflection of those anchors |

**Failures** for schema 2 (`--failures` and the summary's `failures:` list)
are resets with a diagnostic, callbacks with a diagnostic, and callbacks
whose `applied.status` is not `APPLIED` (for example an out-of-reach
rejection, which carries no diagnostic).

**Tick meaning** is the same as for schema 1: `tick` is
`observation.current_tick`, the tick the canonical replay uses for the
result of that callback.

### Schema-1 decisions

A schema-1 trace (for example, an `agents validate --trace-path` trace
written by an earlier release) prints exactly as before. A decision record
shows the full API-v1 `Observation`, and either the `AgentAction` returned
or the diagnostic that explains why not:

```text
tick: 37
agent: A
action_slot: 2
wall_time_ms: 0.412
  observation.pc: 123
  observation.register_a: 1
  observation.register_p: 4
  observation.zero_flag: False
  observation.last_read: 99
  observation.alive: True
  action: write operand=250 value=165
```

**Tick meaning is unambiguous by construction**: a decision record's
`tick` is exactly the tick the observation was produced for — the same
integer the canonical replay's tick uses for the *result* of that
decision. A decision at tick 37 describes what the agent decided while
`replay.jsonl`'s tick-37 snapshot was being produced; the snapshot itself
already reflects that decision's effects (a successful `WRITE`'s byte
change, or a forfeit event for a failed call).

## Comparing two runs

After changing agent code, run `agents test` again and compare the new
run against the old one:

```bash
bytefray agents diverge \
  runs/agents_test/my_agent/2024-01-01T000000-vs-reference \
  runs/agents_test/my_agent/2024-01-02T000000-vs-reference
```

Both traces must have the same schema version. Comparing a schema-1 trace
with a schema-2 trace is refused with `code: trace_schema_mismatch`
(exit `2`) rather than producing a meaningless comparison. As before, exit
`0` means the comparison ran — whether or not it found a divergence — and
exit `2` means it could not run (missing, malformed, unsupported or
mismatched traces).

### Schema-2 divergence

`diverge` walks both traces' `decision_v2` callbacks in file order,
position by position:

1. **Callback identity and order.** At each position the two callbacks
   must have the same tick, entrant, process and callback number. If they
   do not, the result is one of `callback missing from trace a`/`b`,
   `callback identity differs` (for example a different process id),
   `callback order differs` (both callbacks exist in the other trace, at
   another position), or `trace a`/`b ends after N callbacks`.
2. **Content.** With the same identity, the callbacks must have equal
   `observation`, `action`, `applied` result and diagnostic. The reason
   names what differs, for example `reason: action differs` or
   `reason: observation, action, applied_result differ`. The sensing
   fields' absent/`None`/`[]` states are all different values.

**Read `position` first, `reason` second.** `position` is always the first
callback at which the traces stop agreeing. The reason describes what is
different *at that position*, which is not always the root cause. Callback
numbers count a process's calls within a tick in order, so if one trace
lacks a callback in the middle of a tick, the later callbacks of that
process are renumbered. They then line up with the other trace under the
same identity, and the reason is a content difference (usually
`observation, action, applied_result differ`), not `callback missing`.
`callback missing` is reported only when the absent callback is the last
one for that process in that tick, or the following identity no longer
matches. Compare the two printed records to see which one happened.

Never compared: `wall_time_ms`, the diagnostic `message` (free text that
can contain exception text or host paths; its `code`, `stage`,
`exception_type`, `agent_id`, `slot`, `tick` and `action_slot` *are*
compared), the header (seed, names, timeout), and the `reset`,
`declaration` and `binding` records. Process declarations still matter
indirectly: a different process set or share changes the callback
sequence, and a different reach changes `observation.self_reach`.

The trace specification (`docs/specs/v4_api_v2_trace.md` §8) leaves
diagnostics out of a trace's *semantic identity* because their text is
host-specific. `diverge` is a debugging aid, not an identity check: it
compares only a diagnostic's structured fields, which are deterministic,
and ignores its message. A changed failure code is therefore reported
while a changed host path is not.

```text
status: diverged
trace_a: .../trace.jsonl
trace_b: .../trace.jsonl
position: 1
callback_a: tick=1 agent=A process=main callback=1
callback_b: tick=1 agent=A process=main callback=1
reason: observation, action, applied_result differ
--- trace a ---
tick: 1
...
  observation.self_anchor: 1340
...
  action: sense operand=1431 value=None
--- trace b ---
tick: 1
...
  observation.self_anchor: 45
...
  action: sense operand=136 value=None
```

`position` counts callbacks from 1 in file order. Two runs with the same
agents, seed and Ruleset report `status: identical`
(`No divergence found: all N callbacks agree in identity, order and
compared content.`) even though their timings differ.

### Schema-1 divergence

Unchanged. Only the `action`/`diagnostic` at a matched
`(tick, agent, action_slot)` key are compared. `wall_time_ms` and header
metadata (agent display names, seed, timeout) are never compared, so two
runs that made the identical decisions are never reported as diverged
merely because one happened to run faster or was invoked with a
differently-named opponent. A decision present in one trace but missing
from the other at the same key (including one trace simply being shorter)
is itself reported as a divergence — never silently ignored — at the
first tick/agent where that happens.

```text
status: diverged
trace_a: .../trace.jsonl
trace_b: .../trace.jsonl
tick: 12
agent: A
reason: action/diagnostic differ
--- trace a ---
tick: 12
...
  action: write operand=250 value=165
--- trace b ---
tick: 12
...
  action: write operand=250 value=200
```

### Limitations

- `diverge` reports only the *first* divergence, not a full diff.
- It compares decisions, not arena state. Use the replays for that.
- `inspect` reports the replay binding but does not verify it against
  `replay.jsonl`. `battle_engine.spectator_derivation.verify_pair` performs
  that check.
- The Designer's Trace Inspector shows schema-2 process and callback
  identity in each decision block but has no process filter; use
  `agents inspect --process` for that.

## Timeout semantics

`--timeout SECONDS` (default `5.0`, valid range `0.1`–`300.0`) applies
uniformly to worker startup + agent load, `reset()`, and *each individual*
`act()` call — one number, not four. When a call exceeds it:

| Stage | Diagnostic | Effect |
|---|---|---|
| load | `agent_load_timeout` | Match never starts (initialization failure) |
| reset | `agent_reset_timeout` | Match never starts (initialization failure) |
| act | `agent_action_timeout` | That entrant forfeits; the match continues with the survivor |

A worker that crashes or exits unexpectedly is reported as
`agent_worker_exited`; a response that can't be parsed is
`agent_worker_protocol_error`. All five reuse the same structured
diagnostic shape (`code`/`stage`/`message`) every other Agent API failure
already uses — there is no separate error vocabulary to learn.

`agents test`/`agents validate` are supervised by default at their CLI
entry points (5-second timeout); `bytefray run`/`bytefray tournament`
remain completely unsupervised and untimed, exactly as before Agent Lab
existed — nothing about normal match/tournament execution changed.
`bytefray agents evaluate` is also untimed: it runs each cell's agents
without per-call supervision, in its own process or, with `--workers N`
(N > 1), in evaluation worker subprocesses that exist for throughput, not
hang containment. Validate and test a new agent before evaluating it.

## Security boundary

**Agent Lab's worker isolation is development-time hang containment, not
a security sandbox.** Supervised agent code runs with the same OS-level
privileges as Bytefray itself: it can read/write files, open network
connections, spawn further processes, and consume unbounded CPU/memory up
to the timeout. The only guarantee is that Bytefray's own tooling stops
*waiting* for a stalled call and reports which phase stalled. There is no
protection against deliberately hostile code anywhere in this design —
**run only agents you trust**, supervised or not.

## Performance tradeoff

Supervised execution spawns one worker subprocess per Python entrant and
adds an IPC round trip to every `load`/`reset`/`act` call. Measured on a
200-tick, `instr_per_tick=8`, Python-vs-Python development match on this
checkout (best of 3):

| Mode | Wall time (best of 3) |
|---|---|
| unsupervised, untraced (`bytefray run`'s own code path) | ~121 ms |
| unsupervised, traced (`trace_path` set, no timeout) | ~196 ms |
| supervised, traced (default 5.0s timeout, no timeouts hit) | ~811 ms |

Tracing alone is cheap (a few dozen extra milliseconds for a whole
200-tick match) — leaving it on by default (as `agents test`/`agents
validate` do) costs little. Supervision's per-call IPC round trip is the
dominant cost, an order of magnitude slower than the unsupervised path —
this is the accepted, documented tradeoff for being able to name which
phase hung rather than only reporting "the match didn't finish." A
development loop calling `agents test` a handful of times while iterating
on one agent stays well under a second either way; it is not intended for
tight inner-loop use at tournament scale (`bytefray run`/`tournament`
never pay this cost — see "Timeout semantics" above).

## Troubleshooting

**"No trace.jsonl found under directory"** — the run was made with
`--no-trace`, or the path doesn't point at an `agents test`/`agents
validate` run directory. Point `agents inspect`/`diverge` at the exact
directory the failing command printed, or at the `trace.jsonl` file
directly.

**A trace file fails to parse** — `agents inspect`/`diverge` exit `2`
with `code: trace_format_invalid` and a description of the problem, which
usually includes a `file:line` or the record's position after the header.
A few low-level type errors name only the file. A
trace is only ever malformed if something outside Bytefray's own writer
touched it (hand-edited, copied mid-write, or from an incompatible
schema version) — the writer itself flushes one complete JSON line per
record, never a torn partial write under a normal process kill (see
`battle_engine.agent_trace.TraceWriter`'s docstring for exactly what is
and isn't guaranteed).

**`code: trace_schema_unsupported` / "unsupported trace schema version"**
— the trace's header names a schema version other than 1 or 2, so it was
written by a different Bytefray version than the one reading it. Trace
files are not intended to outlive the Bytefray version that wrote them
across a schema bump; inspect it with the version that wrote it, or re-run
`agents test`/`agents validate` to produce a fresh one. (Before schema-2
support, inspecting any current match trace failed this way with
`trace_format_invalid`.)

**`code: trace_schema_mismatch`** — `diverge` was given one schema-1 and
one schema-2 trace. A typical cause is comparing a trace kept from an
earlier release (schema 1, for example an old `agents validate
--trace-path` trace) with a current one (schema 2). Re-run the older
command to get a schema-2 trace, then compare.

**A validation trace and an `agents test` trace diverge at callback 1** —
expected. Validation uses a synthetic observation and applies nothing (see
[Validation traces](#validation-traces)), so it never matches a real
match's first callback.

**A supervised run is much slower than I expected** — see "Performance
tradeoff" above; this is expected for the supervised path. If you don't
need hang containment for this particular run, `--timeout` still defaults
to on for the CLI, so there is currently no `--no-timeout` escape hatch
short of calling the library functions (`test_agent`/`validate_agent`)
directly with `timeout=None`, which is what `bytefray run`/`tournament`
already do.

**My agent's `input()` call raised `EOFError` under a supervised run** —
expected and intentional: a supervised worker's protocol messages travel
over the same stdin/stdout pipes an ordinary Python process would expose
to `input()`/`print()`. The worker redirects agent-visible `stdout` to
`stderr` and agent-visible `stdin` to an empty, already-at-EOF stream
before any agent code runs, specifically so agent I/O can never desync
the protocol — `print()` for debug output is safe (it lands on stderr,
visible in the worker's captured crash context on a later failure), but
an agent should not depend on reading interactively from stdin in either
supervised or unsupervised mode.

## Evaluating a candidate

Validating, testing, and debugging an agent (above, and
[AGENT_AUTHORING.md](AGENT_AUTHORING.md)) tell you whether it works. They
don't tell you whether it's *getting better*. That's what `bytefray
agents evaluate` answers: run a candidate (and, optionally, a baseline to
compare against) against an explicit set of opponents and seeds, and see
where it won, lost, and — if you gave it a baseline — where it improved
or regressed. See [docs/specs/agent_evaluation.md](specs/agent_evaluation.md)
for the full design rationale.

### Evaluation vs. tournament

`bytefray tournament` answers "who won, what are the standings" for a
symmetric group of peers — every entrant plays every other entrant once
per round. `bytefray agents evaluate` answers a different question: "did
*this* candidate improve relative to *this* baseline," against an
asymmetric, author-chosen matrix — the candidate (and baseline) each play
every listed opponent at every explicit seed; opponents never play each
other. If you want standings among a group of peers, use `tournament`. If
you're iterating on one agent and want to know whether your last change
helped, use `agents evaluate`.

### Running an evaluation

```bash
bytefray agents evaluate my_agent \
    --opponents v6_practice_hunter,v6_lattice_architect \
    --seeds 1,2,3,4,5 \
    --ticks 200
```

Under Active Sensing (`bytefray-rules-6-alpha1`), `agents evaluate` supports the three standard tournament arena sizes: **`256`**, **`512` (default)**, and **`1024`** cells via `--arena` (or `--arena-size`). Unsupported arena sizes fail closed so division comparisons remain well-defined. Flag aliases `--arena`/`--arena-size`, `--quota`/`--instr-per-tick`, and `--kill-w`/`--kill-weight` match `bytefray run` and `bytefray tournament`.

This prints the resolved match count before running anything:

```text
candidate: my_agent
baseline: none
opponents: v6_practice_hunter, v6_lattice_architect
seeds: 1, 2, 3, 4, 5
ticks: 200
arena size: 512
subjects: 1  opponents: 2  seeds: 5
matches: 20
Entrant orientation: both
Arena alignment: ruleset_v6_alpha1_seeded_placements -- translation robustness not evaluated
```

Note **20** matches, not 10: every `(opponent, seed)` pair runs under **both entrant orientations** by default (`candidate_first` and `opponent_first` over identical seat-bound seeded coordinates) — see "Entrant orientation" below. Add `--dry-run` to inspect the matrix without running any match. Compare against a previous version of your agent with `--baseline`:

```bash
bytefray agents evaluate my_agent_v2 \
    --baseline my_agent_v1 \
    --opponents v6_practice_hunter,v6_lattice_architect \
    --seeds 1,2,3,4,5
```

Seeds can also be given as an inclusive range (`--seed-range 1:8`). Every seed is used verbatim so each evaluation cell can be reproduced directly with `bytefray agents test`.

### Reusable evaluation presets

Evaluation presets are separate from an agent's parameter presets. Their optional `ruleset` field accepts only `bytefray-rules-6-alpha1`; a preset naming a retired Ruleset (including `bytefray-rules-4`) is rejected during preset loading as retired. Omitting `ruleset` evaluates under Active Sensing; `arena_size` (when specified) must be one of `256`, `512`, or `1024`. Multi-entrant group evaluation (`--group`) is retired; see [Group evaluation (retired)](#group-evaluation-retired).

A small YAML file can save an opponent/seed/ticks/orientation combination you run repeatedly:

```yaml
# <BYTEFRAY_ROOT>/evaluation_presets/standard.yaml
schema: bytefray.evaluation_preset
schema_version: 1
description: Standard Active Sensing evaluation against bundled competitive agents.
opponents: [v6_practice_hunter, v6_lattice_architect, r0n_kudzu]
seeds: [1, 2, 3, 4]
ticks: 200
orientation: both
```

Run it with `--preset`:

```bash
bytefray agents evaluate my_agent --preset standard
```

Candidate is deliberately **not** required in the file above — a preset
usually describes "evaluate whichever agent I'm currently developing
against this fixed opponent/seed matrix," so the positional candidate
argument still works exactly as shown. A preset *may* also set `candidate`
(and `baseline`) for a fixed-subject preset (e.g. a standing regression
check against one released agent); an explicit positional argument always
overrides it. Any other flag you pass explicitly — `--ticks`, `--opponents`,
`--seeds`/`--seed-range`, `--single-orientation`/`--both-orientations` —
overrides the preset's own value for that field the same way; unset fields
fall back to the ordinary CLI defaults. `--workers` is never a preset
field — it's how fast this machine runs the evaluation, not what the
evaluation is, and a preset run at `--workers 1` and `--workers 8`
resolves to the identical `evaluation_id` and identical per-cell results.

A preset is purely a convenience for constructing the request: once
resolved, an evaluation started from `--preset standard` is indistinguishable
from the same flags typed out by hand — it never affects `evaluation_id`,
never introduces a second execution path, and an in-progress evaluation's
resume behavior is governed entirely by its own already-written
`evaluation.json`, never by whatever the preset file currently contains.
See `bytefray agents evaluation-presets list|show|validate` to discover,
inspect, and check presets, and
[docs/V1_6_PHASE3_EVALUATION_PRESETS.md](archive/v1/V1_6_PHASE3_EVALUATION_PRESETS.md)
for the full design record.

### Entrant orientation

Even under Active Sensing's chunked, rotating-start scheduler (`chunk_size = 2`, rotating first mover each tick), seat A still moves first on tick 1 and occupies seat 0 of the seeded placement. Running only `candidate_first` leaves seat-order asymmetry unmeasured.

By default, `agents evaluate` runs **both entrant orientations** for every `(opponent, seed)` pair: `candidate_first` (candidate in seat A) and `opponent_first` (opponent in seat A, sharing the same seat-bound seeded coordinates). Each orientation is an independent cell with its own `schedule_id`, artifact directory, and replay/result pair — never averaged away — while always reporting outcomes from the evaluated subject's perspective.

Pass `--single-orientation` to run `candidate_first` only (half the matrix size). Output explicitly discloses that single-orientation evaluations do not generalize across entrant order.

### Reading the results

Without `--baseline`, you get one aggregate per subject — pooled across both orientations — followed by the per-orientation breakdown and a concise per-opponent `W-L-T` breakdown:

```text
[candidate] my_agent
  win rate: 14/20 (70%)
  wins=14 losses=4 ties=2 played=20
  score_avg=42.1 score_differential_avg=6.3 ticks_avg=198
  territory_avg=54.20% territory_differential_avg=8.40%
  candidate_first: 8/10 (80%)   opponent_first: 6/10 (60%)
  by opponent:
    v6_practice_hunter: 8W-1L-1T (8/10 (80%), score_avg=48.5, diff=+11.2)
    v6_lattice_architect: 6W-3L-1T (6/10 (60%), score_avg=35.7, diff=+1.4)
```

Win rate is always shown with its raw counts (`14/20`), never a bare percentage. With `--baseline`, you additionally get a per-cell comparison with directly executable rerun commands using the real candidate and baseline agent IDs (and `--arena <N>` whenever a non-default arena size such as `256` or `1024` was used):

```text
comparison: 2 improved, 1 regressed, 6 unchanged, 1 inconclusive (of 20 matched cells)
regressions:
  opponent=v6_lattice_architect seed=4 orientation=opponent_first placement=seed_4
    candidate: loss  baseline: tie
    rerun candidate: bytefray agents test --evaluation path/to/evaluation.json --cell <candidate-schedule-id>
    rerun baseline:  bytefray agents test --evaluation path/to/evaluation.json --cell <baseline-schedule-id>
```

`improved`/`regressed`/`unchanged` come from one deterministic rule: the
candidate's and baseline's own `win`/`tie`/`loss` outcome at the same
`(opponent, seed, orientation)` cell, ranked `win > tie > loss`. Nothing
else — not score, not territory — ever flips this classification; those
are reported alongside every cell as supporting data, never as a hidden
tiebreaker. A cell where either side failed to initialize (a fact about
that side's own code, not a real match) is reported separately as
**inconclusive**, not silently folded into "unchanged." Orientation joins
the comparison key too: a candidate's `candidate_first` cell is never
compared against a baseline's `opponent_first` cell for the "same" nominal
matchup. Notice the printed rerun command for an `opponent_first` row: it
reproduces the cell byte for byte, with the opponent (not the subject) in
the always-first-acting slot, matching exactly how that cell actually ran.

### Statistical evidence (v1.6 Phase 4)

With `--baseline`, the comparison summary is followed by a concise
`evidence:` block:

```text
evidence:
  candidate (my_agent_v2): 14/20 (70%)  95% CI [48%, 85%]
  baseline (my_agent_v1): 8/20 (40%)  95% CI [22%, 61%]
  paired: candidate better in 6/9 discordant conditions (67%)  95% CI [35%, 88%]  exact two-sided p=0.508
  consistent: every group with discordant pairs favors the candidate
  consistent: every group with discordant pairs favors the candidate
```

Each win-rate interval is a **Wilson score interval** — the standard
choice for a small-sample binomial proportion, unlike the naive normal
approximation, which misbehaves near 0% or 100%. It describes uncertainty
about the observed proportion **within this specific evaluated sample**,
not a claim about the agent's "true" win rate against some larger,
unevaluated population — Bytefray's opponents and seeds are explicit,
author-chosen values, not random draws. Ties are never credited as a
half-win: the interval is over win vs. not-win, and `tie_rate`/`loss_rate`
are always available alongside it (see `evaluations show` below) so a high
tie rate is never hidden.

The `paired:` line is an **exact** two-sided test (the exact sign test /
exact McNemar test) over *discordant* paired conditions — cells where the
candidate and baseline actually disagreed (one classified `improved`, the
other `regressed`, per the same `win > tie > loss` rule described above).
It answers "of the conditions where the two sides disagreed, how lopsided
was that disagreement," not "did the candidate win more matches overall."
No p-value is ever presented as a bare `SIGNIFICANT`/`NOT SIGNIFICANT`
verdict, and "not significant" never means "no difference" — read the
magnitude (`6/9`, `67%`) and the interval before the p-value.

The two `consistent:`/`mixed:` lines describe whether every opponent (and
every orientation) that had at least one discordant pair pointed the same
direction — opponent and orientation are real blocking factors, and a
pooled number can hide a candidate that only wins against one opponent, or
only when scheduled first. `bytefray agents evaluations show <id>` prints
the full by-opponent/by-orientation breakdown behind those two lines (see
"Evaluation history" below); the live CLI keeps this block short on
purpose. Analysis is always **derived** from the evaluation's own cells,
never persisted in `evaluation.json` — it works on any existing valid
evaluation artifact, including ones produced before v1.6 Phase 4 shipped,
with no need to re-run anything. See
[V1_6_PHASE4_EVALUATION_ANALYSIS.md](archive/v1/V1_6_PHASE4_EVALUATION_ANALYSIS.md)
for the full statistical design, formulas, and limitations.

### Behavior profile (v1.6 Phase 5)

Win rate and score tell you *whether* a candidate did well. They don't
tell you *how* it played — two agents can have similar win rates while
using genuinely different strategies, or different win rates while
playing similarly. Since v1.6 Phase 5, `agents evaluate` prints a concise
`behavior:` block alongside (never merged into) the `evidence:` block
above:

```text
behavior:
  survival: 100% (n=40)   writes/tick: 8.00
  territory: last=31.7%  peak=31.7%  avg=17.1%  retention=100%
  kills: 0.00/match   deaths: 0.00/match
  orientation-sensitive dimensions: territory_last_pct, territory_max_pct
```

Eleven independent dimensions are computed (never combined into one
score): `survival_fraction`, `writes_per_tick`, `writes_per_alive_tick`,
`territory_last_pct`/`territory_max_pct`/`territory_avg_pct`,
`territory_retention` (how much of peak territory was still held at
match end), `territory_spread` (peak minus average — how "peaky" vs.
sustained occupancy was), `kills_per_match`, `kill_involvement_rate`, and
`deaths_per_match`. Every dimension reports a sample count and range
alongside its mean, and reports insufficient data explicitly rather than
a fabricated zero when nothing contributed.

**Behavior is computed entirely from each cell's own already-written
`result.json`** (not the tick-by-tick replay) — nothing here reads
`outcome`, `score_subject`, or `score_opponent`; the input type Phase 5's
analysis functions accept structurally cannot carry those fields. Two
agents with an identical win rate can still show a materially different
behavior profile, and the reverse.

Under Active Sensing (`bytefray-rules-6-alpha1`), `kills_per_match` and `deaths_per_match` measure **core captures** caused and suffered (whereas historical Ruleset v1 artifacts had no core-capture kill mechanic and therefore recorded `0`).

`bytefray agents evaluations show <id>` prints the same profile with a
full by-opponent/by-orientation breakdown (pass `--no-behavior` to skip
it — each scored cell's `result.json` is read once, ~5-6ms/cell measured,
which adds up on a stress-scale, thousands-of-cells artifact; `evaluations
list` never reads this data regardless of the flag, so listing stays
cheap at any scale). Like `analysis:`, behavior is always **derived**,
never persisted in `evaluation.json` — it works on any existing valid
evaluation artifact, including ones produced before Phase 5 shipped. See
[V1_6_PHASE5_BEHAVIOR_ANALYSIS.md](archive/v1/V1_6_PHASE5_BEHAVIOR_ANALYSIS.md) for
the full dimension list, normalization, validation corpus and findings
(including a genuinely ambiguous one, reported honestly), and what was
deliberately deferred (replay-derived territory trajectory, write-
concentration metrics, a combined behavioral-distance scalar, clustering).

### Inspecting a regression

A completed regression cell comes with a command that selects it by schedule ID.
Designer’s **Test in Agent Lab** uses the same command. It uses the recorded
arena, orientation, seed, tick limit, weights, effective parameters and verified
archived agent revisions. Keep the original result, replay, and revision files
available. The catalog’s live agent folders are unaffected.

Reproduction runs archived Python source, which may differ from the installed
revision. Both entrants must have complete source identity and archive evidence.
Verification establishes which code will run. Code safety is unverified, and
the agents run unsandboxed with your permissions. Proceed only when you trust
both agents. Designer shows both agent IDs and archive revisions and asks you
to confirm. The CLI runs without a prompt, including in automation.

Generated commands use PowerShell quoting on Windows and POSIX shell quoting
on Linux and macOS. Historical cells with insufficient evidence can still
be inspected as replays when their replay artifacts are available.

```bash
bytefray agents test --evaluation path/to/evaluation.json --cell <schedule-id>
bytefray agents inspect <printed-run-dir>
```

Bulk evaluation itself always runs **untraced and unsupervised**
(no `trace.jsonl`, no timeout) because tracing/supervision cost real wall
time per match and most of a matrix's cells are never the ones you need
to look at closely; rerunning the one cell you care about through
`agents test` gets you a full trace at negligible extra cost.

### Resuming and retrying

Rerunning the identical `bytefray agents evaluate` command against the
same `--output` directory resumes: every already-completed cell is
trusted (after verifying its recorded seed/entrants/`match_id` and replay
digest, exactly like `tournament`'s resume behavior) rather than rerun.
`--retry-failed` reruns only cells that recorded a genuine tool/
infrastructure failure — an agent's own loss, forfeit, or initialization
failure is a valid evaluation outcome and is never retried implicitly.

### Limitations

Evaluation is Python-agent-only (Agent API v2 under Active Sensing) and supports the three standard division arena sizes (`256`, `512`, `1024`). Evaluations from different arena sizes produce distinct `evaluation_id` values and are classified as `changed_condition` (never falsely aligned) in `agents evaluations compare`.

Both-orientations coverage makes an evaluation entrant-order-fair over each seed's seat-bound placement geometry; it does not evaluate arbitrary address translation beyond the selected seeds.

### In the Designer

The Agent Development tab's **Evaluate…** dialog has two explicit modes:

- **Pairwise** is the existing default. It retains Candidate, optional
  Baseline, Opponents, and the recommended both-orientations control.
- **Group (3+ entrants)** is retired. It required Ruleset v2, which is no
  longer executable, so selecting it shows "Group evaluation is retired (V6
  Phase 2B.12)" and Run stays disabled.

Pairwise results retain Candidate/Opponent/orientation language and allow an
exact **Test in Agent Lab** rerun. Earlier group results instead show Roster, Layout,
and Seat assignment. Their canonical **Open Replay** action remains available,
but Agent Lab rerun is disabled because `agents test` has a pairwise-only
signature and cannot faithfully reproduce a multi-entrant cell.

### Group evaluation (retired)

Multi-entrant evaluation required Ruleset v2 (`bytefray-rules-2`), which V6
Phase 2B.12 retired, so `--group` is refused with a message saying so.
Existing group evaluation artifacts (schema 6) remain readable. The rest of
this section describes those artifacts. Bytefray 5.0.0 and earlier ran three
or more agents together in every cell with:

```bash
bytefray agents evaluate focus_agent --ruleset bytefray-rules-2 --group \
  --opponents roster_agent_b,roster_agent_c --seeds 1,2,3
```

Here all three physical entrants share each match. The Focus designation is a
presentation aid; group analysis remains symmetric across the roster. Standard
layouts vary starting placement, while exhaustive seat assignments generalize
pairwise entrant order. Matrix size is `seeds × 3 layouts × distinct seat
assignments`, so it grows factorially for fully distinct rosters (18 cells per
seed at N=3, 72 at N=4, and 360 at N=5). Duplicate identifiers are supported
for self-play and reduce the number of distinct permutations. In that case,
winner/survival/capture rates use **physical entrant instances** as their
denominator; Bytefray does not invent one logical outcome for multiple seats.

Rerun the same command with the same output directory to resume verified
completed cells. Evaluation History reads the persisted group classification
and uses roster/layout/seat wording for schema-v6 artifacts while retaining
historical pairwise v4/v5 presentation.

### Evaluation history (v0.7)

Every `bytefray agents evaluate` run since v0.7 writes `bytefray.evaluation`
**v2**: the same artifact shape described above, plus a readable planned
identity for the candidate/baseline/every opponent occurrence, the full
effective match configuration (arena size, action budget, win mode,
weights, tick limit), a narrow `rules_compatibility_id` (bumped only when
scoring/winner-resolution/scheduling semantics that affect comparability
actually change), `created_at`/`updated_at`/`finished_at` lifecycle
timestamps, and explicit duplicate-occurrence coordinates. `evaluation_id`
remains a deterministic plan identity, never a run-occurrence ID or a
location/time/outcome — but the v2 payload is richer than v1's, so a v2 id
is never mistaken for a v1 id (`evaluation-v2_...` vs. `evaluation_...`).
v1 artifacts from before v0.7 remain fully readable and are never rewritten.

If the candidate's, baseline's, or an opponent's source changes mid-run
(rare, but possible if you edit an agent while a large matrix is still
executing), the evaluation stops at the first detected drift rather than
silently mixing revisions: the artifact is marked
`lifecycle_state: "aborted"`, `abort_reason: "source_drift"`, every cell
completed before the drift is preserved, and a fresh evaluation is required
to continue (which happens automatically, since the changed source now
produces a different `evaluation_id`/output path anyway).

New history commands read any past evaluation without rerunning it:

```bash
bytefray agents evaluations list                          # every discovered evaluation
bytefray agents evaluations show <evaluation-id-or-path>   # one evaluation in detail
bytefray agents evaluations show <selector> --verify       # + deep replay/result verification
bytefray agents evaluations compare <left> <right>         # right relative to left
```

`compare` never uses the stored candidate-vs-baseline verdicts as its
primary signal; it independently aligns the two evaluations' candidate
cells by shared condition (opponent identity, seed, configuration, rules
compatibility, arena alignment, entrant orientation, duplicate occurrence —
deliberately excluding candidate identity, since that's the thing being
compared) and reports
`improved`/`regressed`/`unchanged`/`inconclusive` with honest denominators,
same as a single evaluation's own comparison table. A candidate whose
*logical id* changed between the two evaluations is reported as "different
candidates," not silently treated as a revision of the same one. See
`docs/specs/evaluation_history.md` for the full identity, lifecycle,
drift, and comparison semantics, including v1's honest limitations (v1
never persisted enough to recover genuine executable identity for
historical opponents/candidates, so `evaluations compare` against a v1
artifact reports those dimensions as unknown rather than guessing).

Since v1.6 Phase 4, `evaluations show` also prints an `analysis:` section —
the same Wilson-interval/exact-paired-test evidence the live CLI shows
(see "Statistical evidence" above), but with the full by-opponent and
by-orientation breakdown always expanded, since `show` is already the
"drill deeper" workflow. This works on any historical v1 or v2 artifact,
derived on the fly from its own cells, never from a stored, potentially
stale statistic. `evaluations compare` prints one shallower
`statistical evidence:` line over its own already-aligned rows — it does
not break that down by opponent/orientation, since the two compared
evaluations may not even share the same opponent/seed set; its existing
`unmatched`/`changed_condition` counts already disclose how much of each
side went unmatched.

Since v1.6 Phase 5, `evaluations show` also prints a `behavior:` section
(see "Behavior profile" above) — the same eleven-dimension profile the
live CLI's concise block summarizes, with the full by-opponent and
by-orientation breakdown always expanded, on by default and skippable with
`--no-behavior`. `evaluations compare` does not currently show a behavior
section (deliberately deferred — see the Phase 5 record's discussion of
why cross-artifact behavior comparison needs its own design pass).

### Agent revisions (v0.8)

Since v0.8, every `bytefray agents evaluate` run durably archives the exact
source of the candidate, baseline (if any), and every opponent — not just
their identity, an actual byte-for-byte copy — at the moment the plan
freezes, before any cell executes. This closes a real gap `evaluations
show`'s planned identity alone couldn't: identity tells you *whether* a
historical evaluation's source matches something, but not what that source
*was* once you've since edited or deleted the live agent.

```bash
bytefray agents revisions list <agent-id>              # every preserved revision relevant to this agent
bytefray agents revisions show <revision-id>            # provenance, omissions, local verification
bytefray agents revisions restore <revision-id> --to <dir>   # write the preserved files to <dir>
```

`evaluations show <selector>` prints each role's revision id next to its
identity; `--verify` also checks that the local store's copy of each
referenced revision still verifies, distinguishing "not available on this
machine" (never treated as corruption — a copied evaluation directory
without its original revision store, or a store that's since been cleaned
up, is expected to read this way) from "invalid" (a snapshot is present but
its bytes don't reconstruct the fingerprint it's filed under — this *is*
a verification failure).

Restoring composes with the rest of the toolchain rather than adding a new
one: `restore` just writes plain files to a directory (never implicitly
into `agents/<id>/`, and never overwriting a non-empty target without
`--force`), and the existing `agents validate`/`agents test`/`agents
evaluate` commands work on that directory exactly like any other agent
folder. A revision is `complete` only when nothing under the agent's
directory had to be omitted (an external symlink target, an unreadable
file); an incomplete revision still has a real, useful identity for
deduplication and comparison, but `restore` reproduces only what was
actually captured, and says so. See `docs/specs/agent_revision.md` for the
full identity/storage/verification design, including exactly what a
revision does and does not preserve.

### Orientation-aware evaluation and fixed arena alignment (v0.9)

Since v0.9, `bytefray agents evaluate` runs both entrant orientations by
default (see "Entrant orientation" above) — `bytefray.evaluation` bumps to
**schema v4**/**identity v4** to carry this: each cell gains
`orientation`/`orientation_index`, and each evaluation gains
`orientation_mode` (`"both"` | `"candidate_first_only"`) and
`arena_alignment_mode` (`"fixed"`, v0.9's only value). Both are threaded
through identity and cross-evaluation comparison the same way
`rules_compatibility_id` already is; `rules_compatibility_id` itself is
unaffected — this is an evaluation-methodology change, not a change to
scoring, winner resolution, or scheduling. v1/v2/v3 artifacts remain fully
readable and are never rewritten: `evaluations show`/`compare` recover
every historical cell's orientation as `candidate_first` and every
historical evaluation's arena alignment as `fixed` — both are certain
historical facts (no prior version of this tool could have produced
anything else), reported as *recovered*, not *unknown*, and not silently
guessed either.
