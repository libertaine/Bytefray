# Bytefray 6.0.0-alpha.3

Bytefray 6.0.0-alpha.3 is an experimental GitHub prerelease. Bytefray
6.0.0-alpha.2 is the rollback release, and 5.0.0 remains the stable release.

Download the Windows x64 installer for the complete Windows application.
Python users can install the wheel. The separate Linux x86_64 Spectator
companion is available for Ubuntu evaluation.

## Ten official sample agents

Alpha 3 expands Bytefray's playable agent ecosystem from four bundled agents to
ten. Six competitive agents with distinct combat personalities join the three
teaching starters and the Practice Hunter practice opponent. Every one is an
ordinary Agent API v2 agent: pick it as an opponent in Designer, pass its ID to
`bytefray run` or `bytefray tournament`, or copy its folder and start your own
agent from it.

| Agent | ID | Processes | Personality |
| --- | --- | ---: | --- |
| Lattice Architect | `v6_lattice_architect` | 3 | Builds a territorial lattice and uses it to spot targets for ranged siege. |
| Kudzu | `r0n_kudzu` | 7 | Spreads along two fronts and retakes contested cells while a taproot repairs its core. |
| Mirage | `r0n_mirage` | 5 | Uses three self-defending fake cores to draw hunters away from a hidden strike. |
| Riposte | `r0n_riposte` | 3 | Disrupts intruders, repairs its core late each tick and follows attackers home. |
| Mirage Weaver | `v6_mirage_weaver` | 3 | Lures hunters with fake core clusters and makes blink-step ambushes. |
| Pyre Berserker | `v6_pyre_berserker` | 2 | Sends two strikers around opposite arcs for a fast double-flank siege. |

