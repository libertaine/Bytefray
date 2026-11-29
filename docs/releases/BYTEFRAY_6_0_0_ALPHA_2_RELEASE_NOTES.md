# Bytefray 6.0.0-alpha.2 — Release Notes (REL-R1 Integration Candidate)

**Status: REL-R1 product integration candidate (not published).** REL-R2
technical and human acceptance qualification (including packaged Windows and
native Ubuntu desktop/GPU checks) is required before tagging or publication.
`6.0.0-alpha.1` remains the published rollback baseline.

**Download this (when published):** `Bytefray-6.0.0-alpha.2-Windows-x64-Setup.exe` —
the only file a Windows user needs. Everything else on the release page (the
Python wheel and source distribution, `SHA256SUMS`, third-party notices and the
compliance source archives) is for Python users, verification and licence
compliance.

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

## Known limitations and REL-R2 carry-forward

- **Gameplay is experimental.** Active Sensing (Alpha) is the sole Ruleset and
  remains experimental; Classic (`bytefray-rules-4`) remains retired.
- **Agent A documented boundary (REL-R1-C2):** warm-reload teardown reflects
  the previously displayed presentation, Agent A startup scales with Agent A's
  own fully verified record length, `manifest.json` is parsed in full, and the
  first switch into Broadcast carries on-demand Broadcast preparation time.
- **REL-R2 qualification required before publication:** packaged Windows and
  Ubuntu viewers, native Ubuntu desktop/GPU execution (WSL2 software-rendered
  testing is supplementary only), packaged Agent A startup/reload timing spot
  checks, perspective-switching and playback-speed isolation, Windows Sandbox
  in-place upgrade from `6.0.0-alpha.1`, and full application-level human
  acceptance.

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
