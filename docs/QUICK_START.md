# Bytefray Quick Start (6.0.0-alpha.5)

Go from a fresh install to building, validating, evaluating, and watching your own **Active Sensing** Python agent in 10 steps.

This walkthrough uses Bytefray `6.0.0-alpha.5` (`bytefray-rules-6-alpha1`, Agent API v2). Python agent execution is not sandboxed. Run agents you trust.

---

## Step 1: Obtain Bytefray 6.0 Alpha

Use the **6.0.0-alpha.5** candidate assets to follow this walkthrough during release review. Published builds are listed on [Bytefray Releases](https://github.com/libertaine/Bytefray/releases).

- **Windows 11 x64 (all-in-one):** `Bytefray-6.0.0-alpha.5-Windows-x64-Setup.exe` — includes the CLI, Agent Designer, Replay Viewer, and **Bytefray Spectator 0.1.0-alpha.3**. No separate Python or Godot install is required.
- **Python wheel (Windows or Linux, Python 3.11–3.14):** `bytefray-6.0.0a5-py3-none-any.whl` — lightweight headless-first install; pair with the standalone [Bytefray Spectator 0.1.0-alpha.3](https://github.com/libertaine/Bytefray-Spectator/releases/tag/v0.1.0-alpha.3) executable to watch broadcast presentations.

> **Release line note:** Bytefray `5.0.0` is the historical stable Classic release and supports Agent API v2 process agents. The `6.0.0-alpha.*` preview uses Agent API v2 with the Active Sensing ruleset.

---

## Step 2 & 3: Install in an Isolated Python Environment

If you installed the Windows `.exe` installer, `bytefray.exe` is in `%LOCALAPPDATA%\Programs\Bytefray 6 Alpha\bin\bytefray\`. The installer does not change `PATH`, so a new PowerShell window reports `The term 'bytefray' is not recognized` until you add that folder. Run this before the first `bytefray` command (installed builds always keep their data in `%LOCALAPPDATA%\Bytefray 6 Alpha` and ignore `BYTEFRAY_ROOT`):

```powershell
$env:Path = "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray;$env:Path"

bytefray --version
```

The output starts with `Bytefray 6.0.0-alpha.5 (package 6.0.0a5)`. The `$env:Path` line affects only the current PowerShell session, so **run it again in every new PowerShell window** before Steps 4–10. If you chose another installation folder in Setup, use its `bin\bytefray` subfolder instead. You can also skip the `PATH` change and run `& "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray\bytefray.exe"` in place of `bytefray`. See [INSTALL.md](../INSTALL.md#use-the-bytefray-command-in-powershell) for details.

For the Python wheel (recommended for Python agent development), create an isolated virtual environment and set a clean data directory (`BYTEFRAY_ROOT`) before the first catalog or match command to keep this walkthrough's agents and results separate from your system profile:

### PowerShell (Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .\bytefray-6.0.0a5-py3-none-any.whl
$env:BYTEFRAY_ROOT = "$PWD\bytefray-data"
bytefray --version
bytefray agents
```

### Bash (Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ./bytefray-6.0.0a5-py3-none-any.whl
export BYTEFRAY_ROOT="$PWD/bytefray-data"
bytefray --version
bytefray agents
```

Activating the virtual environment is what makes `bytefray` available, and it lasts only for that terminal session. In a new terminal, activate it again (and set `BYTEFRAY_ROOT` again if you use one) before continuing.

*(Add `[replay]` for the Pygame viewer or `[designer]` for the PySide6 Agent Designer, e.g. `pip install "./bytefray-6.0.0a5-py3-none-any.whl[replay,designer]"`.)*

Running `bytefray agents` automatically populates `BYTEFRAY_ROOT/agents/` with the ten official Active Sensing sample agents.

---

## Step 4: Run Your First Match

Run a deterministic Active Sensing match (200-tick limit) between **Window Scout** (`v6_window_scout`) and **Practice Hunter** (`v6_practice_hunter`) with both a replay and a decision trace. Practice Hunter captures Window Scout's core at tick 50.

> **PowerShell users:** the multi-line commands in Steps 4–9 use bash line continuations (`\`). In PowerShell, type each command on one line, or end each continued line with a backtick (`` ` ``) instead of `\`.

```bash
bytefray run \
  --a-type v6_window_scout \
  --b-type v6_practice_hunter \
  --seed 17 \
  --ticks 200 \
  --replay runs/first_match/replay.jsonl \
  --trace runs/first_match/trace.jsonl
```

Inspect the trace and play back the match headlessly:

```bash
bytefray agents inspect runs/first_match
bytefray replay --replay runs/first_match/replay.jsonl --renderer headless
```

You should see zero action failures (`failures: 0`), plus per-tick core health (`cores={A:8/8, B:7/8}`), `CORE_BREACH` / `CORE_RECOVER` events, and the final `RESULT` line.

---

## Step 5: Create an Active Sensing Agent

Scaffold a new Agent API v2 package named `my_pulse_scout`:

```bash
bytefray agents create my_pulse_scout
```

This creates `$BYTEFRAY_ROOT/agents/my_pulse_scout/` containing `agent.yaml` and `agent.py`.

### Valid typed `agent.yaml` with parameters and presets

Replace `agent.yaml` with the following manifest. Note the required schema keywords:

- `capabilities: { version: 1, required: [sense] }` enables the `SENSE` action.
- Parameter types use JSON-Schema-style names (`integer`, `number`, `boolean`, `string`) with `minimum` / `maximum` (not `int` / `min` / `max`).
- Each preset wraps its parameter overrides under a `values` mapping.

```yaml
name: my_pulse_scout
display: Pulse Scout
version: 0.1.0
kind: python
api_version: 2
entrypoint: agent.py:create_agent
description: Minimal two-process Active Sensing starter (sweeper + core guardian).
capabilities:
  version: 1
  required:
    - sense
parameters:
  scan_stride:
    type: integer
    default: 54
    minimum: 16
    maximum: 128
    description: Cells advanced between SENSE sweeps.
  strike_reach:
    type: integer
    default: 128
    minimum: 32
    maximum: 255
    description: Action reach for the hunter process (clamped to arena_size - 1).
presets:
  balanced:
    description: Standard 54-cell sweep stride and 128-cell reach.
    values:
      scan_stride: 54
      strike_reach: 128
  wide:
    description: Wider sweep stride for larger arenas.
    values:
      scan_stride: 96
      strike_reach: 192
```

### Approachable `SENSE`-ready `agent.py`

Replace `agent.py` with this clean two-process Active Sensing starter:

- **`guardian`** (25% share, so 2 of the entrant's 8 actions per tick) `READ`s one core cell per action, cycling through all eight. A `READ` result arrives on the guardian's next callback; if it shows that the inspected cell now belongs to another entrant, that next action `WRITE`s the cell back. Because it inspects two cells per tick, the guardian can take up to four ticks to revisit a cell, so it only repairs damage it has actually observed, and a fast attacker can capture the core before the guardian notices.
- **`hunter`** (75% share) sweeps the ring with `SENSE`, tracks contacts delivered in `observation.previous_sense_anchors`, moves within reach, and writes on detected enemy anchors, which disrupts any enemy process standing there.

This starter teaches the API — two processes, `SENSE`, delayed results, reach checks — rather than a winning strategy. Expect it to lose to Practice Hunter.

```python
from __future__ import annotations

from battle_engine.agent_api import (
    ActionKindV2,
    AgentAction,
    AgentV2,
    MatchContextV2,
    ObservationV2,
    ProcessDeclaration,
)


class PulseScoutAgent(AgentV2):
    def __init__(self) -> None:
        self.agent_id = ""
        self.arena = 512
        self.scan_stride = 54
        self.strike_reach = 128
        self.scan_cursor = 0
        self.guard_offset = 0
        self.last_guard_addr: int | None = None
        self.target: int | None = None

    def reset(self, context: MatchContextV2) -> None:
        self.agent_id = context.agent_id
        self.arena = context.arena_size
        params = context.parameters
        self.scan_stride = int(params.get("scan_stride", 54))
        self.strike_reach = min(int(params.get("strike_reach", 128)), self.arena - 1)
        self.scan_cursor = 0
        self.guard_offset = 0
        self.last_guard_addr = None
        self.target = None

    def declare_processes(self) -> list[ProcessDeclaration]:
        return [
            ProcessDeclaration(id="hunter", reach=self.strike_reach, share=0.75),
            ProcessDeclaration(id="guardian", reach=min(32, self.arena - 1), share=0.25),
        ]

    def act(self, obs: ObservationV2) -> AgentAction:
        if obs.self_process_id == "guardian":
            return self._act_guardian(obs)
        return self._act_hunter(obs)

    def _act_guardian(self, obs: ObservationV2) -> AgentAction:
        # Repair immediately if our previous core cell READ showed another owner.
        if (
            self.last_guard_addr is not None
            and obs.previous_action_applied
            and obs.previous_read_owner != self.agent_id
        ):
            addr = self.last_guard_addr
            self.last_guard_addr = None
            if self._dist(obs.self_anchor, addr) <= obs.self_reach:
                return AgentAction(ActionKindV2.WRITE, operand=addr, value=0xCE)

        addr = (obs.own_core_base + self.guard_offset) % self.arena
        self.guard_offset = (self.guard_offset + 1) % obs.own_core_size
        self.last_guard_addr = addr
        if self._dist(obs.self_anchor, addr) <= obs.self_reach:
            return AgentAction(ActionKindV2.READ, operand=addr)
        return AgentAction(ActionKindV2.MOVE, operand=self._shortest_delta(obs.self_anchor, addr))

    def _act_hunter(self, obs: ObservationV2) -> AgentAction:
        # Process delayed SENSE receipts from the previous callback.
        if obs.previous_sense_anchors is not None:
            if obs.previous_sense_anchors:
                self.target = obs.previous_sense_anchors[0]
            else:
                self.target = None

        # If we have a contact, disrupt/attack if in reach, otherwise close in.
        if self.target is not None:
            if self._dist(obs.self_anchor, self.target) <= obs.self_reach:
                target = self.target
                self.target = None
                return AgentAction(ActionKindV2.WRITE, operand=target, value=0x50)
            return AgentAction(
                ActionKindV2.MOVE,
                operand=self._shortest_delta(obs.self_anchor, self.target),
            )

        # Otherwise advance our sweep cursor and SENSE a 55-cell window (+/-27).
        scan_target = (obs.self_anchor + self.scan_cursor) % self.arena
        self.scan_cursor = (self.scan_cursor + self.scan_stride) % self.arena
        if self._dist(obs.self_anchor, scan_target) <= obs.self_reach:
            return AgentAction(ActionKindV2.SENSE, operand=scan_target)
        return AgentAction(
            ActionKindV2.MOVE,
            operand=self._shortest_delta(obs.self_anchor, scan_target),
        )

    def _dist(self, a: int, b: int) -> int:
        d = abs(a - b) % self.arena
        return min(d, self.arena - d)

    def _shortest_delta(self, origin: int, target: int) -> int:
        fwd = (target - origin) % self.arena
        bwd = fwd - self.arena
        delta = bwd if abs(bwd) < abs(fwd) else fwd
        return max(-64, min(64, delta))

def create_agent() -> PulseScoutAgent:
    return PulseScoutAgent()
```

---

## Step 6: Validate Your Agent

Run the dry-run validator to verify your manifest schema, parameter bounds, presets, capabilities, process declarations, and lifecycle hooks:

```bash
bytefray agents validate my_pulse_scout
```

You should see `status: valid`, the effective `scan_stride: 54` and
`strike_reach: 128`, and exit code `0`. A preset overlays the declared
defaults. An explicit override takes precedence over the preset.

```bash
bytefray agents validate my_pulse_scout --preset wide --param scan_stride=80
```

The effective values are `scan_stride: 80` and `strike_reach: 192`.

---

## Step 7: Test Against an Official Opponent

Run a short supervised development match (writes `replay.jsonl`, `result.json`, and `trace.jsonl`):

```bash
bytefray agents test my_pulse_scout --opponent v6_practice_hunter --seed 17 --ticks 200
```

The output reports `winner: v6_practice_hunter` and `termination: last_agent_standing` after 4 ticks: Practice Hunter overwrites the core faster than the guardian's rotation revisits it. A loss is a normal test result (exit code `0`); use the trace to see why.

You can also test a custom preset in `bytefray run`:

```bash
bytefray run \
  --a-type my_pulse_scout --a-preset wide \
  --b-type v6_practice_hunter \
  --seed 17 --ticks 200 \
  --replay runs/preset_match/replay.jsonl \
  --trace runs/preset_match/trace.jsonl
```

Inspect your trace to verify `SENSE` queries, delayed receipts, and zero rejected actions:

```bash
bytefray agents inspect runs/preset_match
```

---

## Step 8: Run a Competitive Evaluation

Evaluate `my_pulse_scout` against multiple opponents across paired orientations (`candidate_first` and `opponent_first`) and compare against a baseline:

```bash
bytefray agents evaluate my_pulse_scout \
  --baseline v6_window_scout \
  --opponents v6_watchful_keeper,v6_practice_hunter \
  --seeds 1,2,3,4 \
  --ticks 200
```

Inspect the saved evaluation directory (including per-opponent `W-L-T` summaries, paired evidence, and executable rerun commands for any regressions), or test across the other standard Active Sensing arena sizes (`256` and `1024`):

```bash
bytefray agents evaluate my_pulse_scout \
  --opponents v6_practice_hunter \
  --seeds 1,2 \
  --ticks 200 \
  --arena 256
```

In Designer, **Test in Agent Lab** reproduces the selected recorded cell at
its original arena size. It asks before executing the verified archived
Python revisions. Choose **Cancel** to return without running them. See
[Inspecting a regression](AGENT_LAB.md#inspecting-a-regression) for the exact
CLI equivalent and trace inspection.

To review or deeply verify a completed evaluation later:

```bash
bytefray agents evaluations list
bytefray agents evaluations show <evaluation-dir> --verify
```

---

## Step 9: Export a Spectator Presentation

Export any completed two-entrant Active Sensing match (that has `replay.jsonl`, `result.json`, and `trace.jsonl`) into a verified Bytefray Spectator presentation bundle:

```bash
bytefray spectator export --source runs/preset_match --out runs/preset_presentation
```

Verify the presentation integrity (optional):

```bash
bytefray spectator verify --presentation runs/preset_presentation
```

---

## Step 10: Watch the Match in Bytefray Spectator 0.1.0-alpha.3

- **Windows installer users:** Open **Bytefray Spectator (6 Alpha)** from the Start Menu (or click **View Last Match** in Bytefray Agent Designer), then choose **File -> Open Presentation** (`Ctrl+O`) and select the `runs\preset_presentation` folder inside the folder where you ran the commands above.
- **Wheel / CLI users (Windows or Linux):** Download `bytefray-spectator.exe` (Windows) or `bytefray-spectator.x86_64` (Linux x86_64) together with `SHA256SUMS` from [Bytefray Spectator v0.1.0-alpha.3](https://github.com/libertaine/Bytefray-Spectator/releases/tag/v0.1.0-alpha.3), verify the checksum, and launch it with the **full path** to the executable and an **absolute** presentation path.

> Spectator resolves a relative `--fixture` path against the folder that contains the Spectator executable, not against your current folder. Always pass an absolute presentation path, as below. Everything after the standalone `--` is passed to Spectator itself.

**Windows (PowerShell)**, run from the folder that contains `runs`. Set `$Spectator` to wherever you saved the download:

```powershell
$Spectator = "$HOME\Downloads\bytefray-spectator.exe"
# Verify: this hash must equal the bytefray-spectator.exe line in SHA256SUMS
(Get-FileHash -Algorithm SHA256 -LiteralPath $Spectator).Hash.ToLowerInvariant()
$Presentation = (Resolve-Path -LiteralPath "runs\preset_presentation").Path
& $Spectator -- "--fixture=$Presentation" --perspective=broadcast
```

**Linux (bash)**, run from the folder that contains `runs`:

```bash
SPECTATOR="$HOME/Downloads/bytefray-spectator.x86_64"
# Verify (run where you saved both files): prints "bytefray-spectator.x86_64: OK"
(cd "$(dirname "$SPECTATOR")" && sha256sum --check --ignore-missing SHA256SUMS)
chmod +x "$SPECTATOR"
PRESENTATION="$(realpath runs/preset_presentation)"
"$SPECTATOR" -- "--fixture=$PRESENTATION" --perspective=broadcast
```

The quotes keep paths that contain spaces intact. To let Agent Designer and `bytefray` find the same download, set `BYTEFRAY_SPECTATOR` to its full path (see [INSTALL.md](../INSTALL.md#connect-spectator-to-bytefray)).

In **Spectator 0.1.0-alpha.3**:

- Hover over any process in the Broadcast **Squad Roster** to highlight it on the arena ring; click to pin it across playback and scrubbing.
- Switch between **Arena Broadcast** and **Agent A** perspectives to see both the full match and the exact partial-information view your agent had.

---

## Next Steps

- Read the complete [Active Sensing Rules](RULES_ACTIVE_SENSING.md) for scheduling, disruption, reach, and scoring details.
- Study the [Agent Authoring Guide](AGENT_AUTHORING.md) and [Agent API v2 Reference](AGENT_API_V2.md).
- Challenge the six competitive sample agents (`v6_lattice_architect`, `r0n_kudzu`, `r0n_mirage`, `r0n_riposte`, `v6_mirage_weaver`, `v6_pyre_berserker`) via `bytefray tournament` (see [TOURNAMENTS.md](TOURNAMENTS.md)).
