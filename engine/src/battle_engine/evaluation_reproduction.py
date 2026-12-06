"""Trace a completed product evaluation cell using its recorded match inputs."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory
from typing import Any

from battle_engine.agent_api import AgentValidationError, parse_entry_point
from battle_engine.agent_parameters import resolve_entrant_parameters
from battle_engine.agent_revisions import (
    agent_revision_fingerprint,
    agent_revision_id,
    agent_revisions_root,
    is_valid_revision_id,
    restore_revision,
)
from battle_engine.agent_test import (
    AgentTestError,
    DevelopmentTestOutcome,
    InitializationFailureOutcome,
    RecordedEntrant,
    test_agent,
)
from battle_engine.agents import agent_spec_from_dir
from battle_engine.config import Config
from battle_engine.evaluation_contracts import (
    ORIENTATION_CANDIDATE_FIRST,
    ORIENTATION_OPPONENT_FIRST,
)
from battle_engine.evaluation_history import (
    AdaptedCell,
    ArtifactReadError,
    ConfidenceValue,
    EvaluationSummary,
    FieldConfidence,
    adapt_any,
    resolve_contained_path,
    verify_cell,
)
from battle_engine.evaluation_identity import agent_identity
from battle_engine.paths import contained_path, get_data_root
from battle_engine.python_runtime import RuntimeDiagnostic
from battle_engine.result_model import read_result
from battle_engine.rules import BYTEFRAY_RULESET_V6_ALPHA1_ID


@dataclass(frozen=True)
class _ArchivedEntrant:
    name: str
    revision_id: str
    identity: dict[str, Any]
    start: int


def _recorded_entrant(
    name: str,
    revision: ConfidenceValue,
    identity: ConfidenceValue,
    start: ConfidenceValue,
) -> _ArchivedEntrant:
    if name in ("", ".", "..") or Path(name).name != name or PureWindowsPath(name).name != name:
        raise ValueError(f"Invalid recorded entrant name {name!r}.")
    revision_id = revision.value
    if (
        revision.confidence != FieldConfidence.RECORDED
        or not isinstance(revision_id, str)
        or not is_valid_revision_id(revision_id)
    ):
        raise ValueError(f"No valid archived revision was recorded for {name!r}.")
    expected = identity.value
    if (
        identity.confidence != FieldConfidence.RECORDED
        or not isinstance(expected, dict)
        or expected.get("agent_id") != name
        or expected.get("kind") != "python"
        or type(expected.get("api_version")) is not int
        or expected["api_version"] != 2
        or "agent_version" not in expected
        or (expected["agent_version"] is not None and (
            not isinstance(expected["agent_version"], str) or not expected["agent_version"].strip()
        ))
        or not isinstance(expected.get("entry_point"), str)
        or not expected["entry_point"].strip()
        or any(
            not isinstance(expected.get(key), str) or not re.fullmatch(r"[0-9a-f]{64}", expected[key])
            for key in ("source_sha256", "local_source_fingerprint")
        )
    ):
        raise ValueError(f"Complete and valid recorded source identity is required for {name!r}.")
    if type(start.value) is not int:
        raise ValueError(f"No recorded starting position for {name!r}.")
    return _ArchivedEntrant(name, revision_id, expected, start.value)


def _recorded_pair(
    summary: EvaluationSummary, schedule_id: str
) -> tuple[AdaptedCell, tuple[_ArchivedEntrant, _ArchivedEntrant]]:
    cell = next((cell for cell in summary.cells if cell.schedule_id == schedule_id), None)
    if cell is None or not cell.is_scored:
        raise ValueError(f"No completed scored cell with schedule ID {schedule_id!r}.")
    if (
        summary.rules_compatibility_id.value != BYTEFRAY_RULESET_V6_ALPHA1_ID
        or summary.group.value is True
        or cell.orientation.value not in (ORIENTATION_CANDIDATE_FIRST, ORIENTATION_OPPONENT_FIRST)
    ):
        raise ValueError("Only two-entrant Active Sensing cells can be reproduced.")
    subject = _recorded_entrant(
        cell.subject_id,
        summary.baseline_agent_revision_id if cell.subject_role == "baseline" else summary.candidate_agent_revision_id,
        summary.baseline_identity if cell.subject_role == "baseline" else summary.candidate_identity,
        cell.subject_start,
    )
    opponent = _recorded_entrant(
        cell.opponent_id, cell.opponent_agent_revision_id, cell.opponent_identity, cell.opponent_start,
    )
    pair = (subject, opponent) if cell.orientation.value == ORIENTATION_CANDIDATE_FIRST else (opponent, subject)
    return cell, pair


def recorded_cell_archives(evaluation_path: Path, schedule_id: str) -> tuple[tuple[str, str], tuple[str, str]]:
    """Read both recorded names and revision IDs in physical order without restoring or running them."""
    _, (first, second) = _recorded_pair(adapt_any(evaluation_path), schedule_id)
    return (first.name, first.revision_id), (second.name, second.revision_id)


def _restore_entrant(
    root: Path, seat_dir: Path, recorded: _ArchivedEntrant, entrant: Mapping[str, Any],
) -> RecordedEntrant:
    name = recorded.name
    metadata = entrant["metadata"]
    if entrant["name"] != name or any(
        key not in metadata or type(metadata[key]) is not type(value) or metadata[key] != value
        for key, value in recorded.identity.items() if key != "agent_id"
    ):
        raise ValueError(f"The recorded source identity for {name!r} does not match the match result.")
    archive = contained_path(seat_dir, name)
    if archive is None or archive == seat_dir.resolve():
        raise ValueError(f"Invalid archive destination for {name!r}.")
    restore_revision(agent_revisions_root(root), recorded.revision_id, archive, require_complete=True)
    fingerprint = agent_revision_fingerprint(archive)
    if fingerprint is None or agent_revision_id(fingerprint) != recorded.revision_id:
        raise ValueError(f"The restored revision for {name!r} failed integrity verification.")
    spec = agent_spec_from_dir(archive)
    if spec is None or spec.kind != "python" or spec.api_version != 2 or spec.entry_point is None:
        raise ValueError(f"Could not load the archived Python manifest for {name!r}.")
    module = spec.entry_point.partition(":")[0]
    if contained_path(archive, module) is None:
        raise ValueError(f"The entry point for {name!r} escapes the archived agent directory.")
    parse_entry_point(spec.entry_point, agent_dir=archive)
    if agent_identity(spec) != recorded.identity:
        raise ValueError(f"The archived source for {name!r} does not match the recorded identity.")
    # Evaluations invoke agents test without per-entrant presets or overrides.
    parameters = metadata.get("parameters", {})
    defaults = resolve_entrant_parameters(
        api_version=spec.api_version, schema=spec.parameter_schema,
        legacy_defaults=spec.defaults, path=spec.dir,
    )
    if not isinstance(parameters, dict) or parameters.keys() != defaults.keys() or any(
        type(parameters[key]) is not type(value) or parameters[key] != value
        for key, value in defaults.items()
    ):
        raise ValueError(f"The recorded parameters for {name!r} do not match its archived manifest.")
    return spec, defaults


def reproduce_cell(
    evaluation_path: Path, schedule_id: str, *, timeout: float, trace: bool,
    confirmed_revisions: tuple[str, str] | None = None,
) -> DevelopmentTestOutcome:
    """Use the recorded match and verified revisions without replacing live agents."""
    try:
        summary = adapt_any(evaluation_path)
        cell, (first_side, second_side) = _recorded_pair(summary, schedule_id)
        if confirmed_revisions is not None and confirmed_revisions != (first_side.revision_id, second_side.revision_id):
            raise ValueError("The recorded revisions changed after confirmation. Reopen the evaluation and try again.")
        subject_identity = summary.baseline_identity if cell.subject_role == "baseline" else summary.candidate_identity
        directory = summary.location.directory
        verified = verify_cell(cell, directory, subject_identity)
        if not verified.verified:
            raise ValueError(verified.error or "Could not verify the recorded match.")
        result = read_result(resolve_contained_path(directory, cell.artifact_dir) / "result.json")
        conditions = result.reproducibility
        weights = conditions["weights"]
        defaults = Config()
        if (
            result.ruleset_id != BYTEFRAY_RULESET_V6_ALPHA1_ID
            or conditions["win_mode"] != defaults.win_mode
            or weights["territory_bucket"] != defaults.weights.territory_bucket
        ):
            raise ValueError("The recorded match uses unsupported scoring conditions.")

        first, second = result.entrants
        root = get_data_root()
        with TemporaryDirectory(prefix="bytefray-cell-") as temporary:
            archive = Path(temporary)
            first_spec = _restore_entrant(root, archive / "seat-a", first_side, first)
            second_spec = _restore_entrant(root, archive / "seat-b", second_side, second)
            outcome = test_agent(
                first["name"], opponent=second["name"],
                data_root=root, seed=cell.seed, ticks=conditions["tick_limit"],
                arena_size=conditions["arena_size"], instr_per_tick=conditions["action_budget"],
                ruleset_id=result.ruleset_id, agent_start=first_side.start, opponent_start=second_side.start,
                kill_weight=weights["kill"], alive_weight=weights["alive"],
                territory_weight=weights["territory"], trace=trace, timeout=timeout,
                recorded_entrants=(first_spec, second_spec),
            )
        if isinstance(outcome, InitializationFailureOutcome):
            raise ValueError("A recorded entrant failed to initialize in the reproduction.")
        rerun = outcome.match_result
        if (
            rerun.match_id != result.match_id
            or result.replay is None
            or rerun.replay_sha256 != result.replay.sha256
        ):
            raise ValueError(f"The reproduction diverged from the recorded replay. See {rerun.replay_path}.")
        return outcome
    except (
        ArtifactReadError, AgentValidationError, KeyError, OSError, TypeError, ValueError,
    ) as exc:
        raise AgentTestError(RuntimeDiagnostic(
            code="evaluation_cell_unavailable", stage="configuration", message=str(exc),
        )) from exc
