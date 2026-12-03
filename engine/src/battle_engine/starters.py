"""Install and refresh bundled starter agents in the writable agent catalog."""

from __future__ import annotations

import hashlib
import json
import shutil
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from battle_engine.paths import get_data_root, get_resource_root

# V6 Phase 2B.12 (docs/research/v6/V6_PHASE2B12_SCOPE_C_RUNTIME_RETIREMENT.md)
# removed the eleven obsolete active starters this tuple used to list:
# * the four native VM starters (runner, writer, seeker, spiral) --
#   VM/blob execution is retired entirely;
# * raider and sentinel (Agent API v1 vulnerable-core demos) -- Agent API
#   v1 execution is retired, and their archetype is already covered by
#   v4_concentrated_attacker/v5_region_attacker (attack) and
#   v4_local_defender/v5_core_defender (defense);
# * claimer, strider, hunter, wanderer, adaptive -- the five Agent API v1
#   expansion-family starters that were content-addressed members of the
#   retired Ruleset-2 benchmark population. The user-approved Scope C
#   disposition removes both those packages and their three corpora; Git
#   history and historical releases retain the reproducibility evidence.
#
# The Classic retirement removed the six v4_* and four v5_* starters. Each
# finds and pursues opponents through passive enemy-anchor visibility, which
# Active Sensing turns off, so under the only remaining Ruleset their
# defining behavior never engages. Their packages stay in the repository,
# byte for byte, because the V5/V6 research corpora fingerprint them as a
# benchmark population; they are no longer installed, packaged or shipped.
# A copy a user already has in the writable agents/ catalog is left alone.
#
# ensure_starter_agents() installs when absent, refreshes when provably an
# untouched older bundled copy, and otherwise preserves, into the writable
# agents/ catalog. The first three are the Active Sensing teaching starters
# (one mechanic each, against controlled fixtures); the fourth is the practice
# opponent and reference for ``bytefray agents test``. The final six are
# competitive samples with their original research identities.
STARTER_AGENT_NAMES = (
    "v6_window_scout",
    "v6_watchful_keeper",
    "v6_roaming_reacquirer",
    "v6_practice_hunter",
    "v6_mirage_weaver",
    "v6_pyre_berserker",
    "v6_lattice_architect",
    "r0n_kudzu",
    "r0n_mirage",
    "r0n_riposte",
)
#: The three teaching starters, unchanged since 5.1.0-alpha.1.
TEACHING_STARTER_NAMES = STARTER_AGENT_NAMES[:3]
#: The bundled practice opponent: searches, attacks and repairs. No balance claim.
PRACTICE_OPPONENT_NAME = "v6_practice_hunter"


def _starter_resource_dir(resource_root: Path) -> Path:
    candidates = (
        resource_root / "battle_engine" / "data" / "starter_agents",
        resource_root / "engine" / "src" / "battle_engine" / "data" / "starter_agents",
    )
    for candidate in candidates:
        if candidate.is_dir():
            return candidate.resolve()
    checked = ", ".join(str(candidate) for candidate in candidates)
    raise FileNotFoundError(f"Starter-agent resource directory not found. Checked: {checked}")


def _validate_starter(source_dir: Path, name: str) -> list[Path]:
    agent_dir = source_dir / name
    manifest = agent_dir / "agent.yaml"
    if not manifest.is_file():
        raise FileNotFoundError(f"Starter agent '{name}' is missing manifest: {manifest}")
    try:
        metadata = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Starter agent '{name}' has malformed manifest {manifest}: {exc}") from exc
    if not isinstance(metadata, dict) or metadata.get("name") != name:
        raise ValueError(
            f"Starter agent '{name}' manifest must be an object with name={name!r}: {manifest}"
        )
    files = starter_content_files(agent_dir)
    if not files:
        raise ValueError(f"Starter agent '{name}' contains no resource files: {agent_dir}")
    return files


