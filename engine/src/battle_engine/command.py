"""Primary ``bytefray`` command dispatcher."""

from __future__ import annotations

import argparse
import importlib
import os
import sys
from collections.abc import Mapping, Sequence

COMMANDS = ("run", "tournament", "replay", "design", "agents", "spectator")

def _version_string() -> str:
    from battle_engine.project_info import get_project_info

    info = get_project_info()
    return (
        f"{info.project_name} {info.display_version}, "
        f"Agent API v{info.agent_api_version}, "
        f"result schema v{info.result_schema_version}, "
        f"replay schema v{info.replay_schema_version}, "
        f"Python {info.python_version}"
    )


def _parser() -> argparse.ArgumentParser:
    from battle_engine.ruleset_names import ACTIVE_SENSING_DISPLAY_NAME

    parser = argparse.ArgumentParser(
        prog="bytefray",
        description="Bytefray engine, replay, designer, and agent tools.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=_version_string(),
        help="show the installed Bytefray version and active API/schema versions and exit",
    )
    subcommands = parser.add_subparsers(dest="command")
    subcommands.add_parser(
        "run", add_help=False, help="run a native Bytefray match"
    )
    subcommands.add_parser(
        "tournament", add_help=False, help="run or resume a native round-robin tournament"
    )
    subcommands.add_parser(
        "replay", add_help=False, help="play a replay using headless or Pygame output"
    )
    subcommands.add_parser(
        "design", add_help=False, help="open the optional PySide6 agent designer"
    )
    subcommands.add_parser(
        "agents",
        add_help=False,
        help="create, validate, test, evaluate, inspect, and manage agents",
    )
    subcommands.add_parser(
        "spectator",
        add_help=False,
        help=f"verify an {ACTIVE_SENSING_DISPLAY_NAME} match and export it for Bytefray Spectator",
    )
    return parser


def _simple_help(
    command: str,
    description: str,
    *,
    raw: bool = False,
) -> int:
    kwargs: dict[str, object] = {"prog": f"bytefray {command}", "description": description}
    if raw:
        kwargs["formatter_class"] = argparse.RawDescriptionHelpFormatter
    parser = argparse.ArgumentParser(**kwargs)  # type: ignore[arg-type]
    parser.print_help()
    return 0


def _design(argv: list[str]) -> int:
    if argv == ["--help"] or argv == ["-h"]:
        return _simple_help(
            "design",
            "Open the optional PySide6 agent designer. Install with: "
            "pip install 'bytefray[designer]'",
        )
    if argv:
        parser = argparse.ArgumentParser(prog="bytefray design", add_help=False)
        parser.error(f"unrecognized arguments: {' '.join(argv)}")
    try:
        module = importlib.import_module("app.agent_designer")
    except ModuleNotFoundError as exc:
        if exc.name and (exc.name == "PySide6" or exc.name.startswith("PySide6.")):
            print(
                "bytefray design requires the optional designer dependencies; "
                "install with: pip install 'bytefray[designer]'",
                file=sys.stderr,
            )
            return 2
        raise
    return int(module.main())


#: Agent commands that resolve agent ids, and so must see the bundled starters
#: even as the very first command in a fresh data folder (6.0.0-alpha.1).
_SEEDING_AGENT_COMMANDS = ("validate", "test", "evaluate")


def _names_a_bundled_starter(arguments: list[str]) -> bool:
    """True when the arguments name a bundled starter (also inside a comma list),
    so seeding happens only when it is needed and never for --help."""

    from battle_engine.starters import STARTER_AGENT_NAMES

    if {"-h", "--help"} & set(arguments):
        return False
    names = {name for argument in arguments for name in argument.split(",")}
    return bool(names & set(STARTER_AGENT_NAMES))


