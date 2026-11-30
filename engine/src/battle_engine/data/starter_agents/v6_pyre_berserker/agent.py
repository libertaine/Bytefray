"""Pyre Berserker -- All-In Twin-Jaw Active Sensing Berserker.

COMBAT PERSONALITY
    Pyre Berserker refuses to dedicate a single static garrison to its own core.
    Instead, it commits 100% of its Q=8 action budget to two symmetrical shock
    strikers -- ``fury_lance`` and ``rage_blade`` -- that explode in opposite
    directions around the circular arena on tick 1:

    - **Twin-Arc Blitz**: ``fury_lance`` sprints clockwise while ``rage_blade``
      sprints counter-clockwise, chaining forward SENSE pulses with full-stride
      MOVE(+-64) lunges and scorched warpath marks. Once a roaming opponent is
      detected away from its core, it engages gap-free stride-8 hunting sweeps.
    - **Blood Target Convergence**: The instant either striker receives a SENSE
      contact or reads an enemy cell, both jaws snap toward opposite flanks
      (``-flank_standoff`` and ``+flank_standoff``) around the prey.
    - **Un-stunnable Double-Hammer Siege**: Once the 8-cell enemy core is
      pinpointed, ``fury_lance`` hammers ascending (0 -> 7) while ``rage_blade``
      hammers descending (7 -> 0) from separate anchors. Disrupting one striker
      simply funnels all 8 actions/tick to its twin via engine quota
      redistribution!
    - **Genuine High-Risk Weakness**: With no parked defender at home, any
      opponent that locates Pyre Berserker's unguarded core first triggers a
      frantic all-out base race or lightning upset.

INFORMATION HYGIENE
    Uses strictly MatchContextV2 and ObservationV2. Determinism is preserved via
    context.rng and sorted integer tie-breaks.
"""

from __future__ import annotations

import random

from battle_engine.agent_api import (
    ActionKindV2,
    AgentAction,
    AgentV2,
    MatchContextV2,
    ObservationV2,
    ProcessDeclaration,
)

FURY_ID = "fury_lance"
RAGE_ID = "rage_blade"

BASE_STRIKER_REACH = 84
STRIKER_SHARE = 0.50
MAX_MOVE_STEP = 64

FURY_BYTE = 0xF1
RAGE_BYTE = 0xF9
WARPATH_BYTE = 0xFB

DEFAULT_FLANK_STANDOFF = 22
DEFAULT_DISRUPT_CADENCE = 5
DEFAULT_WARPATH_MARKS = True

CONTACT_TTL = 22
SCORCH_TTL = 40
ROAM_COOLDOWN = 14