def starter_agent_resource_dir(
    name: str, *, resource_root: Path | None = None
) -> Path:
    """Return one validated bundled starter directory without installing it."""

    resources = (resource_root or get_resource_root()).expanduser().resolve()
    source_dir = _starter_resource_dir(resources)
    if name not in STARTER_AGENT_NAMES:
        raise KeyError(f"Unknown bundled starter agent: {name}")
    _validate_starter(source_dir, name)
    return (source_dir / name).resolve()


# ---------------------------------------------------------------------------
# Bundled-content identity (V5 Alpha 1 Phase E)
# ---------------------------------------------------------------------------

#: Bumped only if the digest algorithm below changes shape. Recorded in every
#: digest so a stored fingerprint can never be silently compared against one
#: produced by different rules -- the same discipline
#: ``agent_api.LOCAL_SOURCE_FINGERPRINT_VERSION`` already applies.
STARTER_CONTENT_DIGEST_VERSION = 1

# Suffixes whose content is normalized to LF before hashing. A starter agent
# package is text by construction (``_validate_starter`` requires a parseable
# ``agent.yaml``; every implementation ships ``.py`` source), and this
# repository checks out ``.py`` with CRLF on Windows (``core.autocrlf=true``)
# while storing and shipping LF -- so the *same* bundled release genuinely has
# different bytes on different platforms. Without normalization a Windows
# install could never be recognized as a pristine copy of the release it came
# from. Anything not listed here is hashed byte for byte.
_TEXT_SUFFIXES = frozenset(
    {".py", ".yaml", ".yml", ".json", ".md", ".txt", ".cfg", ".ini", ".toml"}
)


#: File suffixes treated as Python bytecode, matched case-insensitively.
#: Excluded for the same reason as ``__pycache__`` below: loose bytecode next
#: to a starter's source (e.g. a legacy ``-B``-less layout, or a stray copy)
#: must not contaminate the digest used to detect a user's own edits.
_BYTECODE_SUFFIXES = frozenset({".pyc", ".pyo"})


def starter_content_files(agent_dir: Path) -> list[Path]:
    """Every file that makes up one starter, deterministically ordered.

    ``__pycache__`` is excluded at both ends of the lifecycle: importing a
    bundled starter in a source checkout writes bytecode *into the resource
    tree*, and ``pyproject.toml``'s ``exclude-package-data`` already keeps it
    out of the wheel and sdist. Enumerating it here would make the same
    release's content depend on whether an agent happened to have run before
    the copy -- and would install stale bytecode into a user's catalog. The
    directory-name check and the loose-file suffix check are both
    case-insensitive, so a case-preserving copy or archive (``__PyCache__``,
    a stray ``.PYC``) cannot smuggle bytecode into the digest either.

    A symlinked entry resolving outside ``agent_dir`` is skipped rather than
    followed, matching ``agent_api.local_source_fingerprint``'s containment
    rule.
    """

    if not agent_dir.is_dir():
        return []
    base = agent_dir.resolve()
    files: list[Path] = []
    for candidate in base.rglob("*"):
        if any(part.lower() == "__pycache__" for part in candidate.parts):
            continue
        if candidate.suffix.lower() in _BYTECODE_SUFFIXES:
            continue
        try:
            resolved = candidate.resolve()
            resolved.relative_to(base)
        except (OSError, ValueError):
            continue
        if resolved.is_file():
            files.append(candidate)
    return sorted(files, key=lambda path: path.relative_to(base).as_posix())


def _normalized_content(path: Path) -> bytes:
    content = path.read_bytes()
    if path.suffix.lower() in _TEXT_SUFFIXES:
        content = content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return content


