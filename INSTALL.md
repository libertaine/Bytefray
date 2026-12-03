# Installation Guide

Current development: Python 3.11–3.14; primary development/build Python 3.13.
Stable 3.15 is advisory, unqualified. Python 3.10 is retired from new development.
See [Python support and qualification policy](docs/CI.md); published release records
retain their historical support declarations.


## Windows: Bytefray 6 Alpha (current experimental preview)

The 6 Alpha installer, `Bytefray-<version>-Windows-x64-Setup.exe` (see
[README.md](README.md) and the release notes in `docs/releases/` for the
current preview filename and download link),
is a separate product from Bytefray 5.1 Alpha and from the historical 5.0 stable
installer described below. All three can be installed side by side:

- It installs **for the current Windows account only**, without
  administrator rights, into `%LOCALAPPDATA%\Programs\Bytefray 6 Alpha`:
  the four applications under `bin\` (`bytefray`, `bytefray-cli`,
  `bytefray-agent-designer`, `bytefray-replay-viewer`), plus
  `bin\bytefray-spectator\`, the bundled **Bytefray Spectator 0.1.0-alpha.3**.
- Its data folder is `%LOCALAPPDATA%\Bytefray 6 Alpha` (agents, `runs\`,
  caches). It starts empty: nothing is copied or migrated from 5.0 or
  5.1 Alpha. To use an agent you wrote for 5.1 Alpha, copy its folder into
  `agents\` yourself (Classic-era agents run under Active Sensing but will need
  `SENSE` support to locate opponents). The installer records the folder in
  `bin\bytefray-install.json`, and every installed application uses it even if
  `BYTEFRAY_ROOT` is set, for example by the historical 5.0 installer. Run the
  installer with `/BYTEFRAYDATAROOT=<folder>` to choose another folder; an
  upgrade keeps the folder chosen before. Setup refuses an installation or data
  folder that overlaps one belonging to Bytefray 5.0 or 5.1 Alpha.
- It writes no environment variable and nothing for all users, and it never
  touches the 5.0 or 5.1 Alpha installations, their data or their shortcuts.
  Bytefray 5.1 Alpha stays the release that runs Classic.
- Its Start Menu folder is **Bytefray 6 Alpha**. Uninstall it from
  Settings -> Apps; that removes the programs and shortcuts and keeps the data
  folder.
- Agent Designer finds the bundled Spectator 0.1.0-alpha.3 automatically.
  `BYTEFRAY_SPECTATOR=off` uses the Pygame viewer instead, and
  `BYTEFRAY_SPECTATOR=<executable or folder>` selects another Spectator build.
- Like the 5.0 installer, it is not code-signed (verify SHA-256 against
  `SHA256SUMS` before choosing **More info -> Run anyway**).

### Use the `bytefray` command in PowerShell

The installer does not change `PATH`, so a new PowerShell window reports
`The term 'bytefray' is not recognized` until you add the command's folder.
For the default installation folder, run this before your first `bytefray`
command:

```powershell
$env:Path = "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray;$env:Path"