def _clamp_reach(desired: int, arena: int) -> int:
    if arena <= 16:
        return max(1, arena - 1)
    return max(8, min(desired, arena // 2 - 1, arena - 1))


class PyreBerserkerAgent(AgentV2):
    """Two-process all-offense berserker: twin expanding pincer and dual-flank siege."""

    def __init__(self) -> None:
        self.arena: int = 512
        self.agent_id: str = "A"
        self.sensing_window: int | None = None
        self.rng: random.Random = random.Random(0)

        self.flank_standoff: int = DEFAULT_FLANK_STANDOFF
        self.disrupt_cadence: int = DEFAULT_DISRUPT_CADENCE
        self.warpath_marks: bool = DEFAULT_WARPATH_MARKS

        # Per-process action memory and sweep counters.
        self.last_action: dict[str, tuple[ActionKindV2, int | None]] = {}
        self.last_seen_tick: dict[str, int] = {}
        self.sweep_dir: dict[str, int] = {FURY_ID: 1, RAGE_ID: -1}
        self.sweep_step: dict[str, int] = {FURY_ID: 0, RAGE_ID: 0}
        self.sweep_queue: dict[str, list[int]] = {FURY_ID: [], RAGE_ID: []}
        self.flank_jitter: dict[str, int] = {FURY_ID: 0, RAGE_ID: 0}

        # Shared Blood Target state.
        self.contacts: dict[int, int] = {}  # anchor -> sample tick
        self.scorched: dict[int, int] = {}  # address -> expiry tick
        self.blood_contact: int | None = None
        self.read_sweep_enabled: bool = False
        self.empty_roams: int = 0

        # Shared probe and siege state.
        self.probes: list[int] = []
        self.read_hits: dict[int, bool] = {}
        self.target_core: list[int] | None = None
        self.fury_cursor: int = 0
        self.rage_cursor: int = 7
        self.siege_actions: int = 0
        self.verify_queue: list[int] = []
        self.verify_clean: int = 0
        self.verify_contested: bool = False
        self.pending_home_patch: int | None = None

    def reset(self, context: MatchContextV2) -> None:
        self.__init__()
        self.arena = context.arena_size
        self.agent_id = context.agent_id
        self.sensing_window = context.sensing_window
        self.rng = context.rng

        params = getattr(context, "parameters", {}) or {}
        self.flank_standoff = int(params.get("flank_standoff", DEFAULT_FLANK_STANDOFF))
        self.disrupt_cadence = int(params.get("disrupt_cadence", DEFAULT_DISRUPT_CADENCE))
        self.warpath_marks = bool(params.get("warpath_marks", DEFAULT_WARPATH_MARKS))

        first_dir = 1 if self.rng.random() < 0.5 else -1
        self.sweep_dir = {FURY_ID: first_dir, RAGE_ID: -first_dir}

    def declare_processes(self) -> list[ProcessDeclaration]:
        reach = _clamp_reach(BASE_STRIKER_REACH, self.arena)
        return [
            ProcessDeclaration(id=FURY_ID, reach=reach, share=STRIKER_SHARE),
            ProcessDeclaration(id=RAGE_ID, reach=reach, share=1.0 - STRIKER_SHARE),
        ]

    def act(self, observation: ObservationV2) -> AgentAction:
        disrupted = self._ingest_feedback(observation)
        pid = observation.self_process_id

        if disrupted:
            shift = self.rng.choice((-12, -8, 8, 12))
            self.flank_jitter[pid] = max(-14, min(14, self.flank_jitter[pid] + shift))

        if self.target_core is not None:
            action = self._act_frenzy_siege(observation, pid)
        elif (self.blood_contact is not None or self.probes) and not (
            self.empty_roams >= 2 and pid == RAGE_ID
        ):
            # If the opponent is a kiting roamer (2+ empty contacts), split the jaws:
            # fury_lance probes contacts while rage_blade runs an uninterrupted stride-8 core hunt!
            action = self._act_probe_scent(observation, pid)
        else:
            action = self._act_blitz_sweep(observation, pid)

        normalized = (
            None
            if action.kind is ActionKindV2.MOVE or action.operand is None
            else action.operand % self.arena
        )
        self.last_action[pid] = (action.kind, normalized)
        self.last_seen_tick[pid] = observation.current_tick
        return action

    # -- Shared observation ingestion ---------------------------------------
    def _ingest_feedback(self, obs: ObservationV2) -> bool:
        pid = obs.self_process_id
        prev_tick = self.last_seen_tick.get(pid, 0)
        disrupted = prev_tick > 0 and (obs.current_tick - obs.last_callback_tick) >= 2

        prev_kind, prev_addr = self.last_action.get(pid, (None, None))
        own_core = self._own_core(obs)

        if prev_kind is ActionKindV2.SENSE and obs.previous_sense_anchors is not None:
            for anchor in obs.previous_sense_anchors:
                self.contacts[anchor] = obs.previous_action_tick
            if self.target_core is None and self.blood_contact is None:
                fresh = [a for a in obs.previous_sense_anchors if not self._is_scorched(a)]
                if fresh:
                    self.blood_contact = min(
                        fresh, key=lambda a: (self._dist(a, obs.self_anchor), a)
                    )

        if prev_kind is ActionKindV2.READ and prev_addr is not None and obs.previous_action_applied:
            owner = obs.previous_read_owner
            if prev_addr in own_core:
                if owner != self.agent_id:
                    self.pending_home_patch = prev_addr
            else:
                is_enemy = owner not in (None, self.agent_id)
                if self.target_core is not None and prev_addr in self.target_core:
                    if is_enemy:
                        self.verify_contested = True
                        self.verify_clean = 0
                    else:
                        self.verify_clean += 1
                else:
                    self.read_hits[prev_addr] = is_enemy
                    if is_enemy and self.target_core is None:
                        self._refine_or_lock_core(obs, prev_addr)

        horizon = obs.current_tick - CONTACT_TTL
        self.contacts = {a: t for a, t in self.contacts.items() if t >= horizon}
        self.scorched = {a: exp for a, exp in self.scorched.items() if exp > obs.current_tick}
        return disrupted

    def _refine_or_lock_core(self, obs: ObservationV2, hit_addr: int) -> None:
        own_core = self._own_core(obs)
        core_size = max(1, obs.own_core_size)

        run = self._find_enemy_run(core_size)
        if run is not None:
            self._enter_frenzy_siege(run)
            return

        needed: list[int] = []
        for d in range(1, core_size):
            for sign in (-1, 1):
                c = (hit_addr + sign * d) % self.arena
                if c not in own_core and c not in self.read_hits:
                    needed.append(c)
        if needed:
            self.probes = needed + [p for p in self.probes if p not in needed]
            if self.blood_contact is None:
                self.blood_contact = hit_addr
        else:
            left = hit_addr
            steps = 0
            while steps < core_size and self.read_hits.get((left - 1) % self.arena, False):
                left = (left - 1) % self.arena
                steps += 1
            right = hit_addr
            rsteps = 0
            while rsteps < core_size and self.read_hits.get((right + 1) % self.arena, False):
                right = (right + 1) % self.arena
                rsteps += 1
            if 1 + steps + rsteps >= 4:
                window = [(left + i) % self.arena for i in range(core_size)]
                if not any(c in own_core for c in window):
                    self._enter_frenzy_siege(window)
            else:
                self.scorched[hit_addr] = obs.current_tick + 12

    def _find_enemy_run(self, core_size: int) -> list[int] | None:
        enemy_cells = sorted(a for a, owned in self.read_hits.items() if owned)
        for start in enemy_cells:
            if self.read_hits.get((start - 1) % self.arena, False):
                continue
            run = [start]
            while len(run) < core_size and self.read_hits.get((run[-1] + 1) % self.arena, False):
                run.append((run[-1] + 1) % self.arena)
            if len(run) >= core_size:
                return run[:core_size]
        return None

    def _enter_frenzy_siege(self, cells: list[int]) -> None:
        if cells[0] in self.scorched:
            return
        self.target_core = list(cells)
        self.blood_contact = None
        self.probes = []
        self.read_hits = {}
        self.sweep_queue = {FURY_ID: [], RAGE_ID: []}
        self.fury_cursor = 0
        self.rage_cursor = len(cells) - 1
        self.siege_actions = 0
        self.verify_queue = []
        self.verify_clean = 0
        self.verify_contested = False

    # -- Mode 3: Synchronized 8-Action/Tick Double-Hammer Siege -------------
    def _act_frenzy_siege(self, obs: ObservationV2, pid: str) -> AgentAction:
        assert self.target_core is not None
        target = self.target_core
        core_len = len(target)
        center = target[core_len // 2]
        sig = FURY_BYTE if pid == FURY_ID else RAGE_BYTE

        # Escape decoy / uncontested dead territory so berserkers never stall.
        if self.verify_clean >= 2 and not self.verify_contested:
            for c in target:
                self.scorched[c] = obs.current_tick + SCORCH_TTL
            self.target_core = None
            self.read_sweep_enabled = True
            return AgentAction(ActionKindV2.MOVE, operand=MAX_MOVE_STEP * self.sweep_dir[pid])

        jaw_sign = -1 if pid == FURY_ID else 1
        safe_standoff = min(self.flank_standoff, max(10, obs.self_reach - core_len - 8))
        perch_offset = jaw_sign * safe_standoff + self.flank_jitter[pid]
        desired_perch = (center + perch_offset) % self.arena

        max_cell_dist = max(self._dist(c, obs.self_anchor) for c in target)
        if max_cell_dist > obs.self_reach:
            return self._move_exact_or_step(obs, desired_perch)

        if self._dist(obs.self_anchor, desired_perch) > 16 and self.siege_actions < 2:
            return self._move_exact_or_step(obs, desired_perch)

        if self.verify_queue:
            v_cell = self.verify_queue.pop(0)
            if self._in_reach(obs, v_cell):
                return AgentAction(ActionKindV2.READ, operand=v_cell)

        self.siege_actions += 1

        if (
            self.sensing_window is not None
            and self.siege_actions % self.disrupt_cadence == 0
            and self._in_reach(obs, center)
        ):
            return AgentAction(ActionKindV2.SENSE, operand=center)

        guards = [
            a
            for a in self._contacts_by_freshness(obs)
            if self._dist(a, center) <= 34
            and (obs.current_tick - self.contacts[a]) <= 2
            and self._in_reach(obs, a)
        ]
        if guards:
            guard = guards[0]
            self.contacts.pop(guard, None)
            return AgentAction(ActionKindV2.WRITE, operand=guard, value=sig)

        if self.siege_actions % 20 == 0:
            self.verify_clean = 0
            self.verify_contested = False
            self.verify_queue = [target[0], target[-1]]

        if pid == FURY_ID:
            cell = target[self.fury_cursor % core_len]
            self.fury_cursor = (self.fury_cursor + 1) % core_len
        else:
            cell = target[self.rage_cursor % core_len]
            self.rage_cursor = (self.rage_cursor - 1) % core_len

        return AgentAction(ActionKindV2.WRITE, operand=cell, value=sig)

    # -- Mode 2: Shared Convergence & Bloodhound Probe ----------------------
    def _act_probe_scent(self, obs: ObservationV2, pid: str) -> AgentAction:
        own_core = self._own_core(obs)
        sig = FURY_BYTE if pid == FURY_ID else RAGE_BYTE

        if self.blood_contact is not None and not self.probes:
            contact = self.blood_contact
            probe_span = min(28, max(12, obs.self_reach - 16))
            jaw_sign = -1 if pid == FURY_ID else 1
            desired_perch = (contact + jaw_sign * min(self.flank_standoff, probe_span)) % self.arena
            if self._dist(contact, obs.self_anchor) > max(10, obs.self_reach - probe_span):
                return self._move_exact_or_step(obs, desired_perch)
            self.probes = self._build_stride_probes(contact, probe_span, own_core)
            self.read_hits = {}

        while self.probes:
            probe = self.probes[0]
            if probe in own_core or probe in self.read_hits:
                self.probes.pop(0)
                continue
            if not self._in_reach(obs, probe):
                return self._move_toward(obs, probe, standoff=min(20, max(8, obs.self_reach - 24)))
            self.probes.pop(0)
            return AgentAction(ActionKindV2.READ, operand=probe)

        contact = self.blood_contact
        self.blood_contact = None
        self.read_sweep_enabled = True
        self.empty_roams += 1
        if contact is not None:
            self.scorched[contact] = obs.current_tick + ROAM_COOLDOWN
            sample_tick = self.contacts.get(contact, -999)
            if (
                obs.current_tick - sample_tick <= 2
                and contact not in own_core
                and self._in_reach(obs, contact)
            ):
                self.contacts.pop(contact, None)
                return AgentAction(ActionKindV2.WRITE, operand=contact, value=sig)

        return self._act_blitz_sweep(obs, pid)

    # -- Mode 1: Twin Expanding Opposite-Arc Blitz --------------------------
    def _act_blitz_sweep(self, obs: ObservationV2, pid: str) -> AgentAction:
        own_core = self._own_core(obs)
        direction = self.sweep_dir[pid]

        # Check if any fresh un-scorched contact was banked by the twin jaw
        # (unless rage_blade is dedicated to uninterrupted roamer core-hunting).
        if not (self.empty_roams >= 2 and pid == RAGE_ID):
            fresh = [a for a in self._contacts_by_freshness(obs) if not self._is_scorched(a)]
            if fresh:
                self.blood_contact = fresh[0]
                return self._act_probe_scent(obs, pid)

        # Drain gap-free stride-8 hunting sweeps when chasing a roaming rival's hidden core.
        queue = self.sweep_queue[pid]
        while queue:
            addr = queue.pop(0)
            if addr not in own_core and not self._is_scorched(addr) and self._in_reach(obs, addr):
                return AgentAction(ActionKindV2.READ, operand=addr)

        if self.pending_home_patch is not None:
            patch = self.pending_home_patch
            self.pending_home_patch = None
            if self._in_reach(obs, patch):
                return AgentAction(ActionKindV2.WRITE, operand=patch, value=WARPATH_BYTE)

        step = self.sweep_step[pid]
        self.sweep_step[pid] = step + 1

        if step == 0:
            return AgentAction(ActionKindV2.MOVE, operand=MAX_MOVE_STEP * direction)

        move_stride = 56 if self.read_sweep_enabled else MAX_MOVE_STEP
        lap_cycles = max(2, self.arena // move_stride)
        cycle_len = 3
        cycle_idx = step // cycle_len
        if cycle_idx > 0 and step % (lap_cycles * cycle_len) == 0:
            self.sweep_dir[pid] = -direction
            direction = self.sweep_dir[pid]
            self.read_sweep_enabled = True

        phase = step % cycle_len
        if phase == 1 and self.sensing_window is not None:
            fwd = min(obs.self_reach, 58) * direction
            return AgentAction(ActionKindV2.SENSE, operand=(obs.self_anchor + fwd) % self.arena)

        if phase == 2:
            if self.read_sweep_enabled:
                self.sweep_queue[pid] = [
                    (obs.self_anchor + off) % self.arena
                    for off in (-24, -16, -8, 0, 8, 16, 24)
                    if (obs.self_anchor + off) % self.arena not in own_core
                ]
                if self.sweep_queue[pid]:
                    first = self.sweep_queue[pid].pop(0)
                    if self._in_reach(obs, first):
                        return AgentAction(ActionKindV2.READ, operand=first)
            if self.warpath_marks:
                mark_addr = (obs.self_anchor + direction * 3) % self.arena
                if mark_addr not in own_core and self._in_reach(obs, mark_addr):
                    return AgentAction(ActionKindV2.WRITE, operand=mark_addr, value=WARPATH_BYTE)
            if self._dist(obs.self_anchor, obs.own_core_base) <= 32 and self._in_reach(
                obs, obs.own_core_base
            ):
                return AgentAction(ActionKindV2.READ, operand=obs.own_core_base)

        return AgentAction(ActionKindV2.MOVE, operand=move_stride * direction)

    # -- Geometry helpers ---------------------------------------------------
    def _own_core(self, obs: ObservationV2) -> tuple[int, ...]:
        size = max(1, obs.own_core_size)
        return tuple((obs.own_core_base + i) % self.arena for i in range(size))

    def _dist(self, a: int, b: int) -> int:
        d = (a - b) % self.arena
        return min(d, self.arena - d)

    def _in_reach(self, obs: ObservationV2, address: int) -> bool:
        return self._dist(address, obs.self_anchor) <= obs.self_reach

    def _shortest_delta(self, target: int, anchor: int) -> int:
        fwd = (target - anchor) % self.arena
        bwd = fwd - self.arena
        return bwd if abs(bwd) < abs(fwd) else fwd

    @staticmethod
    def _clamp_move(delta: int) -> int:
        return max(-MAX_MOVE_STEP, min(MAX_MOVE_STEP, delta))

    def _move_exact_or_step(self, obs: ObservationV2, target: int) -> AgentAction:
        delta = self._shortest_delta(target, obs.self_anchor)
        return AgentAction(ActionKindV2.MOVE, operand=self._clamp_move(delta))

    def _move_toward(self, obs: ObservationV2, target: int, *, standoff: int) -> AgentAction:
        delta = self._shortest_delta(target, obs.self_anchor)
        if abs(delta) > standoff:
            step = max(1, min(MAX_MOVE_STEP, abs(delta) - standoff))
            return AgentAction(ActionKindV2.MOVE, operand=step if delta >= 0 else -step)
        return AgentAction(ActionKindV2.MOVE, operand=self._clamp_move(delta))

    def _contacts_by_freshness(self, obs: ObservationV2) -> list[int]:
        return sorted(
            self.contacts,
            key=lambda a: (-self.contacts[a], self._dist(a, obs.self_anchor), a),
        )

    def _is_scorched(self, address: int) -> bool:
        return any(self._dist(address, s) <= 10 for s in self.scorched)

    def _build_stride_probes(
        self, contact: int, span: int, own_core: tuple[int, ...]
    ) -> list[int]:
        offsets = [0]
        d = 6
        while d <= span:
            offsets.append(d)
            offsets.append(-d)
            d += 6
        return [
            addr
            for addr in ((contact + off) % self.arena for off in offsets)
            if addr not in own_core
        ]


def create_agent() -> PyreBerserkerAgent:
    return PyreBerserkerAgent()
