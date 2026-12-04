"""``bytefray agents validate <agent-id>`` — Agent API v2 discover/load/dry-run.

Answers "can Bytefray discover, load, initialize, and successfully execute
this agent's Agent API v2 contract?" without running a full match. Reuses
the exact production discovery (:func:`battle_engine.agents.resolve_agent`)
and loading (:func:`battle_engine.agent_api.load_python_agent`) a real
process match uses, plus small diagnostic-construction helpers factored out
of :mod:`battle_engine.python_runtime` so a validation failure and the
equivalent real-match failure share one code path, not two
hand-synchronized copies. See ``docs/specs/agent_validation.md``.

V6 Phase 2B.12 retired Agent API v1 execution
(docs/research/v6/V6_PHASE2B12_SCOPE_C_RUNTIME_RETIREMENT.md): an Agent API
v1 agent is rejected at Stage 2, before any of its code runs. Historical
v1 data types remain in :mod:`battle_engine.agent_api` for compatibility,
but validation has only the current API-v2 execution path.

Passing validation means only that the agent was discoverable, loadable,
reset successfully, accepted one deterministic observation, and returned
one action the current runtime action contract accepts. It does not mean
the agent is strategically sound, competitive, free of later-tick
failures, safe from hangs/timeouts, sandboxed, or able to complete a real
match.

``--trace-path`` writes a ``bytefray.agent_trace`` schema-2 trace of the dry
run (issue #11; earlier releases wrote schema 1): a header, the ``reset``
record with the sensing window the synthetic context supplied, one
``declaration`` record per validated process, and one ``decision_v2``
record for the single ``act()`` callback. The trace describes only what
validation does. Nothing is applied to an arena, so ``applied_result`` is
always ``None``; no match runs, so there is no ``binding`` record. The
header's ``agents`` map names the synthetic entrant ``A=validate``. See
``docs/specs/agent_validation.md`` §7.1.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import MappingProxyType
from typing import cast

from battle_engine.agent_api import (
    ActionKindV2,
    AgentAction,
    AgentManifestError,
    AgentV2,
    AgentValidationError,
    MatchContextV2,
    ObservationV2,
    ProcessDeclaration,
    load_python_agent,
)
from battle_engine.agent_capabilities import preflight_agent_capabilities
from battle_engine.agent_parameters import (
    ParameterValue,
    parameter_assignment,
    resolve_entrant_parameters,
)
from battle_engine.agent_trace import (
    ABSENT,
    TRACE_SCHEMA_VERSION_V2,
    Absent,
    DeclarationRecord,
    ResetRecord,
    TraceActionV2,
    TraceHeader,
    TraceWriter,
)
from battle_engine.agent_worker import AgentWorkerHandle, WorkerCallStatus
from battle_engine.agents import AgentSpec, resolve_agent
from battle_engine.config import PRODUCT_ARENA_SIZE, Config
from battle_engine.paths import get_data_root
from battle_engine.process_runtime import ProcessMatchController
from battle_engine.python_runtime import (
    InvalidPythonActionError,
    PythonEntrantInitializationError,
    RuntimeDiagnostic,
    _safe_message,
    _to_trace_diagnostic,
    derive_agent_seed,
    diagnose_action_exception,
    diagnose_invalid_action,
    diagnose_load_failure,
    diagnose_reset_failure,
)
from battle_engine.ruleset_policy import (
    PRODUCT_RULESET_IDS,
    RULESET_V6_ALPHA1,
    RulesetPolicy,
    UnknownRulesetError,
    resolve_ruleset_policy,
    ruleset_argument,
)
from battle_engine.supervised_runtime import diagnostic_for_worker_result

# The fixture's synthetic slot identity is deliberately the real slot
# letter a single Python entrant would receive in a real match, not the
# agent's own discovery id and not a validation-only sentinel: cli.py
# builds ``MatchEntrant.python("A", nameA, startA, pythonA)``, so no real
# match ever exposes an agent's own discovery id to its own reset()/act()
# -- only the slot letter. See docs/specs/agent_validation.md §7.
VALIDATION_AGENT_ID = "A"
VALIDATION_SEED = Config().seed
VALIDATION_ARENA_SIZE = PRODUCT_ARENA_SIZE
VALIDATION_SLOT = 0
DEFAULT_AGENT_TIMEOUT = 5.0
MIN_AGENT_TIMEOUT = 0.1
MAX_AGENT_TIMEOUT = 300.0


@dataclass(frozen=True)
class ValidationResult:
    """Successful validation outcome for one Python agent."""

    agent_id: str
    api_version: int
    dry_run_action: AgentAction
    parameters: Mapping[str, ParameterValue] = field(default_factory=dict)


class AgentValidationFailedError(RuntimeError):
    """Validation stopped at the first failing stage; see ``.diagnostic``."""

    def __init__(self, diagnostic: RuntimeDiagnostic) -> None:
        super().__init__(diagnostic.message)
        self.diagnostic = diagnostic


def build_validation_context(
    api_version: int = 2,
    *,
    ruleset_policy: RulesetPolicy | None = None,
    parameters: Mapping[str, ParameterValue] | None = None,
) -> MatchContextV2:
    """Build the one deterministic ``MatchContext`` used for a dry-run reset.

    Uses the exact production seed-derivation function
    (:func:`battle_engine.python_runtime.derive_agent_seed`) with fixed,
    documented inputs, and a ``tick_limit``/``action_budget`` of ``1`` --
    a dry run makes exactly one ``act()`` call, so the context does not
    overstate what it actually does.
    """

    if api_version != 2:
        raise ValueError(f"Agent API v{api_version} validation is retired")
    seed = derive_agent_seed(VALIDATION_SEED, VALIDATION_SLOT, VALIDATION_AGENT_ID, api_version)
    return MatchContextV2(
        agent_id=VALIDATION_AGENT_ID,
        seed=seed,
        arena_size=VALIDATION_ARENA_SIZE,
        tick_limit=1,
        rng=random.Random(seed),
        parameters=MappingProxyType(dict(parameters or {})),
        # Omitted policy preserves the established ruleset-free dry run.
        detection_radius=ruleset_policy.detection_radius if ruleset_policy else None,
        sensing_window=ruleset_policy.sensing_window if ruleset_policy else None,
    )


def build_validation_observation(
    api_version: int = 2,
    declaration: ProcessDeclaration | None = None,
) -> ObservationV2:
    """Build the one deterministic ``Observation`` used for the dry-run ``act()``.

    Field-for-field identical to a fresh entrant's genuine first
    observation in a real match: tick 0 is published before any ``act()``
    call, so the real loop's first ``act()`` happens at ``tick=1``; ``pc``
    starts at the CLI's own ``--a-start`` default of ``0``; every other
    field is ``PythonEntrantState``'s un-mutated dataclass default.
    """

    if api_version != 2:
        raise ValueError(f"Agent API v{api_version} validation is retired")
    if declaration is None:
        raise ValueError("Agent API v2 validation requires a process declaration")
    return ObservationV2(
        current_tick=1,
        last_callback_tick=0,
        previous_action_tick=0,
        self_process_id=declaration.id,
        self_anchor=0,
        self_reach=declaration.reach,
        own_core_base=0,
        own_core_size=8,
        visible_enemy_anchor_addresses=(),
        previous_action_applied=False,
        previous_read_value=None,
        previous_read_owner=None,
    )


def _display_message(diagnostic: RuntimeDiagnostic, agent_id: str) -> str:
    """Rewrite the shared reset/act diagnostic templates' synthetic 'A'
    identity for CLI display.

    ``diagnose_reset_failure``/``diagnose_action_exception``/
    ``diagnose_invalid_action`` are shared verbatim with a real match's
    forfeit path (see the module docstring), so their message text always
    names the *fixture's* per-tick identity (``VALIDATION_AGENT_ID``,
    "A") -- correct and load-bearing for the equivalence tests, since a
    real match's own diagnostics say the same thing for its slot-A
    entrant. But a person running ``bytefray agents validate
    reset_err_agent`` never sees a second agent or a slot letter; telling
    them "Python agent A reset failed" reads as a different agent than
    the one they just named. Only the printed text is adjusted here --
    the underlying ``RuntimeDiagnostic`` returned by ``validate_agent``
    is untouched.
    """

    if diagnostic.stage in ("reset", "declaration", "action"):
        return diagnostic.message.replace(
            f"Python agent {VALIDATION_AGENT_ID} ", f"Python agent {agent_id} ", 1
        )
    return diagnostic.message


def _format_dry_run_action(action: AgentAction) -> str:
    parts = [action.kind.name]
    if action.operand is not None:
        parts.append(f"operand={action.operand}")
    if action.value is not None:
        parts.append(f"value={action.value}")
    return " ".join(parts)


def _validate_agent(
    agent_id: str,
    *,
    data_root: Path | None,
    timeout: float | None = None,
    trace_path: Path | None = None,
    ruleset_id: str | None = None,
    preset: str | None = None,
    parameter_overrides: Mapping[str, ParameterValue] | None = None,
) -> ValidationResult:
    root = (data_root or get_data_root()).expanduser().resolve()
    # None means "unsupervised" (this function's own default, matching
    # every existing caller/test's v0.4.0 behavior exactly) -- only
    # main() resolves a bare `bytefray agents validate` invocation's
    # implicit timeout to DEFAULT_AGENT_TIMEOUT. See
    # docs/specs/agent_lab.md §7.

    # Stage 1: discovery.
    try:
        spec = resolve_agent(root, agent_id)
    except SystemExit as exc:
        raise AgentValidationFailedError(
            RuntimeDiagnostic(
                code="agent_unknown",
                stage="discovery",
                message=_safe_message(exc),
                agent_id=agent_id,
            )
        ) from exc
    except AgentManifestError as exc:
        # _spec_from_dir can raise this directly, before a kind is even
        # known -- reuse diagnose_load_failure's exact message/code
        # normalization and only relabel the stage, rather than
        # duplicating its logic.
        raise AgentValidationFailedError(
            replace(
                diagnose_load_failure(exc, agent_id=agent_id, slot=VALIDATION_SLOT),
                stage="discovery",
            )
        ) from exc

    # Stage 2: supported-kind check.
    if spec.kind != "python":
        raise AgentValidationFailedError(
            RuntimeDiagnostic(
                code="agent_kind_unsupported",
                stage="discovery",
                message=(
                    f"Agent {agent_id!r} is kind {spec.kind!r}; validation currently "
                    "supports Python agents only."
                ),
                agent_id=agent_id,
            )
        )

    # V6 Phase 2B.12 retired Agent API v1 execution
    # (docs/research/v6/V6_PHASE2B12_SCOPE_C_RUNTIME_RETIREMENT.md): a dry
    # run genuinely executes the agent's reset()/act(), so validating a v1
    # agent would be running code no Ruleset can execute for real. Rejected
    # here, at the same discovery stage as the kind check above, rather than
    # failing deeper inside the load/reset/act stages.
    if spec.api_version != 2:
        raise AgentValidationFailedError(
            RuntimeDiagnostic(
                code="agent_api_version_unsupported",
                stage="discovery",
                message=(
                    f"Agent {agent_id!r} declares Agent API v{spec.api_version}; "
                    "validation currently supports Agent API v2 only."
                ),
                agent_id=agent_id,
            )
        )

    try:
        policy = resolve_ruleset_policy(ruleset_id) if ruleset_id is not None else RULESET_V6_ALPHA1
    except UnknownRulesetError as exc:
        raise AgentValidationFailedError(
            RuntimeDiagnostic(
                code="ruleset_unavailable",
                stage="configuration",
                message=_safe_message(exc),
                agent_id=agent_id,
                exception_type=type(exc).__name__,
            )
        ) from exc
    try:
        preflight_agent_capabilities(
            spec, available=policy.available_capabilities, ruleset_id=policy.ruleset_id
        )
    except AgentValidationError as exc:
        raise AgentValidationFailedError(
            diagnose_load_failure(exc, agent_id=agent_id, slot=VALIDATION_SLOT)
        ) from exc
    # An omitted Ruleset means the product default (Active Sensing) for the dry
    # run as well as for preflight, so SENSE validates without --ruleset.
    try:
        parameters = resolve_entrant_parameters(
            api_version=spec.api_version,
            schema=spec.parameter_schema,
            legacy_defaults=spec.defaults,
            preset=preset,
            overrides=parameter_overrides,
            path=spec.dir,
        )
    except AgentValidationError as exc:
        raise AgentValidationFailedError(
            RuntimeDiagnostic(
                code="agent_parameters_invalid",
                stage="configuration",
                message=_safe_message(exc),
                agent_id=agent_id,
            )
        ) from exc

    trace_writer = _open_validation_trace_writer(
        trace_path, api_version=spec.api_version, timeout=timeout
    )
    try:
        if timeout is None:
            result = _validate_agent_unsupervised(
                agent_id, spec, trace_writer=trace_writer, ruleset_policy=policy,
                parameters=parameters,
            )
        else:
            result = _validate_agent_supervised(
                agent_id, spec, timeout=timeout, trace_writer=trace_writer,
                ruleset_policy=policy, parameters=parameters,
            )
        return replace(result, parameters=MappingProxyType(parameters))
    finally:
        if trace_writer is not None:
            trace_writer.close()


def _open_validation_trace_writer(
    trace_path: Path | None, *, api_version: int | None, timeout: float | None
) -> TraceWriter | None:
    if trace_path is None:
        return None
    writer = TraceWriter(trace_path)
    writer.write_header(
        TraceHeader(
            match_seed=VALIDATION_SEED,
            # "validate", not the agent's name: the entrant is the synthetic
            # dry-run fixture, and this is how a reader tells the trace apart
            # from a match trace (which also has a binding record).
            agents={VALIDATION_AGENT_ID: "validate"},
            supervised=timeout is not None,
            agent_call_timeout=timeout,
            schema_version=TRACE_SCHEMA_VERSION_V2,
        )
    )
    return writer


def _validation_sensing_window(ruleset_policy: RulesetPolicy | None) -> int | None:
    """The ``sensing_window`` the dry run's reset context carries (see :func:`build_validation_context`)."""

    return ruleset_policy.sensing_window if ruleset_policy else None