def starter_content_digest(agent_dir: Path) -> str | None:
    """A platform-stable fingerprint of one starter directory's whole content.

    Covers every file the starter ships -- ``agent.yaml`` included, which is
    the point: Phase D changed manifests, not just implementations. Returns
    ``None`` for a directory that is absent or holds no content files, which
    callers read as "nothing installed here yet" rather than as an empty
    starter.

    Line endings are normalized for text files (see ``_TEXT_SUFFIXES``), so
    two checkouts of one release agree. Two files differing *only* in line
    endings are deliberately equal here: whoever converted them changed no
    agent behavior, so treating that as a user modification would block an
    upgrade for no benefit.
    """

    base = agent_dir.resolve() if agent_dir.is_dir() else agent_dir
    entries = starter_content_files(agent_dir)
    if not entries:
        return None
    hasher = hashlib.sha256()
    hasher.update(str(STARTER_CONTENT_DIGEST_VERSION).encode("ascii"))
    for path in entries:
        hasher.update(b"\0")
        hasher.update(path.relative_to(base).as_posix().encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(hashlib.sha256(_normalized_content(path)).digest())
    return hasher.hexdigest()


#: Content digests of bundled starter releases this repository has *superseded*.
#:
#: This is an allowlist for automatic upgrades, and absence is the safe answer.
#: An installed starter whose digest appears here is provably an untouched copy
#: of a specific past bundled release, so replacing it with current bundled
#: content destroys no user work. An installed starter whose digest appears
#: *neither* here nor in the current bundled tree is treated as user-modified
#: and is never overwritten.
#:
#: Maintenance rule, enforced by
#: ``test_v5_alpha1_phase_e_starter_refresh.py::
#: test_current_bundled_content_matches_its_pinned_digest``: when a bundled
#: starter's content changes, append the digest it had *before* the change to
#: that starter's tuple here. Forgetting to is not dangerous -- it only means
#: existing installs keep the older copy -- but the pinned-digest test fails
#: first and says so.
SUPERSEDED_STARTER_DIGESTS: Mapping[str, tuple[str, ...]] = {
    "v6_window_scout": (
        # 6.0.0-alpha.1..3: unconditional READ(own_core_base) fallback when beyond reach 128
        "9d8a90ff209c2a9f13d5f3615cc67923204a095fdde6de9e183ca4ef8be10ce7",
    ),
}

#: The digest each bundled starter currently has, pinned so that changing one
#: is a deliberate act. A failure here means the bundled content moved: append
#: the *old* digest printed by the failure to that starter's
#: :data:`SUPERSEDED_STARTER_DIGESTS` entry (so existing pristine installs
#: upgrade instead of being frozen as "customized"), then update the value
#: below. Never update this alone.
CURRENT_STARTER_DIGESTS: Mapping[str, str] = {
    "v6_window_scout": "f00934f5afd0aa6e401bfb180fa85e9bc009ae643a2c531e5698be512698779e",
    "v6_watchful_keeper": "35b945ad33f34168ea4374dad05fa61fe5b20d08cc15ca2e9af293ebb0c8016e",
    "v6_roaming_reacquirer": "65866988dd2dfdddd9782a8040d932dc84f05cec9b5d6feab3fb6a73c9697f21",
    "v6_practice_hunter": "6e47e865d86bfc7dc4999fefa38d6c6b8537edf0b4d2cd3a85424142204d878f",
    "v6_mirage_weaver": "961319bddfa81f04b8984667bc75755d98505796786b48ac0ae7f01a5b402154",
    "v6_pyre_berserker": "7e795bab5e46433ce64d7697c7c902d0d0a99d3c642b322373bf87de66ff1f85",
    "v6_lattice_architect": "4fe68dac12d70e81bbb7d9f3026cbbf5718f0146f377510ad19d5f2998c76507",
    "r0n_kudzu": "1ac20410e14b445f5abcaba882c3c5aeded6119b716bbbd3c661f3485bcf3b57",
    "r0n_mirage": "7853695687e9cbf75790738861567428a6400c7aebb9ff2225976cbcc7cef44d",
    "r0n_riposte": "2107b7ae07a0ce1b3c52ae0370fab00edaf7cd80fa7c94af5dba6632db16e3ef",
}


@dataclass(frozen=True)
class StarterBootstrapError:
    """One bundled starter that failed validation, captured rather than raised."""

    name: str
    message: str


@dataclass(frozen=True)
class StarterRefresh:
    """One installed starter safely upgraded to current bundled content."""

    name: str
    path: Path
    previous_digest: str
    digest: str


@dataclass(frozen=True)
class StarterCustomization:
    """One installed starter left alone because it is not a pristine bundled copy."""

    name: str
    path: Path
    digest: str
    bundled_digest: str


@dataclass(frozen=True)
class StarterBootstrapResult:
    """Outcome of :func:`ensure_starter_agents`.

    Each bundled starter is validated and installed independently, so one
    malformed starter is recorded in ``errors`` and skipped rather than
    preventing every other starter in ``installed`` from being copied.

    ``installed`` lists individual files newly written into a catalog that did
    not have them; ``refreshed`` and ``customized`` are per-starter and were
    added in V5 Alpha 1 Phase E, defaulted so every pre-existing caller and
    test constructing or reading this result is unaffected.
    """

    installed: tuple[Path, ...]
    errors: tuple[StarterBootstrapError, ...]
    refreshed: tuple[StarterRefresh, ...] = ()
    customized: tuple[StarterCustomization, ...] = ()


def describe_bootstrap_errors(result: StarterBootstrapResult) -> str | None:
    """Human-readable summary of ``result.errors``, or ``None`` if there were none."""

    if not result.errors:
        return None
    lines = ["starter bootstrap completed with errors:"]
    lines.extend(f"  {error.name}: {error.message}" for error in result.errors)
    return "\n".join(lines)


def describe_starter_refresh(result: StarterBootstrapResult) -> str | None:
    """What the refresh pass changed and what it deliberately left alone.

    ``None`` when there is nothing to say, so a caller stays silent on the
    ordinary run where every starter is already current. The customized list
    is the product-visible half of the safety policy: it tells a user *why* a
    bundled starter they edited did not gain the newer bundled version's
    features, which is otherwise indistinguishable from the feature not
    existing at all.
    """

    if not result.refreshed and not result.customized:
        return None
    lines: list[str] = []
    if result.refreshed:
        names = ", ".join(sorted(entry.name for entry in result.refreshed))
        lines.append(f"updated bundled starter agents to their current version: {names}")
    if result.customized:
        names = ", ".join(sorted(entry.name for entry in result.customized))
        lines.append(
            "kept your edited copies of these starter agents, so they do not have "
            f"the current bundled version's changes: {names}. Rename or delete one "
            "to receive the bundled version."
        )
    return "\n".join(lines)


def _copy_missing(
    source_agent_dir: Path, destination_dir: Path, files: list[Path]
) -> list[Path]:
    """Write only files the catalog does not already have, never overwriting.

    The historical ``ensure_starter_agents`` contract, kept verbatim for the
    fresh-install case and for a starter the refresh policy has classified as
    user-modified: restoring a file the user deleted overwrites nothing, while
    an existing file is always theirs.
    """

    created: list[Path] = []
    for source in files:
        relative = source.relative_to(source_agent_dir)
        destination = destination_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            with destination.open("xb") as output, source.open("rb") as input_file:
                shutil.copyfileobj(input_file, output)
        except FileExistsError:
            continue
        created.append(destination.resolve())
    return created


def _mirror_bundled(
    source_agent_dir: Path, destination_dir: Path, files: list[Path]
) -> None:
    """Make ``destination_dir`` exactly reproduce the bundled starter.

    Only reached for a directory whose digest proved it an untouched copy of a
    known past bundled release, so every file in it came from that release and
    removing one the current release dropped is correct rather than
    destructive. Files whose bytes already match are left untouched, so a
    refresh that changes one file does not churn the rest.

    Deliberately idempotent and resumable: re-running this against a
    directory that a prior call only partially updated finishes writing
    whatever was not yet updated (skipping files whose bytes already match)
    and still removes the same stray extras. ``ensure_starter_agents``'s
    refresh-marker recovery (FIND-03, V5 Alpha 1 Maintenance Phase 3) relies
    on exactly this property to recover from an interruption without needing
    an atomic whole-directory replace.
    """

    wanted = {source.relative_to(source_agent_dir): source for source in files}
    for relative, source in wanted.items():
        destination = destination_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        payload = source.read_bytes()
        if destination.is_file() and destination.read_bytes() == payload:
            continue
        destination.write_bytes(payload)
    base = destination_dir.resolve()
    for existing in starter_content_files(destination_dir):
        if existing.relative_to(base) not in wanted:
            existing.unlink()


# ---------------------------------------------------------------------------
# Interrupted-refresh recovery (FIND-03, V5 Alpha 1 Maintenance Phase 3)
# ---------------------------------------------------------------------------
#
# The audit's own suggested fix -- stage a replacement directory and
# atomically rename/replace it into place -- has no safe cross-platform
# primitive for a *non-empty* destination directory on either Windows or
# POSIX, and risks leaving an orphaned staging directory that could surface
# as a bogus entry in the Designer's own agent discovery (V5 Alpha 1
# Maintenance Phase 2's FIND-03 deferral explains this in full). Rather than
# make directory replacement atomic, this makes the *interrupted state
# recoverable*: a small marker file, written and removed with a single
# atomic single-file rename (a primitive both platforms already guarantee),
# records "a mirror toward this bundled digest is in progress" before
# ``_mirror_bundled`` touches anything, and is read back on the next call so
# an interrupted mirror resumes -- via ``_mirror_bundled``'s own idempotency
# -- instead of falling through to the ordinary digest classification, which
# would see the resulting hybrid digest and mislabel the starter
# ``CUSTOMIZED`` forever. The marker lives beside ``agents/``, never inside
# it, so ``discover_agents()`` (which only scans ``<data_root>/agents``)
# never sees it, satisfying the "no temporary agent discovery" invariant
# without any directory staging at all.

_REFRESH_STATE_DIRNAME = ".starter_refresh_state"


def _refresh_marker_path(data_root: Path, name: str) -> Path:
    return data_root / _REFRESH_STATE_DIRNAME / f"{name}.json"


def _write_refresh_marker(data_root: Path, name: str, *, target_digest: str) -> None:
    """Durably record that a mirror toward ``target_digest`` is starting.

    Written to a temp file and renamed into place with ``Path.replace``, so a
    crash mid-write leaves either no marker at all (the mirror had not
    started) or a fully-written one -- never a truncated/partial marker.
    """

    marker = _refresh_marker_path(data_root, name)
    marker.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(
        {"digest_version": STARTER_CONTENT_DIGEST_VERSION, "target_digest": target_digest}
    )
    tmp = marker.with_name(marker.name + ".tmp")
    tmp.write_text(payload, encoding="utf-8")
    tmp.replace(marker)


def _read_refresh_marker(data_root: Path, name: str) -> str | None:
    """Return the marker's recorded target digest, or ``None`` if absent/unreadable.

    An unreadable or malformed marker (truncated by something other than
    this module, or from a future digest-version scheme) is treated as
    absent rather than raising: recovery is a best-effort convenience, never
    a reason to block starter bootstrap.
    """

    marker = _refresh_marker_path(data_root, name)
    if not marker.is_file():
        return None
    try:
        payload = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    if payload.get("digest_version") != STARTER_CONTENT_DIGEST_VERSION:
        return None
    target = payload.get("target_digest")
    return target if isinstance(target, str) else None


def _clear_refresh_marker(data_root: Path, name: str) -> None:
    _refresh_marker_path(data_root, name).unlink(missing_ok=True)


def ensure_starter_agents(
    *,
    resource_root: Path | None = None,
    data_root: Path | None = None,
) -> StarterBootstrapResult:
    """Install missing starters and refresh untouched outdated ones.

    Validation and installation happen per starter: a malformed starter is
    recorded in the result's ``errors`` and skipped, it does not prevent any
    other bundled starter from being validated and installed. Only a wholly
    missing resource root -- there being no bundled starters to consider at
    all -- still raises ``FileNotFoundError``, since that is an environment/
    packaging failure rather than one corrupt starter.

    Each installed starter takes exactly one of four paths, decided by
    comparing its whole content against the bundled tree (V5 Alpha 1 Phase E;
    before it an installed starter was never updated at all, so an upgraded
    installation silently kept whatever manifest it first received and never
    saw a newer bundled version's parameter schema):

    * **absent** -- the current bundled version is installed;
    * **already current** -- nothing is written;
    * **an untouched copy of a superseded bundled release**
      (:data:`SUPERSEDED_STARTER_DIGESTS`) -- upgraded to current bundled
      content;
    * **anything else** -- treated as user-modified and preserved, with only
      missing files restored, exactly as before this policy existed.

    Idempotent by construction: the second run of any of these lands on
    "already current" or "user-modified with nothing missing", and both write
    nothing.

    An interruption partway through the "untouched copy" refresh path is
    recoverable, not fatal: a marker recorded just before the mirror starts
    (see ``_write_refresh_marker``) is read back on the next call and, if it
    still targets the current bundled release, the mirror simply resumes --
    landing on the same fully-refreshed content a single uninterrupted call
    would have produced -- instead of the resulting hybrid digest being
    misclassified as a user edit (FIND-03, V5 Alpha 1 Maintenance Phase 3).
    """
    resources = (resource_root or get_resource_root()).expanduser().resolve()
    writable = (data_root or get_data_root()).expanduser().resolve()
    source_dir = _starter_resource_dir(resources)

    agents_dir = writable / "agents"
    agents_dir.mkdir(parents=True, exist_ok=True)

    created: list[Path] = []
    errors: list[StarterBootstrapError] = []
    refreshed: list[StarterRefresh] = []
    customized: list[StarterCustomization] = []
    for name in STARTER_AGENT_NAMES:
        try:
            files = _validate_starter(source_dir, name)
        except (FileNotFoundError, ValueError) as exc:
            errors.append(StarterBootstrapError(name=name, message=str(exc)))
            continue
        source_agent_dir = source_dir / name
        destination_dir = agents_dir / name

        # Computed before anything is written: restoring a missing file would
        # change the very content this classification is about.
        installed_digest = starter_content_digest(destination_dir)
        bundled_digest = starter_content_digest(source_agent_dir)

        # FIND-03 recovery: a marker from an interrupted mirror takes
        # priority over ordinary classification. If it still targets the
        # current bundled release, resume the (idempotent) mirror rather
        # than let the interrupted state's hybrid digest fall through to
        # ordinary classification, which cannot distinguish it from a real
        # user edit. Otherwise the marker is stale -- either the mirror had
        # already finished and only its own cleanup was interrupted
        # (installed_digest already equals bundled_digest), or the bundled
        # release itself changed since the interruption (a product upgrade
        # in between) -- so it is discarded and whatever is actually on disk
        # is classified normally below.
        marker_target = _read_refresh_marker(writable, name)
        if marker_target is not None:
            if marker_target == bundled_digest and installed_digest != bundled_digest:
                _mirror_bundled(source_agent_dir, destination_dir, files)
                _clear_refresh_marker(writable, name)
                refreshed.append(
                    StarterRefresh(
                        name=name,
                        path=destination_dir.resolve(),
                        previous_digest=str(installed_digest),
                        digest=str(bundled_digest),
                    )
                )
                continue
            _clear_refresh_marker(writable, name)

        if installed_digest is None:
            created.extend(_copy_missing(source_agent_dir, destination_dir, files))
            continue
        if installed_digest == bundled_digest:
            continue
        if installed_digest in SUPERSEDED_STARTER_DIGESTS.get(name, ()):
            _write_refresh_marker(writable, name, target_digest=str(bundled_digest))
            _mirror_bundled(source_agent_dir, destination_dir, files)
            _clear_refresh_marker(writable, name)
            refreshed.append(
                StarterRefresh(
                    name=name,
                    path=destination_dir.resolve(),
                    previous_digest=installed_digest,
                    digest=str(bundled_digest),
                )
            )
            continue
        created.extend(_copy_missing(source_agent_dir, destination_dir, files))
        customized.append(
            StarterCustomization(
                name=name,
                path=destination_dir.resolve(),
                digest=installed_digest,
                bundled_digest=str(bundled_digest),
            )
        )
    return StarterBootstrapResult(
        installed=tuple(created),
        errors=tuple(errors),
        refreshed=tuple(refreshed),
        customized=tuple(customized),
    )
