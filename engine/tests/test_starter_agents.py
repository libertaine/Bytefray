from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from battle_engine import cli, paths, tournament_cli
from battle_engine.agents import discover_agents, resolve_agent
from battle_engine.starters import (
    STARTER_AGENT_NAMES,
    ensure_starter_agents,
    starter_content_files,
)

from app.services.agent_catalog import AgentCatalog


def _resource_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _starter_source_dir(name: str) -> Path:
    return _resource_root() / "engine" / "src" / "battle_engine" / "data" / "starter_agents" / name


def _expected_starter_files(data_root: Path) -> set[Path]:
    """Every file a starter ships, mapped into the destination catalog.

    The four native VM starters ship only ``agent.yaml``; the Python
    starters (added in v0.6.1) also ship ``agent.py`` -- computed from the
    actual source tree rather than hard-coded, so this stays correct
    regardless of which starters carry how many files.

    Enumerated through ``starter_content_files``, the same helper the
    installer itself uses, so "what a starter ships" has one definition. It
    excludes ``__pycache__``: a source checkout accumulates bytecode under
    the bundled tree whenever a starter runs, and ``pyproject.toml`` already
    excludes it from the wheel, so counting it here would make this
    expectation depend on whether an agent happened to have been imported.
    """

    expected: set[Path] = set()
    for name in STARTER_AGENT_NAMES:
        source_dir = _starter_source_dir(name)
        for source in starter_content_files(source_dir):
            relative = source.relative_to(source_dir.resolve())
            expected.add((data_root / "agents" / name / relative).resolve())
    return expected


def _write_synthetic_roster(resources_root: Path, *, malformed: frozenset[str] = frozenset()) -> None:
    """A minimal, disposable stand-in for the real bundled starter tree.

    Every real starter name (:data:`STARTER_AGENT_NAMES`) gets a valid Python
    agent (manifest and agent.py) -- unless its name is in ``malformed``,
    which gets unparsable JSON in ``agent.yaml`` instead. Used to exercise
    per-starter fault isolation (Phase 3 M2) without ever touching the real
    starter resource tree.
    """

    base = resources_root / "battle_engine" / "data" / "starter_agents"
    for name in STARTER_AGENT_NAMES:
        agent_dir = base / name
        agent_dir.mkdir(parents=True)
        if name in malformed:
            agent_dir.joinpath("agent.yaml").write_text("not json", encoding="utf-8")
        else:
            agent_dir.joinpath("agent.yaml").write_text(
                json.dumps(
                    {
                        "name": name,
                        "kind": "python",
                        "api_version": 2,
                        "entrypoint": "agent.py:create_agent",
                        "version": "1.0",
                    }
                ),
                encoding="utf-8",
            )
            agent_dir.joinpath("agent.py").write_text(
                "from battle_engine.agent_api import ActionKindV2, AgentAction, ProcessDeclaration\n"
                "class Agent:\n"
                "    def reset(self, context): self.arena_size = context.arena_size\n"
                "    def declare_processes(self): return [ProcessDeclaration(id='main', reach=self.arena_size - 1, share=1.0)]\n"
                "    def act(self, obs): return AgentAction(ActionKindV2.MOVE, operand=0)\n"
                "def create_agent(): return Agent()\n",
                encoding="utf-8",
            )


def test_empty_data_root_receives_all_starters_and_creates_agents_directory(tmp_path):
    data_root = tmp_path / "Writable Data With Spaces"

    result = ensure_starter_agents(resource_root=_resource_root(), data_root=data_root)

    expected = _expected_starter_files(data_root)
    assert set(result.installed) == expected
    assert all(path.is_file() for path in expected)
    assert result.errors == ()


def test_existing_starter_and_custom_files_are_never_modified(tmp_path):
    data_root = tmp_path / "data"
    existing = data_root / "agents" / "v6_roaming_reacquirer" / "agent.yaml"
    custom = data_root / "agents" / "my_custom_agent" / "notes.txt"
    existing.parent.mkdir(parents=True)
    custom.parent.mkdir(parents=True)
    existing.write_text("user-owned runner", encoding="utf-8")
    custom.write_text("keep me", encoding="utf-8")

    result = ensure_starter_agents(resource_root=_resource_root(), data_root=data_root)

    assert existing.read_text(encoding="utf-8") == "user-owned runner"
    assert custom.read_text(encoding="utf-8") == "keep me"
    assert existing.resolve() not in result.installed


def test_repeated_initialization_is_idempotent(tmp_path):
    first = ensure_starter_agents(resource_root=_resource_root(), data_root=tmp_path)
    second = ensure_starter_agents(resource_root=_resource_root(), data_root=tmp_path)

    assert len(first.installed) == len(_expected_starter_files(tmp_path))
    assert second.installed == ()


def test_source_resource_lookup_uses_repository_resources(tmp_path):
    result = ensure_starter_agents(data_root=tmp_path)

    assert len(result.installed) == len(_expected_starter_files(tmp_path))


