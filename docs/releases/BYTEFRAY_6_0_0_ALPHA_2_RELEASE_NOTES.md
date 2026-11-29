# Bytefray 6.0.0-alpha.2

Bytefray 6.0.0-alpha.2 is an experimental GitHub prerelease. Bytefray
6.0.0-alpha.1 is the rollback release, and 5.0.0 remains the stable release.

Download the Windows x64 installer for the complete Windows application.
Python users can install the wheel. The separate Linux x86_64 Spectator
companion is available for native Ubuntu evaluation.

## What changed from 6.0.0-alpha.1

Bytefray `6.0.0-alpha.2` preserves the Bytefray `6.0.0-alpha.1` engine,
Active Sensing (`bytefray-rules-6-alpha1`) Ruleset, Classic retirement, Agent
API v2, persistence formats, starter agents, and Designer launch/fallback
contract unchanged, and updates the bundled **Bytefray Spectator** companion
from `0.1.0-alpha.1` (`f62b0cb`) to **`0.1.0-alpha.2`** built from qualified
public merge `9ac26a018b8a5a66087d58f139f4b54b7eb70678`:

- **R1-A Tactical Feedback (PR #1):** factual `READ` discovery cues, sensing
  contact reacquisition and core-recovery audio/caption feedback, deployment
  callouts, tactical turning points, cue priority, and adaptive short-match
  Broadcast playback speed (`2 ticks/s` for matches ≤ 60 ticks, `5 ticks/s`
  above 60 ticks).
- **VIS-R2 Arena Broadcast & VIS-R1P Performance (PR #2):** full-bleed Arena
  Broadcast presentation (scoreboard, luminous arena ring, core fortress armor
  strips, progressive telemetry scrubber, clickable turning-point chips,
  victory ceremony with 0.35x slow-mo replay, Wide/Auto-Focus camera) with
  1-key Technical Inspector parity (`I`) and VIS-R1P performance optimizations.
- **Agent A Isolation Corrections (PR #3, REL-R1-C & REL-R1-C2):**
  - Automatic Agent A playback speed derives strictly from the public tick
    limit on direct launch and on every perspective switch, while preserving
    explicit user-selected rates across switches, seeks, restart and replay.
  - Direct Agent A starts (`--perspective=agent_a`) and Agent A reloads verify
    `manifest.json` and `agent_a.json` only, checking `broadcast.json` presence
    and size without opening or reading it. Broadcast is verified and prepared
    on demand on first entry into Broadcast or for `--check`, and preparation
    time during active playback is excluded from the playback clock.

No new gameplay features, experimental R1-B agents, Ruleset changes, or Agent
API changes are included. Active Sensing remains the sole supported product
Ruleset, Classic remains retired, E9 remains LOCKED, and Requirement C remains
NOT ESTABLISHED.

Component versions are listed in the
[6.0.0-alpha.2 compatibility record](BYTEFRAY_6_0_0_ALPHA_2_COMPATIBILITY.md).

## Installing and upgrading on Windows

Run `Bytefray-6.0.0-alpha.2-Windows-x64-Setup.exe` (Windows 11 AMD64,
per-user, no administrator rights, no separate Python or Godot required).
It keeps the Bytefray 6 Alpha AppId (`4F88A2CA-AAEA-438C-84CD-D9572327D48F`),
upgrades `6.0.0-alpha.1` (`6.0.0.1010`) in place to `6.0.0.1020`, preserves
the existing `%LOCALAPPDATA%\Bytefray 6 Alpha` data folder, and stays side by
side with Bytefray 5.0 and Bytefray 5.1 Alpha.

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
license-grant expiration date of **January 13, 2027**.

**Windows SmartScreen.** The installer is not code-signed. Verify the SHA-256
against published `SHA256SUMS` before choosing **More info → Run anyway**.

## Qualification and limitations

- Windows uses the original 6.0.0.1020 installer. The build provenance on the release page records installed Windows Sandbox results and the exact build hashes.
- Ubuntu 24.04 WSL2 exercised the installed wheel, Linux companion validation, export and cache preparation, companion discovery, and a WSLg software-rendered launch.
- The owner deferred native Ubuntu desktop, GPU, audio and native timing qualification, plus hands-on acceptance, until after publication.
- Agent A verifies its own complete record and the shared manifest. Its startup time scales with its own record length. Warm reload timing can reflect teardown of the previously displayed presentation. The first switch to Broadcast incurs preparation time. Two original timing-protocol failures were retained and accepted as measurement limitations in REL-R1-C2.
- Active Sensing (Alpha) remains experimental. This release ships the four product agents, including Practice Hunter. The R1-B research agents are excluded.

## Roll back to Alpha 1

Keep a backup of your Bytefray 6 Alpha data folder. Uninstall Bytefray 6 Alpha
from Windows Settings, then install the published Alpha 1 installer. Inno
Setup refuses a direct downgrade over Alpha 2. Uninstall retains the data
folder by design. Use a pre-upgrade backup if you need the earlier data state.

## Spectator provenance

- **Spectator version:** `0.1.0-alpha.2`
- **Public source:** `libertaine/Bytefray-Spectator` `main`
  `9ac26a018b8a5a66087d58f139f4b54b7eb70678` (tree
  `ffe914d6a123cce3aee8188a6397ffe7dbef6161`)
- **Windows x64 executable (`bytefray-spectator.exe`):** `137,973,128` bytes,
  SHA-256 `943f8ed71e23623db92dcf43469751e05e6515796fd2a80daea603c69e1928d6`
- **Linux x86_64 executable (`bytefray-spectator.x86_64`, evaluation):**
  `102,224,056` bytes, SHA-256
  `f42d5dd76eb4ea390ed75c2908fbc6bd41534767a85696e9a95aa6445f45418e`
- **Engine / templates:** Godot `4.7.2.stable.official.ed1daf0bf`

## Release assets

- [Windows x64 installer](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.2/Bytefray-6.0.0-alpha.2-Windows-x64-Setup.exe)
- [Python wheel](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.2/bytefray-6.0.0a2-py3-none-any.whl)
- [Python source distribution](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.2/bytefray-6.0.0a2.tar.gz)
- [Linux x86_64 Spectator](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.2/bytefray-spectator.x86_64)
- [Build provenance and qualification](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.2/Bytefray-6.0.0-alpha.2-Build-Provenance.md)
- [SHA256SUMS](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.2/SHA256SUMS)
- [Alpha 1 rollback release](https://github.com/libertaine/Bytefray/releases/tag/v6.0.0-alpha.1)

For native Ubuntu testing, save the wheel and Linux companion in one directory
and verify their hashes against the release manifest. Use Python 3.11–3.14.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install './bytefray-6.0.0a2-py3-none-any.whl[designer,replay]'
chmod +x ./bytefray-spectator.x86_64
export BYTEFRAY_SPECTATOR="$PWD/bytefray-spectator.x86_64"
bytefray --version
bytefray-agent-designer
```

In Designer, run a match, select **View Last Match**, and exercise Arena
Broadcast, Agent A, speed selection and perspective switching. Record the
Ubuntu version, display protocol, GPU and driver, audio result and startup
and reload measurements with the two asset hashes.
