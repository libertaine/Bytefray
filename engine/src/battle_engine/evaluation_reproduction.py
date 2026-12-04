"""Trace a completed product evaluation cell using its recorded match inputs."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from battle_engine.agent_api import AgentValidationError
from battle_engine.agent_parameters import resolve_entrant_parameters
from battle_engine.agent_revisions import agent_revisions_root, read_manifest, restore_revision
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
    ArtifactReadError,
    ConfidenceValue,
    adapt_any,
    resolve_contained_path,
    verify_cell,
)
from battle_engine.evaluation_identity import agent_identity
from battle_engine.paths import get_data_root
from battle_engine.python_runtime import RuntimeDiagnostic
from battle_engine.result_model import read_result
from battle_engine.rules import BYTEFRAY_RULESET_V6_ALPHA1_ID


def _restore_entrant(
    root: Path,
    archive: Path,
    revision: ConfidenceValue,
    identity: ConfidenceValue,
    entrant: Mapping[str, Any],
) -> RecordedEntrant:
    name = entrant["name"]
    if not isinstance(revision.value, str) or not isinstance(identity.value, dict):
        raise ValueError(f"{name!r} has no recorded agent revision and source identity.")
    store = agent_revisions_root(root)
    manifest = read_manifest(store, revision.value)
    if manifest is None or manifest.get("omitted"):
        raise ValueError(f"The archived revision for {name!r} is missing or incomplete.")
    if name in ("", ".", "..") or Path(name).name != name:
        raise ValueError(f"Invalid recorded entrant name {name!r}.")
    archive = archive / name
    restore_revision(store, revision.value, archive)
    spec = agent_spec_from_dir(archive)
    if spec is None or spec.kind != "python" or spec.api_version != 2:
        raise ValueError(f"Could not load the archived Python manifest for {name!r}.")
    expected = identity.value
    actual = agent_identity(spec)
    if any(actual.get(key) != value for key, value in expected.items()):
        raise ValueError(f"The archived source for {name!r} does not match the recorded identity.")
    parameters = entrant["metadata"].get("parameters", {})
    if not isinstance(parameters, dict) or resolve_entrant_parameters(
        api_version=spec.api_version, schema=spec.parameter_schema,
        legacy_defaults=spec.defaults, overrides=parameters, path=spec.dir,
    ) != parameters:
        raise ValueError(f"The recorded parameters for {name!r} do not match its archived manifest.")
    return spec, parameters


def reproduce_cell(
    evaluation_path: Path, schedule_id: str, *, timeout: float, trace: bool
) -> DevelopmentTestOutcome:
    """Use the recorded match and verified revisions without replacing live agents."""
    try:
        summary = adapt_any(evaluation_path)
        cell = next((cell for cell in summary.cells if cell.schedule_id == schedule_id), None)
        if cell is None or not cell.is_scored:
            raise ValueError(f"No completed scored cell with schedule ID {schedule_id!r}.")
        if (
            summary.rules_compatibility_id.value != BYTEFRAY_RULESET_V6_ALPHA1_ID
            or summary.group.value is True
            or cell.orientation.value not in (ORIENTATION_CANDIDATE_FIRST, ORIENTATION_OPPONENT_FIRST)
        ):
            raise ValueError("Only two-entrant Active Sensing cells can be reproduced.")
        if cell.subject_role == "baseline":
            subject_identity = summary.baseline_identity
            subject_revision = summary.baseline_agent_revision_id
        else:
            subject_identity = summary.candidate_identity
            subject_revision = summary.candidate_agent_revision_id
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

        sides = (
            (subject_revision, subject_identity, cell.subject_start.value),
            (cell.opponent_agent_revision_id, cell.opponent_identity, cell.opponent_start.value),
        )
        if cell.orientation.value == ORIENTATION_OPPONENT_FIRST:
            sides = sides[::-1]
        first, second = result.entrants
        first_side, second_side = sides
        root = get_data_root()
        with TemporaryDirectory(prefix="bytefray-cell-") as temporary:
            archive = Path(temporary)
            first_spec = _restore_entrant(root, archive / "seat-a", first_side[0], first_side[1], first)
            second_spec = _restore_entrant(root, archive / "seat-b", second_side[0], second_side[1], second)
            outcome = test_agent(
                first["name"], opponent=second["name"],
                data_root=root, seed=cell.seed, ticks=conditions["tick_limit"],
                arena_size=conditions["arena_size"], instr_per_tick=conditions["action_budget"],
                ruleset_id=result.ruleset_id, agent_start=first_side[2], opponent_start=second_side[2],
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
