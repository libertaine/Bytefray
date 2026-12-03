from __future__ import annotations

import sys
from typing import Any

from battle_engine.replay import (
    AgentEvent,
    KillDeathEvent,
    MatchResult,
    ReplayHeader,
    ReplayRecord,
    RuntimeEvent,
)

from .base import AbstractRenderer


class HeadlessRenderer(AbstractRenderer):
    """
    Minimal text renderer for debugging/logging.
    Prints one line per event with stable, grep-friendly formatting.
    """

    def __init__(self, stream=None) -> None:
        super().__init__()
        self._out = stream or sys.stdout
        self._arena = None
        self._agents: dict[str, Any] = {}
        self._arena_size: int = 0
        self._owners: list[str | None] = []
        self._core_cells: dict[str, tuple[int, ...]] = {}
        self._prev_core_intact: dict[str, int] = {}

    def setup(self, metadata: dict[str, Any] | None = None) -> None:
        super().setup(metadata)
        if not metadata:
            return
        self._arena = metadata.get("arena")
        self._agents = metadata.get("agents", {})
        # Header
        self._out.write("[BATTLE:HEADLESS] start")
        if self._arena:
            self._out.write(f" arena={self._arena}")
        if self._agents:
            self._out.write(f" agents={self._agents}")
        self._out.write("\n")
        self._out.flush()

    def on_event(self, record: ReplayRecord) -> None:
        if isinstance(record, ReplayHeader):
            self._arena_size = max(0, int(record.config.arena_size))
            self._owners = [None] * self._arena_size if self._arena_size else []
            self._core_cells = {}
            self._prev_core_intact = {}
            parts = [f"HEADER arena={record.config.arena_size}"]
            if record.ruleset_id:
                parts.append(f"ruleset={record.ruleset_id}")
            if record.entrants:
                entrant_map = {
                    str(e.get("agent_id", "")): str(e.get("name", ""))
                    for e in record.entrants
                    if isinstance(e, dict) and e.get("agent_id")
                }
                if entrant_map:
                    parts.append(f"entrants={entrant_map}")
            self._println(0, " ".join(parts))
            return
        if isinstance(record, MatchResult):
            parts = [
                f"RESULT winner={record.winner or 'tie'}",
                f"score={dict(record.score)}",
            ]
            if record.termination_reason:
                parts.append(f"reason={record.termination_reason}")
            self._println(record.ticks, " ".join(parts))
            return

        writes_by_owner: dict[str, int] = {}
        if self._arena_size > 0 and record.memory_diffs:
            for diff in record.memory_diffs:
                length = max(0, int(diff.length))
                if length <= 0:
                    continue
                if record.tick == 0 and diff.owner:
                    # The tick-0 diffs are the recorded core seeding. The VM
                    # merges a run of writes only while addresses ascend, so a
                    # core that crosses the end of the ring is recorded as two
                    # diffs (for example 506..511 and 0..1 on a 512-cell
                    # arena). Every seeded cell belongs to its owner's core.
                    seeded = list(self._core_cells.get(diff.owner, ()))
                    for offset in range(length):
                        cell = (int(diff.address) + offset) % self._arena_size
                        if cell not in seeded:
                            seeded.append(cell)
                    self._core_cells[diff.owner] = tuple(seeded)
                    self._prev_core_intact[diff.owner] = len(seeded)
                for offset in range(length):
                    self._owners[(int(diff.address) + offset) % self._arena_size] = diff.owner
                if record.tick > 0 and diff.owner:
                    writes_by_owner[diff.owner] = writes_by_owner.get(diff.owner, 0) + length

        core_intact: dict[str, int] = {}
        if self._core_cells and self._owners:
            for entrant_id, cells in self._core_cells.items():
                core_intact[entrant_id] = sum(
                    1 for addr in cells if self._owners[addr] == entrant_id
                )

        tick_parts = [
            f"TICK score={dict(record.score)}",
            f"agents={len(record.agents)}",
            f"processes={len(record.processes)}",
        ]
        if core_intact:
            cores_text = ", ".join(
                f"{eid}:{core_intact[eid]}/{len(self._core_cells[eid])}"
                for eid in self._core_cells
            )
            tick_parts.append(f"cores={{{cores_text}}}")
        if writes_by_owner:
            writes_text = ", ".join(
                f"{eid}:{count}" for eid, count in sorted(writes_by_owner.items())
            )
            tick_parts.append(f"writes={{{writes_text}}}")
        self._println(record.tick, " ".join(tick_parts))

        if record.tick > 0 and core_intact:
            for entrant_id, intact in core_intact.items():
                prev = self._prev_core_intact.get(entrant_id, intact)
                total = len(self._core_cells[entrant_id])
                if intact < prev:
                    self._println(
                        record.tick,
                        f"CORE_BREACH entrant={entrant_id} intact={intact}/{total}",
                    )
                elif intact > prev:
                    self._println(
                        record.tick,
                        f"CORE_RECOVER entrant={entrant_id} intact={intact}/{total}",
                    )
                self._prev_core_intact[entrant_id] = intact

        for process in record.processes:
            self._println(
                record.tick,
                f"PROCESS entrant={process.entrant_id} id={process.process_id} "
                f"anchor={process.anchor} reach={process.reach} "
                f"disrupted={str(process.disrupted).lower()}",
            )
        for event in record.events:
            if isinstance(event, KillDeathEvent):
                self._println(record.tick, f"{event.event_type.upper()} victim={event.victim} killer={event.killer}")
            elif isinstance(event, AgentEvent):
                event_cells = list(event.cells) if event.cells else event.cell_count
                self._println(record.tick, f"{event.event_type.upper()} who={event.agent_id} pos={event.position} cells={event_cells}")
            elif isinstance(event, RuntimeEvent):
                stage = f" stage={event.stage}" if event.stage else ""
                self._println(
                    record.tick,
                    f"{event.event_type.upper()} victim={event.victim} reason={event.reason}{stage}",
                )

    def teardown(self) -> None:
        self._println(None, "END")
        self._out.flush()

    def _println(self, tick, msg: str) -> None:
        if tick is None:
            self._out.write(f"[    ] {msg}\n")
        else:
            self._out.write(f"[{tick:04d}] {msg}\n")
        # Do not flush on every line for performance; rely on OS or final flush.
