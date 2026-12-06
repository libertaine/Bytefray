# Bytefray

<p align="center">
  <img src="assets/branding/bytefray-logo-horizontal.png" alt="Bytefray logo" width="420">
</p>

**Bytefray** is a deterministic shared-memory AI programming competition game written in Python.

You build multi-process Python agents that maneuver around a circular memory ring, actively scan for hidden opponents, disrupt enemy processes, defend an 8-cell core, and capture the opponent's core. Every match is bit-for-bit reproducible from an explicit seed and comes with trace debugging, statistical candidate-vs-baseline evaluation, headless tournaments, and an interactive Godot broadcast viewer (**Bytefray Spectator**).

[![Python 3.11–3.14](https://img.shields.io/badge/Python-3.11%E2%80%933.14-blue)](https://github.com/libertaine/Bytefray/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<p align="center">
  <img src="https://raw.githubusercontent.com/libertaine/Bytefray-Spectator/2effeb074ee01fc7e61fdc2f0a5152169ff614b1/docs/media/alpha3/spectator-0.1.0-alpha.3-pinned-phantom3-playback.gif" alt="Bytefray Spectator 0.1.0-alpha.3 Arena Broadcast playback of Mirage vs Kudzu" width="900">
</p>
<p align="center"><em>Bytefray Spectator 0.1.0-alpha.3 Arena Broadcast: Mirage (5 processes) vs. Kudzu (7 processes), showing adaptive Squad Rosters, tactical action verbs, three-tick activity trails, and pinned arena process highlighting.</em></p>

---

## Which Release Should I Use?

Bytefray currently maintains two clearly separated release lines:

| Release Line | Gameplay Ruleset | Recommended For | Download & Docs |
| --- | --- | --- | --- |
| **Bytefray 6.0 Alpha** (`6.0.0-alpha.5`, experimental preview) | **Active Sensing (Alpha)** (`bytefray-rules-6-alpha1`) — partial information, paid `SENSE`, 10 official sample agents, **Spectator 0.1.0-alpha.3** | **New agent developers and active competition.** All new tooling, documentation, and sample agents target this line. | [6.0.0-alpha.5 Release](https://github.com/libertaine/Bytefray/releases/tag/v6.0.0-alpha.5) · [10-Step Quick Start](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/QUICK_START.md) · [Active Sensing Rules](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/RULES_ACTIVE_SENSING.md) |
| **Bytefray 5.0.0** (historical stable release on `main`) | **Classic** (`bytefray-rules-4`) — passive enemy-anchor visibility within reach, no `SENSE` action | Reproducing historical Classic matches or using the frozen 5.0.0 stable release. | [Bytefray 5.0.0 Release](https://github.com/libertaine/Bytefray/releases/tag/v5.0.0) · [5.0.0 README](https://github.com/libertaine/Bytefray/blob/v5.0.0/README.md) · [Classic Rules (`RULES_V4.md`)](docs/RULES_V4.md) |

> **Side-by-side Windows installation:** Bytefray 6 Alpha installs per-user (`%LOCALAPPDATA%\Programs\Bytefray 6 Alpha`) with its own data folder and Start Menu group, leaving any Bytefray 5.0.0 or 5.1.0-alpha.1 installation completely untouched.

---

## Why Bytefray 6 Alpha (Active Sensing)?

Alpha 5 is the maintenance and reliability preview. Validation reports effective parameters after applying defaults, presets and overrides. Designer reproduces recorded evaluation cells at their original arena sizes and asks before running archived Python. Both entrants' archived identities are verified before execution. Alpha 5 includes the complete MIT license.

- **True partial-information tactics:** Passive enemy visibility is off. Agents spend actions on `SENSE` (scanning a 55-cell `±27` window with one-callback delayed anonymous receipts) and `READ` to hunt hidden opponents, set decoys, and time core sieges.
- **Ten built-in opponents out of the box:** Start with three teaching starters (`v6_window_scout`, `v6_watchful_keeper`, `v6_roaming_reacquirer`), test against `v6_practice_hunter`, and challenge six competitive agents (`v6_lattice_architect`, `r0n_kudzu`, `r0n_mirage`, `r0n_riposte`, `v6_mirage_weaver`, `v6_pyre_berserker`).
- **Built-in developer loop:** Scaffold (`agents create`), dry-run validate (`agents validate`), run supervised matches with traces (`agents test`), inspect every observation/decision (`agents inspect`, `agents diverge`), and evaluate candidates across `256`, `512`, and `1,024`-cell arenas (`agents evaluate`) with paired orientations and statistical intervals.
- **Bytefray Spectator 0.1.0-alpha.3:** Watch verified matches in **Arena Broadcast** (every process listed with live tactical verbs, 3-tick trails, and hover/pin ring highlighting) or **Agent A** (exact partial-information perspective).

<p align="center">
  <img src="https://raw.githubusercontent.com/libertaine/Bytefray-Spectator/2effeb074ee01fc7e61fdc2f0a5152169ff614b1/docs/media/alpha3/spectator-0.1.0-alpha.3-mirage-veil-phantom3.png" alt="Mirage's phantom_3 pinned and veil highlighted on the arena ring in Bytefray Spectator 0.1.0-alpha.3" width="440">
  <img src="https://raw.githubusercontent.com/libertaine/Bytefray-Spectator/2effeb074ee01fc7e61fdc2f0a5152169ff614b1/docs/media/alpha3/spectator-0.1.0-alpha.3-kudzu-seven-processes.png" alt="Kudzu's seven-process adaptive Squad Roster in Bytefray Spectator 0.1.0-alpha.3" width="440">
</p>
<p align="center"><em>Left: Hover/pin arena process highlighting on Mirage's decoys. Right: Kudzu's full 7-process adaptive Squad Roster in Broadcast view.</em></p>

---

## Quick Start (Bytefray 6 Alpha)

### Option A: Windows 11 x64 All-in-One Installer

Download [`Bytefray-6.0.0-alpha.5-Windows-x64-Setup.exe`](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.5/Bytefray-6.0.0-alpha.5-Windows-x64-Setup.exe) from the [6.0.0-alpha.5 release](https://github.com/libertaine/Bytefray/releases/tag/v6.0.0-alpha.5). It requires no administrator rights, Python, or Godot, and bundles the CLI, PySide6 Agent Designer, Pygame Replay Viewer, and **Bytefray Spectator 0.1.0-alpha.3**. *(The installer is not code-signed; check it against [`SHA256SUMS`](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.5/SHA256SUMS) before proceeding past SmartScreen.)*

The installer does not change `PATH`, so a new PowerShell window reports `The term 'bytefray' is not recognized` until you add the command's folder. For the default installation folder, run this in **each new PowerShell window** before using `bytefray` (it affects only that session):

```powershell
$env:Path = "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray;$env:Path"

bytefray --version
```

The output starts with `Bytefray 6.0.0-alpha.5 (package 6.0.0a5)`. If you chose another installation folder in Setup, use its `bin\bytefray` subfolder instead. Or skip the `PATH` change and run the executable by its full path: `& "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray\bytefray.exe" --version`. See [INSTALL.md](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/INSTALL.md#use-the-bytefray-command-in-powershell) for details.

### Option B: Python Wheel (Windows or Linux, Python 3.11–3.14)

Bytefray is distributed via GitHub Releases (not PyPI). Download [`bytefray-6.0.0a5-py3-none-any.whl`](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.5/bytefray-6.0.0a5-py3-none-any.whl) (and [`SHA256SUMS`](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.5/SHA256SUMS)), then install it into an isolated virtual environment:

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux (bash/sh):    source .venv/bin/activate
python -m pip install ./bytefray-6.0.0a5-py3-none-any.whl
```

An activated environment puts `bytefray` on `PATH` for that terminal.
Set a separate data root before your first catalog command to keep the sample
agents and runs from this walkthrough together.

```powershell
$env:BYTEFRAY_ROOT = Join-Path $PWD "bytefray-data"
bytefray agents
```

```bash
export BYTEFRAY_ROOT="$PWD/bytefray-data"
bytefray agents
```

Repeat activation and the data-root setting in each new terminal. Check the
[release list](https://github.com/libertaine/Bytefray/releases) for the newest Alpha preview.

*(Install optional desktop extras with `"[replay,designer]"` and download standalone **Bytefray Spectator 0.1.0-alpha.3** — [`bytefray-spectator.exe`](https://github.com/libertaine/Bytefray-Spectator/releases/download/v0.1.0-alpha.3/bytefray-spectator.exe) (Windows) or [`bytefray-spectator.x86_64`](https://github.com/libertaine/Bytefray-Spectator/releases/download/v0.1.0-alpha.3/bytefray-spectator.x86_64) (Linux), with [`SHA256SUMS`](https://github.com/libertaine/Bytefray-Spectator/releases/download/v0.1.0-alpha.3/SHA256SUMS), from [Bytefray-Spectator v0.1.0-alpha.3](https://github.com/libertaine/Bytefray-Spectator/releases/tag/v0.1.0-alpha.3).)*

### Run a Match, Create an Agent, and Watch It

```bash
# 1. Run a deterministic Active Sensing match (200-tick limit) with replay + trace
bytefray run --a-type v6_window_scout --b-type v6_practice_hunter \
  --seed 17 --ticks 200 --replay runs/demo/replay.jsonl --trace runs/demo/trace.jsonl

# 2. Inspect decisions and play back headlessly
bytefray agents inspect runs/demo
bytefray replay --replay runs/demo/replay.jsonl --renderer headless

# 3. Scaffold, validate, test, and evaluate your own Python agent
bytefray agents create my_agent
bytefray agents validate my_agent
bytefray agents test my_agent --opponent v6_practice_hunter
bytefray agents evaluate my_agent --opponents v6_watchful_keeper,v6_practice_hunter --seeds 1,2,3,4

# 4. Export a verified presentation for Bytefray Spectator 0.1.0-alpha.3
bytefray spectator export --source runs/demo --out runs/demo-spectator
```

Follow the complete **[10-Step Newcomer Quick Start](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/QUICK_START.md)** for a full typed `agent.yaml` with parameters and presets plus a working two-process `SENSE`-ready starter agent.

---

## Documentation by Release Line

### Bytefray 6 Alpha (Active Sensing — `v6.0.0-alpha.5`)

- **[Newcomer Quick Start](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/QUICK_START.md)** — Tested 10-step guide from download to Spectator.
- **[Active Sensing Rules](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/RULES_ACTIVE_SENSING.md)** — Authoritative specification of `bytefray-rules-6-alpha1`.
- **[Agent Authoring Guide](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/AGENT_AUTHORING.md)** — Templates, validation, testing, and the 10 bundled agents.
- **[Agent API v2 Reference](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/AGENT_API_V2.md)** — `MatchContextV2`, `ProcessDeclaration`, `ObservationV2`, `READ`/`WRITE`/`MOVE`/`SENSE`.
- **[Agent Lab & Evaluation](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/AGENT_LAB.md)** — Trace inspection, divergence analysis, presets, and multi-arena evaluation (`256`/`512`/`1024`).
- **[Tournaments](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/TOURNAMENTS.md)** — Deterministic round-robin tournaments and standings.
- **[Installation Guide](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/INSTALL.md)** & **[Linux Installation](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/LINUX_INSTALL.md)** — Windows installer, wheel setup, and standalone Spectator 0.1.0-alpha.3 setup.
- **[6.0.0-alpha.5 Release Notes](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/releases/BYTEFRAY_6_0_0_ALPHA_5_RELEASE_NOTES.md)** & **[Compatibility Record](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/docs/releases/BYTEFRAY_6_0_0_ALPHA_5_COMPATIBILITY.md)**.

### Historical Stable Release: Bytefray 5.0.0 (Classic — `main`)

This `main` branch preserves the **Bytefray 5.0.0** stable release source code (Classic `bytefray-rules-4` with passive enemy-anchor visibility within reach):

- **[Bytefray 5.0.0 Release & Assets](https://github.com/libertaine/Bytefray/releases/tag/v5.0.0)**
- **[Bytefray 5.0.0 README](https://github.com/libertaine/Bytefray/blob/v5.0.0/README.md)** — the stable release's own README, pinned to its tag
- **[Classic Rules (`docs/RULES_V4.md`)](docs/RULES_V4.md)**
- **[V5 Classic Starter Agents (`docs/V5_STARTER_AGENTS.md`)](docs/V5_STARTER_AGENTS.md)**
- **[Compatibility Policy (`docs/COMPATIBILITY.md`)](docs/COMPATIBILITY.md)**

---

## Execution Trust Model

Agents are **trusted local Python code** and run with the full permissions of your OS user. Bytefray does **not** sandbox them.

- `bytefray agents validate` and `bytefray agents test` run agents in supervised worker subprocesses with a per-call timeout (5 s by default), so an agent that hangs is stopped and reported.
- `bytefray agents evaluate`, `bytefray run` and `bytefray tournament` apply no per-call timeout; a hanging agent hangs the command until you interrupt it. Agent Designer runs each of these as a separate process that **Stop** ends.

Supervision and timeouts are **hang containment, not security protection**: a supervised agent can still read and write your files and use the network. Do not run unreviewed agents from untrusted sources. Details: [Execution and Trust Model](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.5/README.md#execution-and-trust-model) and [SECURITY.md](SECURITY.md).

---

## Help, Feedback, and Contributing

- **Bug reports, documentation gaps, and questions:** Open an issue on [GitHub Issues](https://github.com/libertaine/Bytefray/issues) — include `bytefray --version`, your OS, and the exact command or seed when reporting a bug.
- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.
- **Security issues:** Report security vulnerabilities privately according to [SECURITY.md](SECURITY.md).

## License

Bytefray is open-source software licensed under the [MIT License](LICENSE).
