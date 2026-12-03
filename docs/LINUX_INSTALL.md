# Bytefray Linux installation

Bytefray supports Python 3.11 through 3.14. Two Linux distribution paths
exist in principle: a self-contained binary archive (no local Python
required) and a Python wheel/source install. No AppImage, Debian, or Flatpak
artifact is provided. Not every release's asset list includes a
self-contained Linux archive; check the
[release page](https://github.com/libertaine/Bytefray/releases) (see also
the "Quick Start" section of [README.md](../README.md#quick-start)) for what
the current release actually ships before following the corresponding
section below.

## Self-contained Linux binary distribution

When a release provides one, download the self-contained archive,
`bytefray-<version>-linux-x86_64.tar.gz`, from the
[release page](https://github.com/libertaine/Bytefray/releases) and extract
it; do not copy only the top-level executables, since their adjacent shared
libraries, Qt plugins, and resources are required:

```bash
tar -xzf bytefray-<version>-linux-x86_64.tar.gz
./bytefray/bytefray --version
```

This produces four self-contained onedir applications (`bytefray`,
`bytefray-cli`, `bytefray-agent-designer`, `bytefray-replay-viewer`); no
local Python interpreter, `pip`, or virtual environment is required. As with
the Windows portable ZIP, each application defaults its writable data to its
own directory beside its executable unless `BYTEFRAY_ROOT` is set once to a
shared directory before launching any of them.

**Official release-build baseline.** The frozen artifact is built on
**Ubuntu 24.04 LTS** (not a newer or arbitrary Ubuntu release) and qualified
byte-for-byte, unrebuilt, on **Ubuntu 26.04**. The measured maximum required
glibc symbol version is `GLIBC_2.38`. Ubuntu 22.04 LTS (glibc 2.35) and
Debian 12 "Bookworm" (glibc 2.36) are **not** claimed as compatible, and no
universal Linux compatibility is claimed; only the two Ubuntu releases
actually tested are called out above. See
[`docs/archive/v4/V4_RC2_LINUX_RELEASE_BASELINE_QUALIFICATION.md`](archive/v4/V4_RC2_LINUX_RELEASE_BASELINE_QUALIFICATION.md)
for the full qualification record.

## Python wheel installation

Advanced/development users can instead install the wheel or an editable
source checkout on a supported Python version. Create an isolated
environment and install the wheel:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install ./bytefray-<version>-py3-none-any.whl
```

To also install optional desktop tools (`pygame-ce` replay viewer and PySide6 Agent Designer) from the local wheel (see [README.md](../README.md#downloads) for the current `<version>` filename):

```bash
python -m pip install "./bytefray-<version>-py3-none-any.whl[replay,designer]"
```

PySide6 and pygame-ce are not required for the core CLI. Replay rendering
uses [pygame-ce](https://pyga.me/), a maintained, actively-released fork of
Pygame, through the standard `pygame` Python namespace -- application and
agent code continues to `import pygame` unchanged. pygame-ce publishes
binary wheels for current CPython releases (including 3.14) promptly, so a
supported Python normally installs `replay`/`gui` without needing SDL2
development headers or a local compiler; classic Pygame's Linux wheel
coverage can lag a new CPython release, which forces pip to fall back to a
source build that fails without `sdl2-config` and the SDL2 dev packages
installed. CI validates pygame-ce and Designer startup under X11/Xvfb across
the package's minimum and current-generation Python versions. That is not
full visible/input GUI validation. Bytefray 5.0.0 was additionally
smoke-tested on a native GNOME/Wayland desktop — Ubuntu 26.04.1 LTS, Python
3.14.4 — where both `bytefray-agent-designer` and
`bytefray replay --renderer pygame` launched, ran stably, and exited cleanly;
see
[`docs/archive/v5/V5_FINAL_ARTIFACT_REBUILD_AND_CROSS_PLATFORM_REQUALIFICATION.md`](archive/v5/V5_FINAL_ARTIFACT_REBUILD_AND_CROSS_PLATFORM_REQUALIFICATION.md#23-native-linux-wayland-gui-qualification--final-closeout-2026-09-15)
for the full evidence. That establishes native GNOME/Wayland as validated for
the tested Ubuntu configuration, not as a guarantee across every Wayland
compositor, distribution, or GPU stack, and it did not include the deeper
click-through UX checks in `docs/MANUAL_SMOKE_TESTS.md`. The Linux wheel
should still be treated as headless-first by default outside that one tested
configuration.

## Writable data and starter agents

`BYTEFRAY_ROOT` selects the writable data root. When it is unset, an installed
Linux wheel uses `$XDG_DATA_HOME/bytefray`, or `~/.local/share/bytefray` when
`XDG_DATA_HOME` is unset. Recognized source and editable checkouts continue to
use the repository root.

Packaged starter agents are read-only resources. `bytefray agents` installs any
missing bundled sample agent (the ten Agent API v2 agents described in the
[agent authoring guide](AGENT_AUTHORING.md#learning-from-the-bundled-agents))
into the writable catalog before listing it, without overwriting user files:

```bash
bytefray agents
```

With no `--replay` option, matches write
`<data-root>/runs/_loose/replay.jsonl` and its sibling `summary.json`. An
explicit relative `--replay` path remains relative to the current working
directory; an explicit absolute path is preserved. The canonical summary is
always beside the selected replay.

## Headless operation

```bash
bytefray --help
bytefray run --ticks 500 --a-type v6_practice_hunter --b-type r0n_kudzu \
  --replay runs/demo/replay.jsonl --trace runs/demo/trace.jsonl
bytefray replay --replay runs/demo/replay.jsonl --renderer headless
```

## Bytefray Spectator on Linux (evaluation companion)

Linux wheel installations do not bundle the Godot-based Spectator binary. To
watch exported presentations on Linux x86_64:

1. Download `bytefray-spectator.x86_64` from
   [Bytefray Spectator Releases](https://github.com/libertaine/Bytefray-Spectator/releases)
   (see [README.md](../README.md) and the current release notes in
   `docs/releases/` for the exact qualified version and SHA-256 checksum).
2. Download `SHA256SUMS` from the same release, verify the checksum, mark the
   file executable, export a match presentation and open it. Run Spectator by
   its full path with an **absolute** presentation path: Spectator resolves a
   relative `--fixture` path against its own executable's folder, not your
   current folder. Everything after the standalone `--` goes to Spectator.

```bash
SPECTATOR="$HOME/Downloads/bytefray-spectator.x86_64"
(cd "$(dirname "$SPECTATOR")" && sha256sum --check --ignore-missing SHA256SUMS)
chmod +x "$SPECTATOR"
export BYTEFRAY_SPECTATOR="$SPECTATOR"   # lets Designer and bytefray find it too
bytefray spectator export --source runs/demo --out runs/demo-presentation
"$SPECTATOR" -- "--fixture=$(realpath runs/demo-presentation)" --perspective=broadcast
```

Requires glibc 2.28+ and an OpenGL 3.3 driver. Note that the Linux Spectator
companion is evaluated under Ubuntu 24.04 WSL2 (headless and software rendering);
native Ubuntu desktop GPU and audio qualification remains deferred.