def test_installed_linux_initializes_starters_in_xdg_data_home(
    monkeypatch, tmp_path
):
    xdg_data = tmp_path / "isolated xdg data"
    data_root = paths.installed_data_root(
        {"XDG_DATA_HOME": str(xdg_data), "HOME": str(tmp_path / "unused home")},
        platform="linux",
    )
    monkeypatch.setattr(paths, "get_data_root", lambda environ=None: data_root)
    monkeypatch.setattr("battle_engine.starters.get_data_root", lambda: data_root)

    first = ensure_starter_agents(resource_root=_resource_root())
    second = ensure_starter_agents(resource_root=_resource_root())

    assert set(first.installed) == _expected_starter_files(data_root)
    assert second.installed == ()


def test_frozen_lookup_reads_meipass_and_writes_beside_executable(monkeypatch, tmp_path):
    extraction = tmp_path / "Read Only Extraction"
    packaged_resources = extraction / "battle_engine" / "data" / "starter_agents"
    source_resources = (
        _resource_root() / "engine" / "src" / "battle_engine" / "data" / "starter_agents"
    )
    for name in STARTER_AGENT_NAMES:
        target = packaged_resources / name
        target.mkdir(parents=True)
        target.joinpath("agent.yaml").write_bytes(
            source_resources.joinpath(name, "agent.yaml").read_bytes()
        )
    executable = tmp_path / "Portable Build With Spaces" / "bytefray-agent-designer.exe"
    executable.parent.mkdir()
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(extraction), raising=False)
    monkeypatch.setattr(sys, "executable", str(executable))
    monkeypatch.delenv("BYTEFRAY_ROOT", raising=False)

    result = ensure_starter_agents()

    assert all(path.is_relative_to(executable.parent / "agents") for path in result.installed)
    assert not (extraction / "agents").exists()


def test_missing_resource_set_has_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="Starter-agent resource directory not found"):
        ensure_starter_agents(resource_root=tmp_path / "missing", data_root=tmp_path / "data")


# ---------------------------------------------------------------------------
# Phase 3 M2: malformed-starter fault isolation
# ---------------------------------------------------------------------------


def test_malformed_starter_is_isolated_valid_starters_still_install(tmp_path):
    """One malformed bundled starter is recorded as an error and skipped; it
    must not prevent every other valid starter from installing. This is the
    fault-isolation fix: eagerly validating the whole roster before any
    copying began used to abort the entire bootstrap -- 0/16 starters
    installed -- for a single bad manifest anywhere in the roster."""

    resources = tmp_path / "resources"
    _write_synthetic_roster(resources, malformed=frozenset({"v6_roaming_reacquirer"}))

    result = ensure_starter_agents(resource_root=resources, data_root=tmp_path / "data")

    installed_names = {path.parent.name for path in result.installed}
    assert installed_names == set(STARTER_AGENT_NAMES) - {"v6_roaming_reacquirer"}
    assert not (tmp_path / "data" / "agents" / "v6_roaming_reacquirer").exists()
    assert len(result.errors) == 1
    assert result.errors[0].name == "v6_roaming_reacquirer"
    assert "malformed manifest" in result.errors[0].message


def test_existing_unrelated_agent_untouched_when_a_starter_is_malformed(tmp_path):
    resources = tmp_path / "resources"
    _write_synthetic_roster(resources, malformed=frozenset({"v6_roaming_reacquirer"}))
    data_root = tmp_path / "data"
    custom = data_root / "agents" / "my_custom_agent" / "notes.txt"
    custom.parent.mkdir(parents=True)
    custom.write_text("keep me", encoding="utf-8")

    ensure_starter_agents(resource_root=resources, data_root=data_root)

    assert custom.read_text(encoding="utf-8") == "keep me"


def test_requesting_malformed_starter_after_partial_bootstrap_fails_clearly(tmp_path):
    """The malformed starter itself stays unusable: it was never installed,
    so resolving it by name fails the same clear way any unknown agent
    name does -- fail-closed, never a silent fallback."""

    resources = tmp_path / "resources"
    _write_synthetic_roster(resources, malformed=frozenset({"v6_roaming_reacquirer"}))
    data_root = tmp_path / "data"

    ensure_starter_agents(resource_root=resources, data_root=data_root)

    with pytest.raises(SystemExit, match="Unknown agent 'v6_roaming_reacquirer'"):
        resolve_agent(data_root, "v6_roaming_reacquirer")


