# Bytefray 6.0.0-alpha.5

Alpha 5 is a maintenance and reliability release for Active Sensing
(`bytefray-rules-6-alpha1`), Agent API v2 and the ten-agent roster.
The Python wheel version is `6.0.0a5`. Windows binaries and Setup use
numeric version `6.0.0.1050`. Spectator remains `0.1.0-alpha.3`.

## What changed

- Validation applies declared parameter defaults, the selected preset and
  explicit overrides in that order. CLI output exposes effective values.
- Designer and CLI reproduce a recorded evaluation cell at its original
  arena size, orientation, seed, tick limit, weights and effective parameter
  values. Successful reproduction verifies the original replay fingerprint
  and writes a new trace.
- Both archived source identities must be complete and match the verified
  restored sources and canonical result before either entrant starts. Keep
  the original evaluation result, replay and revision files available.
- Designer shows both agent IDs and archived revisions before execution.
  **Cancel** is the default. CLI reproduction is noninteractive. **Python
  agent execution is not sandboxed.** Archived Python runs with your
  permissions. Verify that you trust both agents before continuing.
- The complete MIT license restores the standard title and warranty and
  liability text with the original copyright notice.
- The installation and authoring guides explain isolated wheel data roots,
  session-local PowerShell CLI setup and the recorded reproduction workflow.

## Install or upgrade

Windows x64 Setup uses the existing 6 Alpha installation and data locations.
Its PowerShell command is available by full path or via the session-local
PATH line in the [installation instructions](../../INSTALL.md). The
[Quick Start](../QUICK_START.md) covers a first match on Windows and Linux.
For a wheel install, activate its environment and set `BYTEFRAY_ROOT` before
the first catalog or match command to keep the walkthrough's data separate.

Classic Bytefray 5.0.0 remains stable and can be installed side by side.
[Alpha 4](https://github.com/libertaine/Bytefray/releases/tag/v6.0.0-alpha.4)
is the rollback release for the experimental preview line.

## Qualification, compatibility and limitations

Automated Windows, WSL2 and hosted CI qualification passed, and the owner
confirmed all 13 Windows acceptance criteria (clean install, Alpha 4 upgrade
and data preservation, Classic side-by-side, repair, uninstall, version
display, CLI first match, effective parameter validation, non-default arena
reproduction, archived Python warning and cancellation, trace inspection and
bundled Spectator launch).

The [compatibility record](BYTEFRAY_6_0_0_ALPHA_5_COMPATIBILITY.md) lists
platforms and persisted format versions. Existing replay and Spectator
presentation schemas are preserved. **Python agent execution is not
sandboxed.** Native Ubuntu desktop, GPU, audio and timing qualification remain
deferred. MAINT-X3 remains open and unreproduced.

The Windows installer redistributes unmodified Microsoft Visual C++ runtime
`14.51.36247.0` under Visual Studio Community 2026 18.11.1 (terms ID
`BYTEFRAY-6.0-MSVC-RUNTIME-TERMS-1`), verified valid through January 13, 2027
at 17:00 UTC. Runtime grant renewal remains unverified.