def _seed_starter_agents() -> int | None:
    """Install the bundled starters, as ``bytefray agents`` and ``run`` already do.

    Non-destructive: existing user files always win. Returns an exit code only
    when the starters cannot be initialized at all."""

    from battle_engine.paths import get_data_root
    from battle_engine.starters import describe_bootstrap_errors, ensure_starter_agents

    try:
        bootstrap = ensure_starter_agents(data_root=get_data_root())
    except (FileNotFoundError, OSError) as exc:
        print(f"ERROR: Could not initialize starter agents: {exc}", file=sys.stderr)
        return 2
    warning = describe_bootstrap_errors(bootstrap)
    if warning:
        print(f"WARNING: {warning}", file=sys.stderr)
    return None


def _agents(argv: list[str]) -> int:
    if argv and argv[0] in _SEEDING_AGENT_COMMANDS and _names_a_bundled_starter(argv[1:]):
        failed = _seed_starter_agents()
        if failed is not None:
            return failed
    if argv and argv[0] == "create":
        from battle_engine.agent_scaffold import main as scaffold_main

        return scaffold_main(argv[1:])
    if argv and argv[0] == "validate":
        from battle_engine.agent_validation import main as validate_main

        return validate_main(argv[1:])
    if argv and argv[0] == "test":
        from battle_engine.agent_test import main as test_main

        return test_main(argv[1:])
    if argv and argv[0] == "evaluate":
        from battle_engine.evaluation_cli import main as evaluate_main

        return evaluate_main(argv[1:])
    if argv and argv[0] == "evaluations":
        from battle_engine.evaluation_history.cli import main as evaluations_main

        return evaluations_main(argv[1:])
    if argv and argv[0] == "evaluation-presets":
        from battle_engine.evaluation_presets import main as evaluation_presets_main

        return evaluation_presets_main(argv[1:])
    if argv and argv[0] == "revisions":
        from battle_engine.agent_revisions_cli import main as revisions_main

        return revisions_main(argv[1:])
    if argv and argv[0] == "export":
        from battle_engine.agent_package_cli import export_main

        return export_main(argv[1:])
    if argv and argv[0] == "import":
        from battle_engine.agent_package_cli import import_main

        return import_main(argv[1:])
    if argv and argv[0] == "package":
        from battle_engine.agent_package_cli import package_main

        return package_main(argv[1:])
    if argv and argv[0] == "inspect":
        from battle_engine.agent_inspect import inspect_main

        return inspect_main(argv[1:])
    if argv and argv[0] == "diverge":
        from battle_engine.agent_inspect import diverge_main

        return diverge_main(argv[1:])
    if argv and argv[0] == "_worker":
        # Internal, undocumented: a hidden supervised-execution worker
        # subprocess (docs/specs/agent_lab.md §6), reached only by
        # battle_engine.agent_worker.AgentWorkerHandle spawning another
        # invocation of this same executable. Never invoked directly by a
        # user and deliberately omitted from --help text.
        from battle_engine.agent_worker import main as worker_main

        return worker_main(argv[1:])
    if argv and argv[0] == "_evaluation_worker":
        # Internal, undocumented: a hidden parallel-evaluation-cell worker
        # subprocess (v1.6 Phase 2, docs/V1_6_PHASE2_PARALLEL_EVALUATION.md),
        # reached only by battle_engine.evaluation_worker.
        # EvaluationCellWorkerHandle spawning another invocation of this
        # same executable. Never invoked directly by a user and
        # deliberately omitted from --help text.
        from battle_engine.evaluation_worker import main as evaluation_worker_main

        return evaluation_worker_main(argv[1:])
    if argv == ["--help"] or argv == ["-h"]:
        return _simple_help(
            "agents",
            "Manage, develop, debug, and evaluate Agent API v2 Python agents.\n\n"
            "Run 'bytefray agents' with no subcommand to list discovered agents.\n\n"
            "Authoring & validation:\n"
            "  agents create <agent-id>           Scaffold a new Python agent package\n"
            "  agents validate <agent-id>         Dry-run lifecycle and manifest checks\n"
            "  agents test <agent-id>             Run a short development match with trace\n\n"
            "Debugging:\n"
            "  agents inspect <run-dir>           Inspect actions, sensing, and failures in a trace\n"
            "  agents diverge <run-a> <run-b>     Find the first tick two traces disagree\n\n"
            "Competitive evaluation:\n"
            "  agents evaluate <candidate-id>     Run a deterministic evaluation matrix\n"
            "  agents evaluation-presets list|show|validate\n"
            "                                     Inspect reusable evaluation presets\n"
            "  agents evaluations list|show|compare\n"
            "                                     Browse, verify, and compare saved evaluations\n\n"
            "Revisions & sharing:\n"
            "  agents revisions list|show|restore Inspect or restore archived agent revisions\n"
            "  agents export <agent-id>           Package an agent into a .bytefray-agent file\n"
            "  agents package show <file>         Inspect a package without executing it\n"
            "  agents import <file>               Import a packaged agent into this catalog\n\n"
            "Run 'bytefray agents <subcommand> --help' for subcommand options.",
            raw=True,
        )
    if argv:
        parser = argparse.ArgumentParser(prog="bytefray agents", add_help=False)
        parser.error(f"unrecognized arguments: {' '.join(argv)}")
    from battle_engine.cli import main as engine_main

    return engine_main(["--list-agents"])