def test_unrelated_match_proceeds_despite_unused_malformed_starter(monkeypatch, tmp_path, capsys):
    """Product-path control for ``bytefray run``: a malformed bundled
    starter the requested match never references must not block it."""

    resources = tmp_path / "resources"
    _write_synthetic_roster(resources, malformed=frozenset({"v6_watchful_keeper"}))
    data_root = tmp_path / "data"
    monkeypatch.setattr("battle_engine.starters.get_resource_root", lambda: resources)
    monkeypatch.setenv("BYTEFRAY_ROOT", str(data_root))
    monkeypatch.chdir(tmp_path)

    result = cli.main(
        [
            "--a-type", "v6_window_scout",
            "--b-type", "v6_roaming_reacquirer",
            "--ticks", "2",
            "--replay", str(data_root / "runs" / "unrelated-match.jsonl"),
            "--quiet",
        ]
    )

    assert result == 0
    assert (data_root / "runs" / "unrelated-match.jsonl").is_file()
    assert "v6_watchful_keeper" in capsys.readouterr().err


def test_agents_list_warns_but_does_not_fail_on_malformed_starter(monkeypatch, tmp_path, capsys):
    """Product-path control for ``bytefray agents --list``: the malformed
    starter is reported, valid starters are still discovered, exit is 0."""

    resources = tmp_path / "resources"
    _write_synthetic_roster(resources, malformed=frozenset({"v6_watchful_keeper"}))
    data_root = tmp_path / "data"
    monkeypatch.setattr("battle_engine.starters.get_resource_root", lambda: resources)
    monkeypatch.setenv("BYTEFRAY_ROOT", str(data_root))

    result = cli.main(["--list-agents"])

    assert result == 0
    captured = capsys.readouterr()
    assert "v6_watchful_keeper" in captured.err
    assert "v6_roaming_reacquirer" in captured.out


def test_tournament_proceeds_despite_unused_malformed_starter(monkeypatch, tmp_path, capsys):
    """Product-path control for ``bytefray tournament``: same contract as
    ``bytefray run`` -- an unused malformed starter must not block it."""

    resources = tmp_path / "resources"
    _write_synthetic_roster(resources, malformed=frozenset({"v6_watchful_keeper"}))
    data_root = tmp_path / "data"
    monkeypatch.setattr("battle_engine.starters.get_resource_root", lambda: resources)
    monkeypatch.setenv("BYTEFRAY_ROOT", str(data_root))
    monkeypatch.chdir(tmp_path)

    result = tournament_cli.main(
        [
            "v6_window_scout", "v6_roaming_reacquirer",
            "--rounds", "1",
            "--ticks", "3",
            "--quota", "8",
            "--quiet",
        ]
    )

    assert result == 0
    assert "v6_watchful_keeper" in capsys.readouterr().err


def test_every_starter_parses_and_designer_catalog_discovers_it(tmp_path):
    result = ensure_starter_agents(resource_root=_resource_root(), data_root=tmp_path)
    assert result.errors == ()

    specs = discover_agents(tmp_path)
    rows = AgentCatalog(tmp_path).list_agents()

    assert set(specs) == set(STARTER_AGENT_NAMES)
    assert {row.meta["name"] for row in rows} == set(STARTER_AGENT_NAMES)


    newcomers = {
        "v6_mirage_weaver": "Mirage Weaver",
        "v6_pyre_berserker": "Pyre Berserker",
        "v6_lattice_architect": "Lattice Architect",
        "r0n_kudzu": "Kudzu",
        "r0n_mirage": "Mirage",
        "r0n_riposte": "Riposte",
    }
    by_id = {row.agent_id: row for row in rows}
    assert len(rows) == 10
    for name, display in newcomers.items():
        assert specs[name].display == by_id[name].name == display
        assert specs[name].parameter_schema == by_id[name].parameter_schema
    assert specs["r0n_mirage"].version == "0.1.1"


def test_all_ten_starters_can_enter_a_product_tournament(monkeypatch, tmp_path):
    monkeypatch.setenv("BYTEFRAY_ROOT", str(tmp_path / "data"))
    output = tmp_path / "tournament"

    result = tournament_cli.main([
        *STARTER_AGENT_NAMES, "--ticks", "2", "--output", str(output), "--quiet"
    ])

    assert result == 0
    record = json.loads((output / "tournament.json").read_text(encoding="utf-8"))
    assert len(record["matches"]) == 45
    assert {match["status"] for match in record["matches"]} == {"completed"}
    assert {name for match in record["matches"] for name in match["entrant_ids"]} == set(
        STARTER_AGENT_NAMES
    )


def test_manifest_only_starters_run_with_existing_builtin_implementations(
    monkeypatch, tmp_path
):
    ensure_starter_agents(resource_root=_resource_root(), data_root=tmp_path)
    monkeypatch.setenv("BYTEFRAY_ROOT", str(tmp_path))
    monkeypatch.chdir(tmp_path)

    result = cli.main(
        [
            "--a-type", "v6_window_scout",
            "--b-type", "v6_roaming_reacquirer",
            "--ticks", "2",
            "--replay", str(tmp_path / "runs" / "starter-match.jsonl"),
            "--quiet",
        ]
    )

    assert result == 0
    assert (tmp_path / "runs" / "starter-match.jsonl").is_file()