def _trace_validation_reset(
    trace_writer: TraceWriter | None,
    start: float,
    diagnostic: RuntimeDiagnostic | None,
    sensing_window: int | None,
) -> None:
    if trace_writer is None:
        return
    # Same omission rule as a match's reset record: the window the context
    # carried, or absent when the context carried none.
    trace_window: int | Absent = ABSENT if sensing_window is None else sensing_window
    trace_writer.write_reset(
        ResetRecord(
            agent_id=VALIDATION_AGENT_ID,
            wall_time_ms=(time.perf_counter() - start) * 1000,
            diagnostic=_to_trace_diagnostic(diagnostic),
            sensing_window=trace_window,
        )
    )


def _trace_declarations(
    trace_writer: TraceWriter | None, declarations: list[ProcessDeclaration]
) -> None:
    """One record per validated declaration, in declared order, as a match writes them."""

    if trace_writer is None:
        return
    for declaration in declarations:
        trace_writer.write_declaration(
            DeclarationRecord(
                agent_id=VALIDATION_AGENT_ID,
                process_id=declaration.id,
                reach=declaration.reach,
                share=declaration.share,
            )
        )


def _validate_agent_unsupervised(
    agent_id: str, spec: AgentSpec, *, trace_writer: TraceWriter | None,
    ruleset_policy: RulesetPolicy | None = None,
    parameters: Mapping[str, ParameterValue],
) -> ValidationResult:
    """Stages 3-5 in-process; explicit policy supplies capability-aware context."""

    # Stage 3: manifest/API version/entry point, import/factory, and
    # contract checking -- one indivisible call to the real production
    # loader. Not split into three CLI-visible sub-stages: doing so would
    # require either duplicating load_python_agent's internal control flow
    # or guessing where inside it a failure occurred.
    try:
        loaded = load_python_agent(spec)
    except AgentValidationError as exc:
        raise AgentValidationFailedError(
            diagnose_load_failure(exc, agent_id=VALIDATION_AGENT_ID, slot=VALIDATION_SLOT)
        ) from exc

    api_version = loaded.metadata.api_version
    if api_version != 2:  # Defensive: the loader rejects this before import.
        raise AgentValidationFailedError(
            RuntimeDiagnostic(
                code="agent_api_version_unsupported",
                stage="load",
                message=f"Agent API v{api_version} execution is retired.",
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
            )
        )

    # Stage 4: deterministic reset.
    context = build_validation_context(
        api_version, ruleset_policy=ruleset_policy, parameters=parameters
    )
    instance = cast(AgentV2, loaded.instance)
    reset_start = time.perf_counter()
    try:
        instance.reset(context)
    except Exception as exc:
        # Exception, not BaseException: KeyboardInterrupt/SystemExit must
        # propagate rather than being reported as an ordinary validation
        # failure, matching the current process runtime's identical narrowing.
        diagnostic = diagnose_reset_failure(exc, agent_id=VALIDATION_AGENT_ID, slot=VALIDATION_SLOT)
        _trace_validation_reset(trace_writer, reset_start, diagnostic, context.sensing_window)
        raise AgentValidationFailedError(diagnostic) from exc
    _trace_validation_reset(trace_writer, reset_start, None, context.sensing_window)

    try:
        declared = instance.declare_processes()
    except Exception as exc:
        raise AgentValidationFailedError(
            RuntimeDiagnostic(
                code="agent_process_declaration_failed",
                stage="declaration",
                message=(
                    f"Python agent {VALIDATION_AGENT_ID} process declaration "
                    f"failed: {type(exc).__name__}: {exc}"
                ),
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
                exception_type=type(exc).__name__,
            )
        ) from exc
    try:
        declarations = ProcessMatchController._validate_declarations(
            declared,
            agent_id=VALIDATION_AGENT_ID,
            slot=VALIDATION_SLOT,
            arena_size=VALIDATION_ARENA_SIZE,
        )
    except PythonEntrantInitializationError as exc:
        raise AgentValidationFailedError(exc.diagnostic) from exc
    _trace_declarations(trace_writer, declarations)

    # Stage 5: one deterministic act(), validated by the real action
    # validator -- not a reimplementation.
    observation = build_validation_observation(
        api_version,
        declarations[0],
    )
    act_start = time.perf_counter()
    try:
        action = instance.act(observation)
    except Exception as exc:
        diagnostic = diagnose_action_exception(
            exc,
            agent_id=VALIDATION_AGENT_ID,
            slot=VALIDATION_SLOT,
            tick=_observation_tick(observation),
            action_slot=0,
        )
        _trace_decision(trace_writer, observation, act_start, None, diagnostic)
        raise AgentValidationFailedError(diagnostic) from exc

    try:
        validated_action = ProcessMatchController._validate_v2_action(
            action, sensing_available=bool(ruleset_policy and ruleset_policy.sensing_window)
        )
    except (InvalidPythonActionError, ValueError) as exc:
        invalid = (
            exc
            if isinstance(exc, InvalidPythonActionError)
            else InvalidPythonActionError(str(exc))
        )
        diagnostic = diagnose_invalid_action(
            invalid,
            agent_id=VALIDATION_AGENT_ID,
            slot=VALIDATION_SLOT,
            tick=_observation_tick(observation),
            action_slot=0,
        )
        _trace_decision(trace_writer, observation, act_start, None, diagnostic)
        raise AgentValidationFailedError(diagnostic) from exc

    _trace_decision(trace_writer, observation, act_start, validated_action, None)
    return ValidationResult(
        agent_id=agent_id, api_version=api_version, dry_run_action=validated_action
    )


