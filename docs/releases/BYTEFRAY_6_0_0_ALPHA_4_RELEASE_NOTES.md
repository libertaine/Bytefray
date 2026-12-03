# Bytefray 6.0.0-alpha.4

Bytefray 6.0.0-alpha.4 is an experimental GitHub prerelease focused on
**developer experience modernization** and **Bytefray Spectator 0.1.0-alpha.3**
integration. Bytefray 6.0.0-alpha.3 is the rollback release, and 5.0.0 remains
the historical stable release.

Download the Windows x64 installer for the complete Windows application,
including Spectator. Python users can install the wheel and download
Spectator separately for Windows or Linux.

No gameplay Ruleset, Agent API, scoring rule, or artifact schema changed in this
release. Active Sensing (`bytefray-rules-6-alpha1`) remains the sole executable
product Ruleset, and Agent API v2 remains the sole executable agent interface.

## Highlights

### 1. Authoritative Active Sensing documentation and executable Quick Start

- **[Active Sensing Rules](../RULES_ACTIVE_SENSING.md):** Implementation-verified
  specification of arena geometry, core placement and capture, process
  declarations, the current reach contract, action quotas, chunked scheduling,
  `MOVE` clamping, `READ`, `WRITE`, `SENSE`, delayed observations, disruption
  and recovery, information isolation, scoring, termination, tiebreaks, and
  determinism.
- **[Newcomer Quick Start](../QUICK_START.md):** Tested 10-step walkthrough from
  installation through running a first match, authoring a `SENSE`-ready Python
  agent with typed YAML parameters and presets, validating, testing, running a
  competitive evaluation, exporting a Spectator presentation, and watching it in
  Bytefray Spectator 0.1.0-alpha.3.
- **Modernized user documentation:** `README.md`, `INSTALL.md`,
  `docs/AGENT_AUTHORING.md`, `docs/AGENT_API_V2.md`, `docs/AGENT_LAB.md`,
  `docs/TOURNAMENTS.md`, `docs/LINUX_INSTALL.md`, `docs/ROADMAP.md`, and
  `docs/FUTURE_PLANS.md` are updated around Active Sensing, Agent API v2, the
  ten official sample agents, and Spectator 0.1.0-alpha.3, with historical
  Classic / API v1 documentation clearly separated.

### 2. Bytefray Spectator 0.1.0-alpha.3 integration

