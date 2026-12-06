# app/agent_designer.py
from __future__ import annotations

import codecs
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from battle_engine.agent_evaluation import (
    ORIENTATION_CANDIDATE_FIRST,
    ORIENTATION_OPPONENT_FIRST,
)
from battle_engine.agent_package import (
    PACKAGE_EXTENSION,
    AgentPackageError,
    PackageImportConflictError,
    export_agent,
    import_package,
    inspect_package,
)
from battle_engine.evaluation_cli import recorded_rerun_arguments
from battle_engine.evaluation_history import ArtifactReadError
from battle_engine.evaluation_reproduction import recorded_cell_archives
from battle_engine.launchers import (
    build_agents_command,
    build_designer_match_arguments,
    build_match_command,
)
from battle_engine.paths import canonical_replay_directory, get_branding_icon_path, get_data_root
from battle_engine.project_info import get_project_info
from battle_engine.replay_integrity import ResultReplayRequest, preflight_result_replay
from battle_engine.starters import (
    PRACTICE_OPPONENT_NAME,
    describe_bootstrap_errors,
    describe_starter_refresh,
    ensure_starter_agents,
)
from PySide6.QtCore import QProcess, QProcessEnvironment, Qt, QTimer, QUrl, Slot
from PySide6.QtGui import QAction, QDesktopServices, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QInputDialog,
    QMainWindow,
    QMessageBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.services.agent_catalog import AgentCatalog, AgentRow
from app.services.agent_workflows import (
    build_development_test_presentation,
    build_validation_presentation,
)
from app.services.designer_workflows import (
    EVALUATION_MODE_PAIRWISE,
    DesignerEvaluationPlan,
    DesignerValidationError,
    build_designer_evaluate_command,
    build_designer_evaluate_command_from_plan,
    build_designer_evaluation_plan,
    build_designer_tournament_command,
    designer_trace_path,
    match_artifact_paths,
    new_match_run_directory,
    read_evaluation_presentation,
    read_match_presentation,
    read_tournament_presentation,
    validate_entrant_parameters,
    validate_homogeneous,
)
from app.services.engine import open_pygame_client_direct
from app.services.replay_integrity import replay_failure_message, result_replay_request
from app.services.ruleset_options import (
    DESIGNER_RULESET_ID,
    validate_designer_agent_rows,
)
from app.services.tournament_results import (
    describe_tournament_not_run,
    new_tournament_output_directory,
    read_tournament_results,
    tournament_state_signature,
)
from app.views.advanced import AdvancedPanel
from app.views.agent_package import (
    PackageDetailsDialog,
    format_export_result_text,
    format_import_result_text,
    format_package_inspection_text,
)
from app.views.development import AgentDevelopmentPanel, NewAgentDialog
from app.views.evaluation import EvaluationDialog, EvaluationResultsDialog
from app.views.evaluation_history import EvaluationHistoryDialog
from app.views.replay_history import ReplayHistoryWindow
from app.views.simple import SimplePanel
from app.views.tournament import (
    TournamentDialog,
    TournamentHistoryDialog,
    TournamentResultsDialog,
)
from app.widgets.designer_presentation import DesignerIdentityHeader
from app.widgets.spectator_launch import SpectatorLaunchController


def _resolve_data_root() -> Path:
    """Compatibility wrapper for the shared writable data-root resolver."""
    return get_data_root()