def _trace_decision(
    trace_writer: TraceWriter | None,
    observation: ObservationV2,
    start: float,
    action: AgentAction | None,
    diagnostic: RuntimeDiagnostic | None,
) -> None:
    """Record the one dry-run ``act()`` callback as a ``decision_v2`` record.

    Written by the same serializer a match uses for every callback, so the
    observation is mirrored field for field. ``action`` is the validated
    action, or ``None`` when the callback failed (a match records a failed
    callback the same way). ``applied_result`` is always ``None``: validation
    never applies an action to an arena, so there is no outcome to record.
    ``previous_sense_anchors`` is absent because no SENSE preceded the
    callback, so no reflection is owed.
    """

    if trace_writer is None:
        return
    trace_action = (
        None
        if action is None
        else TraceActionV2(kind=action.kind.value, operand=action.operand, value=action.value)
    )
    ProcessMatchController._emit_decision_trace(
        trace_writer,
        VALIDATION_AGENT_ID,
        observation.self_process_id,
        start,
        observation,
        trace_action,
        _to_trace_diagnostic(diagnostic),
        None,
    )


def _observation_tick(observation: ObservationV2) -> int:
    return observation.current_tick


def _validate_agent_supervised(
    agent_id: str, spec: AgentSpec, *, timeout: float, trace_writer: TraceWriter | None,
    ruleset_policy: RulesetPolicy | None = None,
    parameters: Mapping[str, ParameterValue],
) -> ValidationResult:
    """Stages 3-5 via one whole-dry-run-lifetime worker subprocess, with a timeout.

    Uses the same worker protocol as the current process runtime at one-call
    granularity -- see ``docs/specs/agent_lab.md`` §6/§10.
    """

    handle = AgentWorkerHandle(agent_id=VALIDATION_AGENT_ID, slot=VALIDATION_SLOT)
    handle.start()
    try:
        load_result = handle.load(
            spec, timeout=timeout,
            ruleset_id=(ruleset_policy or RULESET_V6_ALPHA1).ruleset_id,
        )
        if load_result.status is not WorkerCallStatus.OK:
            diagnostic = diagnostic_for_worker_result(
                load_result,
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
                stage="load",
                timeout=timeout,
                exit_code=handle.exit_code,
            )
            raise AgentValidationFailedError(diagnostic)

        assert load_result.payload is not None
        api_version = load_result.payload["metadata"]["api_version"]

        sensing_window = _validation_sensing_window(ruleset_policy)
        reset_start = time.perf_counter()
        reset_result = handle.reset(
            match_seed=VALIDATION_SEED,
            api_version=api_version,
            arena_size=VALIDATION_ARENA_SIZE,
            tick_limit=1,
            action_budget=1,
            timeout=timeout,
            detection_radius=ruleset_policy.detection_radius if ruleset_policy else None,
            sensing_window=sensing_window,
            parameters=parameters,
        )
        if reset_result.status is not WorkerCallStatus.OK:
            diagnostic = diagnostic_for_worker_result(
                reset_result,
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
                stage="reset",
                timeout=timeout,
                exit_code=handle.exit_code,
            )
            _trace_validation_reset(trace_writer, reset_start, diagnostic, sensing_window)
            raise AgentValidationFailedError(diagnostic)
        _trace_validation_reset(trace_writer, reset_start, None, sensing_window)

        if api_version != 2:
            raise AgentValidationFailedError(
                RuntimeDiagnostic(
                    code="agent_api_version_unsupported",
                    stage="load",
                    message=f"Agent API v{api_version} execution is retired.",
                    agent_id=VALIDATION_AGENT_ID,
                    slot=VALIDATION_SLOT,
                )
            )
        declaration_result = handle.declare_processes(timeout=timeout)
        if declaration_result.status is not WorkerCallStatus.OK:
            diagnostic = diagnostic_for_worker_result(
                declaration_result,
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
                stage="declaration",
                timeout=timeout,
                exit_code=handle.exit_code,
            )
            raise AgentValidationFailedError(diagnostic)
        assert declaration_result.payload is not None
        declaration_payload = declaration_result.payload.get("declarations")
        try:
            declared = (
                [ProcessDeclaration(**item) for item in declaration_payload]
                if isinstance(declaration_payload, list)
                else declaration_payload
            )
            declarations = ProcessMatchController._validate_declarations(
                declared,
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
                arena_size=VALIDATION_ARENA_SIZE,
            )
        except (TypeError, PythonEntrantInitializationError) as exc:
            diagnostic = (
                exc.diagnostic
                if isinstance(exc, PythonEntrantInitializationError)
                else RuntimeDiagnostic(
                    code="agent_process_declaration_invalid",
                    stage="declaration",
                    message=(
                        f"Python agent {VALIDATION_AGENT_ID} returned malformed "
                        "process declarations."
                    ),
                    agent_id=VALIDATION_AGENT_ID,
                    slot=VALIDATION_SLOT,
                    exception_type=type(exc).__name__,
                )
            )
            raise AgentValidationFailedError(diagnostic) from exc
        _trace_declarations(trace_writer, declarations)

        observation = build_validation_observation(
            api_version,
            declarations[0],
        )
        act_start = time.perf_counter()
        act_result = handle.act(observation, action_slot=0, timeout=timeout)
        if act_result.status is not WorkerCallStatus.OK:
            diagnostic = diagnostic_for_worker_result(
                act_result,
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
                stage="action",
                timeout=timeout,
                exit_code=handle.exit_code,
                tick=_observation_tick(observation),
                action_slot=0,
            )
            _trace_decision(trace_writer, observation, act_start, None, diagnostic)
            raise AgentValidationFailedError(diagnostic)

        assert act_result.payload is not None
        action_payload = act_result.payload.get("action")
        if action_payload is None:
            invalid_action = InvalidPythonActionError(
                "act() must return one AgentAction"
            )
            diagnostic = diagnose_invalid_action(
                invalid_action,
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
                tick=_observation_tick(observation),
                action_slot=0,
            )
            _trace_decision(trace_writer, observation, act_start, None, diagnostic)
            raise AgentValidationFailedError(diagnostic)

        try:
            validated_action = AgentAction(
                kind=ActionKindV2(action_payload["kind"]),
                operand=action_payload.get("operand"),
                value=action_payload.get("value"),
            )
            validated_action = ProcessMatchController._validate_v2_action(
                validated_action,
                sensing_available=bool(ruleset_policy and ruleset_policy.sensing_window),
            )
        except (KeyError, ValueError, InvalidPythonActionError) as exc:
            invalid = (
                exc
                if isinstance(exc, InvalidPythonActionError)
                else InvalidPythonActionError(str(exc))
            )
            diagnostic = diagnose_invalid_action(
                invalid,
                agent_id=VALIDATION_AGENT_ID,
                slot=VALIDATION_SLOT,
                tick=_observation_tick(observation),
                action_slot=0,
            )
            _trace_decision(trace_writer, observation, act_start, None, diagnostic)
            raise AgentValidationFailedError(diagnostic) from exc
        _trace_decision(trace_writer, observation, act_start, validated_action, None)
        return ValidationResult(
            agent_id=agent_id, api_version=api_version, dry_run_action=validated_action
        )
    finally:
        handle.close()


