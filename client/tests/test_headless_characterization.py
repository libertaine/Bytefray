from __future__ import annotations

import json

from battle_client.cli import main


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
