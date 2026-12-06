"""AUTHOR-R1 focused regression and multi-arena qualification suite.

Covers:
- Defect A: v6_window_scout out-of-reach fallback fix & starter digest upgrade
- Defect B: executable evaluation rerun commands with real agent ids
- Defect C: ruleset-derived default arena reporting (512 default for Active Sensing)
- Defect D: CLI discoverability (agents --help, evaluate --help, no blob=none, flag aliases)
- Defect E: per-opponent W/L/D evaluation summaries (live and evaluations show)
- Section 6: Active Sensing multi-arena evaluation (256, 512, 1024) qualification
"""

from __future__ import annotations

import json
import os
import random
import shlex
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest
from battle_engine import agent_test, cli, evaluation_cli, tournament_cli
from battle_engine.agent_api import ActionKindV2, MatchContextV2, ObservationV2
from battle_engine.agent_revisions import (
    OmittedAgentPath,
    archive_agent_revision_from_walk,
    walk_agent_files,
)
from battle_engine.agent_trace import read_trace_v2
from battle_engine.command import main as cli_main
from battle_engine.data.starter_agents.v6_window_scout.agent import (
    create_agent as create_window_scout,
)
from battle_engine.evaluation_cli import recorded_rerun_command, rerun_command
from battle_engine.evaluation_contracts import (
    ACTIVE_SENSING_EVALUATION_ARENA_SIZES,
    EvaluationConfigurationError,
    EvaluationRequest,
    default_arena_size_for_ruleset,
)
from battle_engine.evaluation_history import (
    ConfidenceValue,
    adapt_any,
    align,
    effective_condition_lines,
    verify_summary,
)
from battle_engine.evaluation_service import EvaluationService
from battle_engine.rules import BYTEFRAY_RULESET_V6_ALPHA1_ID
from battle_engine.ruleset_policy import BYTEFRAY_RULESET_V2_ID
from battle_engine.starters import (
    CURRENT_STARTER_DIGESTS,
    SUPERSEDED_STARTER_DIGESTS,
    ensure_starter_agents,
    starter_content_digest,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def _setup_starters(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    ensure_starter_agents(resource_root=REPO_ROOT, data_root=tmp_path)
    monkeypatch.setenv("BYTEFRAY_ROOT", str(tmp_path))
    return tmp_path


# ---------------------------------------------------------------------------
# Defect A: Window Scout out-of-reach fallback
# ---------------------------------------------------------------------------


def test_window_scout_fallback_stays_in_reach_when_far_from_core() -> None:
    agent = create_window_scout()
    agent.reset(
        MatchContextV2(
            agent_id="A",
            seed=17,
            arena_size=512,
            tick_limit=200,
            rng=random.Random(17),
            sensing_window=27,
        )
    )
    # Callback 1 senses; callback 2 with no contact hits fallback.
    obs_near = ObservationV2(
        current_tick=0,
        last_callback_tick=-1,
        previous_action_tick=-1,
        self_process_id="main",
        self_anchor=459,
        self_reach=128,
        own_core_base=459,
        own_core_size=8,
        visible_enemy_anchor_addresses=(),
        previous_action_applied=True,
        previous_read_value=None,
        previous_read_owner=None,
    )
    assert agent.act(obs_near).kind is ActionKindV2.SENSE

    # Now simulate anchor > 128 cells away from core (distance 200 on 512 ring)
    obs_far = ObservationV2(
        current_tick=4,
        last_callback_tick=3,
        previous_action_tick=3,
        self_process_id="main",
        self_anchor=147,
        self_reach=128,
        own_core_base=459,
        own_core_size=8,
        visible_enemy_anchor_addresses=(),
        previous_action_applied=True,
        previous_read_value=None,
        previous_read_owner=None,
        previous_sense_anchors=(),
    )
    fallback = agent.act(obs_far)
    assert fallback.kind is ActionKindV2.READ
    assert fallback.operand == 147


def test_window_scout_demo_match_has_zero_out_of_reach_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _setup_starters(tmp_path, monkeypatch)
    out_dir = tmp_path / "demo"
    out_dir.mkdir()
    rc = cli_main(
        [
            "run",
            "--a-type",
            "v6_window_scout",
            "--b-type",
            "v6_practice_hunter",
            "--seed",
            "17",
            "--ticks",
            "200",
            "--replay",
            str(out_dir / "replay.jsonl"),
            "--trace",
            str(out_dir / "trace.jsonl"),
        ]
    )
    assert rc == 0
    doc = read_trace_v2(out_dir / "trace.jsonl")
    rejected = [
        d
        for d in doc.decisions
        if d.applied_result is not None and d.applied_result.status != "APPLIED"
    ]
    assert rejected == []

    capsys.readouterr()
    assert cli_main(["agents", "inspect", str(out_dir)]) == 0
    inspect_out = capsys.readouterr().out
    assert "failures: 0" in inspect_out


def test_window_scout_superseded_alpha3_digest_recorded() -> None:
    assert (
        "9d8a90ff209c2a9f13d5f3615cc67923204a095fdde6de9e183ca4ef8be10ce7"
        in SUPERSEDED_STARTER_DIGESTS["v6_window_scout"]
    )
    scout_dir = REPO_ROOT / "engine" / "src" / "battle_engine" / "data" / "starter_agents" / "v6_window_scout"
    assert starter_content_digest(scout_dir) == CURRENT_STARTER_DIGESTS["v6_window_scout"]


# ---------------------------------------------------------------------------
# Defect B: Evaluation rerun commands
# ---------------------------------------------------------------------------


def test_evaluation_rerun_commands_use_real_ids_and_execute(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _setup_starters(tmp_path, monkeypatch)
    eval_dir = tmp_path / "eval_rerun"
    rc = cli_main(
        [
            "agents",
            "evaluate",
            "v6_window_scout",
            "--baseline",
            "v6_practice_hunter",
            "--opponents",
            "v6_watchful_keeper",
            "--seeds",
            "1",
            "--ticks",
            "60",
            "--output",
            str(eval_dir),
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "<candidate>" not in out
    assert "<baseline>" not in out
    rerun_lines = [
        line.split(":", 1)[1].strip()
        for line in out.splitlines()
        if "rerun candidate:" in line or "rerun baseline:" in line
    ]
    assert rerun_lines, f"Expected regression rerun commands in output:\n{out}"
    for command in rerun_lines:
        tokens = shlex.split(command)
        assert tokens[0] == "bytefray"
        assert cli_main(tokens[1:]) == 0


def test_rerun_command_appends_arena_only_when_non_default() -> None:
    assert (
        rerun_command("cand", "opp", 7, 100, arena_size=512)
        == "bytefray agents test cand --opponent opp --seed 7 --ticks 100"
    )
    assert (
        rerun_command("cand", "opp", 7, 100, arena_size=256)
        == "bytefray agents test cand --opponent opp --seed 7 --ticks 100 --arena 256"
    )


# ---------------------------------------------------------------------------
# Defect C: Default arena reporting
# ---------------------------------------------------------------------------


def test_default_arena_size_for_ruleset_contract() -> None:
    assert default_arena_size_for_ruleset(BYTEFRAY_RULESET_V6_ALPHA1_ID) == 512
    assert default_arena_size_for_ruleset(BYTEFRAY_RULESET_V2_ID) == 4096
    assert default_arena_size_for_ruleset(None) == 4096


def test_evaluations_show_does_not_mark_active_sensing_512_as_non_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _setup_starters(tmp_path, monkeypatch)
    eval_dir = tmp_path / "eval_512"
    rc = cli_main(
        [
            "agents",
            "evaluate",
            "v6_window_scout",
            "--opponents",
            "v6_watchful_keeper",
            "--seeds",
            "1",
            "--ticks",
            "40",
            "--output",
            str(eval_dir),
        ]
    )
    assert rc == 0
    capsys.readouterr()

    assert cli_main(["agents", "evaluations", "show", str(eval_dir)]) == 0
    show_out = capsys.readouterr().out
    assert "arena size: 512 (non-default)" not in show_out

    summary = adapt_any(eval_dir / "evaluation.json")
    assert effective_condition_lines(summary) == []

    # Active Sensing at 256 IS non-default relative to 512
    summary_256 = replace(
        summary,
        effective_conditions=ConfidenceValue.recorded({"arena_size": 256, "action_budget": 8}),
    )
    assert effective_condition_lines(summary_256) == ["arena size: 256 (non-default) (recorded)"]


# ---------------------------------------------------------------------------
# Defect D: CLI discoverability and flag compatibility
# ---------------------------------------------------------------------------


def test_agents_help_and_evaluate_help_are_concise_and_ascii(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cli_main(["agents", "--help"]) == 0
    agents_help = capsys.readouterr().out
    assert agents_help.isascii()
    assert "Authoring & validation:" in agents_help
    assert "evaluate <candidate-id>" in agents_help

    with pytest.raises(SystemExit) as exc_info:
        cli_main(["agents", "evaluate", "--help"])
    assert exc_info.value.code == 0
    eval_help = capsys.readouterr().out
    assert eval_help.isascii()
    assert "research-capture-hold" not in eval_help
    assert "--arena" in eval_help
    assert "--quota" in eval_help
    assert "--kill-w" in eval_help


def test_flag_aliases_work_consistently_across_clis() -> None:
    run_args = cli.parse_args(
        ["--arena-size", "256", "--instr-per-tick", "6", "--kill-weight", "7.5"]
    )
    assert run_args.arena == 256
    assert run_args.quota == 6
    assert run_args.kill_w == 7.5

    tourn_args = tournament_cli._parser().parse_args(
        ["a", "b", "--arena-size", "256", "--instr-per-tick", "6", "--kill-weight", "7.5"]
    )
    assert tourn_args.arena == 256
    assert tourn_args.quota == 6
    assert tourn_args.kill_w == 7.5

    eval_args = evaluation_cli._parser().parse_args(
        ["cand", "--arena", "256", "--quota", "6", "--kill-w", "7.5"]
    )
    assert eval_args.arena_size == 256
    assert eval_args.instr_per_tick == 6
    assert eval_args.kill_weight == 7.5

    test_args = agent_test._parser().parse_args(["cand", "--arena", "256"])
    assert test_args.arena == 256
    test_args_alias = agent_test._parser().parse_args(["cand", "--arena-size", "1024"])
    assert test_args_alias.arena == 1024


# ---------------------------------------------------------------------------
# Defect E: Per-opponent W/L/D summaries
# ---------------------------------------------------------------------------


def test_evaluation_and_show_include_per_opponent_wld_without_changing_json(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _setup_starters(tmp_path, monkeypatch)
    eval_dir = tmp_path / "eval_multi_opp"
    rc = cli_main(
        [
            "agents",
            "evaluate",
            "v6_practice_hunter",
            "--opponents",
            "v6_window_scout,v6_watchful_keeper",
            "--seeds",
            "1",
            "--ticks",
            "50",
            "--output",
            str(eval_dir),
        ]
    )
    assert rc == 0
    eval_out = capsys.readouterr().out
    assert "by opponent:" in eval_out
    assert "v6_window_scout:" in eval_out
    assert "v6_watchful_keeper:" in eval_out
    assert "W-" in eval_out

    assert cli_main(["agents", "evaluations", "show", str(eval_dir)]) == 0
    show_out = capsys.readouterr().out
    assert "by opponent:" in show_out
    assert "v6_window_scout:" in show_out
    assert "v6_watchful_keeper:" in show_out

    assert cli_main(["agents", "evaluations", "show", str(eval_dir), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["candidate_id"] == "v6_practice_hunter"
    assert payload["opponent_ids"] == ["v6_window_scout", "v6_watchful_keeper"]


# ---------------------------------------------------------------------------
# Section 6: Multi-arena evaluation qualification (256, 512, 1024)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("arena_size", sorted(ACTIVE_SENSING_EVALUATION_ARENA_SIZES))
def test_active_sensing_multi_arena_evaluation_contracts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, arena_size: int
) -> None:
    _setup_starters(tmp_path, monkeypatch)
    out_a = tmp_path / f"eval_{arena_size}_a"
    out_b = tmp_path / f"eval_{arena_size}_b"

    service = EvaluationService()
    req_a = EvaluationRequest(
        candidate_id="v6_practice_hunter",
        opponent_ids=("v6_window_scout",),
        seeds=(1, 2),
        output_dir=out_a,
        ticks=40,
        data_root=tmp_path,
        arena_size=arena_size,
    )
    req_b = replace(req_a, output_dir=out_b)

    res_a = service.run(req_a)
    res_b = service.run(req_b)

    # Determinism & identity
    assert res_a.evaluation_id == res_b.evaluation_id
    assert len(res_a.cells) == 4  # 2 seeds x 2 orientations
    assert all(cell.status == "completed" for cell in res_a.cells)
    assert [cell.match_id for cell in res_a.cells] == [cell.match_id for cell in res_b.cells]
    assert [cell.result_id for cell in res_a.cells] == [cell.result_id for cell in res_b.cells]

    # Seat-bound orientation pairing within the arena bounds
    by_seed = {}
    for cell in res_a.cells:
        assert 0 <= cell.subject_start < arena_size
        assert 0 <= cell.opponent_start < arena_size
        by_seed.setdefault(cell.seed, {})[cell.orientation] = cell
    for pair in by_seed.values():
        cf = pair["candidate_first"]
        of = pair["opponent_first"]
        assert cf.subject_start == of.opponent_start
        assert cf.opponent_start == of.subject_start

    # Revision archiving & deep verification
    summary = adapt_any(res_a.state_path)
    verified_summary, verification = verify_summary(summary, data_root=tmp_path)
    assert verification.verified_count == 4
    assert verification.failed == ()
    assert verification.revision_issues == ()
    assert verified_summary.candidate_agent_revision_id.value is not None

    # Resume is a clean no-op
    resumed = service.run(req_a)
    assert resumed.evaluation_id == res_a.evaluation_id
    assert [c.match_id for c in resumed.cells] == [c.match_id for c in res_a.cells]

    # Standalone rerun command reproduces the cell byte for byte
    sample_cell = res_a.cells[0]
    cmd = rerun_command(
        sample_cell.subject_id,
        sample_cell.opponent_id,
        sample_cell.seed,
        40,
        sample_cell.orientation,
        arena_size=arena_size,
    )
    if arena_size == 512:
        assert "--arena" not in cmd
    else:
        assert f"--arena {arena_size}" in cmd
    standalone = agent_test.test_agent(
        sample_cell.subject_id if sample_cell.orientation == "candidate_first" else sample_cell.opponent_id,
        opponent=(
            sample_cell.opponent_id
            if sample_cell.orientation == "candidate_first"
            else sample_cell.subject_id
        ),
        seed=sample_cell.seed,
        ticks=40,
        arena_size=arena_size,
        data_root=tmp_path,
        resource_root=REPO_ROOT,
        trace=False,
    )
    assert isinstance(standalone, agent_test.DevelopmentTestOutcome)
    assert standalone.match_result.match_id == sample_cell.match_id
    assert standalone.match_result.result_id == sample_cell.result_id


def test_active_sensing_cross_arena_evaluations_never_collide_or_falsely_align(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_starters(tmp_path, monkeypatch)
    service = EvaluationService()
    res_256 = service.run(
        EvaluationRequest(
            candidate_id="v6_practice_hunter",
            opponent_ids=("v6_window_scout",),
            seeds=(1,),
            output_dir=tmp_path / "eval_256",
            ticks=30,
            data_root=tmp_path,
            arena_size=256,
        )
    )
    res_512 = service.run(
        EvaluationRequest(
            candidate_id="v6_practice_hunter",
            opponent_ids=("v6_window_scout",),
            seeds=(1,),
            output_dir=tmp_path / "eval_512",
            ticks=30,
            data_root=tmp_path,
            arena_size=512,
        )
    )
    res_1024 = service.run(
        EvaluationRequest(
            candidate_id="v6_practice_hunter",
            opponent_ids=("v6_window_scout",),
            seeds=(1,),
            output_dir=tmp_path / "eval_1024",
            ticks=30,
            data_root=tmp_path,
            arena_size=1024,
        )
    )

    assert len({res_256.evaluation_id, res_512.evaluation_id, res_1024.evaluation_id}) == 3

    comparison = align(adapt_any(res_256.state_path), adapt_any(res_512.state_path))
    assert comparison.rows == ()
    assert len(comparison.changed_condition) == 2
    assert comparison.denominators.changed_condition == 2


@pytest.mark.parametrize("bad_arena", [64, 128, 300, 2048, 4096])
def test_active_sensing_rejects_unsupported_arena_with_user_friendly_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, bad_arena: int
) -> None:
    _setup_starters(tmp_path, monkeypatch)
    req = EvaluationRequest(
        candidate_id="v6_practice_hunter",
        opponent_ids=("v6_window_scout",),
        seeds=(1,),
        output_dir=tmp_path / f"bad_{bad_arena}",
        ticks=20,
        data_root=tmp_path,
        arena_size=bad_arena,
    )
    with pytest.raises(EvaluationConfigurationError) as exc_info:
        EvaluationService().run(req)
    msg = str(exc_info.value)
    assert "incompatible with the" in msg
    assert "256, 512, 1024" in msg
    assert "Sec H.1" not in msg


# ---------------------------------------------------------------------------
# AUTHOR-R3: research Ruleset reference and the Active Sensing quota message
# ---------------------------------------------------------------------------


def test_compatibility_doc_lists_every_research_evaluation_ruleset(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`agents evaluate --help` points here, so the list must match the parser."""

    import re

    text = (REPO_ROOT / "docs" / "COMPATIBILITY.md").read_text(encoding="utf-8")
    section = text.split("### Research-only evaluation Rulesets", 1)[1].split("\n## ", 1)[0]
    listed = re.findall(r"^\| `(bytefray-rules-6-research-[a-z0-9-]+)` \|", section, flags=re.MULTILINE)
    research = [
        ruleset
        for ruleset in evaluation_cli._EVALUATE_RULESET_CHOICES
        if ruleset != BYTEFRAY_RULESET_V6_ALPHA1_ID
    ]
    assert listed == research
    assert len(research) == 14

    with pytest.raises(SystemExit):
        evaluation_cli._parser().parse_args(["--help"])
    help_text = " ".join(capsys.readouterr().out.split())
    assert "14 V6 research rulesets" in help_text
    assert "docs/COMPATIBILITY.md lists them under 'Research-only evaluation Rulesets'" in help_text


def test_active_sensing_quota_error_names_active_sensing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _setup_starters(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    code = cli_main(
        ["run", "--a-type", "v6_window_scout", "--b-type", "v6_practice_hunter",
         "--ticks", "5", "--quota", "4"]
    )
    captured = capsys.readouterr()
    assert code == 2
    output = captured.out + captured.err
    assert (
        "Active Sensing (Alpha) (bytefray-rules-6-alpha1) fixes the entrant action "
        "quota at Q=8; received 4." in output
    )
    assert "Ruleset v4" not in output


def test_research_ruleset_quota_error_keeps_its_historical_wording() -> None:
    from battle_engine.config import Config
    from battle_engine.process_runtime import ProcessMatchController
    from battle_engine.python_runtime import PythonEntrantInitializationError
    from battle_engine.ruleset_policy import resolve_ruleset_policy

    policy = resolve_ruleset_policy("bytefray-rules-6-research-scale")
    with pytest.raises(PythonEntrantInitializationError) as info:
        ProcessMatchController.from_python_entrants(
            Config(arena_size=512, instr_per_tick=4), (), 10, ruleset_policy=policy
        )
    assert info.value.diagnostic.code == "match_configuration_invalid"
    assert info.value.diagnostic.message == (
        "Bytefray Ruleset v4 fixes the entrant action quota at Q=8; received 4."
    )


@pytest.mark.parametrize("arena_size", [256, 512, 1024])
def test_recorded_rerun_preserves_match_and_revisions(tmp_path, monkeypatch, capsys, arena_size):
    _setup_starters(tmp_path, monkeypatch)
    output = tmp_path / "recorded evaluation"
    assert cli_main([
        "agents", "evaluate", "v6_window_scout", "--opponents", "v6_watchful_keeper",
        "--seeds", "17", "--ticks", "12", "--arena", str(arena_size),
        "--kill-weight", "7.5", "--output", str(output),
    ]) == 0
    capsys.readouterr()
    state = output / "evaluation.json"
    cells = json.loads(state.read_text(encoding="utf-8"))["cells"]
    assert {cell["orientation"] for cell in cells} == {"candidate_first", "opponent_first"}

    live = tmp_path / "agents" / "v6_window_scout" / "agent.py"
    drifted_code = "raise RuntimeError('the live revision must not run')\n"
    live.write_text(drifted_code, encoding="utf-8")
    for cell in cells:
        original = json.loads((output / cell["artifact_dir"] / "result.json").read_text(encoding="utf-8"))
        command = shlex.split(recorded_rerun_command(state, cell["schedule_id"], powershell=False))
        assert cli_main(command[1:]) == 0
        lines = capsys.readouterr().out.splitlines()
        result = Path(next(line.removeprefix("result: ") for line in lines if line.startswith("result: ")))
        trace = result.with_name("trace.jsonl")
        assert trace.is_file()
        reproduced = json.loads(result.read_text(encoding="utf-8"))
        assert reproduced["match_id"] == original["match_id"]
        assert reproduced["replay"]["sha256"] == original["replay"]["sha256"]
        assert reproduced["reproducibility"] == original["reproducibility"]
        assert reproduced["reproducibility"]["weights"]["kill"] == 7.5
        assert reproduced["entrants"] == original["entrants"]
    assert live.read_text(encoding="utf-8") == drifted_code


@pytest.fixture
def marked_evaluation(tmp_path, monkeypatch, capsys):
    _setup_starters(tmp_path, monkeypatch)
    names = ("v6_window_scout", "v6_watchful_keeper")
    sources = tuple(tmp_path / "agents" / name / "agent.py" for name in names)
    markers = tuple(tmp_path / f"{name}-loaded.txt" for name in names)
    for source, marker in zip(sources, markers, strict=True):
        with source.open("a", encoding="utf-8") as stream:
            stream.write(f"\nfrom pathlib import Path as MarkerPath\nMarkerPath({str(marker)!r}).touch()\n")
    output = tmp_path / "reviewer's recorded evaluation"
    assert cli_main([
        "agents", "evaluate", names[0], "--opponents", names[1],
        "--seeds", "17", "--ticks", "12", "--output", str(output),
    ]) == 0
    capsys.readouterr()
    for marker in markers:
        assert marker.is_file()
        marker.unlink()
    state = output / "evaluation.json"
    return state, json.loads(state.read_text(encoding="utf-8")), markers


@pytest.mark.parametrize("seat", [0, 1])
@pytest.mark.parametrize("evidence", [
    "missing identity", "empty identity", "partial identity", "malformed identity", "wrong source hash",
    "missing archive", "incomplete archive", "changed source", "changed manifest file list",
    "changed manifest revision", "partial manifest", "wrong effective parameters",
])
def test_recorded_rerun_checks_both_entrants_before_execution(
    tmp_path, capsys, marked_evaluation, seat, evidence,
):
    state, data, markers = marked_evaluation
    cell = next(row for row in data["cells"] if row["orientation"] == "candidate_first")
    identities = data["planned_identities"]
    identity = identities["candidate"] if seat == 0 else identities["opponents"][0]
    revisions = data["agent_revisions"]
    revision = revisions["candidate"] if seat == 0 else revisions["opponents"][0]
    store = tmp_path / "agent_revisions"
    snapshot = store / revision["agent_revision_id"]
    manifest_path = snapshot / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if evidence == "missing identity":
        if seat == 0:
            del identities["candidate"]
        else:
            identities["opponents"].clear()
        diagnostic = "source identity"
    elif evidence == "empty identity":
        identity.clear()
        diagnostic = "source identity"
    elif evidence == "partial identity":
        del identity["local_source_fingerprint"]
        diagnostic = "source identity"
    elif evidence == "malformed identity":
        identity["api_version"] = 2.0
        diagnostic = "source identity"
    elif evidence == "wrong source hash":
        identity["source_sha256"] = "0" * 64
        diagnostic = "identity"
    elif evidence == "missing archive":
        manifest_path.rename(snapshot / "removed-manifest.json")
        diagnostic = "No archived revision found"
    elif evidence == "incomplete archive":
        walk = walk_agent_files(snapshot / "files")
        incomplete = replace(walk, omitted=(OmittedAgentPath("omitted.py", "unreadable"),))
        archived = archive_agent_revision_from_walk(incomplete, store_root=store)
        assert archived.archived and not archived.complete
        revision["agent_revision_id"] = archived.agent_revision_id
        diagnostic = "is incomplete"
    elif evidence == "changed source":
        source = snapshot / "files" / "agent.py"
        with source.open("a", encoding="utf-8") as stream:
            stream.write("\n# changed archived bytes\n")
        diagnostic = "does not verify"
    elif evidence == "wrong effective parameters":
        path = state.parent / cell["artifact_dir"] / "result.json"
        result = json.loads(path.read_text(encoding="utf-8"))
        parameters = result["entrants"][seat]["metadata"].setdefault("parameters", {})
        if seat == 0:
            parameters["search_interval"] = 5  # Valid override, but these evaluations use defaults.
        else:
            parameters["unused"] = 1
        path.write_text(json.dumps(result), encoding="utf-8")
        diagnostic = "recorded parameters"
    else:
        if evidence == "changed manifest file list":
            manifest["files"].pop()
        elif evidence == "changed manifest revision":
            manifest["agent_revision_id"] = "agent-revision_" + "0" * 64
        else:
            assert evidence == "partial manifest"
            del manifest["fingerprint_version"]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        diagnostic = "does not verify"
    state.write_text(json.dumps(data), encoding="utf-8")

    assert cli_main([
        "agents", "test", "--evaluation", str(state), "--cell", cell["schedule_id"],
    ]) == 2
    output = capsys.readouterr().err
    assert "evaluation_cell_unavailable" in output
    assert diagnostic in output
    assert not any(marker.exists() for marker in markers)


def test_recorded_rerun_generated_command_executes_with_quoted_path(marked_evaluation):
    state, data, markers = marked_evaluation
    windows = sys.platform == "win32"
    shell = (shutil.which("pwsh") or shutil.which("powershell")) if windows else shutil.which("sh")
    if shell is None:
        pytest.skip("Command shell unavailable")
    cell = data["cells"][0]
    command = recorded_rerun_command(state, cell["schedule_id"])
    prefix = [shell, "-NoProfile", "-NonInteractive", "-Command"] if windows else [shell, "-c"]
    environment = dict(os.environ)
    environment["PATH"] = os.pathsep.join([str(Path(sys.executable).parent), environment["PATH"]])
    completed = subprocess.run(
        [*prefix, command], capture_output=True, text=True, env=environment, check=False, timeout=60,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert all(marker.is_file() for marker in markers)
    original = json.loads((state.parent / cell["artifact_dir"] / "result.json").read_text(encoding="utf-8"))
    path = next(line[8:] for line in completed.stdout.splitlines() if line.startswith("result: "))
    result = json.loads(Path(path).read_text(encoding="utf-8"))
    assert result["replay"]["sha256"] == original["replay"]["sha256"]


def test_recorded_rerun_rejects_revisions_other_than_the_confirmed_pair(marked_evaluation, capsys):
    state, data, markers = marked_evaluation
    stale = "agent-revision_" + "0" * 64
    assert cli_main([
        "agents", "test", "--evaluation", str(state), "--cell", data["cells"][0]["schedule_id"],
        "--confirmed-revisions", stale, stale,
    ]) == 2
    assert "revisions changed after confirmation" in capsys.readouterr().err
    assert not any(marker.exists() for marker in markers)