def validate_agent(
    agent_id: str,
    *,
    data_root: Path | None = None,
    timeout: float | None = None,
    trace_path: Path | None = None,
    ruleset_id: str | None = None,
    preset: str | None = None,
    parameter_overrides: Mapping[str, ParameterValue] | None = None,
) -> ValidationResult:
    """Validate one Python agent's Agent API v2 contract with one dry-run tick.

    ``timeout=None`` (the default) is unsupervised, in-process, and
    untimed. Effective parameters use defaults, then the optional preset,
    then explicit overrides. Passing a ``timeout`` runs the same dry run
    through one whole-call-lifetime worker subprocess instead
    (``docs/specs/agent_lab.md`` §6), so a hung ``reset()``/``act()`` is
    reported and recovered rather than hanging this call forever;
    ``bytefray agents validate``'s CLI entry point (:func:`main`) supplies
    a default timeout so the *interactive* default is safe even though
    this function's own default is not.

    Raises :class:`AgentValidationFailedError` at the first failing stage
    (discovery, configuration, load, reset, declaration, or action); returns a
    :class:`ValidationResult` only if every stage succeeds. An unavailable
    explicit Ruleset is reported as ``ruleset_unavailable`` at configuration,
    before capability preflight or execution. Any exception
    not already one of the typed validation failures (a bug in this
    module, not the agent under test) is caught once here and reported as
    a ``validation_internal_error`` diagnostic rather than propagating
    raw, matching every other failure path's no-traceback requirement.
    """

    try:
        return _validate_agent(
            agent_id, data_root=data_root, timeout=timeout, trace_path=trace_path,
            ruleset_id=ruleset_id, preset=preset, parameter_overrides=parameter_overrides,
        )
    except AgentValidationFailedError:
        raise
    except Exception as exc:
        raise AgentValidationFailedError(
            RuntimeDiagnostic(
                code="validation_internal_error",
                stage="internal",
                message=_safe_message(exc),
                agent_id=agent_id,
                exception_type=type(exc).__name__,
            )
        ) from exc


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bytefray agents validate",
        description=(
            "Discover, load, reset, and dry-run one Agent API v2 Python agent. "
            "Passing validation proves the agent was discoverable, loadable, reset "
            "successfully, and returned one action the current runtime accepts for "
            "one deterministic tick -- it does not prove strategic correctness, "
            "later-tick success, timeout safety, sandboxing, or full-match completion."
        ),
    )
    parser.add_argument("agent_id", help="agent's discovery id to validate")
    parser.add_argument("--preset", metavar="NAME", help="apply a named manifest parameter preset")
    parser.add_argument(
        "--param", action="append", type=parameter_assignment, metavar="KEY=VALUE", default=[],
        help="override one agent parameter (repeatable; overrides the preset)",
    )
    parser.add_argument(
        "--ruleset", type=ruleset_argument(PRODUCT_RULESET_IDS),
        choices=sorted(PRODUCT_RULESET_IDS),
        default=None, help="explicit Ruleset for capability-aware dry-run validation",
    )
    parser.add_argument(
        "--timeout",
        type=_timeout_value,
        default=None,
        help=(
            f"per-call load/reset/act timeout in seconds for supervised worker "
            f"execution (default: {DEFAULT_AGENT_TIMEOUT:g}; range "
            f"{MIN_AGENT_TIMEOUT:g}-{MAX_AGENT_TIMEOUT:g}). Development-time hang "
            "containment only -- not a security sandbox."
        ),
    )
    parser.add_argument(
        "--trace-path",
        type=Path,
        default=None,
        help=(
            "write a bytefray.agent_trace schema-2 file for this dry run "
            "(default: none). It records the synthetic reset, the declared "
            "processes and the one act() callback; nothing is applied to an "
            "arena and it has no replay binding."
        ),
    )
    return parser