def _tournament(argv: list[str]) -> int:
    from battle_engine.tournament_cli import main as tournament_main

    return tournament_main(argv)


def _configure_output_streams(environ: Mapping[str, str] | None = None) -> None:
    """Apply ``PYTHONIOENCODING``, and escape rather than crash on unencodable text.

    On Windows a redirected stdout/stderr uses the ANSI code page (cp1252), which
    cannot encode many folder names (Greek, Cyrillic, CJK), and an installed
    Bytefray keeps its data under the user's profile folder. Designer reads every
    child command's output through a pipe as UTF-8 and sets
    ``PYTHONIOENCODING=utf-8`` for it, which a source checkout's interpreter
    applies itself. A frozen Bytefray's embedded interpreter ignores PYTHON*
    variables, so the same setting is applied here; then a printed path reaches
    Designer intact (it parses ``agents test``'s ``replay:`` line, for example).
    Without the variable, unencodable characters are escaped instead, so printing
    a path never ends a command that has already done its work.
    """
    values = os.environ if environ is None else environ
    encoding, _, errors = values.get("PYTHONIOENCODING", "").partition(":")
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            if encoding.strip():
                reconfigure(encoding=encoding.strip(), errors=errors.strip() or "backslashreplace")
                continue
        except LookupError:
            pass  # an unknown encoding name: keep the stream's own encoding
        reconfigure(errors="backslashreplace")


def main(argv: Sequence[str] | None = None) -> int:
    _configure_output_streams()
    arguments = list(sys.argv[1:] if argv is None else argv)
    parser = _parser()
    namespace, remainder = parser.parse_known_args(arguments)
    if namespace.command is None:
        if remainder:
            parser.error(f"unrecognized arguments: {' '.join(remainder)}")
        parser.print_help()
        return 0

    if namespace.command == "run":
        from battle_engine.cli import main as engine_main

        return engine_main(remainder)
    if namespace.command == "tournament":
        return _tournament(remainder)
    if namespace.command == "replay":
        from battle_client.cli import main as replay_main

        return replay_main(remainder)
    if namespace.command == "design":
        return _design(remainder)
    if namespace.command == "agents":
        return _agents(remainder)
    if namespace.command == "spectator":
        # Lazy, like ``replay``: the exporter needs battle_client's verified
        # sensing projection, which the engine package never imports eagerly.
        from battle_client.spectator_export import main as spectator_main

        return spectator_main(remainder)
    parser.error(f"unknown command: {namespace.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
