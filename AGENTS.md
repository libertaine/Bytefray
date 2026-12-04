# Agent Development Guidance

This file is the authoritative, tool-agnostic reference for any coding agent
(Claude, Codex, or otherwise) working in this repository. Tool-specific entry
points (e.g. [`CLAUDE.md`](CLAUDE.md)) should defer to this file rather than
duplicating it.

## What this project is

Bytefray is a programmable-agent arena inspired by Core
War: deterministic VM and Python agents compete in a shared memory arena,
with canonical replay/result recording and a headless tournament service.
See [README.md](README.md) for the user-facing overview and
[ARCHITECTURE.md](ARCHITECTURE.md) for the full component map — read that
file before making non-trivial changes; the summary below is intentionally
abbreviated.

## Architecture boundaries

- **Multi-root source layout.** Packages live under `engine/src/battle_engine`
  (simulation core, CLI), `client/src/battle_client` (replay client,
  renderers), and `app/` (PySide6 designer, Pygame-oriented tools, packaged
  from the repo root rather than a `src` tree). `pyproject.toml` discovers
  all three via `tool.setuptools.packages.find`.
- **Dependency direction is intentionally acyclic.** `config`, `instructions`,
  and `agent_state` are standard-library-only leaves; `vm` depends on
  `instructions`/`agent_state`; `core` (the `Kernel` facade) sits above `vm`;
  `match`/`scoring`/`statistics`/`results` sit above `core`; telemetry
  adapters and the CLI/app layer sit above that. Don't introduce a dependency
  that runs the other direction (e.g. `vm` importing `core`). See the
  "Dependency direction as implemented" section of ARCHITECTURE.md for the
  full diagram.
- **The VM executes instructions only.** It does not calculate scores or
  statistics; those are separate services (`ScoringPolicy`,
  `StatisticsCollector`). Domain statistics and result construction do not
  write files — replay/summary serialization is confined to `telemetry`.
- **Compatibility surfaces are deliberate, not accidental.** `battle_engine.core`
  re-exports names like `VM`, `Config`, `Weights`, `Agent`, `enc` from their
  new extracted modules so existing imports keep working. `Kernel` remains
  the public mutable match-state object. Don't collapse these re-exports or
  "clean up" the facade without checking who still imports through it.
- **`_legacy/` is frozen historical code**, retained as a characterized
  migration fixture. Don't assume something is unused just because it looks
  legacy — check whether it is imported, tested, or wired to an entry point
  before deleting it.

## Testing expectations

- Run the suite with `python -m pytest` — no extra flags required.
  `pytest.ini` already sets `-m "not gui"`, repo-local cache/temp dirs, and
  `testpaths` (`_legacy/tests`, `engine/tests`, `client/tests`).
