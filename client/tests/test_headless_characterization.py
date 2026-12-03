from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from battle_client.cli import main
from battle_engine.cli import main as engine_main
from battle_engine.python_runtime import CORE_SIZE


def test_headless_client_processes_replay_without_pygame(tmp_path, capsys):
    replay = tmp_path / "replay.jsonl"
    replay.write_text(
        "\n".join(
            [
                json.dumps({"tick": 0, "ver": 6, "config": {"arena_size": 32}}),
                json.dumps({"tick": 1, "agents": [], "score": {}, "events": []}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (tmp_path / "summary.json").write_text(
        json.dumps({"arena": 32, "agents": {"A": "writer", "B": "runner"}}),
        encoding="utf-8",
    )

    assert main(["--replay", str(replay), "--renderer", "headless"]) == 0
    output = capsys.readouterr().out
    assert "[BATTLE:HEADLESS] start arena=32" in output
    assert "HEADER arena=32" in output
    assert "TICK score={}" in output
    assert "[    ] END" in output


def test_help_text_is_pure_ascii(capsys):
    """Regression: a frozen PyInstaller build's console renders a non-ASCII
    character (e.g. an em dash) in printed CLI output as a replacement
    character instead of the source glyph, even though a source `python`
    invocation in the same console renders it correctly. Found live in this
    parser's `description` (an em dash) during v3.0.0-rc1 qualification;
    fixed to ASCII `--` and pinned here so it cannot regress.
    """
    try:
        main(["--help"])
    except SystemExit:
        pass
    output = capsys.readouterr().out
    assert output.isascii(), f"non-ASCII in --help output: {output!r}"


def test_headless_client_prints_schema4_process_state(tmp_path, capsys):
    replay = tmp_path / "process-replay.jsonl"
    replay.write_text(
        "\n".join(
            [
                json.dumps({"tick": 0, "ver": 6, "config": {"arena_size": 32}}),
                json.dumps(
                    {
                        "tick": 1,
                        "agents": [],
                        "score": {},
                        "events": [],
                        "processes": [
                            {
                                "entrant_id": "A",
                                "process_id": "scout",
                                "anchor": 12,
                                "reach": 8,
                                "disrupted": True,
                            }
                        ],
                    }
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    assert main(["--replay", str(replay), "--renderer", "headless"]) == 0
    output = capsys.readouterr().out
    assert "processes=1" in output
    assert "PROCESS entrant=A id=scout anchor=12 reach=8 disrupted=true" in output


def test_headless_client_reports_core_health_breaches_recoveries_writes_and_forfeits(
    tmp_path, capsys
):
    replay = tmp_path / "active-sensing-replay.jsonl"
    replay.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "record_type": "header",
                        "schema": "battle2.replay",
                        "schema_version": 4,
                        "ruleset_id": "bytefray-rules-6-alpha1",
                        "config": {"arena_size": 64},
                        "entrants": [
                            {"agent_id": "A", "name": "v6_window_scout"},
                            {"agent_id": "B", "name": "v6_practice_hunter"},
                        ],
                    }
                ),
                json.dumps(
                    {
                        "record_type": "tick",
                        "schema": "battle2.replay",
                        "schema_version": 4,
                        "tick": 0,
                        "agents": [],
                        "score": {"A": 0, "B": 0},
                        "memory_diffs": [
                            {"address": 0, "length": 8, "owner": "A", "values": [206] * 8},
                            {"address": 32, "length": 8, "owner": "B", "values": [206] * 8},
                        ],
                        "events": [],
                        "processes": [],
                    }
                ),
                json.dumps(
                    {
                        "record_type": "tick",
                        "schema": "battle2.replay",
                        "schema_version": 4,
                        "tick": 1,
                        "agents": [],
                        "score": {"A": 1.0, "B": 1.0},
                        "memory_diffs": [
                            {"address": 32, "length": 1, "owner": "A", "values": [66]},
                        ],
                        "events": [],
                        "processes": [],
                    }
                ),
                json.dumps(
                    {
                        "record_type": "tick",
                        "schema": "battle2.replay",
                        "schema_version": 4,
                        "tick": 2,
                        "agents": [],
                        "score": {"A": 2.0, "B": 2.0},
                        "memory_diffs": [
                            {"address": 32, "length": 1, "owner": "B", "values": [82]},
                        ],
                        "events": [
                            {
                                "event_type": "forfeit",
                                "victim": "A",
                                "reason": "runtime_error",
                                "stage": "act",
                            }
                        ],
                        "processes": [],
                    }
                ),
                json.dumps(
                    {
                        "record_type": "result",
                        "schema": "battle2.replay",
                        "schema_version": 4,
                        "winner": "B",
                        "win_mode": "score_fallback",
                        "ticks": 2,
                        "score": {"A": 2.0, "B": 7.0},
                        "termination_reason": "forfeit",
                    }
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    assert main(["--replay", str(replay), "--renderer", "headless"]) == 0
    output = capsys.readouterr().out
    assert output.isascii()
    assert "HEADER arena=64 ruleset=bytefray-rules-6-alpha1" in output
    assert "entrants={'A': 'v6_window_scout', 'B': 'v6_practice_hunter'}" in output
    assert "cores={A:8/8, B:8/8}" in output
    assert "cores={A:8/8, B:7/8} writes={A:1}" in output
    assert "CORE_BREACH entrant=B intact=7/8" in output
    assert "CORE_RECOVER entrant=B intact=8/8" in output
    assert "FORFEIT victim=A reason=runtime_error stage=act" in output
    assert "RESULT winner=B score={'A': 2.0, 'B': 7.0} reason=forfeit" in output


# ---------------------------------------------------------------------------
# Cores that cross the end of the circular arena (AUTHOR-R2 F-1).
#
# The VM merges consecutive writes into one memory diff only while addresses
# ascend, so a core seeded across address 0 is recorded as two tick-0 diffs.
# The summary must still count all eight seeded cells.
# ---------------------------------------------------------------------------


def _tick(tick: int, diffs: list[dict], events: list[dict] | None = None) -> dict:
    return {
        "record_type": "tick",
        "schema": "battle2.replay",
        "schema_version": 4,
        "tick": tick,
        "agents": [],
        "score": {"A": float(tick), "B": float(tick)},
        "memory_diffs": diffs,
        "events": events or [],
        "processes": [],
    }


def _diff(address: int, length: int, owner: str, value: int = 66) -> dict:
    return {"address": address, "length": length, "owner": owner, "values": [value] * length}


def _write_replay(path: Path, arena: int, ticks: list[dict], result: dict) -> Path:
    header = {
        "record_type": "header",
        "schema": "battle2.replay",
        "schema_version": 4,
        "ruleset_id": "bytefray-rules-6-alpha1",
        "config": {"arena_size": arena},
        "entrants": [
            {"agent_id": "A", "name": "wrapped_core"},
            {"agent_id": "B", "name": "plain_core"},
        ],
    }
    path.write_text(
        "\n".join(json.dumps(record) for record in (header, *ticks, result)) + "\n",
        encoding="utf-8",
    )
    return path


def _render(replay: Path, capsys) -> list[str]:
    assert main(["--replay", str(replay), "--renderer", "headless"]) == 0
    return capsys.readouterr().out.splitlines()


def _tick_line(lines: list[str], tick: int) -> str:
    return next(line for line in lines if line.startswith(f"[{tick:04d}] TICK"))


def _core_events(lines: list[str]) -> list[str]:
    return [line for line in lines if re.search(r"\] (CORE_BREACH|CORE_RECOVER|KILL|DEATH) ", line)]


def _wrapped_core_ticks() -> list[dict]:
    # 64-cell arena: A's core is cells 60..63 and 0..3 (seeded as two diffs,
    # exactly as the VM records it); B's core is 28..35.
    return [
        _tick(0, [_diff(60, 4, "A", 0xCE), _diff(0, 4, "A", 0xCE), _diff(28, 8, "B", 0xCE)]),
        # Partial damage on both sides of address 0.
        _tick(1, [_diff(62, 1, "B"), _diff(1, 1, "B")]),
        # A repairs the cell just before the wrap.
        _tick(2, [_diff(62, 1, "A", 0xCE)]),
        # B takes every remaining cell; the recorded kill event follows.
        _tick(
            3,
            [_diff(60, 4, "B"), _diff(0, 4, "B")],
            [{"event_type": "kill", "killer": "B", "victim": "A"}],
        ),
    ]


_WRAPPED_RESULT = {
    "record_type": "result",
    "schema": "battle2.replay",
    "schema_version": 4,
    "winner": "B",
    "win_mode": "score_fallback",
    "ticks": 3,
    "score": {"A": 3.0, "B": 8.0},
    "termination_reason": "last_agent_standing",
}


def test_non_wrapped_core_keeps_its_eight_cell_summary(tmp_path, capsys):
    replay = _write_replay(
        tmp_path / "replay.jsonl",
        64,
        [
            _tick(0, [_diff(8, 8, "A", 0xCE), _diff(40, 8, "B", 0xCE)]),
            _tick(1, [_diff(15, 1, "B")]),
        ],
        {**_WRAPPED_RESULT, "ticks": 1, "winner": "tie", "termination_reason": "tick_limit"},
    )
    lines = _render(replay, capsys)
    assert "cores={A:8/8, B:8/8}" in _tick_line(lines, 0)
    assert "cores={A:7/8, B:8/8}" in _tick_line(lines, 1)
    assert _core_events(lines) == ["[0001] CORE_BREACH entrant=A intact=7/8"]


def test_wrapped_core_counts_all_eight_seeded_cells(tmp_path, capsys):
    replay = _write_replay(tmp_path / "replay.jsonl", 64, _wrapped_core_ticks()[:1], _WRAPPED_RESULT)
    lines = _render(replay, capsys)
    assert "cores={A:8/8, B:8/8}" in _tick_line(lines, 0)
    assert _core_events(lines) == []


def test_partially_damaged_wrapped_core(tmp_path, capsys):
    replay = _write_replay(tmp_path / "replay.jsonl", 64, _wrapped_core_ticks()[:2], _WRAPPED_RESULT)
    lines = _render(replay, capsys)
    assert "cores={A:6/8, B:8/8} writes={B:2}" in _tick_line(lines, 1)
    assert _core_events(lines) == ["[0001] CORE_BREACH entrant=A intact=6/8"]


def test_wrapped_core_recovery_and_capture(tmp_path, capsys):
    replay = _write_replay(tmp_path / "replay.jsonl", 64, _wrapped_core_ticks(), _WRAPPED_RESULT)
    lines = _render(replay, capsys)
    assert "cores={A:7/8, B:8/8} writes={A:1}" in _tick_line(lines, 2)
    assert "cores={A:0/8, B:8/8} writes={B:8}" in _tick_line(lines, 3)
    assert _core_events(lines) == [
        "[0001] CORE_BREACH entrant=A intact=6/8",
        "[0002] CORE_RECOVER entrant=A intact=7/8",
        "[0003] CORE_BREACH entrant=A intact=0/8",
        "[0003] KILL victim=A killer=B",
    ]
    assert lines[-2] == "[0003] RESULT winner=B score={'A': 3.0, 'B': 8.0} reason=last_agent_standing"


def _recorded_core_series(replay: Path, arena: int) -> list[dict[str, int]]:
    """Independent oracle: each entrant's intact core cells per tick, from the
    recorded core base (``pc``), the rules' core size and recorded ownership."""

    owners: list[str | None] = [None] * arena
    bases: dict[str, int] = {}
    series: list[dict[str, int]] = []
    for line in replay.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        if record.get("record_type") != "tick":
            continue
        if record["tick"] == 0:
            bases = {agent["id"]: agent["pc"] for agent in record["agents"]}
        for diff in record["memory_diffs"]:
            for offset in range(diff["length"]):
                owners[(diff["address"] + offset) % arena] = diff["owner"]
        series.append(
            {
                entrant: sum(owners[(base + i) % arena] == entrant for i in range(CORE_SIZE))
                for entrant, base in bases.items()
            }
        )
    return series


@pytest.mark.parametrize(
    ("arena", "seed", "wrapped_entrant", "expected_events"),
    [
        # Independently reproduced in AUTHOR-R2: A's core is 506..511 and 0..1.
        (
            512,
            23,
            "A",
            [
                "[0005] CORE_BREACH entrant=A intact=2/8",
                "[0006] CORE_BREACH entrant=A intact=0/8",
                "[0006] KILL victim=A killer=B",
            ],
        ),
        # B's core is 249..255 and 0; A's plain core is captured.
        (
            256,
            3,
            "B",
            [
                "[0001] CORE_BREACH entrant=A intact=4/8",
                "[0002] CORE_BREACH entrant=A intact=0/8",
                "[0002] KILL victim=A killer=B",
            ],
        ),
        # A's core is 1021..1023 and 0..4.
        (1024, 62, "A", None),
    ],
)
def test_real_match_wrapped_cores_match_recorded_ownership(
    tmp_path, capsys, monkeypatch, arena, seed, wrapped_entrant, expected_events
):
    monkeypatch.setenv("BYTEFRAY_ROOT", str(tmp_path / "data"))
    replay = tmp_path / "match" / "replay.jsonl"
    assert (
        engine_main(
            [
                "--a-type", "v6_window_scout",
                "--b-type", "v6_practice_hunter",
                "--seed", str(seed),
                "--arena", str(arena),
                "--ticks", "200",
                "--quiet",
                "--replay", str(replay),
            ]
        )
        == 0
    )
    capsys.readouterr()

    tick0 = json.loads(replay.read_text(encoding="utf-8").splitlines()[1])
    base = {agent["id"]: agent["pc"] for agent in tick0["agents"]}[wrapped_entrant]
    assert base + CORE_SIZE > arena, "fixture no longer exercises a wrapped core"
    assert sum(1 for diff in tick0["memory_diffs"] if diff["owner"] == wrapped_entrant) == 2

    lines = _render(replay, capsys)
    oracle = _recorded_core_series(replay, arena)
    for tick, expected in enumerate(oracle):
        cores = ", ".join(f"{entrant}:{intact}/{CORE_SIZE}" for entrant, intact in expected.items())
        assert f"cores={{{cores}}}" in _tick_line(lines, tick), tick
    if expected_events is not None:
        assert _core_events(lines) == expected_events
