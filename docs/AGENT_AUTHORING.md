# Bytefray Agent Authoring Guide

Bytefray agents are Python programs written against
[Agent API v2](AGENT_API_V2.md), the supported agent contract. Every match
runs under **Active Sensing (Alpha)** (`bytefray-rules-6-alpha1`), the only
product Ruleset, which is also what an omitted `--ruleset` means.

- Want a fast 10-step walkthrough with a `SENSE`-ready starter and valid typed YAML? Start with **[QUICK_START.md](QUICK_START.md)**.
- Need the complete gameplay specification (core capture, reach contract, scheduling, `SENSE`, disruption, scoring)? Read **[RULES_ACTIVE_SENSING.md](RULES_ACTIVE_SENSING.md)**.

> **Before running `bytefray` commands:** the commands in this guide need `bytefray` on `PATH`. With the Windows installer, run the session `PATH` line in [INSTALL.md](../INSTALL.md#use-the-bytefray-command-in-powershell) in each new PowerShell window. With the Python wheel, activate its virtual environment and set `BYTEFRAY_ROOT` before the first command to use a separate data root.

Python agent execution is not sandboxed. Designer asks before executing
archived Python during evaluation reproduction. Review the
[recorded execution workflow](AGENT_LAB.md#inspecting-a-regression) and run
agents you trust.

## Supported and retired agent forms

| Form | Status |
|---|---|
| Python, Agent API v2 (`kind: python`, `api_version: 2`) | **Supported.** Created, validated, tested and run by every `bytefray` command and by Agent Designer. |
| Python, Agent API v1 (`api_version: 1`) | Retired from execution. `agents validate` reports `agent_api_version_unsupported`, and a match refuses it. |
| Native VM built-ins (`runner`, `writer`, …) and blob agents | Retired from execution. A match reports them as unknown agents. |
| Redcode warriors | Retired from execution. |

Recorded replays and results of retired forms remain readable. To run one,
use the release that last executed it: Bytefray 5.0.0 for Agent API v1, VM
and blob agents. [AGENT_API_V1.md](AGENT_API_V1.md) is kept as the historical
v1 contract, and [COMPATIBILITY.md](COMPATIBILITY.md) records each
retirement.

User agents live under the configured writable data root in
`agents/<discovery-name>/`. The directory name is the CLI discovery ID.

## Create an agent

The fastest way to get a valid, immediately discoverable agent is
`bytefray agents create`:

```bash
bytefray agents create my_agent
```

This writes an Agent API v2 agent, `agents/my_agent/agent.yaml` and
`agents/my_agent/agent.py`, under the configured writable data root. Agent
API v2 is the default and the only accepted value of `--api-version`, so
`--api-version 2` changes nothing and `--api-version 1` is refused. The
command refuses to touch an existing directory or file at that path (there is
no `--force`), and prints the paths it wrote plus a suggested next command:

```text
agent: my_agent
api_version: 2
manifest: <data_root>/agents/my_agent/agent.yaml
source: <data_root>/agents/my_agent/agent.py
Run 'bytefray run --a-type my_agent --b-type <opponent>' to try it.
```

`--template` chooses the starting point:

| `--template` | Starting point |
|---|---|
| `blank` (default) | A minimal skeleton: one process that writes the cell it occupies. |
| `annotated` | The same contract, heavily commented: reading before writing, address wraparound and the per-tick action budget. |
| `window_scout`, `watchful_keeper`, `roaming_reacquirer` | A personal copy of a teaching starter, with its parameters and presets. Its manifest gets your ID as `name` and a `display` label such as `my_scout (Window Scout copy)`. |

```bash
bytefray agents create my_annotated --template annotated
bytefray agents create my_scout --template window_scout
```

Agent Designer's **New Agent…** dialog offers the same choices as its
"Starting point" list. Every template is a starting point to edit, not a
strategy worth keeping as-is.

Edit the generated `agent.py`, then validate before running a real match:

```bash
bytefray agents validate my_agent
```

## Validate before running

`bytefray agents validate <agent-id>` discovers, loads and resets one Python
agent, calls `declare_processes()`, then dry-runs a single deterministic
`act()` call, without running a full match:

```text
agent: my_agent
status: valid
api_version: 2
dry_run_action: WRITE operand=0 value=165
```

This proves the agent satisfies the Agent API v2 contract for one
deterministic dry-run call: it is discoverable, loadable, resets, declares a
valid process roster and returns one action the runtime accepts. The dry run
accepts `SENSE` (a Window Scout copy reports `dry_run_action: SENSE
operand=91`). It does **not** prove the agent will win, survive, or avoid
failing on a later tick, and it proves nothing about strategy quality,
later-tick correctness, or security sandboxing — see [Agent Lab](AGENT_LAB.md)
for what the `agents validate`/`test` timeout does and does not cover.

On failure, `bytefray agents validate` reports a stable machine-readable
`stage`/`code`, a human-readable `error` message, and exits `2` without a
raw traceback:

```text
agent: my_agent
status: invalid
stage: reset
code: agent_reset_failed
error: Python agent my_agent reset failed: RuntimeError: boom
detail: RuntimeError
```

Validation is supported for Python (`kind: python`) agents only. An Agent API
v1 manifest fails at the `discovery` stage with
`agent_api_version_unsupported`, and an unknown ID reports a clear unknown
result rather than a misleading pass. See [AGENT_API_V2.md](AGENT_API_V2.md)
for the full contract this checks. By default, `bytefray agents validate`
runs its `reset()`/`declare_processes()`/`act()` calls through a supervised
worker process with a 5-second per-call timeout (`--timeout`, see
[Agent Lab](AGENT_LAB.md)) so a genuinely non-returning callback is reported
and recovered rather than hanging the command forever. This is
development-time hang **containment**, not a security sandbox: worker code
runs with the same OS privileges as the CLI itself.

Run a validated agent against another one, such as the practice opponent:

```bash
bytefray run --a-type my_agent --b-type v6_practice_hunter --ticks 100
```

The recommended author workflow is **create → validate → test → replay →
modify → repeat**:

```bash
bytefray agents create my_agent
bytefray agents validate my_agent
bytefray agents test my_agent
bytefray replay --replay <reported-replay-path>
```

The generated agent implements `reset(context)`, `declare_processes()` and
`act(observation)`, as specified in [AGENT_API_V2.md](AGENT_API_V2.md).
Omitting `--ruleset` resolves to `bytefray-rules-6-alpha1` (Active Sensing),
the only Ruleset any agent can be run under. `bytefray-rules-4` (Classic) and
its two alphas are retired; see [COMPATIBILITY.md](COMPATIBILITY.md) and
[releases/CLASSIC_RULESET_RETIREMENT.md](releases/CLASSIC_RULESET_RETIREMENT.md).

## Learning from the bundled agents

`bytefray agents create`'s scaffold is deliberately minimal -- it proves
the Agent API v2 contract, not a strategy. For decision-logic ideas, read
the source of the ten bundled Active Sensing agents. They are installed
under `agents/` in the writable data root, and each module docstring
describes the agent's strategy.

Three `v6_*` starters demonstrate Agent API v2 under Active Sensing:
Window Scout (paid SENSE, delayed anonymous receipt, informed MOVE and
WRITE), Watchful Keeper (delivered READ ownership and defensive response) and
Roaming Reacquirer (rescanning stale contacts and searching anew). They use
absolute arena addresses for `READ`/`WRITE`/`SENSE` and signed relative
deltas for `MOVE`. The Classic `v4_*` and `v5_*` starters of earlier
releases are no longer installed.

**Teaching agents and the practice opponent are different things.** The
three starters above are *teaching agents*: each shows one Active Sensing
idea against controlled fixtures, and none of them tries to win, so two of
them matched against each other simply tie. Since 6.0.0-alpha.1 a fourth
bundled agent, `v6_practice_hunter` (Practice Hunter), is a *practice
opponent*: it searches with `SENSE`, takes over the cores it finds and
repairs its own, using only what any agent can observe. It is the default
opponent for `bytefray agents test` and Designer's first matchup. It makes
no balance claim and is not tuned to be strong; a simple agent of your own
can beat it.

Six competitive samples complete the roster. Select them in Designer, or
pass their IDs to `bytefray run`, `bytefray agents evaluate`, and
`bytefray tournament`. They were qualified in the
[Grand Tournament](research/agent_r1/AGENT_R1_GRAND_TOURNAMENT_REPORT.md) and
are bundled unchanged (so the module docstrings of Kudzu, Mirage, and Riposte
still mention their research origin).

| Agent | ID | Processes | Play style |
| --- | --- | ---: | --- |
| Mirage Weaver | `v6_mirage_weaver` | 3 | Lures hunters with fake core clusters and makes blink-step ambushes. Symmetric starts against Pyre Berserker can stall in repeated disruption. |
| Pyre Berserker | `v6_pyre_berserker` | 2 | Sends two strikers around opposite arcs for a fast double-flank siege. Its undefended core is vulnerable if the opening attack fails. |
| Lattice Architect | `v6_lattice_architect` | 3 | Builds a territorial lattice and uses it to spot targets for ranged siege. Fast attacks can reach its core before the lattice is ready. |
| Kudzu | `r0n_kudzu` | 7 | Spreads along two fronts and retakes contested cells while a taproot repairs its core. It can struggle to cover large arenas. |
| Mirage | `r0n_mirage` | 5 | Uses three self-defending fake cores to draw hunters away from a hidden strike. The illusions offer little against passive rivals, and the all-in leaves home exposed. |
| Riposte | `r0n_riposte` | 3 | Disrupts intruders, repairs its core late each tick and follows attackers home. It can stall when an opponent breaks off before the counterattack. |

**Watching multi-process matches in Bytefray Spectator 0.1.0-alpha.3.**
Spectator `0.1.0-alpha.3`'s adaptive Broadcast Squad Roster lists every process
for all ten bundled agents at full row size (up to 7 processes per entrant,
compact rows up to 12, and an explicit `+N MORE` summary beyond 12), shows
per-process tactical action verbs (`SCANNING`, `ATTACKING`, `BREACHING`,
`RECOVERING`, etc.) with three-tick activity trails, and lets you hover or click
any process row to highlight or pin that process on the arena ring. Agent A
remains strictly isolated to that entrant's partial-information perspective.

### Start from a bundled agent

To start from a teaching starter, pass `--template window_scout`,
`--template watchful_keeper` or `--template roaming_reacquirer` to
`bytefray agents create`, as shown above.

To start from any other bundled agent, copy its folder rather than editing it
in place:

1. Copy `agents/<bundled id>/` to `agents/<new id>/`. The folder name is the
   new agent's ID.
2. In the copy's `agent.yaml`, set `name` to the new ID and give `display` a
   label of your own. Discovery uses the folder name, but an unchanged
   `display` lists two agents with the same label in Designer and
   `bytefray agents`.
3. Edit `agent.py`, then validate and test the copy:

```bash
bytefray agents validate my_kudzu
bytefray agents test my_kudzu --opponent v6_lattice_architect
```

Bytefray manages only the ten bundled IDs. It installs a missing bundled
agent, and refreshes one only when its folder is an untouched copy of an
earlier bundled release. A bundled-ID folder you edited, or created yourself,
is kept as it is, and other agent folders are never touched. A copy under a
new ID also keeps the original available as a reference opponent. See
[Agent Lab](AGENT_LAB.md#evaluating-a-candidate) for an `agents evaluate`
example using compatible Python opponents.

## Development-test your agent

`bytefray agents validate` and `bytefray agents test` answer genuinely
different questions:

| | `agents validate` | `agents test` |
|---|---|---|
| Question | Can the agent satisfy one Agent API lifecycle pass? | Can the agent execute through real match semantics for a short development run, and what happened? |
| Execution | One `reset()`, one `declare_processes()`, one `act()`; no arena, no opponent. | A real match, up to 200 ticks, against a real opponent. |
| Artifacts | None -- a dry run produces no replay/result. | Canonical `replay.jsonl`/`result.json`/`summary.json`, identical in shape to `bytefray run`'s. |
| A forfeit/exception in the checked callback | The one validation failure reported -- validation itself failed. | One entrant's outcome within an otherwise successfully executed match -- the *test* still succeeded. |

`bytefray agents test <agent-id>` runs the agent under test against either the
bundled practice opponent `v6_practice_hunter` or, with
`--opponent <agent-id>`, another discovered Python agent, through the exact
production match machinery (`NativeMatchService`) that `bytefray run` uses --
there is no separate test-only simulation loop, result format, or replay
format. `--seed` (default: the project's own default seed, `1337`) and
`--ticks` (default: `200`, a short development-loop budget distinct from
`bytefray run`'s default of `3000`) override the match's seed and tick budget:

```text
agent: my_agent
opponent: v6_practice_hunter
ruleset: bytefray-rules-6-alpha1
seed: 1337
arena: 512
ticks: 117/200
winner: my_agent
termination: last_agent_standing
result: <data_root>/runs/agents_test/my_agent/<run-label>/result.json
replay: <data_root>/runs/agents_test/my_agent/<run-label>/replay.jsonl
summary: <data_root>/runs/agents_test/my_agent/<run-label>/summary.json
trace: <data_root>/runs/agents_test/my_agent/<run-label>/trace.jsonl

Run 'bytefray replay --replay <replay-path>' to inspect it.
Run 'bytefray agents inspect <run-dir>' to inspect decisions.
```

Like `validate`, `agents test` runs supervised by default (`--timeout`,
default 5 seconds) and writes a `trace.jsonl` development-trace artifact
alongside the usual `replay.jsonl`/`result.json`/`summary.json` unless
`--no-trace` is passed. See [Agent Lab](AGENT_LAB.md) for what that trace
records and how to read it with `bytefray agents inspect`/`diverge`.

**Bytefray exits `0` whenever it successfully evaluated user-agent
behavior, even when that behavior prevented a match from starting.**
A test-agent forfeit, death, or loss within a completed match is one
case. If the agent under test itself fails to load, import, or `reset()`
before tick zero, that is exit `0` too (the evaluation succeeded; it just
found nothing to run), with no replay/result/summary produced, since the
canonical match never began. The trace of the failed call is still written:

```text
agent: my_agent
status: initialization_failed
stage: reset
code: agent_reset_failed
error: Python agent my_agent reset failed: RuntimeError: boom
detail: RuntimeError
result: none
replay: none
trace: <data_root>/runs/agents_test/my_agent/<run-label>/trace.jsonl
```

The identical rule applies to an **explicitly selected `--opponent`**: it
is user-provided agent code being evaluated by this development test just
like the tested agent itself, so its own pre-tick-zero initialization
failure is also exit `0`, identified by the opponent's own discovery id:

```text
agent: my_agent
opponent: other_python_agent
status: initialization_failed
stage: reset
code: agent_reset_failed
error: Python agent other_python_agent reset failed: RuntimeError: boom
detail: RuntimeError
result: none
replay: none
trace: <data_root>/runs/agents_test/my_agent/<run-label>/trace.jsonl
```

Only a problem that is *not* a fact about evaluated user code returns
exit `2`: an unknown agent/opponent, a non-Python agent/opponent, or the
**internal bundled reference opponent** (the practice opponent
`v6_practice_hunter`, used when `--opponent` is omitted) failing to
initialize. The reference opponent is Bytefray-owned
infrastructure, not user code, so its own failure means the tool or its
bundled fixture is broken -- not a result about your agent.

`bytefray agents test` never opens the replay viewer automatically; run
the printed `bytefray replay --replay <path>` command as a separate, explicit next
step. If you want to compare more than one opponent, or run more than a
short development match, use `bytefray tournament` or `bytefray run`
directly -- see [TOURNAMENTS.md](TOURNAMENTS.md):

```bash
bytefray tournament my_agent v6_practice_hunter v6_lattice_architect --ticks 3000
```

## Debugging with Agent Lab: trace, inspect, diverge

`agents validate`/`agents test` cover the first half of the authoring loop
(**create → validate → test**). Agent Lab covers the second half —
**inspect → debug → modify → repeat** — by recording exactly what your
agent saw and decided at each `reset()`/`act()` call, and by containing a
callback that never returns instead of hanging the tool forever. See
[docs/AGENT_LAB.md](AGENT_LAB.md) for the full mental model, troubleshooting,
and more examples; this section is the quick-start version.

**Trace is not replay.** `replay.jsonl` is the canonical match record —
what actually happened in the arena, tick by tick, and is what
`bytefray replay` renders. `trace.jsonl` is a separate, optional
development artifact — what your agent was *shown* (`ObservationV2`) and
what it *decided* (`AgentAction` or a failure diagnostic) at each call
that produced that replay. Use replay to see the match; use trace to see
your agent's reasoning.

**`bytefray agents inspect <run-dir>`** answers "what happened in this
run?" without re-running any agent code — it only parses the already-written
`trace.jsonl`:

```bash
# Summary: record counts, tick range, per-agent failures
bytefray agents inspect runs/agents_test/my_agent/<run-label>

# Everything my_agent decided on tick 37
bytefray agents inspect runs/agents_test/my_agent/<run-label> --tick 37 --agent A

# Just the failures (forfeits, timeouts, exceptions)
bytefray agents inspect runs/agents_test/my_agent/<run-label> --failures
```

**`bytefray agents diverge <run-a> <run-b>`** answers "where did two runs
first disagree?" — useful after changing agent code, to confirm a fix
changed behavior starting at the tick you expect and not earlier:

```bash
bytefray agents diverge runs/agents_test/my_agent/2024-.../ runs/agents_test/my_agent/2024-.../
```

It reports `status: identical` (with no divergence) or the first
disagreement — for a current (schema-2) trace, the first callback whose
tick/entrant/process/callback identity, observation, action, applied
result or diagnostic differs. Timing fields (`wall_time_ms`) and header
metadata are never compared, so two runs that made the identical
decisions are never reported as diverged just because one happened to run
faster. See [AGENT_LAB.md](AGENT_LAB.md#comparing-two-runs) for the exact
rules for schema-1 and schema-2 traces.

**`--timeout SECONDS`** (both commands, default `5.0`, range `0.1`–`300.0`)
bounds every `load`/`reset()`/`act()` call. When a call exceeds it, that
call is reported with a diagnostic (`agent_load_timeout`/
`agent_reset_timeout`/`agent_action_timeout`) and the affected entrant
forfeits (or, for a load/reset timeout before tick zero, the match never
starts) — the tool always gets its console back. **This is
development-time hang containment, not sandboxing**: a supervised agent
runs with the same OS privileges as the CLI itself and can still read/write
files, open network connections, or consume unbounded CPU up to the
timeout. It only guarantees that Bytefray's own tooling stops *waiting*
and tells you which phase stalled. Pass `--no-trace` to skip writing
`trace.jsonl` for one run (it is cheap enough to leave on by default).

## Using the Agent Designer (GUI)

Watchful Keeper is an experimental Active Sensing starter. Create a personal copy
with **New Agent → Watchful Keeper — personal copy**, or
`bytefray agents create my_keeper --template watchful_keeper`. Every
Designer surface runs **Active Sensing (Alpha)** (`bytefray-rules-6-alpha1`),
so there is no Ruleset to select before Validate or a match. The copy preserves bundled source,
capabilities and presets and cannot overwrite an existing agent.

Keeper stays at its observed own core. A delivered READ showing non-own
ownership supports one same-cell `0x4b` repair attempt. A delivered positive
SENSE sample supports one legal defensive WRITE to its smallest reachable
address. Old coordinates are historical; a WRITE is no hit or victory report.
Otherwise it inspects eight modular core cells and considers a scan on its own
callback cadence. In Advanced, edit integer `scan_interval` (2..16, default 4)
and `perimeter_offset` (0..128, default 27). Validate is a supervised dry run;
Development Test executes a full match with manifest defaults. Use Advanced for
edited-parameter full matches and Open Replay for their associated result.
Changed settings/source label retained earlier output without rewriting it.

Roaming Reacquirer is the third experimental Active Sensing starter. Create a copy
with **New Agent → Roaming Reacquirer — personal copy**, or
`bytefray agents create my_reacquirer --template roaming_reacquirer`. It scans
relative to its
own anchor. A positive receipt is an anonymous historical sample: it holds the
smallest address and pays `rescan_wait` READs before it rescans that address.
If an applied rescan omits the address, it records only "absent in a newer
sample". It then pays a forward MOVE and a new search, and answers a new
anonymous contact with one `0x52` WRITE when that address is in reach. A new
contact is never assumed to be the same process. An applied empty search leads
to another forward MOVE. Refused or missing scan feedback teaches nothing and
does not refresh older samples. In Advanced, edit integer `search_offset`
(0..128, default 91), `move_step` (1..64, default 64) and `rescan_wait` (1..8,
default 3).

The same create → validate → test → replay loop is also available from the
PySide6 Agent Designer's **Agent Development** tab (`bytefray-agent-designer`
or `bytefray design`), without touching a terminal:

1. **New Agent…** prompts for an agent id and a "Starting point" (Blank,
   Annotated Example, or a personal copy of one of the three teaching
   starters), then calls the identical scaffold used by
   `bytefray agents create --template ...` (an id that would be rejected by
   the CLI is rejected here too, with the same rule shown inline). The new
   agent is selected automatically once created.
2. **Validate**/**Test** first reload the read-only source preview from
   disk, so what is shown always matches what is about to run -- useful
   after editing the agent externally without reselecting it in the combo
   box. A standalone **Reload** button next to the preview does the same
   refresh without running anything. Validate/Test themselves have always
   read straight from disk regardless of the preview; only the preview
   itself could go stale before this.
3. **Validate** runs `bytefray agents validate <agent-id>` out-of-process
   and shows "Last validation: Valid" with the API version and dry-run
   action, or "Invalid" with the failing stage/code/error -- the same
   outcome the CLI reports, not a re-implementation of it. This status text
   is selectable, so a long error (a file path plus a Python exception
   message) can be copied out rather than only read.
4. **Development Test** runs `bytefray agents test <agent-id>` with the
   panel's Opponent (default **Practice Hunter (v6_practice_hunter) —
   default**), Seed (default `1337`), Ticks (default `200`), and
   **Timeout (s)** (default `5.0`) options, mirroring
   `--opponent`/`--seed`/`--ticks`/`--timeout` exactly (see "Debugging with
   Agent Lab" above for what the timeout does). The result area shows
   "Last development test: Complete" with winner/termination/ticks and any
   forfeits, "Initialization failed" for a pre-tick-zero failure of the
   tested agent or an explicit opponent (no replay exists in that case), or
   "Could not be completed" for a tool/infrastructure failure -- kept
   visually distinct so a bad agent and a broken tool are never confused.
5. **Open Replay** (inside the Development Test result) launches the
   existing external Pygame replay viewer for a completed test's replay.
   It is independent of the Simple/Advanced tabs' own "Open Last Replay"
   button -- running a development test never changes what that other
   button opens.
6. **Inspect Trace** (next to Open Replay) opens the read-only Trace
   Inspector dialog over that test's `trace.jsonl` -- tick/agent selectors
   and Prev/Next step through recorded decisions, with a "Failures only"
   filter. It is enabled whenever the last completed test wrote a trace
   (always, unless a run used `--no-trace`). Unlike Validate/Test, opening
   it runs no agent code and cannot hang: it only reads an already-written
   file, directly on the GUI thread.
7. **Open Agent Folder** opens the agent's directory in the OS file
   browser so `agent.py` can be edited in an external editor; return to the
   Designer and click Reload (or Validate/Test, which reload automatically)
   to see the effect.

Only one Designer-owned process (a match, a tournament, a validation, or a
development test) ever runs at a time: while any of them is active, every
other Run/Validate/Test control is disabled. Validate/Test are supervised
by default (the same development-time hang containment described above,
not a security sandbox) so a hung callback is caught and reported on its
own; the Simple/Advanced tab's existing Stop button remains available as a
manual fallback (or closing the Designer window), acting on whichever
operation is currently running -- never a graceful mid-call interruption,
just an unconditional process kill.

## Underlying file format (manual reference)

This section documents the minimal (`--template blank`) shape by hand,
useful when you want to understand or hand-edit the underlying
manifest/source format rather than start from the generated files. It matches
what `bytefray agents create` generates with no `--template` flag.

`agents/example/agent.yaml`:

```yaml
kind: python
api_version: 2
entrypoint: agent.py:create_agent
version: "0.1.0"
```

`kind: python` and `api_version: 2` are required; any other API version is
refused. `entrypoint` names `<file>:<factory>` inside the agent folder.

`name`/`display` are recognized but deliberately omitted here: agent
identity is always the directory basename, never a manifest field. `display`
is the label Designer and `bytefray agents` show. The bundled agents and the
starter copies set both, which is why a copied bundled agent needs its own
`display`.

### Optional manifest sections

| Key | Meaning |
| --- | --- |
| `name` | Informational. Discovery always uses the folder name. |
| `display` | The label shown in Designer and `bytefray agents`. |
| `description` | Free text shown in listings. |
| `parameters` | A declared parameter schema. |
| `presets` | Named, schema-validated parameter sets. Requires `parameters`. |
| `capabilities` | `{version: 1, required: [sense]}` declares that the agent needs `SENSE`. A Ruleset without it is refused before agent code runs. Active Sensing provides it. Omit the block if the agent never senses. |

`parameters`, `presets` and `capabilities` are **optional and additive**. A
manifest that declares none of them is valid. The bundled agents' manifests
are JSON documents named `agent.yaml`; JSON is valid YAML, so either style
works.

```yaml
kind: python
api_version: 2
entrypoint: agent.py:create_agent
version: "1.1.0"

parameters:
  # key: lowercase letter, then lowercase letters, digits or underscores
  search_stride_divisor:
    type: integer          # integer | number | boolean | string | choice
    default: 1             # required, and validated against the constraints below
    minimum: 1             # integer/number only
    maximum: 8             # integer/number only
    description: >-        # optional; this is what a user reads when choosing
      Divides the search stride. 1 moves a full reach per action.
  stance:
    type: choice
    default: balanced
    choices: [cautious, balanced, aggressive]   # required for choice; unique strings

presets:
  standard:
    description: The declared defaults.
    values:
      search_stride_divisor: 1
  careful:
    values:
      search_stride_divisor: 4
      stance: cautious
```

Resolution is always `schema defaults < selected preset < explicit
overrides`, and the resolved values reach the agent as `context.parameters`
in `reset()`. Full semantics, the exact coercion rules (including the explicit
boolean vocabulary), and the CLI flags are in
[AGENT_API_V2.md](AGENT_API_V2.md#m-parameters-and-presets).

**Invalid declarations are rejected when the agent is resolved**, before any
of its code is imported, as an ordinary manifest error naming the file:

```yaml
parameters:
  bad_type:      { type: date,    default: 1 }              # unsupported type
  no_default:    { type: integer, minimum: 1 }              # 'default' is required
  impossible:    { type: integer, default: 0, minimum: 1 }  # default breaks its own bound
  wrong_bounds:  { type: string,  default: "a", minimum: 1 }# bounds need integer/number
  empty_menu:    { type: choice,  default: "a", choices: [] }
  Bad-Key:       { type: integer, default: 1 }              # key syntax
presets:
  typo: { values: { no_such_parameter: 1 } }                # must be a declared key
```

A manifest may declare **either** `parameters` **or** a non-empty legacy
`defaults:` block, never both. A manifest without a schema accepts values
supplied through `$BYTEFRAY_AGENT_A_PARAMS_JSON` (which the Agent Designer's
*Agent Params* tab exports) or `--a-param` free-form and unvalidated, and
unknown keys are still accepted. Strictness — unknown keys rejected, values
type-checked and range-checked — applies only to an agent that opted in by
declaring a schema.

`agents/example/agent.py`:

```python
"""Starting point for a Bytefray Agent API v2 process agent."""

from battle_engine.agent_api import (
    ActionKindV2,
    AgentAction,
    MatchContextV2,
    ObservationV2,
    ProcessDeclaration,
)


class Agent:
    def reset(self, context: MatchContextV2) -> None:
        # Called once before tick 0. Save whatever state your strategy needs.
        self.rng = context.rng
        self.signature = 0xA5

    def declare_processes(self) -> list[ProcessDeclaration]:
        # Called once after reset. Declares the processes this agent runs and
        # how its per-tick action budget is split between them; shares must
        # total 1.0. One process is the simplest thing that works.
        return [ProcessDeclaration(id="main", reach=1, share=1.0)]

    def act(self, observation: ObservationV2) -> AgentAction:
        # Called once per scheduled action; must return exactly one
        # AgentAction. Strategy goes here. This starting point claims the
        # cell the active process currently occupies.
        return AgentAction(
            kind=ActionKindV2.WRITE,
            operand=observation.self_anchor,
            value=self.signature,
        )


def create_agent() -> Agent:
    return Agent()
```

Every entrant in a match must be an Agent API v2 Python agent.

## Runtime model

The factory is called once per load and must return an object with callable
`reset(context)`, `declare_processes()` and `act(observation)` methods. The
engine creates a fresh instance and an independent deterministic RNG
(`context.rng`) for each entrant, then calls `reset` once, `declare_processes`
once, and `act` once for every action the entrant is scheduled to take.

Each load also executes a fresh private module. Module globals persist within
one entrant's match, but they are not reused by a later match or another entrant,
even when the same source file is selected again.

An entrant is a team of one or more processes, declared once and fixed for the
whole match. Each entrant gets eight actions per tick in total, split among
its processes by their declared shares; more processes buy positions and
roles, never more actions. Entrants are scheduled in chunks of two actions,
and the starting entrant rotates from tick to tick. Internal Python
computation is not charged or sandboxed; fairness is defined as equal charged
battlefield operations.

Each `act()` call receives an `ObservationV2` for the acting process: the
tick, its process ID, anchor and reach, the address and size of the entrant's
own core, and feedback from that process's previous action. Enemy positions
are never given passively: `visible_enemy_anchor_addresses` is always empty
under Active Sensing, and contacts arrive only as `SENSE` receipts in
`previous_sense_anchors`. Observations never reveal an enemy core, enemy
process identities, or engine objects.

Available action kinds (`ActionKindV2`) are:

```text
READ   absolute address within the process's reach
WRITE  absolute address within reach, plus an integer value
MOVE   signed delta from the process's anchor, clamped to ±64, then wrapped
SENSE  absolute target within reach; the anonymous enemy anchors within ±27
       cells arrive at that process's next callback
```

An entrant is eliminated when it owns none of the eight cells of its own core.
See [AGENT_API_V2.md](AGENT_API_V2.md) for exact operands, wrapping,
read/write semantics, deterministic seed derivation, quota allocation and
typed failures.

## Failure behavior

Import, factory, contract, `reset()` and `declare_processes()` failures
reject the match before tick zero and leave no replay or summary that can be
mistaken for success. An `act()` exception or an invalid action forfeits that
entrant; the match continues while another entrant remains. A `READ`, `WRITE`
or `SENSE` aimed outside the acting process's reach is not a failure: it is
reported as not applied and still costs the action. Forfeits produce stable
structured replay events without raw exception text or tracebacks and do not
create opponent kills.

## Not supported

- matches that mix Agent API generations or runtimes: every entrant must be
  an Agent API v2 Python agent;
- spawning, retiring or destroying processes during a match: the declared
  roster is fixed; and
- human-controlled entrants.

`bytefray agents validate`/`test` (and the Designer's Validate/Test) are
supervised with a timeout by default (see "Debugging with Agent Lab"
above) — a non-returning `act()`/`reset()` there is reported and
recovered rather than hanging the tool. **`bytefray run` and
`bytefray tournament` remain unsupervised and untimed**, exactly as
before Agent Lab: a non-returning `act()` in an ordinary match or
tournament run still cannot be interrupted safely short of killing the
process. In every case — supervised or not — Python code can perform
arbitrary in-process computation and runs with the same OS privileges as
Bytefray itself; this is development-time hang containment, never a
security boundary. Run only agents you trust.

## Retired formats

The native VM built-ins (`runner`, `writer`, `bomber`, `flooder`, `spiral` and
`seeker`), blob agents (`model.blob`), Agent API v1 Python agents and Redcode
warriors are retired from execution. Their exact historical behavior is
documented in [RULES.md](RULES.md) and [AGENT_API_V1.md](AGENT_API_V1.md), and
their recorded artifacts remain readable. Bytefray 5.0.0 is the last release
that runs them.