bytefray --version
```

The output starts with `Bytefray 6.0.0-alpha.4 (package 6.0.0a4)`.

- The change lasts only for the current PowerShell session. Every new
  PowerShell window needs the `$env:Path` line again. Nothing is saved to your
  user or system environment.
- If you chose another installation folder in Setup, use
  `<your installation folder>\bin\bytefray` in place of
  `$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray`.
- Without changing `PATH`, you can run the executable by its full path:

  ```powershell
  & "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray\bytefray.exe" --version
  ```

- If the version is not 6.0.0-alpha.4, another `bytefray` comes first, such as
  an activated virtual environment. `(Get-Command bytefray).Source` shows which
  one runs.
- Python wheel users don't need this line. Activating the virtual environment
  (`.\.venv\Scripts\Activate.ps1`, or `source .venv/bin/activate` on Linux)
  puts its `bytefray` on `PATH` for that session; activate it again in each new
  session ([Python wheel on Windows](#python-wheel-on-windows)).

## Historical Stable Windows Installer (Bytefray 5.0.0 — Classic)

Download the Windows installer, `Bytefray-Setup-<version>.exe`, from the
[current release](https://github.com/libertaine/Bytefray/releases) (see the
"Windows" section of [README.md](README.md#windows) for the exact current
filename and download link, which is kept up to date on every release). It
installs four onedir applications beneath `C:\Program Files\Bytefray\bin`:
`bytefray`, `bytefray-cli`, `bytefray-agent-designer`, and
`bytefray-replay-viewer`. The v0.1 `match-runner` command was removed in
v0.3; use `bytefray-replay-viewer` (or
`bytefray replay --renderer pygame`) instead. The release archive containing
the corresponding portable
application trees is named `bytefray-<version>-windows.zip`. Extract the
entire ZIP for portable use; do not copy only the top-level executables
because their adjacent DLLs, Qt plugins, and resources are required.

The installer sets `BYTEFRAY_ROOT` to `%ProgramData%\Bytefray` and does not
modify `PATH`.
Uninstall removes programs, shortcuts, and the installed environment settings,
but preserves user-created agents, replays, summaries, logs, and other data
beneath `%ProgramData%\Bytefray`.

**The installer is not code-signed.** Bytefray is an independently published
hobby project with no code-signing certificate and no accumulated Microsoft
SmartScreen reputation, so Windows will very likely show a "Windows
protected your PC" SmartScreen warning (and some antivirus products may
flag or delay the download) the first time you run it. This reflects the
installer's lack of a paid signing certificate, not a known defect. If you
trust the source, choose **More info -> Run anyway** to proceed. There is
no plan to purchase a signing certificate at this time; this note will be
updated if that changes.

The installed executables remain available by their full paths, for example:

```powershell
& 'C:\Program Files\Bytefray\bin\bytefray\bytefray.exe' --help
& 'C:\Program Files\Bytefray\bin\bytefray-agent-designer\bytefray-agent-designer.exe'
& 'C:\Program Files\Bytefray\bin\bytefray-replay-viewer\bytefray-replay-viewer.exe'
```

## Portable Windows applications

Download the portable application archive, `bytefray-<version>-windows.zip`,
from the [current release](https://github.com/libertaine/Bytefray/releases)
(see the "Windows" section of [README.md](README.md#windows) for the exact
current filename and download link) and extract the entire archive; do not
copy only the top-level executables, since their adjacent DLLs, Qt plugins,
and resources are required.

Each of the four extracted applications (`bytefray`, `bytefray-cli`,
`bytefray-agent-designer`, `bytefray-replay-viewer`) is self-contained and, with
no `BYTEFRAY_ROOT` set, defaults its writable data (agents, replays,
history) to its own directory beside its `.exe` — the same behavior the
Windows installer relies on before it sets a shared `BYTEFRAY_ROOT`. This
means the four portable applications do **not** share one agents/replays
catalog with each other by default: an agent created with the portable
`bytefray-agent-designer.exe` is not visible to a separately-launched portable
`bytefray-replay-viewer.exe` or `bytefray-cli.exe` from the same extracted ZIP.
Set `BYTEFRAY_ROOT` once, to any writable directory, before launching any of
the four executables (for example in a small wrapper script placed next to
the extracted folder) so they all read and write the same data:

```powershell
$env:BYTEFRAY_ROOT = "C:\path\to\shared\bytefray-data"
& ".\bytefray-agent-designer\bytefray-agent-designer.exe"
```

Using only the unified `bytefray.exe` (`bytefray.exe run`, `bytefray.exe
design`, `bytefray.exe replay`, `bytefray.exe agents ...`) has the same effect
without setting anything, since every one of its subcommands runs in that
same process and therefore already shares its own adjacent data directory.

## Python wheel on Windows

Python users can install the release wheel into an isolated environment (see
the "Python" section of [README.md](README.md#python) for the exact current
wheel filename and download link):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .\bytefray-<version>-py3-none-any.whl
bytefray --help
```

A normal, non-editable wheel installation uses `%LOCALAPPDATA%\Bytefray` for
writable data. If `LOCALAPPDATA` is unavailable, it falls back to
`%USERPROFILE%\AppData\Local\Bytefray` (or the equivalent current-user home).
`BYTEFRAY_ROOT` overrides this location.