The [agent authoring guide](../AGENT_AUTHORING.md#learning-from-the-bundled-agents)
gives each agent's known weakness. Their Python sources are byte-identical to
the qualified research versions; only manifest names and descriptions were
written for the product.

### Grand Tournament

All ten agents met in the AGENT-R1 Grand Tournament: 5,400 primary matches
across 256-, 512- and 1,024-cell arenas, plus 90 supplemental matches and 36
deterministic repeats that all reproduced their original replays.

- **Lattice Architect is the Grand Tournament champion** at 861–217–2. It won
  the 512- and 1,024-cell divisions.
- **Kudzu's territorial strategy won the 256-cell division** at 302–57–1 and
  finished second overall at 845–234–1. Two spreading fronts and an
  independent taproot that repairs its core give it a strategy no other agent
  in the roster plays.
- **Counterplay is real.** No single strategy dominated. Practice Hunter, the
  original practice opponent, beat the champion 87–32–1 and finished third.
  Kudzu swept Pyre Berserker 120–0, and Mirage beat Practice Hunter 102–18
  despite finishing seventh. Four directed cycles met the preregistered
  thresholds, for example Lattice Architect beat Pyre Berserker, which beat
  Practice Hunter, which beat Lattice Architect.

These are research measurements under one protocol, not a balance claim. The
tournament's spectator-entertainment ranking is an automated heuristic score,
not a human judgement; no human acceptance testing of the agents is claimed.
The [Grand Tournament report](../research/agent_r1/AGENT_R1_GRAND_TOURNAMENT_REPORT.md)
and [standings](../research/agent_r1/AGENT_R1_STANDINGS.md) have every
head-to-head record.

## Spectator compatibility and diagnostics

- **Clamped moves export.** `bytefray spectator export`, `spectator prepare`
  and Designer's View Last Match now accept matches in which an agent
  requested a MOVE beyond the ±64-cell limit. The engine always clamped those
  moves, but the exporter refused the legal match and Designer fell back to the
  Pygame viewer.
- **Accurate failure reporting.** Export failures name the stage that failed.
  Reconstruction failures on verified evidence report the new status code
  `reconstruction_failed`, and view-building failures report
  `projection_failed`. Designer's Spectator Unavailable message says which
  stage failed and still opens the verified Pygame replay.
- **Spectator 0.1.0-alpha.2 is bundled unchanged.** It reads every new agent's
  matches in both the Broadcast and Agent A perspectives. Its Broadcast Squad
  Roster lists at most three processes per entrant, so Mirage shows three of
  five and Kudzu three of seven. The others still play, appear on the arena
  ring and are listed in full in the Agent A perspective.

## Updated agent development documentation

The [agent authoring guide](../AGENT_AUTHORING.md) now teaches Agent API v2 as
the only supported agent contract, with current `agents create`, `validate`
and `test` output and instructions for copying a bundled agent. The
[Agent API v2 guide](../AGENT_API_V2.md) describes `SENSE` and its receipts as
the Active Sensing features they are. Agent API v1 is documented as historical.

No Ruleset, Agent API, file format or engine behavior changed. Active Sensing
(`bytefray-rules-6-alpha1`) remains the only supported Ruleset, Classic remains
retired, E9 remains LOCKED, and Requirement C remains NOT ESTABLISHED.

Component versions are listed in the
[6.0.0-alpha.3 compatibility record](BYTEFRAY_6_0_0_ALPHA_3_COMPATIBILITY.md).

## Installing and upgrading on Windows

Run `Bytefray-6.0.0-alpha.3-Windows-x64-Setup.exe` (Windows 11 AMD64,
per-user, no administrator rights, no separate Python or Godot required).
It keeps the Bytefray 6 Alpha AppId (`4F88A2CA-AAEA-438C-84CD-D9572327D48F`),
upgrades `6.0.0-alpha.2` (`6.0.0.1020`) and `6.0.0-alpha.1` (`6.0.0.1010`) in
place to `6.0.0.1030`, preserves the existing `%LOCALAPPDATA%\Bytefray 6 Alpha`
data folder, and stays side by side with Bytefray 5.0 and Bytefray 5.1 Alpha.

The first time Alpha 3 runs, it adds the six new agents to your data folder's
`agents\` catalog. Your own agents, your match history and any bundled agent
you edited are kept as they are. If you already have a folder with one of the
new agents' IDs, Bytefray keeps your folder and does not install that agent
over it.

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

- The build provenance on the release page records the installed Windows
  Sandbox results, the Ubuntu 24.04 WSL2 evaluation and the exact build hashes.
- Native Ubuntu desktop, GPU, audio and timing qualification and hands-on
  acceptance remain deferred by the owner, as for Alpha 2. WSL2 and hosted
  Linux checks are not native Ubuntu desktop qualification.
- A MOVE's trace record and Broadcast frame keep the requested operand, while
  the engine moves by the clamped displacement. For a request beyond ±64,
  Spectator export confirms only the direction.
- A reported Spectator label issue (MAINT-X3) is open; it did not reproduce.
- If you already had your own folder with a new agent's ID, the first run keeps
  it and lists it among your "edited copies" of bundled agents, although
  Bytefray did not install it. Rename the folder to receive the bundled agent.
- The Grand Tournament's automated entertainment ranking is a heuristic score,
  not human entertainment acceptance.
- The Kudzu, Mirage and Riposte module docstrings still describe them as
  research candidates, because their sources are bundled unchanged.
- Agent A timing limitations accepted for Alpha 2 carry forward unchanged.
- Active Sensing (Alpha) remains experimental.

## Roll back to Alpha 2

Keep a backup of your Bytefray 6 Alpha data folder. Uninstall Bytefray 6 Alpha
from Windows Settings, then install the published Alpha 2 installer. Inno
Setup refuses a direct downgrade over Alpha 3. Uninstall retains the data
folder by design, so Alpha 2 then lists the six new agents as ordinary agents
in your catalog. Use a pre-upgrade backup if you need the earlier data state.

## Spectator provenance

- **Spectator version:** `0.1.0-alpha.2` (unchanged from Bytefray 6.0.0-alpha.2)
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

- [Windows x64 installer](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.3/Bytefray-6.0.0-alpha.3-Windows-x64-Setup.exe)
- [Python wheel](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.3/bytefray-6.0.0a3-py3-none-any.whl)
- [Python source distribution](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.3/bytefray-6.0.0a3.tar.gz)
- [Linux x86_64 Spectator](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.3/bytefray-spectator.x86_64)
- [Build provenance and qualification](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.3/Bytefray-6.0.0-alpha.3-Build-Provenance.md)
- [SHA256SUMS](https://github.com/libertaine/Bytefray/releases/download/v6.0.0-alpha.3/SHA256SUMS)
- [Alpha 2 rollback release](https://github.com/libertaine/Bytefray/releases/tag/v6.0.0-alpha.2)

For Ubuntu evaluation, save the wheel and Linux companion in one directory and
verify their hashes against the release manifest. Use Python 3.11–3.14.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install './bytefray-6.0.0a3-py3-none-any.whl[designer,replay]'
chmod +x ./bytefray-spectator.x86_64
export BYTEFRAY_SPECTATOR="$PWD/bytefray-spectator.x86_64"
bytefray --version
bytefray agents
bytefray-agent-designer
```