class AgentDesigner(QMainWindow):
    """Main window combining Simple and Advanced tabs."""
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Bytefray – Agent Designer")

        # Build data_root and shared catalog
        data_root = _resolve_data_root()
        # What the starter refresh did, or deliberately declined to do (V5
        # Alpha 1 Phase E0). Held until the panels exist and then written to
        # the Advanced engine log rather than raised as a dialog: an upgraded
        # catalog is normal, and a customized starter is a standing condition
        # that would otherwise interrupt every single launch.
        self._starter_refresh_notice: str | None = None
        try:
            bootstrap = ensure_starter_agents(data_root=data_root)
        except (FileNotFoundError, OSError) as exc:
            QMessageBox.critical(
                self,
                "Starter Agents Unavailable",
                f"Bytefray could not initialize its starter agents.\n\n{exc}",
            )
        else:
            warning = describe_bootstrap_errors(bootstrap)
            if warning:
                QMessageBox.warning(self, "Some Starter Agents Unavailable", warning)
            self._starter_refresh_notice = describe_starter_refresh(bootstrap)
        self.data_root = data_root            # <-- keep for later
        self._proc = None                         # <-- init process handle
        self._last_replay = None                  # <-- init replay capture
        self._last_result_path = None
        self._result_path = None
        self._tournament_output = None
        self._tournament_state_before = None
        self._tournament_stderr = ""
        self._evaluation_output = None
        self._evaluation_ticks = None
        self._active_workflow = "match"
        self._validate_agent_id = None
        self._validate_stdout = ""
        self._validate_stderr = ""
        self._test_agent_id = None
        self._test_stdout = ""
        self._test_stderr = ""
        self.catalog = AgentCatalog(data_root)
        # Single modeless Replay History browser. One index, one worker
        # thread, one window: reopening raises the existing one rather than
        # starting a second background scan over the same run tree.
        self._replay_history: ReplayHistoryWindow | None = None
        # Bytefray Spectator, preferred for supported V6 alpha1 matches when
        # installed or configured (app/services/spectator_viewer.py); every
        # other match keeps the Pygame viewer. Its export runs in a child
        # process, never on this GUI thread.
        self._spectator = SpectatorLaunchController(data_root, self, self._open_pygame_result_replay)
        self._spectator.log.connect(self._append_spectator_log)

        # Tabs + panels
        self.tabs = QTabWidget(self)
        self.tabs.setAccessibleName("Designer workspace")

        try:
            self.simple = SimplePanel(catalog=self.catalog)
            # reacts to 'Refresh Agents' in Simple tab
            self.simple.refreshAgentsRequested.connect(self.refresh_agents)
            self.simple.runRequested.connect(self._on_simple_run)
            self.simple.stopRequested.connect(self._on_stop_run)
            self.simple.openReplayRequested.connect(self._on_open_replay)
            self.tabs.addTab(self.simple, "Simple")
            # default log target so finish/stop never hit AttributeError
            self._log_target = self.simple
        except Exception as e:
            QMessageBox.critical(self, "Simple Panel Error", str(e))

        try:
            self.advanced = AdvancedPanel(catalog=self.catalog, data_root=data_root)
            # reacts to 'Refresh Agents' in Advanced tab
            self.advanced.refreshAgentsRequested.connect(self.refresh_agents)
            self.advanced.runRequested.connect(self._on_advanced_run)
            self.advanced.stopRequested.connect(self._on_stop_run)
            self.advanced.openReplayRequested.connect(self._on_open_replay)
            self.tabs.addTab(self.advanced, "Advanced")
        except Exception as e:
            QMessageBox.warning(
                self,
                "Advanced Panel Unavailable",
                f"Failed to initialize Advanced panel with data_root={data_root}\n\n{e}",
            )

        try:
            self.development = AgentDevelopmentPanel(catalog=self.catalog)
            self.development.refreshAgentsRequested.connect(self.refresh_agents)
            self.development.newAgentRequested.connect(self._on_new_agent)
            self.development.openFolderRequested.connect(self._on_open_agent_folder)
            self.development.exportAgentRequested.connect(self._on_export_agent)
            self.development.validateRequested.connect(self._on_validate_agent)
            self.development.testRequested.connect(self._on_test_agent)
            self.development.openTestReplayRequested.connect(self._on_open_test_replay)
            self.development.inspectTraceRequested.connect(self._on_inspect_trace)
            self.development.evaluateRequested.connect(self._on_evaluate)
            self.development.sourceRevisionChanged.connect(self.advanced._mark_earlier_result)
            self.tabs.addTab(self.development, "Agent Development")
        except Exception as e:
            QMessageBox.warning(
                self,
                "Agent Development Panel Unavailable",
                f"Failed to initialize Agent Development panel with data_root={data_root}\n\n{e}",
            )

        central = QWidget(self)
        central_layout = QVBoxLayout(central)
        central_layout.setContentsMargins(8, 8, 8, 8)
        central_layout.setSpacing(8)
        self.identityHeader = DesignerIdentityHeader(central)
        central_layout.addWidget(self.identityHeader)
        central_layout.addWidget(self.tabs, 1)
        self.setCentralWidget(central)
        self._build_menus()
        self.resize(1000, 720)

        # Initial population of agent lists
        self.refresh_agents()

        if self._starter_refresh_notice is not None:
            advanced = getattr(self, "advanced", None)
            if advanced is not None:
                for line in self._starter_refresh_notice.splitlines():
                    advanced.appendLog(f"[Starters] {line}")

    def _build_menus(self) -> None:
        file_menu = self.menuBar().addMenu("File")
        # V5 Alpha 1 Phase 1/2: tooltips must be enabled on the menu so that
        # "Open Last Output Folder"'s explanatory hover tip is discoverable.
        file_menu.setToolTipsVisible(True)
        file_menu.addAction("Import Agent Package…", self._on_import_agent_package)
        file_menu.addAction("Inspect Agent Package…", self._on_inspect_agent_package)
        self.exportAgentPackageAction = file_menu.addAction(
            "Export Agent Package…", self._on_export_agent_package
        )
        file_menu.addSeparator()
        self.openOutputFolderAction = file_menu.addAction(
            "Open Last Output Folder", self._on_open_output_folder
        )
        # Wording matches _on_open_output_folder's actual fallback chain
        # exactly (never "tournament/evaluation/replay output" in general,
        # which the implementation does not guarantee): a tournament's
        # output folder takes priority for the rest of this session once
        # any tournament has run, even over a later single match -- it is
        # not simply "whichever happened most recently" -- and only falls
        # back to this installation's runs folder before either has run.
        self.openOutputFolderAction.setToolTip(
            "Opens this session's tournament output folder, if you have run a "
            "tournament (Tools > Run Tournament…) -- this takes priority even "
            "over a single match run afterward. Otherwise opens the folder "
            "from your last single match (Simple/Advanced > Run Match). "
            "Before either has run, opens this installation's runs folder."
        )
        file_menu.addSeparator()
        self.exitAction = file_menu.addAction("Exit", self.close)
        self.exitAction.setShortcut(QKeySequence.StandardKey.Quit)
        self.exitAction.setMenuRole(QAction.MenuRole.QuitRole)

        tools = self.menuBar().addMenu("Tools")
        tools.setToolTipsVisible(True)
        tools.addAction("Run Tournament…", self._on_tournament)

        history_menu = self.menuBar().addMenu("History")
        history_menu.addAction("Replay History…", self._on_replay_history)
        history_menu.addAction("Tournament History…", self._on_tournament_history)
        history_menu.addAction("Evaluation History…", self._on_evaluation_history)

        help_menu = self.menuBar().addMenu("Help")
        about_action = help_menu.addAction("About Bytefray", self._on_about)
        about_action.setMenuRole(QAction.MenuRole.AboutRole)

    @Slot()
    def refresh_agents(self, *, select: str | None = None) -> None:
        """Repopulate agent dropdowns in every panel from the shared catalog.

        This is the single centralized catalog-refresh entry point: every
        panel's combo is repopulated from one fresh ``list_agents()`` call,
        preserving each combo's own current selection where still present.
        ``select`` additionally selects a specific agent in the Agent
        Development tab afterward (used after a successful "New Agent").
        """
        try:
            rows = self.catalog.list_agents()  # returns list of AgentRow
            if hasattr(self, "simple"):
                self.simple.setAgents(rows)
            if hasattr(self, "advanced"):
                self.advanced.setAgents(rows)
            if hasattr(self, "development"):
                self.development.setAgents(rows)
                if select:
                    self.development.selectAgent(select)
        except Exception as e:
            QMessageBox.warning(self, "Agent Load Failed", str(e))

    def _cfgget(self, obj, *names, default=None):
        for n in names:
            if hasattr(obj, n):
                return getattr(obj, n)
            if isinstance(obj, dict) and n in obj:
                return obj[n]
        return default

    @staticmethod
    def _resolve_agent_row(
        rows: Sequence[AgentRow], identifier: str | None
    ) -> AgentRow | None:
        """Resolve a combo value by canonical discovery id.

        Agent selectors store ``AgentRow.agent_id`` under ``Qt.UserRole``;
        ``row.name`` is only the human-facing display label.  Legacy rows
        without an explicit id still use their name as the canonical value.
        A unique display-name fallback preserves older direct callers, but
        ambiguous duplicate displays deliberately fail closed.
        """
        if not identifier:
            return None
        canonical_matches = [
            row for row in rows if (row.agent_id or row.name) == identifier
        ]
        if len(canonical_matches) == 1:
            return canonical_matches[0]
        if canonical_matches:
            return None
        display_matches = [row for row in rows if row.name == identifier]
        return display_matches[0] if len(display_matches) == 1 else None

    # ------------------------------------------------------------------
    # QProcess lifecycle
    # ------------------------------------------------------------------
    def _dispose_process(self) -> None:
        """Detach and schedule cleanup of the current process, if any.

        Disconnecting a process's signals before killing/replacing it means
        a 'finished'/'errorOccurred' notification that the OS delivers
        *after* this call (the child's actual exit is always asynchronous
        relative to a kill() request) can no longer reach any slot -- this
        removes the stale-signal race at its source, rather than only
        detecting it after the fact. The per-signal handlers below also
        verify the emitting process is still the active one, as a second,
        independent safety net in case a future connection is ever added
        without going through this method.
        """
        proc = self._proc
        if proc is None:
            return
        for signal in (
            proc.finished,
            proc.errorOccurred,
            proc.readyReadStandardOutput,
            proc.readyReadStandardError,
        ):
            try:
                signal.disconnect()
            except (RuntimeError, TypeError):
                pass  # Nothing was connected, or the object is already gone.
        if proc.state() != QProcess.NotRunning:
            proc.kill()
        proc.deleteLater()
        self._proc = None

    def _start_process(
        self, command: list[str], env: QProcessEnvironment, working_directory: Path, *, label: str
    ) -> QProcess:
        """Build, wire, and start a fresh QProcess, replacing any prior one.

        Every signal connection closes over ``proc`` explicitly (rather than
        reading ``self._proc`` from inside the handler) so a handler can
        reliably tell whether it is still hearing from the currently active
        process, independent of Qt's ``sender()`` tracking.
        """
        self._dispose_process()
        # Output is read as UTF-8 (_pipe_proc_output), and some of it is parsed
        # (agents test's replay: line), so ask the child to write UTF-8: a data
        # root under a non-Latin profile name must survive the pipe intact.
        # battle_engine.command applies this in frozen builds too.
        env.insert("PYTHONIOENCODING", "utf-8")
        proc = QProcess(self)
        proc.setProcessEnvironment(env)
        proc.setWorkingDirectory(str(working_directory))
        proc.setProgram(command[0])
        proc.setArguments(command[1:])
        proc.readyReadStandardOutput.connect(lambda p=proc: self._pipe_proc_output(p))
        proc.readyReadStandardError.connect(lambda p=proc: self._pipe_proc_output(p))
        proc.finished.connect(lambda code, status, p=proc: self._on_proc_finished(p, code, status))
        proc.errorOccurred.connect(
            lambda error, p=proc: self._on_proc_error(p, label, command[0], error)
        )
        self._proc = proc
        return proc

    def _on_advanced_run(self, cfg):
        # make sure Advanced tab gets log output immediately
        self._log_target = self.advanced

        # Accept multiple possible field names from the Advanced panel
        a_name = self._cfgget(cfg, "a_type", "aType", "a", "agentA", "a_kind", "aName")
        b_name = self._cfgget(cfg, "b_type", "bType", "b", "agentB", "b_kind", "bName")
        c_name = self._cfgget(cfg, "c_type", "cType", "c", "agentC", "c_kind", "cName")
        arena  = self._cfgget(cfg, "arena", "map_size", "board", default=256)
        ticks  = self._cfgget(cfg, "ticks", "steps", "frames", default=200)

        # optional weights / seed
        alive_w = self._cfgget(cfg, "alive_w", "aliveW", "aliveWeight")
        kill_w  = self._cfgget(cfg, "kill_w",  "killW",  "killWeight")
        terr_w  = self._cfgget(cfg, "territory_w", "territoryW", "territoryWeight")
        bucket  = self._cfgget(cfg, "territory_bucket", "territoryBucket")
        seed    = self._cfgget(cfg, "seed", "rng_seed")

        # Resolve the exact discovery ids emitted by the shared agent combos.
        rows = self.catalog.list_agents()
        rowA = self._resolve_agent_row(rows, a_name)
        rowB = self._resolve_agent_row(rows, b_name)
        if not rowA or not rowB:
            self.advanced.appendLog(f"[RunMatch] could not resolve agents: A='{a_name}' B='{b_name}'\n")
            return
        rowC = self._resolve_agent_row(rows, c_name) if c_name else None
        if c_name and not rowC:
            self.advanced.appendLog(f"[RunMatch] could not resolve agents: C='{c_name}'\n")
            return
        roster_rows = (rowA, rowB) + ((rowC,) if rowC else ())
        try:
            validate_homogeneous(roster_rows)
            validate_designer_agent_rows(roster_rows)
            # V5 Alpha 1 Phase E1: the authoritative pre-launch parameter
            # gate, at the one place every Advanced match is actually
            # started. The panel already blocks Run on the same canonical
            # resolver, but a RunConfig can also arrive programmatically, and
            # no route into a match may start a subprocess that is only going
            # to fail once the agent is imported. Non-v2 agents are
            # deliberately not checked here -- they never receive resolved
            # parameters, and cli.py warns about and ignores whatever is
            # supplied, which is the behaviour the Designer has always had.
            for slot, row, params in (
                ("A", rowA, self._cfgget(cfg, "a_params", "aParams")),
                ("B", rowB, self._cfgget(cfg, "b_params", "bParams")),
                ("C", rowC, self._cfgget(cfg, "c_params", "cParams")),
            ):
                if row is not None:
                    validate_entrant_parameters(row, params, slot=slot)
        except (DesignerValidationError, ValueError) as exc:
            self.advanced.appendLog(f"[RunMatch] {exc}\n")
            QMessageBox.warning(self, "Unsupported Match", str(exc))
            return

        a_type = rowA.agent_id or (rowA.meta.get("name") if isinstance(getattr(rowA, "meta", None), dict) else None) or Path(rowA.path).name or a_name
        b_type = rowB.agent_id or (rowB.meta.get("name") if isinstance(getattr(rowB, "meta", None), dict) else None) or Path(rowB.path).name or b_name
        c_type = None
        if rowC:
            c_type = rowC.agent_id or (rowC.meta.get("name") if isinstance(getattr(rowC, "meta", None), dict) else None) or Path(rowC.path).name or c_name

        run_directory = new_match_run_directory(self.data_root)
        result_path, replay_path = match_artifact_paths(run_directory / "replay.jsonl")
        match_arguments = build_designer_match_arguments(
            ticks=ticks,
            arena=arena,
            a_type=a_type,
            b_type=b_type,
            ruleset_id=DESIGNER_RULESET_ID,
            c_type=c_type,
            alive_w=alive_w,
            kill_w=kill_w,
            territory_w=terr_w,
            territory_bucket=bucket,
            seed=seed,
        )
        match_arguments.extend(("--replay", str(replay_path)))
        match_arguments.extend(("--trace", str(designer_trace_path(replay_path))))
        try:
            command = build_match_command(match_arguments)
        except FileNotFoundError as exc:
            self.advanced.appendLog(f"[RunMatch] {exc}\n")
            return

        # disable controls; set log target (again, just to be explicit)
        self.simple.setBusy(True)
        self.advanced.setBusy(True)
        if hasattr(self, "development"):
            self.development.setBusy(True)
        self._log_target = self.advanced
        self._result_path = result_path
        self._active_workflow = "match"

        # child env
        env = QProcessEnvironment.systemEnvironment()
        root = self.data_root
        eng = str(root / "engine" / "src")
        cli = str(root / "client" / "src")
        sep = ";" if sys.platform == "win32" else ":"
        existing = env.value("PYTHONPATH") or ""
        env.insert("PYTHONPATH", eng + sep + cli + (sep + existing if existing else ""))
        env.insert("BYTEFRAY_AGENTS_DIR", str(root / "agents"))
        # Force the child to resolve the identical data root this process
        # did, rather than relying on inheritance alone: inheritance only
        # reproduces the same root when it was itself set from an explicit
        # BYTEFRAY_ROOT env var (true after an
        # normal install, which sets one system-wide). In a portable,
        # no-installer, no-env-var checkout, get_data_root() falls back to
        # "the directory containing the running executable" -- a
        # *different* directory for this Designer process (its own onedir
        # folder) than for a sibling bytefray.exe/bytefray-cli.exe child, so
        # the child would silently look for agents this process just wrote
        # in the wrong place ("Unknown agent") without this override.
        env.insert("BYTEFRAY_ROOT", str(root))

        # Advanced tab's per-agent "Agent Params" JSON editors (RunConfig.a_params
        # /b_params) are a per-run override of the selected agent's construction
        # parameters -- they must reach the child process, not just be validated
        # locally and dropped. cli.py's _resolve_agent reads these exact names.
        a_params = self._cfgget(cfg, "a_params", "aParams")
        b_params = self._cfgget(cfg, "b_params", "bParams")
        c_params = self._cfgget(cfg, "c_params", "cParams")
        if a_params is not None:
            env.insert("BYTEFRAY_AGENT_A_PARAMS_JSON", json.dumps(a_params))
        if b_params is not None:
            env.insert("BYTEFRAY_AGENT_B_PARAMS_JSON", json.dumps(b_params))
        if rowC and c_params is not None:
            env.insert("BYTEFRAY_AGENT_C_PARAMS_JSON", json.dumps(c_params))

        proc = self._start_process(command, env, root, label="RunMatch")

        c_log = f"  C={c_name} -> type='{c_type}'" if rowC else ""
        self.advanced.appendLog(
            f"[RunMatch] A={a_name} -> type='{a_type}'  "
            f"B={b_name} -> type='{b_type}'{c_log}\n"
            f"[RunMatch] ticks={ticks} arena={arena} seed={seed} "
            f"alive_w={alive_w} kill_w={kill_w} territory_w={terr_w} bucket={bucket}\n"
            f"[RunMatch] output: {run_directory}\n"
        )
        proc.start()

    def _pipe_proc_output(self, proc=None):
        if proc is None or proc is not self._proc:
            return  # Stale signal from a process this window has already moved past.
        # One incremental decoder per stream for this process's lifetime, so a
        # character split across two reads is not lost.
        decoders = getattr(proc, "bf_decoders", None)
        if decoders is None:
            decoders = proc.bf_decoders = (
                codecs.getincrementaldecoder("utf-8")("ignore"),
                codecs.getincrementaldecoder("utf-8")("ignore"),
            )
        out = decoders[0].decode(bytes(proc.readAllStandardOutput()))
        err = decoders[1].decode(bytes(proc.readAllStandardError()))
        if self._active_workflow == "validate":
            # Validation's stdout/stderr is the structured `label: value`
            # payload itself (docs/specs/agent_validation.md Sec 3.4), not
            # human log narration -- buffer it for parsing at process exit
            # instead of piping it into a Simple/Advanced log panel.
            self._validate_stdout += out
            self._validate_stderr += err
            return
        if self._active_workflow in ("test", "evaluation_agent_lab_test"):
            # Same reasoning as validation: a development test's
            # stdout/stderr is the structured `label: value` payload
            # docs/specs/agent_test.md Sec 11 documents, not human log
            # narration -- buffer it for parsing at process exit. An Agent
            # Lab rerun launched from the Evaluate results dialog is the
            # exact same `agents test` invocation shape, so it reuses this
            # identical buffering/parsing path (docs/specs/agent_evaluation.md
            # Sec 10).
            self._test_stdout += out
            self._test_stderr += err
            return
        if self._active_workflow == "tournament":
            self._tournament_stderr += err
        text = (out or "") + (err or "")
        if text:
            # send to active tab’s log
            if getattr(self, "_log_target", None):
                self._log_target.appendLog(text)
            else:
                self.simple.appendLog(text)  # fallback

    def _on_simple_run(self, cfg):
        rows = self.catalog.list_agents()
        rowA = self._resolve_agent_row(rows, cfg.a_type)
        rowB = self._resolve_agent_row(rows, cfg.b_type)
        if not rowA or not rowB:
            self.simple.appendLog(f"[RunMatch] could not resolve agents: A='{cfg.a_type}' B='{cfg.b_type}'\n")
            self.simple.setBusy(False)
            return
        try:
            validate_homogeneous((rowA, rowB))
            validate_designer_agent_rows((rowA, rowB))
        except (DesignerValidationError, ValueError) as exc:
            self.simple.appendLog(f"[RunMatch] {exc}\n")
            QMessageBox.warning(self, "Unsupported Match", str(exc))
            return

        # Prefer the canonical discovery id; retain legacy fallbacks for rows
        # constructed before AgentRow.agent_id existed.
        a_type = rowA.agent_id or (rowA.meta.get("name") if hasattr(rowA, "meta") and isinstance(rowA.meta, dict) else None) or Path(rowA.path).name or cfg.a_type
        b_type = rowB.agent_id or (rowB.meta.get("name") if hasattr(rowB, "meta") and isinstance(rowB.meta, dict) else None) or Path(rowB.path).name or cfg.b_type

        # Build CLI args with the correct flags
        run_directory = new_match_run_directory(self.data_root)
        result_path, replay_path = match_artifact_paths(run_directory / "replay.jsonl")
        match_arguments = build_designer_match_arguments(
            ticks=cfg.ticks,
            arena=cfg.arena,
            a_type=a_type,
            b_type=b_type,
            ruleset_id=DESIGNER_RULESET_ID,
        )
        match_arguments.extend(("--replay", str(replay_path)))
        match_arguments.extend(("--trace", str(designer_trace_path(replay_path))))
        try:
            command = build_match_command(match_arguments)
        except FileNotFoundError as exc:
            self.simple.appendLog(f"[RunMatch] {exc}\n")
            return

        # disable controls while running
        self.simple.setBusy(True)
        if hasattr(self, "development"):
            self.development.setBusy(True)
        self._result_path = result_path
        self._active_workflow = "match"

        # child env (so imports/agents work)
        env = QProcessEnvironment.systemEnvironment()
        root = self.data_root
        eng = str(root / "engine" / "src")
        cli = str(root / "client" / "src")
        sep = ";" if sys.platform == "win32" else ":"
        existing = env.value("PYTHONPATH") or ""
        env.insert("PYTHONPATH", eng + sep + cli + (sep + existing if existing else ""))
        env.insert("BYTEFRAY_AGENTS_DIR", str(root / "agents"))
        # See _on_advanced_run: forces the child onto this process's exact
        # data root instead of relying on inheritance alone.
        env.insert("BYTEFRAY_ROOT", str(root))

        proc = self._start_process(command, env, root, label="RunMatch")

        # start
        self.simple.appendLog(
            f"[RunMatch] A={cfg.a_type} -> type='{a_type}'  "
            f"B={cfg.b_type} -> type='{b_type}'  "
            f"ticks={cfg.ticks} arena={cfg.arena}\n"
            f"[RunMatch] output: {run_directory}\n"
        )
        proc.start()

    def _on_stop_run(self):
        was_validating = self._active_workflow == "validate"
        was_testing = self._active_workflow == "test"
        validate_agent_id = self._validate_agent_id
        test_agent_id = self._test_agent_id
        self._dispose_process()
        self.simple.setBusy(False)
        self.advanced.setBusy(False)
        if hasattr(self, "development"):
            self.development.setBusy(False)
            if was_validating and validate_agent_id:
                self.development.show_stopped(validate_agent_id)
            elif was_testing and test_agent_id:
                self.development.show_test_stopped(test_agent_id)
        if was_validating or was_testing:
            return  # Validate/Test have no Simple/Advanced log target to narrate the stop.
        if self._active_workflow == "evaluation_agent_lab_test":
            return  # Same reasoning: this is a bare agents-test rerun, not a logged workflow.
        if self._log_target:
            label = (
                "Evaluate"
                if self._active_workflow == "evaluate"
                else "Tournament"
                if self._active_workflow == "tournament"
                else "RunMatch"
            )
            self._log_target.appendLog(f"[{label}] stopped.\n")

    def _on_proc_finished(self, proc, code, status):
        if proc is not self._proc:
            return  # Stale signal from a process this window has already moved past.
        self.simple.setBusy(False)
        self.advanced.setBusy(False)
        if hasattr(self, "development"):
            self.development.setBusy(False)
        if self._active_workflow == "validate":
            self._present_validation_result(code)
            return
        if self._active_workflow == "test":
            self._present_test_result(code)
            return
        if self._active_workflow == "evaluation_agent_lab_test":
            self._present_evaluation_agent_lab_test_result(code)
            return
        label = (
            "Tournament"
            if self._active_workflow == "tournament"
            else "Evaluate"
            if self._active_workflow == "evaluate"
            else "RunMatch"
        )
        if self._log_target:
            self._log_target.appendLog(f"[{label}] finished with exit code {code}\n")
        if self._active_workflow == "tournament":
            self._present_tournament_result(code)
            return
        if self._active_workflow == "evaluate":
            self._present_evaluation_result(code)
            return
        if code == 0 and self._result_path:
            try:
                result = read_match_presentation(self._result_path)
                self._last_replay = result.replay_path
                self._last_result_path = result.result_path
                if hasattr(self, "advanced"):
                    self.advanced.note_completed_replay(self._last_replay)
                self._log_target.appendLog(
                    f"[Result] winner={result.winner}; termination={result.termination_reason}\n"
                    f"[Result] canonical result: {result.result_path}\n"
                    f"[Result] replay: {result.replay_path or 'not available'}\n"
                )
                if hasattr(self, "advanced"):
                    self.advanced.show_result(result)
                spectator = getattr(self, "_spectator", None)
                if spectator is not None and result.result_path is not None:
                    spectator.prewarm(Path(result.result_path))
            except (OSError, ValueError, KeyError) as exc:
                self._log_target.appendLog(f"[Result] Could not read canonical result: {exc}\n")
        if self._last_replay and Path(self._last_replay).is_file():
            # enable in both; Advanced tab definitely has the button
            self.simple.enableOpenReplay(True)
            self.advanced.enableOpenReplay(True)

    def _on_proc_error(self, proc, label: str, program: str, error) -> None:
        if proc is not self._proc:
            return  # Stale signal from a process this window has already moved past.
        self.simple.setBusy(False)
        self.advanced.setBusy(False)
        message = f"[{label}] failed to start '{program}': {error}"
        if hasattr(self, "development"):
            self.development.setBusy(False)
            if self._active_workflow == "validate":
                self.development.show_tool_failure(self._validate_agent_id or "", message)
            elif self._active_workflow == "test":
                self.development.show_test_tool_failure(self._test_agent_id or "", message)
        if self._active_workflow not in ("validate", "test"):
            self._log_target.appendLog(message + "\n")
        QMessageBox.critical(self, f"{label} Failed", message)

    def _on_open_replay(self):
        # "View Last Match" intentionally stays enabled while a new run is
        # busy (Option A): each run now writes to its own directory
        # (new_match_run_directory), and the stale-process guards above
        # ensure self._last_replay only ever names a genuinely completed
        # run's replay -- never the file a currently-running match is still
        # writing. If either guarantee is ever relaxed, this button should
        # move back into setBusy()'s disabled set.
        last_result_path = getattr(self, "_last_result_path", None)
        if last_result_path is not None:
            self._open_result_replay(result_replay_request(last_result_path))
            return
        path = None
        if getattr(self, "_last_replay", None) is None:
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Open Replay",
                str(canonical_replay_directory(self.data_root)),
                "Bytefray Replays (*.jsonl)",
            )
        else:
            message = replay_failure_message(None)
            QMessageBox.warning(self, message.title, message.body)
        if path:
            try:
                open_pygame_client_direct(self.data_root, Path(path))
            except (FileNotFoundError, OSError) as exc:
                QMessageBox.critical(self, "Replay Launch Failed", str(exc))

    def _on_tournament(self) -> None:
        rows = self.catalog.list_agents()
        # A fixed default folder made every later tournament with a different roster fail as
        # incompatible state; each launch now proposes its own folder, like match runs.
        default = new_tournament_output_directory(self.data_root)
        dialog = TournamentDialog(rows, default, self)
        if not dialog.exec():
            return
        try:
            command = build_designer_tournament_command(
                dialog.selected_rows(),
                rounds=dialog.rounds.value(),
                seed=dialog.seed.value(),
                output_dir=dialog.output_path(),
            )
        except (DesignerValidationError, OSError) as exc:
            QMessageBox.warning(self, "Invalid Tournament", str(exc))
            return
        self._tournament_output = dialog.output_path().expanduser().resolve()
        self._tournament_state_before = tournament_state_signature(self._tournament_output)
        self._tournament_stderr = ""
        self._active_workflow = "tournament"
        self._log_target = self.advanced if hasattr(self, "advanced") else self.simple
        self.simple.setBusy(True)
        self.advanced.setBusy(True)
        if hasattr(self, "development"):
            self.development.setBusy(True)
        env = QProcessEnvironment.systemEnvironment()
        sep = ";" if sys.platform == "win32" else ":"
        existing = env.value("PYTHONPATH") or ""
        source = [str(self.data_root), str(self.data_root / "engine" / "src")]
        env.insert("PYTHONPATH", sep.join(source + ([existing] if existing else [])))
        env.insert("BYTEFRAY_AGENTS_DIR", str(self.data_root / "agents"))
        # See the identical override in _on_validate_agent/_on_test_agent:
        # forces the child to resolve the same data root as this process
        # instead of relying on inheritance alone, which only reproduces it
        # in an installed (env-var-configured) deployment, not a portable,
        # no-installer checkout.
        env.insert("BYTEFRAY_ROOT", str(self.data_root))

        proc = self._start_process(command, env, self.data_root, label="Tournament")

        self._log_target.appendLog(f"[Tournament] output: {self._tournament_output}\n")
        proc.start()

    def _present_tournament_result(self, code: int) -> None:
        output = self._tournament_output
        if not output:
            return
        if tournament_state_signature(output) == self._tournament_state_before:
            # This run wrote nothing, so any tournament.json here belongs to an earlier run.
            self._log_target.appendLog("[Tournament] no results were recorded by this run.\n")
            QMessageBox.warning(
                self,
                "Tournament Did Not Run",
                describe_tournament_not_run(
                    code,
                    self._tournament_stderr,
                    had_earlier_results=self._tournament_state_before is not None,
                ),
            )
            return
        state_path = output / "tournament.json"
        try:
            result = read_tournament_presentation(state_path)
            results = read_tournament_results(output)
        except (OSError, ValueError, KeyError) as exc:
            self._log_target.appendLog(f"[Tournament] Could not read state: {exc}\n")
            QMessageBox.warning(self, "Tournament Results Unavailable", str(exc))
            return
        self._log_target.appendLog(
            f"[Tournament] {result.tournament_id} ({result.division})\n"
            f"[Tournament] completed={result.completed} failed={result.failed} "
            f"rejected={result.rejected} corrupted={result.corrupted}\n"
            "[Tournament] standings:\n"
        )
        for row in result.standings:
            self._log_target.appendLog(
                f"  {row.get('agent_id')}: W={row.get('wins')} L={row.get('losses')} "
                f"T={row.get('ties')} score={row.get('score_total')}\n"
            )
        dialog = TournamentResultsDialog(results, parent=self)
        dialog.openReplayRequested.connect(self._on_verified_replay_path)
        dialog.exec()

    def _on_tournament_history(self) -> None:
        dialog = TournamentHistoryDialog(self.data_root, parent=self)
        dialog.openReplayRequested.connect(self._on_verified_replay_path)
        dialog.exec()

    def _plan_default_evaluation_output(self, dialog: EvaluationDialog) -> Path:
        """This plan's own content-addressed default output directory.

        Computed via the same ``EvaluationService.preflight`` the CLI's
        ``--output``-omitted default already uses -- an in-process,
        Qt-free call that only resolves agent manifests (no agent code
        executes), the identical safety boundary the CLI's own preflight
        already relies on (docs/specs/evaluation_history.md Sec 17).
        """
        plan = self._build_evaluation_plan(
            dialog, self.data_root / "runs" / "evaluations"
        )
        return self.data_root / "runs" / "evaluations" / plan.evaluation_id

    def _build_evaluation_plan(
        self, dialog: EvaluationDialog, output_dir: Path
    ) -> DesignerEvaluationPlan:
        mode_getter = getattr(dialog, "mode", None)
        mode = mode_getter() if callable(mode_getter) else EVALUATION_MODE_PAIRWISE
        workers_getter = getattr(dialog, "workers", None)
        workers = workers_getter() if callable(workers_getter) else 1
        return build_designer_evaluation_plan(
            candidate_id=dialog.candidate_id(),
            baseline_id=dialog.baseline_id(),
            opponent_ids=dialog.opponent_ids(),
            seeds_text=dialog.seeds_text(),
            seed_range_text=dialog.seed_range_text(),
            ticks=dialog.ticks(),
            output_dir=output_dir,
            data_root=self.data_root,
            both_orientations=dialog.both_orientations(),
            mode=mode,
            workers=workers,
            ruleset_id=DESIGNER_RULESET_ID,
        )

    def _on_evaluation_history(self) -> None:
        """Open the Evaluation History browser.

        Browsing and comparison execute no agent code and spawn no process;
        they read already-written ``evaluation.json``/``agent_revisions``
        artifacts through
        ``battle_engine.evaluation_history``/``battle_engine.agent_revisions``,
        exactly like ``TraceInspectorDialog`` reads an already-written trace.
        Revision restore is the dialog's sole explicit mutation and uses the
        engine's authoritative restore workflow.
        Its "Test in Agent Lab"/"Open Replay" cell drill-down reuses the
        identical handlers the fresh-run ``EvaluationResultsDialog`` already
        wires (``_on_evaluation_test_in_agent_lab``/
        ``_on_evaluation_open_replay``) -- one execution/replay-launch path,
        not two.
        """
        process_active = (
            self._proc is not None
            and self._proc.state() != QProcess.NotRunning
        )
        dialog = EvaluationHistoryDialog(
            self.data_root,
            allow_restore=not process_active,
            parent=self,
        )
        dialog.testInAgentLabRequested.connect(self._on_evaluation_test_in_agent_lab)
        dialog.openReplayRequested.connect(self._on_evaluation_open_replay)
        dialog.agentCatalogChanged.connect(self._on_agent_catalog_changed)
        dialog.exec()

    def _on_replay_history(self) -> None:
        """Open (or raise) the modeless Replay History browser.

        Deliberately modeless and deliberately not gated on an active match:
        browsing finished history reads already-written artifacts through the
        Qt-free ``battle_engine.replay_history`` service on its own worker
        thread, executes no agent code, and spawns no process, so there is
        nothing for a running match to conflict with.

        Opening does no corpus work on the GUI thread -- the window shows
        immediately, its worker opens the index and requests the cached first
        page, and reconciliation follows in the background.
        """

        existing = self._replay_history
        if existing is not None:
            existing.show()
            existing.raise_()
            existing.activateWindow()
            return
        window = ReplayHistoryWindow(data_root=self.data_root, parent=self)
        self._replay_history = window
        window.windowClosed.connect(self._on_replay_history_closed)
        window.destroyed.connect(self._on_replay_history_closed)
        window.setAttribute(Qt.WA_DeleteOnClose, True)
        window.show()

    @Slot()
    def _on_replay_history_closed(self) -> None:
        self._replay_history = None

    @Slot(str)
    def _on_agent_catalog_changed(self, affected_agent_id: str) -> None:
        """Refresh catalog views and clear evidence invalidated by a live restore.

        A concrete id means the restore changed that live agent, which becomes
        the Development selection after the refresh.  An empty id is the
        conservative catalog-wide sentinel (catalog-root restore or an alias
        whose lexical and resolved identities disagree); in that case retain
        the prior selection by discovery id and invalidate its cached evidence.
        """

        if not hasattr(self, "development"):
            self.refresh_agents()
            return
        selected = self.development.selectedAgentRow()
        previous_id = selected.agent_id if selected is not None else None
        selection_id = affected_agent_id or previous_id
        self.refresh_agents(select=selection_id)
        selected = self.development.selectedAgentRow()
        selected_id = selected.agent_id if selected is not None else None
        if selected_id is not None and (
            not affected_agent_id or selected_id == affected_agent_id
        ):
            self.development.invalidateAgentState(
                selected_id,
                "Revision files were restored into the live agent catalog.",
            )

    def _on_evaluate(self) -> None:
        """Open the Evaluate dialog and launch ``bytefray agents evaluate`` (v0.6).

        Same out-of-process reasoning as Validate/Test/Tournament -- an
        evaluation runs an entire matrix of arbitrary, un-timed-out user
        Python matches -- and shares the identical single ``self._proc``
        slot, so an Evaluate click while any process is already active is a
        no-op (docs/specs/agent_evaluation.md Sec 13).
        """
        if not hasattr(self, "development"):
            return
        if self._proc is not None and self._proc.state() != QProcess.NotRunning:
            return
        agents = self.development.python_agent_names()
        if not agents:
            QMessageBox.information(
                self, "Evaluate", "No Python agents are available yet. Create one first."
            )
            return
        row = self.development.selectedAgentRow()
        default_candidate = row.agent_id if row is not None else None
        # v1.6 Phase 3 (docs/V1_6_PHASE3_EVALUATION_PRESETS.md): discover and
        # load presets in-process, purely for dialog prefill -- the same
        # read-only, no-agent-code-executed reasoning already used for
        # ``_plan_default_evaluation_output``'s in-process ``preflight()``
        # call below. A preset that fails to load (invalid YAML, unsupported
        # schema) is silently omitted from the dropdown rather than blocking
        # the whole dialog; ``bytefray agents evaluation-presets validate``
        # is the tool for diagnosing why.
        from battle_engine.evaluation_presets import (
            EvaluationPresetError,
            list_presets,
            load_preset,
        )

        presets: dict = {}
        for name in list_presets(self.data_root):
            try:
                presets[name] = load_preset(self.data_root, name)
            except EvaluationPresetError:
                continue
        # A directory-only placeholder shown before the user has picked
        # opponents/seeds; every plan's *actual* content-addressed default
        # (matching what a bare `bytefray agents evaluate` would use) is
        # computed below, once the full request is known, unless the user
        # has typed something else into the field themselves
        # (docs/specs/evaluation_history.md Sec 17 -- avoids forcing every
        # evaluation into one fixed, colliding "designer-evaluation" path).
        placeholder_output = self.data_root / "runs" / "evaluations"
        dialog = EvaluationDialog(
            agents,
            default_candidate=default_candidate,
            default_output=placeholder_output,
            presets=presets,
            data_root=self.data_root,
            agent_metadata=self.development.python_agent_metadata(),
            parent=self,
        )
        if not dialog.exec():
            return

        output_dir = dialog.output_path()
        if output_dir == placeholder_output:
            try:
                output_dir = self._plan_default_evaluation_output(dialog)
            except DesignerValidationError as exc:
                QMessageBox.warning(self, "Invalid Evaluation", str(exc))
                return

        try:
            mode_getter = getattr(dialog, "mode", None)
            mode = mode_getter() if callable(mode_getter) else EVALUATION_MODE_PAIRWISE
            # v3.0 Phase 4: same defensive-``getattr`` fallback as ``mode``
            # above -- a dialog double that predates the worker-count
            # control (e.g. a test fixture) still evaluates serially.
            workers_getter = getattr(dialog, "workers", None)
            workers = workers_getter() if callable(workers_getter) else 1
            if mode == EVALUATION_MODE_PAIRWISE:
                # The pairwise command surface is otherwise unchanged, but
                # the Ruleset is now always sent explicitly (v3.0.0-alpha2)
                # instead of being left to the CLI's omitted-selection
                # resolver. It must be the same value
                # ``_build_evaluation_plan`` used to derive this run's
                # evaluation_id/output directory, or the launched run would
                # land in a directory named for a differently-resolved
                # evaluation.
                command = build_designer_evaluate_command(
                    candidate_id=dialog.candidate_id(),
                    baseline_id=dialog.baseline_id(),
                    opponent_ids=dialog.opponent_ids(),
                    seeds_text=dialog.seeds_text(),
                    seed_range_text=dialog.seed_range_text(),
                    ticks=dialog.ticks(),
                    output_dir=output_dir,
                    both_orientations=dialog.both_orientations(),
                    preset_name=dialog.preset_name(),
                    workers=workers,
                    ruleset_id=DESIGNER_RULESET_ID,
                )
            else:
                plan = self._build_evaluation_plan(dialog, output_dir)
                command = build_designer_evaluate_command_from_plan(plan)
        except (DesignerValidationError, OSError) as exc:
            QMessageBox.warning(self, "Invalid Evaluation", str(exc))
            return

        self._evaluation_output = output_dir.expanduser().resolve()
        self._evaluation_ticks = dialog.ticks()
        self._active_workflow = "evaluate"
        self._log_target = self.advanced if hasattr(self, "advanced") else self.simple
        self.simple.setBusy(True)
        self.advanced.setBusy(True)
        self.development.setBusy(True)

        env = QProcessEnvironment.systemEnvironment()
        sep = ";" if sys.platform == "win32" else ":"
        existing = env.value("PYTHONPATH") or ""
        source = [str(self.data_root), str(self.data_root / "engine" / "src")]
        env.insert("PYTHONPATH", sep.join(source + ([existing] if existing else [])))
        env.insert("BYTEFRAY_AGENTS_DIR", str(self.data_root / "agents"))
        # Same forced-root override as _on_tournament/_on_validate_agent/_on_test_agent.
        env.insert("BYTEFRAY_ROOT", str(self.data_root))

        proc = self._start_process(command, env, self.data_root, label="Evaluate")
        self._log_target.appendLog(f"[Evaluate] output: {self._evaluation_output}\n")
        proc.start()

    def _present_evaluation_result(self, code: int) -> None:
        if not self._evaluation_output:
            return
        if code == 2:
            # An invalid request; the process's own stderr (piped to the log
            # target by _pipe_proc_output) already explains why. No
            # evaluation.json to read.
            return
        state_path = self._evaluation_output / "evaluation.json"
        try:
            presentation = read_evaluation_presentation(state_path)
        except (OSError, ValueError, KeyError, DesignerValidationError) as exc:
            if self._log_target:
                self._log_target.appendLog(f"[Evaluate] Could not read results: {exc}\n")
            return
        if self._log_target:
            self._log_target.appendLog(f"[Evaluate] {presentation.evaluation_id}\n")
        dialog = EvaluationResultsDialog(presentation, parent=self)
        dialog.testInAgentLabRequested.connect(self._on_evaluation_test_in_agent_lab)
        dialog.openReplayRequested.connect(self._on_evaluation_open_replay)
        dialog.exec()

    def _on_evaluation_test_in_agent_lab(
        self,
        subject_id: str,
        opponent_id: str,
        seed: int,
        ticks: int | None = None,
        orientation: str = ORIENTATION_CANDIDATE_FIRST,
        recorded_cell: tuple[Path, str] | None = None,
    ) -> None:
        """Confirm archived execution before launching Agent Lab and Trace Inspector."""
        if self._proc is not None and self._proc.state() != QProcess.NotRunning:
            return
        effective_ticks = ticks if ticks is not None else (self._evaluation_ticks or 200)
        if orientation == ORIENTATION_CANDIDATE_FIRST:
            tested_id, against_id = subject_id, opponent_id
        elif orientation == ORIENTATION_OPPONENT_FIRST:
            # ``agents test`` always puts its positional agent in physical
            # slot A.  Swapping the arguments is the canonical way
            # ``agent_evaluation.rerun_command`` reproduces an
            # opponent-first cell byte for byte.
            tested_id, against_id = opponent_id, subject_id
        else:
            QMessageBox.critical(
                self,
                "Agent Lab Test Failed",
                f"Cannot reproduce evaluation cell with unknown orientation {orientation!r}.",
            )
            return
        arguments = [
            tested_id,
            "--opponent",
            against_id,
            "--seed",
            str(seed),
            "--ticks",
            str(effective_ticks),
        ]
        if recorded_cell is not None:
            try:
                (first, first_revision), (second, second_revision) = recorded_cell_archives(*recorded_cell)
            except (ArtifactReadError, KeyError, OSError, TypeError, ValueError) as exc:
                QMessageBox.information(self, "Agent Lab Reproduction Unavailable", str(exc))
                return
            confirmation = QMessageBox(self)
            confirmation.setIcon(QMessageBox.Warning)
            confirmation.setWindowTitle("Run Archived Python in Agent Lab?")
            confirmation.setTextFormat(Qt.PlainText)
            confirmation.setText(
                f"Seat A  {first}\n{first_revision}\n\nSeat B  {second}\n{second_revision}"
            )
            confirmation.setInformativeText(
                "This runs archived Python source that may differ from the installed revisions. "
                "Identity verification checks which code will run. Code safety is unverified, "
                "and execution is unsandboxed with your permissions. Proceed only if you trust both agents."
            )
            confirmation.setStandardButtons(QMessageBox.Yes | QMessageBox.Cancel)
            confirmation.button(QMessageBox.Yes).setText("Run Archived Python")
            confirmation.setDefaultButton(QMessageBox.Cancel)
            confirmation.setEscapeButton(QMessageBox.Cancel)
            if confirmation.exec() != QMessageBox.Yes:
                return
            arguments = [
                *recorded_rerun_arguments(*recorded_cell),
                "--confirmed-revisions", first_revision, second_revision,
            ]
        try:
            command = build_agents_command("test", arguments)
        except FileNotFoundError as exc:
            QMessageBox.critical(self, "Agent Lab Test Failed", str(exc))
            return

        self._active_workflow = "evaluation_agent_lab_test"
        self._test_agent_id = tested_id
        self._test_stdout = ""
        self._test_stderr = ""
        self.simple.setBusy(True)
        self.advanced.setBusy(True)
        if hasattr(self, "development"):
            self.development.setBusy(True)

        env = QProcessEnvironment.systemEnvironment()
        root = self.data_root
        eng = str(root / "engine" / "src")
        cli = str(root / "client" / "src")
        sep = ";" if sys.platform == "win32" else ":"
        existing = env.value("PYTHONPATH") or ""
        env.insert("PYTHONPATH", eng + sep + cli + (sep + existing if existing else ""))
        env.insert("BYTEFRAY_AGENTS_DIR", str(root / "agents"))
        env.insert("BYTEFRAY_ROOT", str(root))

        proc = self._start_process(command, env, root, label="AgentLabTest")
        proc.start()

    def _present_evaluation_agent_lab_test_result(self, code: int) -> None:
        presentation = build_development_test_presentation(
            code, self._test_stdout, self._test_stderr, agent_id=self._test_agent_id or ""
        )
        if presentation.trace_path is not None and Path(presentation.trace_path).is_file():
            from app.views.trace_inspector import TraceInspectorDialog

            dialog = TraceInspectorDialog(Path(presentation.trace_path), parent=self)
            dialog.exec()
        else:
            QMessageBox.warning(
                self, "Agent Lab Test",
                self._test_stderr.strip() or "The rerun did not produce a trace to inspect.",
            )

    def _open_result_replay(
        self, request: ResultReplayRequest, *, allow_spectator: bool = True
    ) -> None:
        outcome = preflight_result_replay(request)
        if not outcome.verified or outcome.replay_path is None:
            message = replay_failure_message(outcome.failure)
            QMessageBox.warning(self, message.title, message.body)
            return
        # The preflight above stays authoritative for both viewers. Spectator
        # takes over only a supported match it can actually be launched for;
        # its own export re-verifies every artifact before anything is shown.
        spectator = getattr(self, "_spectator", None)
        if allow_spectator and spectator is not None and spectator.open_match(request):
            return
        try:
            open_pygame_client_direct(self.data_root, outcome.replay_path)
        except (FileNotFoundError, OSError) as exc:
            QMessageBox.critical(self, "Replay Launch Failed", str(exc))

    def _open_pygame_result_replay(self, request: ResultReplayRequest) -> None:
        """Spectator could not show a match: re-verify the same request and use the Pygame viewer."""
        self._open_result_replay(request, allow_spectator=False)

    def _append_spectator_log(self, text: str) -> None:
        target = getattr(self, "_log_target", None) or getattr(self, "simple", None)
        if target is not None:
            target.appendLog(text)

    def _on_evaluation_open_replay(self, request: ResultReplayRequest) -> None:
        self._open_result_replay(request)

    def _on_verified_replay_path(self, replay: Path) -> None:
        """Launch a path a specialized UI preflighted in the same click.

        Tournament and Replay History need their own contextual UI/state
        handling. Only Tournament emits through this Designer slot; Replay
        History owns its launcher directly.
        """

        try:
            open_pygame_client_direct(self.data_root, Path(replay))
        except (FileNotFoundError, OSError) as exc:
            QMessageBox.critical(self, "Replay Launch Failed", str(exc))

    def _on_new_agent(self) -> None:
        dialog = NewAgentDialog(self.data_root, parent=self)
        if not dialog.exec() or dialog.result is None:
            return
        result = dialog.result
        self.refresh_agents(select=result.agent_id)
        if hasattr(self, "development"):
            self.development.setStatus(
                f"Created agent '{result.agent_id}'.\n"
                f"manifest: {result.manifest_path}\n"
                f"source: {result.source_path}"
            )

    def _on_validate_agent(self) -> None:
        """Validate the selected Python agent out-of-process (QProcess).

        Validation executes arbitrary, unsandboxed, un-timed-out user
        Python during import/factory construction/``reset()``/``act()``
        (docs/specs/agent_designer_workflow.md Sec 5) -- it must never run
        synchronously on this (the GUI) thread. Shares the existing single
        ``self._proc`` slot/lifecycle machinery with match/tournament
        launch (Sec 14.1), so a Validate click while any process is already
        active is a no-op rather than replacing the in-flight run.
        """
        if not hasattr(self, "development"):
            return
        if self._proc is not None and self._proc.state() != QProcess.NotRunning:
            return  # A process (match/tournament/validate/test) is already active.
        row = self.development.selectedAgentRow()
        if row is None:
            return
        agent_id = row.agent_id

        try:
            command = build_agents_command("validate", [
                agent_id, "--ruleset", DESIGNER_RULESET_ID,
                "--timeout", str(self.development.selected_timeout()),
            ])
        except FileNotFoundError as exc:
            self.development.show_tool_failure(agent_id, str(exc))
            return

        self._active_workflow = "validate"
        self._validate_agent_id = agent_id
        self._validate_stdout = ""
        self._validate_stderr = ""
        self.development.showValidating(agent_id)
        self.simple.setBusy(True)
        self.advanced.setBusy(True)
        self.development.setBusy(True)

        # Same child environment construction already used for match
        # launch (see _on_advanced_run), plus a PYTHONPATH extension for a
        # source checkout.
        env = QProcessEnvironment.systemEnvironment()
        root = self.data_root
        eng = str(root / "engine" / "src")
        cli = str(root / "client" / "src")
        sep = ";" if sys.platform == "win32" else ":"
        existing = env.value("PYTHONPATH") or ""
        env.insert("PYTHONPATH", eng + sep + cli + (sep + existing if existing else ""))
        env.insert("BYTEFRAY_AGENTS_DIR", str(root / "agents"))
        env.insert("BYTEFRAY_ROOT", str(root))

        proc = self._start_process(command, env, root, label="Validate")
        proc.start()

    def _present_validation_result(self, code: int) -> None:
        if not hasattr(self, "development"):
            return
        presentation = build_validation_presentation(
            code, self._validate_stdout, self._validate_stderr, agent_id=self._validate_agent_id or ""
        )
        self.development.show_validation_result(presentation)

    def _on_test_agent(self) -> None:
        """Development-test the selected Python agent out-of-process (QProcess).

        Same process-boundary reasoning as ``_on_validate_agent`` --
        ``agents test`` executes up to 200 (default) ticks of fully
        arbitrary, un-timed-out user Python (docs/specs/agent_designer_workflow.md
        Sec 5/Sec 11) -- and shares the identical single ``self._proc``
        slot/lifecycle machinery, so a Test click while any process is
        already active is a no-op rather than replacing the in-flight run.
        """
        if not hasattr(self, "development"):
            return
        if self._proc is not None and self._proc.state() != QProcess.NotRunning:
            return  # A process (match/tournament/validate/test) is already active.
        row = self.development.selectedAgentRow()
        if row is None:
            return
        agent_id = row.agent_id
        opponent_id = self.development.selected_opponent_id()
        seed = self.development.selected_seed()
        ticks = self.development.selected_ticks()
        timeout = self.development.selected_timeout()

        arguments = [agent_id]
        if opponent_id is not None:
            arguments.extend(("--opponent", opponent_id))
        arguments.extend(("--seed", str(seed)))
        arguments.extend(("--ticks", str(ticks)))
        arguments.extend(("--timeout", str(timeout)))
        # Always explicit, never inherited from the CLI omitted-selection
        # resolver.
        arguments.extend(("--ruleset", DESIGNER_RULESET_ID))

        try:
            command = build_agents_command("test", arguments)
        except FileNotFoundError as exc:
            self.development.show_test_tool_failure(agent_id, str(exc))
            return

        self._active_workflow = "test"
        self._test_agent_id = agent_id
        self._test_stdout = ""
        self._test_stderr = ""
        self.development.showTesting(agent_id, opponent_id or PRACTICE_OPPONENT_NAME)
        self.simple.setBusy(True)
        self.advanced.setBusy(True)
        self.development.setBusy(True)

        # Same child environment construction already used for match
        # launch/validate (see _on_advanced_run), plus a PYTHONPATH
        # extension for a source checkout.
        env = QProcessEnvironment.systemEnvironment()
        root = self.data_root
        eng = str(root / "engine" / "src")
        cli = str(root / "client" / "src")
        sep = ";" if sys.platform == "win32" else ":"
        existing = env.value("PYTHONPATH") or ""
        env.insert("PYTHONPATH", eng + sep + cli + (sep + existing if existing else ""))
        env.insert("BYTEFRAY_AGENTS_DIR", str(root / "agents"))
        env.insert("BYTEFRAY_ROOT", str(root))

        proc = self._start_process(command, env, root, label="AgentTest")
        proc.start()

    def _present_test_result(self, code: int) -> None:
        if not hasattr(self, "development"):
            return
        presentation = build_development_test_presentation(
            code, self._test_stdout, self._test_stderr, agent_id=self._test_agent_id or ""
        )
        self.development.show_test_result(presentation)

    def _on_open_test_replay(self) -> None:
        """Open a development test's own replay -- independent of "View Last Match".

        Deliberately does not touch ``self._last_replay`` (Sec 13 of the
        Phase 4 spec): a development test's replay must never silently
        become the Simple/Advanced "View Last Match" target, since a user
        bouncing between tabs should never be surprised by which replay
        that button opens.
        """
        if not hasattr(self, "development"):
            return
        result_path = self.development.last_test_result_path()
        if result_path is None:
            return
        self._open_result_replay(result_replay_request(result_path))

    def _on_inspect_trace(self) -> None:
        """Open the Trace Inspector over the last development test's trace.

        Unlike Validate/Test/Open Replay, this executes no agent code and
        reads no live process -- it only parses an already-written
        ``trace.jsonl`` (docs/specs/agent_lab.md §11) -- so it runs
        directly on the GUI thread with no QProcess/busy-state involved.
        """
        if not hasattr(self, "development"):
            return
        path = self.development.last_test_trace_path()
        if not path:
            return
        from app.views.trace_inspector import TraceInspectorDialog

        dialog = TraceInspectorDialog(Path(path), parent=self)
        dialog.exec()

    def _on_open_agent_folder(self) -> None:
        if not hasattr(self, "development"):
            return
        row = self.development.selectedAgentRow()
        if row is None:
            QMessageBox.information(self, "Open Agent Folder", "Select an agent first.")
            return
        path = Path(row.path)
        if not path.is_dir():
            QMessageBox.warning(self, "Open Agent Folder", f"Agent folder not found:\n{path}")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    # ---- Agent package export/import/inspect (v1.3), thin wrapper over the
    # authoritative v1.2 battle_engine.agent_package engine. None of these
    # three operations execute agent code (Sec 6 of
    # docs/specs/agent_package.md: package validity/integrity/inspection is
    # ZIP/JSON plus safe JSON/YAML data parsing of agent.yaml, never
    # compile()/exec()/importlib on the packaged agent's own files) -- so,
    # exactly like New Agent's
    # in-process scaffold call, all three run synchronously on the GUI
    # thread with no QProcess involved. ----

    def _on_export_agent(self) -> None:
        if not hasattr(self, "development"):
            return
        row = self.development.selectedAgentRow()
        if row is None:
            QMessageBox.information(self, "Export Agent", "Select a Python agent first.")
            return
        directory = QFileDialog.getExistingDirectory(
            self,
            "Choose destination folder for the exported agent",
            str(self.data_root),
        )
        if not directory:
            return
        try:
            result = export_agent(row.agent_id, data_root=self.data_root, output=Path(directory))
        except AgentPackageError as exc:
            QMessageBox.critical(self, "Export Failed", f"[{exc.code}] {exc}")
            return
        QMessageBox.information(self, "Export Agent", format_export_result_text(result))

    def _on_export_agent_package(self) -> None:
        if not hasattr(self, "development"):
            return
        row = self.development.selectedAgentRow()
        if row is None:
            QMessageBox.information(self, "Export Agent Package", "Select a Python agent first.")
            return
        agent_id = row.agent_id or row.name
        if not agent_id:
            QMessageBox.information(self, "Export Agent Package", "Select a Python agent first.")
            return
        default_path = str(self.data_root / f"{agent_id}{PACKAGE_EXTENSION}")
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Agent Package",
            default_path,
            "Bytefray Agent Packages (*.bytefray-agent);;All Files (*.*)",
        )
        if not path:
            return
        dest = Path(path)
        if not dest.name.endswith(PACKAGE_EXTENSION):
            dest = dest.with_name(dest.name + PACKAGE_EXTENSION)
            if dest.exists():
                reply = QMessageBox.question(
                    self,
                    "Confirm Overwrite",
                    f"'{dest.name}' already exists.\nDo you want to replace it?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return
        try:
            result = export_agent(agent_id, data_root=self.data_root, output=dest)
        except AgentPackageError as exc:
            QMessageBox.critical(self, "Export Failed", f"[{exc.code}] {exc}")
            return
        except Exception as exc:
            QMessageBox.critical(self, "Export Failed", str(exc))
            return
        QMessageBox.information(self, "Export Agent Package", format_export_result_text(result))

    def _on_inspect_agent_package(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Inspect Agent Package",
            str(self.data_root),
            "Bytefray Agent Packages (*.bytefray-agent);;All Files (*.*)",
        )
        if not path:
            return
        inspection = inspect_package(Path(path))
        PackageDetailsDialog(inspection, allow_import=False, parent=self).exec()

    def _on_import_agent_package(self) -> None:
        if self._proc is not None and self._proc.state() != QProcess.NotRunning:
            QMessageBox.information(
                self,
                "Import Agent Package",
                "Wait for the active operation to finish, or stop it, before importing an agent.",
            )
            return
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Agent Package",
            str(self.data_root),
            "Bytefray Agent Packages (*.bytefray-agent);;All Files (*.*)",
        )
        if not path:
            return
        inspection = inspect_package(Path(path))
        if not inspection.valid:
            QMessageBox.critical(
                self, "Import Agent Package", format_package_inspection_text(inspection)
            )
            return
        if not inspection.compatible:
            QMessageBox.warning(
                self, "Import Agent Package", format_package_inspection_text(inspection)
            )
            return
        dialog = PackageDetailsDialog(inspection, allow_import=True, parent=self)
        dialog.exec()
        if not dialog.import_requested:
            return
        self._import_package_with_retry(Path(path))

    def _import_package_with_retry(self, path: Path, as_agent_id: str | None = None) -> None:
        """Perform the authoritative, fail-closed import (Sec 7/8 of
        docs/specs/agent_package.md). A destination-id collision with
        genuinely different content is the one failure this offers an
        explicit, in-dialog retry for -- entering an alternate id and
        retrying is exactly the GUI equivalent of the CLI's own
        ``--as AGENT_ID`` flag; nothing is auto-renamed."""

        candidate_id = as_agent_id
        while True:
            try:
                result = import_package(
                    path,
                    data_root=self.data_root,
                    as_agent_id=candidate_id,
                )
            except PackageImportConflictError as exc:
                alt_id, ok = QInputDialog.getText(
                    self,
                    "Import Agent Package",
                    f"{exc}\n\nEnter a different agent id to import under, or Cancel to abort:",
                )
                if not ok or not alt_id.strip():
                    return
                candidate_id = alt_id.strip()
                continue
            except AgentPackageError as exc:
                QMessageBox.critical(self, "Import Failed", f"[{exc.code}] {exc}")
                return

            # Refresh/select first so every subsequent interaction observes
            # the newly imported catalog identity, including when display
            # labels are duplicated or differ from discovery ids.
            self.refresh_agents(select=result.agent_id)
            QMessageBox.information(
                self, "Import Agent Package", format_import_result_text(result)
            )
            return

    def _on_open_output_folder(self) -> None:
        path = self._tournament_output or (
            self._result_path.parent if self._result_path else self.data_root / "runs"
        )
        if not path.exists():
            QMessageBox.information(self, "Output Folder", f"Output does not exist yet:\n{path}")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def _on_about(self) -> None:
        info = get_project_info()
        QMessageBox.about(
            self,
            "About Bytefray",
            f"{info.project_name} {info.display_version}\n"
            f"Agent API v{info.agent_api_version}\n"
            f"Result schema v{info.result_schema_version}; replay schema v{info.replay_schema_version}\n"
            f"Python {info.python_version}\n"
            f"License: {info.license_name}\n{info.project_url}",
        )

    def closeEvent(self, event) -> None:
        # Detach and kill any active match/tournament subprocess before the
        # window (and this object's slots) go away, so a delayed signal
        # from it can never run against a partially/fully destroyed window,
        # and so the child is not left running detached from the app.
        self._dispose_process()
        # Stop an in-flight Spectator export (it only ever writes a staging
        # directory in the presentation cache). A Spectator window that is
        # already open is an independent application and stays open.
        spectator = getattr(self, "_spectator", None)
        if spectator is not None:
            spectator.shutdown()
        # Join the Replay History worker before this window's children are
        # destroyed. Without this the browser's QThread could outlive the
        # objects its queued signals target -- the "QThread: Destroyed while
        # thread is still running" class of shutdown fault.
        history, self._replay_history = self._replay_history, None
        if history is not None:
            history.shutdownWorker()
            history.close()
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    icon_path = get_branding_icon_path()
    if icon_path is not None:
        app.setWindowIcon(QIcon(str(icon_path)))
    win = AgentDesigner()
    win.show()
    smoke_exit_ms = os.environ.get("BYTEFRAY_GUI_SMOKE_EXIT_MS", "").strip()
    if smoke_exit_ms:
        QTimer.singleShot(max(0, int(smoke_exit_ms)), app.quit)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