Bytefray 6.0.0-alpha.4 pins and bundles published
[Bytefray Spectator 0.1.0-alpha.3](https://github.com/libertaine/Bytefray-Spectator/releases/tag/v0.1.0-alpha.3),
resolving the 3-process Broadcast Squad Roster display limit from Alpha 3:

- **Adaptive Broadcast Squad Roster:** Displays every process at full row size
  for squads up to 7 processes (covering all ten official Bytefray agents,
  including Mirage's 5 processes and Kudzu's 7 processes), compact rows up to 12
  processes, and an explicit `+N MORE` summary beyond 12.
- **Tactical action verbs & three-tick activity trails:** Each process row shows
  its current action verb (`SCANNING`, `ATTACKING`, `BREACHING`, `RECOVERING`,
  `CLAIMING`, `DEPLOYING`, etc.) alongside a three-tick pip trail.
- **Arena process highlighting:** Hovering a roster row highlights that process
  on the arena ring; clicking pins the highlight through playback, scrubbing,
  and restart while keeping Agent A strictly isolated.

### 3. Developer-facing defect fixes and CLI polish

- **Window Scout (`v6_window_scout`) fallback fixed:** Window Scout now checks
  whether its own core is within reach before falling back to `READ(own_core_base)`
  and reads `self_anchor` when farther than 128 cells away, eliminating 162
  `REJECTED_OUT_OF_REACH` trace failures during the documented demonstration
  match against Practice Hunter without changing its teaching role. Untouched
  Alpha 1–3 installations refresh automatically on first run; edited copies are
  preserved.
- **Executable evaluation rerun commands:** Regression and inconclusive rerun
  commands printed by `bytefray agents evaluate` now use the real candidate and
  baseline agent IDs instead of literal `<candidate>` / `<baseline>` placeholders
  and include `--arena <N>` when reproducing a non-default arena. They reproduce
  a cell exactly at the default kill weight; `bytefray agents test` has no
  kill-weight option, so a command printed for an evaluation run with
  `--kill-weight` replays the cell at the default weight. Agent Designer's
  **Test in Agent Lab** still replays a cell at the default 512-cell arena; for
  a 256- or 1,024-cell evaluation, run the printed command instead.
- **Accurate default-arena reporting:** `bytefray agents evaluations show` and
  Designer's evaluation history derive default arena size from the evaluation's
  Ruleset contract (512 cells for Active Sensing, 4096 for legacy v1/v2) rather
  than misclassifying 512 cells as `(non-default)`.
- **Cleaner CLI discoverability & consistent flags:** `bytefray agents --help`
  now prints a structured subcommand index; `bytefray agents` removes retired
  `blob=none` noise; `bytefray agents evaluate --help` summarizes Active Sensing
  cleanly while retaining explicit historical research rulesets for reproduction
  (listed in [COMPATIBILITY.md](../COMPATIBILITY.md#research-only-evaluation-rulesets));
  `run`, `tournament` and `agents evaluate` accept both spellings of
  `--arena` / `--arena-size`, `--quota` / `--instr-per-tick` and
  `--kill-w` / `--kill-weight`; and `agents test` gains `--arena` /
  `--arena-size` (it has no quota or kill-weight options). If both spellings
  of one option are given, the last one wins.
- **Per-opponent evaluation summaries:** `bytefray agents evaluate` and
  `bytefray agents evaluations show` print concise per-opponent `W-L-T`
  breakdowns alongside pooled statistics without altering JSON output contracts.

### 4. Multi-arena Active Sensing evaluation and improved headless replay

- **Multi-arena evaluation (`256`, `512`, `1024`):** `bytefray agents evaluate`
  now supports all three standard Active Sensing tournament arena sizes (256,
  512 default, and 1024 cells) with deterministic replay, seat-bound orientation
  pairing, revision archiving, deep `--verify` checks, and strict cross-arena
  isolation in `evaluations compare`. Unsupported arena sizes fail closed with a
  clear user-facing explanation.
- **More informative headless replay:** `bytefray replay --renderer headless`
  now reports match entrants/ruleset in the header, per-tick core health
  (`cores={A:8/8, B:7/8}`) and write counts (`writes={...}`), explicit
  `CORE_BREACH` / `CORE_RECOVER` and `FORFEIT` lines, and final termination
  reason — using only existing schema-4 replay records. Core health is derived
  from each entrant's recorded tick-0 core seeding and the recorded cell
  ownership changes, including cores that wrap past the end of the arena.

## Installing on Windows or Linux

### Windows x64 installer (includes Bytefray Spectator 0.1.0-alpha.3)

Run `Bytefray-6.0.0-alpha.4-Windows-x64-Setup.exe` (Windows 11 AMD64, per-user,
no administrator rights, no separate Python or Godot required). It keeps the
Bytefray 6 Alpha AppId (`4F88A2CA-AAEA-438C-84CD-D9572327D48F`), upgrades
`6.0.0-alpha.3` (`6.0.0.1030`), `6.0.0-alpha.2` (`6.0.0.1020`), and
`6.0.0-alpha.1` (`6.0.0.1010`) in place to `6.0.0.1040`, preserves
`%LOCALAPPDATA%\Bytefray 6 Alpha`, and installs side by side with Bytefray 5.0
and Bytefray 5.1 Alpha.

**Microsoft Visual C++ runtime terms.** Bytefray includes Microsoft Visual C++
runtime files (`14.51.36247.0`, 24 Microsoft-signed copies) redistributed by Rod
Satterfield under Microsoft's Visual Studio Community 2026 Distributable Code
terms (`VS2026_Comm_ENU.1033`), which require everyone who installs them to
agree to terms that protect them. Setup shows those terms on its License page
and continues only after you select **I accept the agreement**; a copy is
installed in `licenses\microsoft-visual-cpp-runtime\`. They apply only to the
Microsoft files: Bytefray stays under the MIT License and every other component
under its own license. An unattended installation (`/SILENT` or `/VERYSILENT`)
shows no pages, so it is refused unless it also passes
`/ACCEPTMICROSOFTRUNTIMETERMS=BYTEFRAY-6.0-MSVC-RUNTIME-TERMS-1`, which accepts
those terms on behalf of the person the installation is for. The Visual Studio
Community 2026 18.11.1 build providing this redistribution grant carries a
license-grant expiration date of **January 13, 2027 at 17:00 UTC**.

**Windows SmartScreen.** The installer is not code-signed. Verify the SHA-256
against published `SHA256SUMS` before choosing **More info -> Run anyway**.

**Using the `bytefray` command.** The installer does not change `PATH`, so a
new PowerShell window reports `The term 'bytefray' is not recognized`. For the
default installation folder, run this before the first `bytefray` command:

```powershell
$env:Path = "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray;$env:Path"

bytefray --version
```

The output starts with `Bytefray 6.0.0-alpha.4 (package 6.0.0a4)`. The
change lasts only for the current PowerShell session, so run the line again in
every new PowerShell window. If you chose another installation folder in Setup, use its
`bin\bytefray` subfolder instead. You can also run the executable by its full
path without changing `PATH`:

```powershell
& "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray\bytefray.exe" --version
```

[INSTALL.md](https://github.com/libertaine/Bytefray/blob/v6.0.0-alpha.4/INSTALL.md#use-the-bytefray-command-in-powershell)
has the details.

### Python wheel users (Windows or Linux) + standalone Spectator 0.1.0-alpha.3

The Python wheel (`bytefray-6.0.0a4-py3-none-any.whl`) installs the engine, CLI,
and optional Pygame/Designer extras (`[replay]`, `[designer]`) without bundling
the Godot-based Spectator binary. Install it into a virtual environment;
activating that environment (`.\.venv\Scripts\Activate.ps1` on Windows,
`source .venv/bin/activate` on Linux) is what puts `bytefray` on `PATH`, for
the current session only. To watch exported presentations in Spectator:

1. Download the standalone executable from
   [Bytefray Spectator v0.1.0-alpha.3](https://github.com/libertaine/Bytefray-Spectator/releases/tag/v0.1.0-alpha.3):
   - Windows x64: `bytefray-spectator.exe`
     (`137,987,352` bytes, SHA-256 `73e06bd667dd9999bbe51e4f0339edde50f636c895762d875fc0b4b2ba737911`)
   - Linux x86_64 (evaluation): `bytefray-spectator.x86_64`
     (`102,238,280` bytes, SHA-256 `d929f99a9f00f1b51d3e5af8374bdbcbe2419bc012da8b46a634ad2687e9f46c`)
2. Verify its SHA-256 against `SHA256SUMS`.
3. Either point `BYTEFRAY_SPECTATOR` at the downloaded executable, place it in
   `<data-root>/spectator/`, or launch it directly by its full path with an
   **absolute** presentation path. Spectator resolves a relative `--fixture`
   path against its own executable's folder, not the current folder:

```powershell
# Windows PowerShell
$Spectator = "$HOME\Downloads\bytefray-spectator.exe"
$Presentation = (Resolve-Path -LiteralPath "<presentation-dir>").Path
& $Spectator -- "--fixture=$Presentation" --perspective=broadcast
```

```bash
# Linux
SPECTATOR="$HOME/Downloads/bytefray-spectator.x86_64"
"$SPECTATOR" -- "--fixture=$(realpath "<presentation-dir>")" --perspective=broadcast
```

## Spectator provenance

- **Spectator release:** [v0.1.0-alpha.3](https://github.com/libertaine/Bytefray-Spectator/releases/tag/v0.1.0-alpha.3)
- **Binary build source:** `libertaine/Bytefray-Spectator` `release/0.1.0-alpha.3`
  `90592c04d988bb081dd840094991c814fc585734` (tree
  `6d304de81a4512758657440b6e8b882349d4b07c`)
- **Tagged release commit:** `602c04decbae678a7c993dfffd96d276e8a3ef8a`
- **Windows x64 executable (`bytefray-spectator.exe`):** `137,987,352` bytes,
  SHA-256 `73e06bd667dd9999bbe51e4f0339edde50f636c895762d875fc0b4b2ba737911`
- **Linux x86_64 executable (`bytefray-spectator.x86_64`, evaluation):**
  `102,238,280` bytes, SHA-256
  `d929f99a9f00f1b51d3e5af8374bdbcbe2419bc012da8b46a634ad2687e9f46c`
- **Third-party notices archive:** `Bytefray-Spectator-0.1.0-alpha.3-ThirdParty-Notices.zip`,
  SHA-256 `ce1bc8cad3118650c0db16ceb398d869b812a89dcd1b1a1ccc00056f7f49bbac`
- **Godot source archive:** `Godot-4.7.2-stable-source.tar.gz`,
  SHA-256 `e954996374cbd1cb5d72e0e3781cc537408e6ce73b010b12c6c2f308a820690a`
- **Engine / templates:** Godot `4.7.2.stable.official.ed1daf0bf`

Component versions are listed in the
[6.0.0-alpha.4 compatibility record](BYTEFRAY_6_0_0_ALPHA_4_COMPATIBILITY.md).

## Qualification and limitations

- The build provenance on the release page records the installed Windows
  Sandbox results, the owner's hands-on acceptance, the Ubuntu 24.04 WSL2
  evaluation and the exact build hashes. The Windows Sandbox qualification
  passed 322/322 on its fifth run; the four earlier runs failed only on
  diagnosed test-harness errors, which the owner accepted.
- Native Ubuntu desktop, GPU, audio and timing qualification remains deferred
  by the owner. WSL2 and hosted Linux checks are not native Ubuntu desktop
  qualification.
- Agents are trusted Python code with your user's permissions. Only
  `agents validate` and `agents test` apply a per-call timeout, and that is
  hang containment, not a sandbox. Do not run agents you have not reviewed.
- Rerun commands reproduce evaluation cells at the default kill weight (see
  above).
- **Designer arena size (confirmed).** Agent Designer's **Test in Agent Lab**
  action reproduces a 256-cell or 1,024-cell evaluation case at the default
  512 cells. The rerun command that `bytefray agents evaluate` and
  `bytefray agents evaluations show` print keeps the original `--arena`
  value. **Workaround:** run that printed command from the command line. A fix
  is on the maintenance backlog.
- A MOVE's trace record and Broadcast frame keep the requested operand, while
  the engine moves by the clamped displacement. For a request beyond ±64,
  Spectator export confirms only the direction.
- Five Spectator export failure codes still show Designer's generic Spectator
  Unavailable message rather than a stage-specific one.
- A reported Spectator label issue (MAINT-X3) is open; it did not reproduce.
- Active Sensing (Alpha) remains experimental.

## Roll back to Alpha 3

Keep a backup of your Bytefray 6 Alpha data folder. Uninstall Bytefray 6 Alpha
from Windows Settings, then install the published Alpha 3 installer. Inno Setup
refuses a direct downgrade over Alpha 4. Uninstall retains the data folder by
design; use a pre-upgrade backup if you need the earlier starter state.

## Release assets

- [Windows x64 installer](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.4/Bytefray-6.0.0-alpha.4-Windows-x64-Setup.exe)
- [Python wheel](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.4/bytefray-6.0.0a4-py3-none-any.whl)
- [Python source distribution](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.4/bytefray-6.0.0a4.tar.gz)
- [Linux x86_64 Spectator 0.1.0-alpha.3](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.4/bytefray-spectator.x86_64)
- [Build provenance and qualification](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.4/Bytefray-6.0.0-alpha.4-Build-Provenance.md)
- [SHA256SUMS](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.4/SHA256SUMS)
- [Bytefray Spectator 0.1.0-alpha.3 release](https://github.com/libertaine/Bytefray-Spectator/releases/tag/v0.1.0-alpha.3)
- [Alpha 3 rollback release](https://github.com/libertaine/Bytefray/releases/tag/v6.0.0-alpha.3)