## Windows development

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[replay,designer,dev]"
bytefray design
```

## Bytefray Spectator for Python Wheel Users (Windows & Linux)

The Windows 6 Alpha installer bundles the qualified **Bytefray Spectator**
companion automatically. If you installed Bytefray from a Python wheel or source
checkout (on Windows or Linux), Spectator is a separate standalone executable —
no Godot installation is required.

### Download and verify

Download the matching standalone executable from
[Bytefray Spectator Releases](https://github.com/libertaine/Bytefray-Spectator/releases)
(see [README.md](README.md) and the release notes in `docs/releases/` for the
exact qualified Spectator version and SHA-256 checksums) and verify it against
`SHA256SUMS`:

| Platform | File | Notes |
| --- | --- | --- |
| Windows 11 x64 | `bytefray-spectator.exe` | Single file; no Python or Godot required |
| Linux x86_64 (evaluation) | `bytefray-spectator.x86_64` | Single file; glibc 2.28+ and OpenGL 3.3 driver; run `chmod +x` first |

Download `SHA256SUMS` from the same release, then compare:

```powershell
# Windows PowerShell: must equal the bytefray-spectator.exe line in SHA256SUMS
(Get-FileHash -Algorithm SHA256 -LiteralPath "C:\Tools\Bytefray Spectator\bytefray-spectator.exe").Hash.ToLowerInvariant()
```

```bash
# Linux, in the folder holding both files: prints "bytefray-spectator.x86_64: OK"
sha256sum --check --ignore-missing SHA256SUMS
```

### Connect Spectator to Bytefray

Agent Designer and `bytefray` locate Spectator in this order:

1. `BYTEFRAY_SPECTATOR`, pointing to:
   * an exported Spectator executable (`bytefray-spectator.exe` or `bytefray-spectator.x86_64`);
   * the folder containing one;
   * a Spectator Godot project folder (requires `BYTEFRAY_GODOT` or `GODOT` set to Godot 4.7.2).

   Set `BYTEFRAY_SPECTATOR=off` to always use the Pygame viewer instead.
2. A portable Spectator build placed in `<data root>/spectator/`.
3. `bytefray-spectator` on `PATH`.

```powershell
# Windows PowerShell
$env:BYTEFRAY_SPECTATOR = "C:\Tools\Bytefray Spectator\bytefray-spectator.exe"
```

```bash
# Linux
chmod +x "$HOME/Applications/bytefray-spectator/bytefray-spectator.x86_64"
export BYTEFRAY_SPECTATOR="$HOME/Applications/bytefray-spectator/bytefray-spectator.x86_64"
```

Verified presentations are cached under `<data root>/cache/spectator/`, and
deleting that folder is always safe.

To export a completed match and open it directly, run Spectator by its full
path and give it an **absolute** presentation path. Spectator resolves a
relative `--fixture` path against its own executable's folder, not your
current folder. Everything after the standalone `--` is passed to Spectator.

```powershell
# Windows PowerShell, from the folder that contains <match dir>
bytefray spectator export --source "<match dir>" --out "<presentation dir>"
$Spectator = "C:\Tools\Bytefray Spectator\bytefray-spectator.exe"
$Presentation = (Resolve-Path -LiteralPath "<presentation dir>").Path
& $Spectator -- "--fixture=$Presentation" --perspective=broadcast
```

```bash
# Linux, from the folder that contains <match dir>
bytefray spectator export --source "<match dir>" --out "<presentation dir>"
SPECTATOR="$HOME/Applications/bytefray-spectator/bytefray-spectator.x86_64"
"$SPECTATOR" -- "--fixture=$(realpath "<presentation dir>")" --perspective=broadcast
```

See [docs/QUICK_START.md](docs/QUICK_START.md) and
[docs/specs/spectator_export.md](docs/specs/spectator_export.md).

## macOS

macOS is **not a currently supported or tested distribution target.** No
macOS build, packaging, or CI job exists for Bytefray. The pure Python
wheel may work there in principle, since Pygame and PySide6 both publish
macOS wheels upstream, but this has never been built or validated and
carries no support guarantee. If you try it, please report your results as
a GitHub issue — see [SECURITY.md](SECURITY.md) for how to report anything
security-sensitive privately instead.