def _timeout_value(value: str) -> float:
    parsed = float(value)
    if not (MIN_AGENT_TIMEOUT <= parsed <= MAX_AGENT_TIMEOUT):
        raise argparse.ArgumentTypeError(
            f"must be between {MIN_AGENT_TIMEOUT} and {MAX_AGENT_TIMEOUT} seconds"
        )
    return parsed


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    agent_id = args.agent_id
    # The CLI is supervised by default, matching agents test's identical
    # policy (docs/specs/agent_lab.md §7) -- validate_agent()'s own
    # default stays unsupervised for existing library callers/tests.
    effective_timeout = DEFAULT_AGENT_TIMEOUT if args.timeout is None else args.timeout

    try:
        result = validate_agent(
            agent_id, timeout=effective_timeout, trace_path=args.trace_path,
            ruleset_id=args.ruleset, preset=args.preset, parameter_overrides=dict(args.param),
        )
    except AgentValidationFailedError as exc:
        diagnostic = exc.diagnostic
        print(f"agent: {agent_id}", file=sys.stderr)
        print("status: invalid", file=sys.stderr)
        print(f"stage: {diagnostic.stage}", file=sys.stderr)
        print(f"code: {diagnostic.code}", file=sys.stderr)
        print(f"error: {_display_message(diagnostic, agent_id)}", file=sys.stderr)
        if diagnostic.exception_type:
            print(f"detail: {diagnostic.exception_type}", file=sys.stderr)
        return 2

    print(f"agent: {agent_id}")
    print("status: valid")
    print(f"api_version: {result.api_version}")
    print(f"dry_run_action: {_format_dry_run_action(result.dry_run_action)}")
    if result.parameters:
        print(f"parameters: {json.dumps(dict(result.parameters), sort_keys=True)}")
    if args.trace_path is not None:
        print(f"trace: {args.trace_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