- Use a disposable `--basetemp` when the default `.pytest-tmp` contains
  retained evidence. The root hook refuses overlaps with the paths in
  `tools/qualification/pytest_basetemp.json`. See
  [the safe temp workflow](docs/WINDOWS_DEV_NOTES.md#retained-research-evidence-and-pytest-temporary-directories).
- Frozen V6/E9 science is qualified separately from the product. The root
  `conftest.py` deselects exactly the inventory listed in
  `tools/qualification/frozen_science_e9.json` (all E9 test modules and
  eight E8 freeze cases), which `.github/workflows/frozen-science.yml`
  verifies at the pinned historical snapshot commit. Protected research
  evidence (`tools/research/v6/`, `docs/research/v6/`, the E9 tests) must stay
  byte-identical to that snapshot; `test_frozen_science_boundary.py` enforces
  it. Never edit a frozen test or expected hash, or grow the transfer
  inventory, to make product CI pass. See
  [docs/releases/FROZEN_SCIENCE_QUALIFICATION.md](docs/releases/FROZEN_SCIENCE_QUALIFICATION.md).
- Tests marked `gui` are display-backed and intentionally excluded from the
  headless run; they're exercised by a dedicated CI workflow instead. Don't
  add plain (unmarked) tests that require a display.
- Type-check with `mypy engine/src/battle_engine` and
  `mypy client/src/battle_client` (two separate invocations — see
  `[tool.mypy]` in `pyproject.toml` and
  [docs/WINDOWS_DEV_NOTES.md](docs/WINDOWS_DEV_NOTES.md) for why a plain
  `mypy .` doesn't resolve imports correctly on some platforms).
- Lint with `ruff check .` — required by `ci.yml`'s `quality-package` job.
  Three rule codes (`BLE001`, `S110`, `TRY004`) are ignored project-wide
  because they conflict with a deliberate, documented `except Exception:
  pass` pattern used in several compatibility/optional-feature code paths;
  see [docs/RUFF_DEBT.md](docs/RUFF_DEBT.md) before changing that ignore
  list or adding a new one. `_legacy/`'s frozen source files are excluded from
  linting entirely (same doc).
- If `pytest` fails with a Windows `PermissionError` on a temp/cache path,
  that's a known stale-directory/ACL class of problem documented in
  WINDOWS_DEV_NOTES.md, not a project bug — don't "fix" it by changing
  `pytest.ini`'s repo-local cache/temp paths back to OS defaults.
- New engine behavior should get characterization or scenario coverage under
  `engine/tests`; client/renderer behavior under `client/tests`. Prefer
  extending existing focused test modules over adding ad hoc scripts at the
  repo root.

## Supported environments

- Development supports Python **3.11 through 3.14**. Primary development and
  build Python is **3.13**; 3.12 and 3.14 are other qualified versions.
  Stable 3.15 is advisory/unqualified; there is no arbitrary upper bound.
  Python 3.10 is retired for new development; the published Alpha record
  stays immutable. Review support annually in October. See [docs/CI.md](docs/CI.md).
- Core install requires only PyYAML. GUI/dev functionality is opt-in via
  extras: `replay` (pygame-ce, providing the `pygame` import namespace),
  `designer` (PySide6), `dev`, `windows-build`; `gui` is a compatibility
  aggregate of `replay`+`designer`.
- The Linux wheel is **headless-first** — see
  [docs/LINUX_INSTALL.md](docs/LINUX_INSTALL.md). Windows is the primary GUI
  development target; see [docs/WINDOWS_DEV_NOTES.md](docs/WINDOWS_DEV_NOTES.md).
- Windows packaging targets AMD64 only (no ARM64 claim) and requires
  administrative installation via the Inno Setup installer.

## Release / build constraints

- Windows builds are produced by the PowerShell scripts and PyInstaller spec
  files under `tools/` (`tools/build_win.ps1` is invoked by CI). The unified
  `bytefray.exe` explicitly collects the `app` package and Qt dependencies so
  all four dispatcher commands work from one build.
- Wheels contain **Python packages and package-local assets only**. Repo-level
  `agents/` directories are runtime/user data, not package data. SDK archives
  and historical builds are deliberately excluded from the Python wheel.
- CI runs the full product suite with replay dependencies on Python 3.13
  every PR and the exact reduced research inventory on 3.11. Pushes to
  main/development add 3.12 reduced and 3.14 full; weekly and manual release
  qualification run the full 3.11–3.14 matrix. Quality/package checks include
  Ruff, engine/client/helper mypy, wheel and sdist inspection. Windows 3.13
  preserves containment, junction and EXE/notices checks. Linux X11 smoke
  runs on 3.13 with qualified PySide6 6.11.2 and covers the W7 Replay History correction.
  Automated checks do not replace manual native desktop/installer qualification.

## Compatibility requirements

- Bytefray is the only current product and command name. The obsolete
  `battle2`, `battle-cli`, and `battle-*` command wrappers and Windows
  executable names were retired for v1.4. Do not reintroduce them as active
  compatibility surfaces.
- Internal package names (`battle_engine`, `battle_client`) and the
  `battle2.*` schema identifiers (`battle2.result`, `battle2.replay`) are
  **stable protocol identifiers** and are retained unchanged even though the
  product is now branded Bytefray. Do not rename these to match the new
  branding.
- `BYTEFRAY_ROOT` is the sole supported data-root environment variable.
  Obsolete predecessor variables are intentionally ignored.
- Schema/version changes (replay, result, Agent API) are versioned
  explicitly — see [docs/REPLAY_SCHEMA.md](docs/REPLAY_SCHEMA.md),
  [docs/RESULT_SCHEMA.md](docs/RESULT_SCHEMA.md),
  [docs/AGENT_API_V1.md](docs/AGENT_API_V1.md), and
  [docs/AGENT_API_V2.md](docs/AGENT_API_V2.md). Bump the version and update
  the schema doc rather than silently changing wire shape in place.
- Every component versions independently — application, Rulesets, Agent
  API, formats, Spectator, research — per
  [docs/COMPONENT_VERSIONING.md](docs/COMPONENT_VERSIONING.md). Never
  renumber or rename an existing identity to tidy a sequence. Ruleset
  display names ("Active Sensing (Alpha)") live only in
  `battle_engine.ruleset_names`, are presentation only, and must never be
  persisted, accepted as input or used for compatibility. Release component
  compatibility is declared once, in `docs/releases/*_COMPATIBILITY.json`,
  and checked by `tools/release_compatibility.py`.
- Agent API v2 is a stable contract, not a replacement for the frozen
  historical ones above — see [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md)
  for exactly what stays frozen (API v1, Ruleset v1/v2, schema-3 replays)
  alongside what it adds.
- **`bytefray-rules-6-alpha1` (Active Sensing) is the only product
  Ruleset.** Classic (`bytefray-rules-4`) was retired after
  `v5.1.0-alpha.1` (see
  [docs/releases/CLASSIC_RULESET_RETIREMENT.md](docs/releases/CLASSIC_RULESET_RETIREMENT.md)):
  it is passive historical metadata, a request naming it is rejected as
  retired rather than remapped, and an omitted `--ruleset` resolves to
  Active Sensing. Do not reintroduce Classic execution, a Classic starter
  in the packaged roster, or a single-option Ruleset control in the
  Designer. `bytefray-rules-6-research-scale` is field-identical to Classic
  gameplay and remains a research-only identity; do not promote it.
- **The retired v4 identities' history.** `bytefray-rules-4` was
  promoted at `v4.0.0-rc1` Phase 2 from `bytefray-rules-4-alpha2`, which
  differed from `bytefray-rules-4-alpha1` in exactly two gameplay
  semantics — seed-derived core placement and round-robin intra-entrant
  process selection — on the same Agent API v2 and the same replay schema
  4. Both alphas' semantics are **frozen** and, since V6 Phase 2B.10 Scope
  B retired both from executable registration, can no longer produce a
  new match at all: a historical alpha1/alpha2 fixture, golden, or
  deterministic vector that starts failing is still an implementation
  defect, never something to re-bless, but the evidence now lives as
  frozen-golden characterizations
  (`engine/tests/test_v4_historical_immutability.py`) and committed fixture
  replays rather than live dual execution. `bytefray-rules-4` was
  gameplay-identical to what alpha2 used to run (never aliased to it — a
  fully distinct dispatch/hash/persistence identity); none of the three
  remains selectable anywhere. Historical alpha1/alpha2 artifacts
  remain fully readable — see
  [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md)'s "Retired from execution
  / still recognised" table. See
  [docs/V4_ALPHA2_DESIGN.md](docs/V4_ALPHA2_DESIGN.md) and
  [docs/RULES_V4.md](docs/RULES_V4.md).
- A Ruleset's gameplay semantics belong on its
  `RulesetPolicy` (`core_placement`, `process_selection`, the scheduler
  fields), not on `MatchRequest`. A per-match override field that only
  research code can set is how a hidden experiment switch becomes accidental
  public API — the Phase 4 research branch's five such fields were
  deliberately not carried into the product for exactly this reason.

## Git safety

- Before modifying files, inspect the current branch, working-tree status,
  and any existing uncommitted changes. Preserve unrelated user changes.
- Never force-push, `reset --hard`, or otherwise rewrite `main`, any
  release/foundation branch, or any `origin/*` branch without explicit user
  instruction.
- Prefer new commits over amending; never amend a commit that's already been
  pushed.
- Don't bypass hooks (`--no-verify`) or disable signing to get a commit or
  push through — fix the underlying failure instead.
- Only commit when asked. When staging, review what's actually included
  rather than blindly using `git add -A`/`git add .`.

## Task discipline

- Before implementing non-trivial behavior, read the relevant
  architecture/schema documentation and check `docs/specs/` for an existing
  specification.
- Make the smallest change that satisfies the requested behavior; don't
  opportunistically refactor adjacent code unless required for correctness.
- Preserve public and compatibility surfaces unless the task explicitly
  changes them.
- Run the focused tests first, then the appropriate broader validation
  (`python -m pytest`, relevant `mypy` invocation) before reporting
  completion.

## Where to look for deeper documentation

| Topic | Doc |
|---|---|
| Full architecture / dependency graph | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Contribution workflow (spec → issue → prompt → PR) | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Version history | [CHANGELOG.md](CHANGELOG.md) |
| Install paths, env vars | [INSTALL.md](INSTALL.md) |
| Windows dev environment quirks | [docs/WINDOWS_DEV_NOTES.md](docs/WINDOWS_DEV_NOTES.md) |
| Linux wheel install | [docs/LINUX_INSTALL.md](docs/LINUX_INSTALL.md) |
| Writing agents | [docs/AGENT_AUTHORING.md](docs/AGENT_AUTHORING.md) |
| Debugging agents: trace, inspect, diverge, timeouts | [docs/AGENT_LAB.md](docs/AGENT_LAB.md) |
| Agent API v1 contract (historical, frozen) | [docs/AGENT_API_V1.md](docs/AGENT_API_V1.md) |
| Agent API v2 contract (`declare_processes()`, `ObservationV2`, `ActionKindV2`) | [docs/AGENT_API_V2.md](docs/AGENT_API_V2.md) |
| Bytefray Ruleset v1 (gameplay semantics, historical/frozen) | [docs/RULES.md](docs/RULES.md) |
| Bytefray Ruleset v2 beta (gameplay semantics, historical/frozen) | [docs/RULES_V2.md](docs/RULES_V2.md) |
| Bytefray Ruleset v4 alpha1 design/semantics -- frozen historical behavior for this alpha, not a live target for further gameplay iteration | [docs/V4_ALPHA1_DESIGN.md](docs/V4_ALPHA1_DESIGN.md) |
| Bytefray Ruleset v4 alpha2 gameplay contract (frozen supported alpha identity; written as a delta against the alpha1 freeze) | [docs/V4_ALPHA2_DESIGN.md](docs/V4_ALPHA2_DESIGN.md) |
| Evidence behind the alpha2 rule changes (Phase 4 controlled gameplay study) | [docs/archive/v4/V4_ALPHA2_PHASE4_GAMEPLAY_STUDY.md](docs/archive/v4/V4_ALPHA2_PHASE4_GAMEPLAY_STUDY.md) |
| Result schema | [docs/RESULT_SCHEMA.md](docs/RESULT_SCHEMA.md) |
| Replay schema | [docs/REPLAY_SCHEMA.md](docs/REPLAY_SCHEMA.md) |
| Headless tournaments | [docs/TOURNAMENTS.md](docs/TOURNAMENTS.md) |
| Compatibility axes (Ruleset/Agent API/schema/methodology) | [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) |
| Component naming and versioning policy; release compatibility records | [docs/COMPONENT_VERSIONING.md](docs/COMPONENT_VERSIONING.md), `docs/releases/` |
| Manual smoke-test checklist | [docs/MANUAL_SMOKE_TESTS.md](docs/MANUAL_SMOKE_TESTS.md) |
| Feature specs (source of truth before implementing) | `docs/specs/` |
