"""Lattice Architect -- Territorial Web-Builder & Coordinated Siege Grandmaster.

COMBAT PERSONALITY
    Lattice Architect plays Bytefray in two unmistakable acts:

    **Act I -- Imperial Infrastructure**:
    - ``citadel_warden`` (reach 72, 25% quota): Holds armored off-core
      bastion posts, continuously audits the 8-cell core, sweeps wide perimeter
      SENSE arcs (covering +-65 cells around the citadel!) to detect and
      counter-disrupt incoming hunters, constructs a gleaming territory
      curtain around home when calm, and drops into **Citadel Lockdown**
      (rapid multi-cell recovery + counter-snipes) whenever breached.
    - ``lattice_probe`` (reach 64, 37.5% quota): Expands clockwise in geometric
      32-cell steps, building luminous pylon ribs while sweeping gap-free
      stride-8 READ surveys and forward SENSE fans. Any enemy cell or
      overwritten pylon triggers immediate triangulation.
    - ``siege_lance`` (reach 96, 37.5% quota): Expands the mirror
      counter-clockwise wing during Act I with gap-free stride-8 surveys and
      luminous ribs, painting a symmetrical twin-wing territory empire across
      the ring.

    **Act II -- Coordinated Spotter + Artillery Siege**:
    - Once an enemy stronghold is verified, ``lattice_probe`` enters Spotter
      mode (pinning & stunning enemy defenders with SENSE + precision WRITEs
      and verifying live resistance) while ``siege_lance`` closes into
      artillery range for relentless interleaved Core Annexation volleys!
    - **Citadel Recovery Comebacks**: If ``citadel_warden`` enters Lockdown
      under heavy pressure and no enemy stronghold is yet locked, ``siege_lance``
      recalls to counter-disrupt the intruder and restore the citadel.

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

WARDEN_ID = "citadel_warden"
PROBE_ID = "lattice_probe"
LANCE_ID = "siege_lance"

BASE_WARDEN_REACH = 72
BASE_PROBE_REACH = 64
BASE_LANCE_REACH = 96

WARDEN_SHARE = 0.25
PROBE_SHARE = 0.375
LANCE_SHARE = 0.375

MAX_MOVE_STEP = 64

CITADEL_BYTE = 0xC1
LATTICE_BYTE = 0xC5
SIEGE_BYTE = 0xC9

DEFAULT_RIB_WIDTH = 5
DEFAULT_CURTAIN_RADIUS = 18
DEFAULT_CITADEL_SCAN_INTERVAL = 4

WARDEN_POSTS = (-16, 24, -22, 30)
WARDEN_WATCH_OFFSETS = (0, 48, -48, 24, -24)
ANNEX_ORDER = (0, 4, 1, 5, 2, 6, 3, 7)

CONTACT_TTL = 28
SCORCH_TTL = 38


def _clamp_reach(desired: int, arena: int) -> int:
    if arena <= 16:
        return max(1, arena - 1)
    return max(8, min(desired, arena // 2 - 1, arena - 1))


class LatticeArchitectAgent(AgentV2):
    """Three-process territorial architect: armored citadel warden, surveyor, siege artillery."""

    def __init__(self) -> None:
        self.arena: int = 512
        self.agent_id: str = "A"
        self.sensing_window: int | None = None
        self.rng: random.Random = random.Random(0)

        self.rib_width: int = DEFAULT_RIB_WIDTH
        self.curtain_radius: int = DEFAULT_CURTAIN_RADIUS
        self.citadel_scan_interval: int = DEFAULT_CITADEL_SCAN_INTERVAL

        self.probe_dir: int = 1
        self.lance_dir: int = -1

        self.last_action: dict[str, tuple[ActionKindV2, int | None]] = {}
        self.last_seen_tick: dict[str, int] = {}

        # Shared intelligence & territorial state.
        self.contacts: dict[int, int] = {}
        self.scorched: dict[int, int] = {}
        self.pylon_centers: list[int] = []

        # Citadel warden state.
        self.warden_actions: int = 0
        self.warden_post_idx: int = 0
        self.warden_watch_idx: int = 0
        self.warden_audit_idx: int = 0
        self.warden_repairs: list[int] = []
        self.home_breached: set[int] = set()
        self.curtain_queue: list[int] = []
        self.curtain_initialized: bool = False
        self.warden_need_shift: bool = False
        self.warden_lockdown_ticks: int = 0
        self.warden_refresh_idx: int = 0

        # Probe / triangulation state.
        self.probe_step: int = 0
        self.probe_rib_cells: list[int] = []
        self.probe_survey_queue: list[int] = []
        self.probe_queue: list[int] = []
        self.probe_hits: dict[int, bool] = {}
        self.probe_focus_contact: int | None = None
        self.probe_spot_ticks: int = 0

        # Lance / Act I wing & Act II siege state.
        self.lance_step: int = 0
        self.lance_rib_cells: list[int] = []
        self.lance_survey_queue: list[int] = []
        self.stronghold: list[int] | None = None
        self.pinned_guard: int | None = None
        self.pinned_guard_tick: int = -999
        self.last_guard_stun_tick: int = -1
        self.siege_writes: int = 0
        self.verify_queue: list[int] = []
        self.verify_clean: int = 0
        self.verify_contested: bool = False
        self.lance_standoff_sign: int = 1

    def reset(self, context: MatchContextV2) -> None:
        self.__init__()
        self.arena = context.arena_size
        self.agent_id = context.agent_id
        self.sensing_window = context.sensing_window
        self.rng = context.rng

        params = getattr(context, "parameters", {}) or {}
        self.rib_width = int(params.get("rib_width", DEFAULT_RIB_WIDTH))
        self.curtain_radius = int(params.get("curtain_radius", DEFAULT_CURTAIN_RADIUS))
        self.citadel_scan_interval = int(
            params.get("citadel_scan_interval", DEFAULT_CITADEL_SCAN_INTERVAL)
        )

        self.probe_dir = 1 if self.rng.random() < 0.5 else -1
        self.lance_dir = -self.probe_dir
        self.warden_post_idx = self.rng.randrange(len(WARDEN_POSTS))
        self.lance_standoff_sign = self.lance_dir

    def declare_processes(self) -> list[ProcessDeclaration]:
        return [
            ProcessDeclaration(
                id=WARDEN_ID,
                reach=_clamp_reach(BASE_WARDEN_REACH, self.arena),
                share=WARDEN_SHARE,
            ),
            ProcessDeclaration(
                id=PROBE_ID,
                reach=_clamp_reach(BASE_PROBE_REACH, self.arena),
                share=PROBE_SHARE,
            ),
            ProcessDeclaration(
                id=LANCE_ID,
                reach=_clamp_reach(BASE_LANCE_REACH, self.arena),
                share=LANCE_SHARE,
            ),
        ]

    def act(self, observation: ObservationV2) -> AgentAction:
        disrupted = self._ingest_feedback(observation)
        pid = observation.self_process_id
        if pid == WARDEN_ID:
            action = self._act_warden(observation, disrupted)
        elif pid == PROBE_ID:
            action = self._act_probe(observation, disrupted)
        else:
            action = self._act_lance(observation, disrupted)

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
            if self.stronghold is not None:
                center = self.stronghold[len(self.stronghold) // 2]
                near_target = [
                    a for a in obs.previous_sense_anchors if self._dist(a, center) <= 34
                ]
                if near_target:
                    self.pinned_guard = min(near_target, key=lambda a: (self._dist(a, center), a))
                    self.pinned_guard_tick = obs.previous_action_tick
                elif prev_addr is not None and self._dist(prev_addr, center) <= 8:
                    self.pinned_guard = None

        if prev_kind is ActionKindV2.READ and prev_addr is not None and obs.previous_action_applied:
            owner = obs.previous_read_owner
            if prev_addr in own_core:
                if owner != self.agent_id:
                    self.home_breached.add(prev_addr)
                    self.warden_lockdown_ticks = max(self.warden_lockdown_ticks, 6)
                    if prev_addr not in self.warden_repairs:
                        self.warden_repairs.insert(0, prev_addr)
                else:
                    self.home_breached.discard(prev_addr)
            else:
                is_enemy = owner not in (None, self.agent_id)
                if self.stronghold is not None and prev_addr in self.stronghold:
                    if is_enemy:
                        self.verify_contested = True
                        self.verify_clean = 0
                    else:
                        self.verify_clean += 1
                else:
                    self.probe_hits[prev_addr] = is_enemy
                    if is_enemy and self.stronghold is None:
                        self._triangulate_enemy_cell(obs, prev_addr)

        horizon = obs.current_tick - CONTACT_TTL
        self.contacts = {a: t for a, t in self.contacts.items() if t >= horizon}
        self.scorched = {a: exp for a, exp in self.scorched.items() if exp > obs.current_tick}
        return disrupted

    def _triangulate_enemy_cell(self, obs: ObservationV2, hit_addr: int) -> None:
        own_core = self._own_core(obs)
        core_size = max(1, obs.own_core_size)

        run = self._find_enemy_run(core_size)
        if run is not None:
            self._lock_stronghold(run)
            return

        neighbors: list[int] = []
        for dist in range(1, core_size):
            for sign in (-1, 1):
                c = (hit_addr + sign * dist) % self.arena
                if c not in own_core and c not in self.probe_hits:
                    neighbors.append(c)
        if neighbors:
            self.probe_queue = neighbors + [p for p in self.probe_queue if p not in neighbors]
            if self.probe_focus_contact is None:
                self.probe_focus_contact = hit_addr
        else:
            left = hit_addr
            steps = 0
            while steps < core_size and self.probe_hits.get((left - 1) % self.arena, False):
                left = (left - 1) % self.arena
                steps += 1
            right = hit_addr
            rsteps = 0
            while rsteps < core_size and self.probe_hits.get((right + 1) % self.arena, False):
                right = (right + 1) % self.arena
                rsteps += 1
            if 1 + steps + rsteps >= 4:
                window = [(left + i) % self.arena for i in range(core_size)]
                if not any(c in own_core for c in window):
                    self._lock_stronghold(window)
            else:
                self.scorched[hit_addr] = obs.current_tick + 14

    def _find_enemy_run(self, core_size: int) -> list[int] | None:
        enemy_cells = sorted(a for a, owned in self.probe_hits.items() if owned)
        for start in enemy_cells:
            if self.probe_hits.get((start - 1) % self.arena, False):
                continue
            run = [start]
            while len(run) < core_size and self.probe_hits.get((run[-1] + 1) % self.arena, False):
                run.append((run[-1] + 1) % self.arena)
            if len(run) >= core_size:
                return run[:core_size]
        return None

    def _lock_stronghold(self, cells: list[int]) -> None:
        if cells[0] in self.scorched:
            return
        self.stronghold = list(cells)
        self.pinned_guard = None
        self.pinned_guard_tick = -999
        self.last_guard_stun_tick = -1
        self.probe_queue = []
        self.probe_hits = {}
        self.probe_focus_contact = None
        self.siege_writes = 0
        self.verify_queue = []
        self.verify_clean = 0
        self.verify_contested = False

    # -- Citadel Warden (Armored Bastion & Wide Counter-Battery) ------------
    def _act_warden(self, obs: ObservationV2, disrupted: bool) -> AgentAction:
        own_core = self._own_core(obs)
        core_len = len(own_core)
        home_mid = (obs.own_core_base + core_len // 2) % self.arena
        self.warden_actions += 1

        if not self.curtain_initialized:
            self.curtain_initialized = True
            self.curtain_queue = self._build_citadel_curtain(obs, own_core)

        if disrupted:
            self.warden_need_shift = True
            self.warden_lockdown_ticks = max(self.warden_lockdown_ticks, 6)

        if self.warden_lockdown_ticks > 0 and self.last_seen_tick.get(WARDEN_ID, 0) < obs.current_tick:
            self.warden_lockdown_ticks -= 1

        max_post_off = max(9, obs.self_reach - core_len - 4)
        raw_post = WARDEN_POSTS[self.warden_post_idx]
        clamped_post = max(-max_post_off, min(max_post_off, raw_post))
        post = (obs.own_core_base + clamped_post) % self.arena

        if obs.self_anchor in own_core or (self.warden_need_shift and obs.self_anchor != post):
            if self.warden_need_shift and obs.self_anchor == post:
                self._shift_warden_post()
                raw_post = WARDEN_POSTS[self.warden_post_idx]
                clamped_post = max(-max_post_off, min(max_post_off, raw_post))
                post = (obs.own_core_base + clamped_post) % self.arena
            self.warden_need_shift = False
            delta = self._shortest_delta(post, obs.self_anchor)
            if delta != 0:
                return AgentAction(ActionKindV2.MOVE, operand=self._clamp_move(delta))

        # Priority 1: Immediately repair any proven breached core cell!
        while self.warden_repairs:
            cell = self.warden_repairs.pop(0)
            if self._in_reach(obs, cell):
                self.home_breached.discard(cell)
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=CITADEL_BYTE)

        # Priority 2: Counter-disrupt any fresh intruder inside our 88-cell citadel defense zone!
        intruders = [
            a
            for a in self._contacts_by_freshness(obs)
            if (obs.current_tick - self.contacts[a]) <= 2
            and self._in_reach(obs, a)
            and a not in own_core
        ]
        if intruders:
            target = intruders[0]
            self.contacts.pop(target, None)
            self.warden_lockdown_ticks = max(self.warden_lockdown_ticks, 4)
            self._shift_warden_post()
            self.warden_need_shift = True
            return AgentAction(ActionKindV2.WRITE, operand=target, value=CITADEL_BYTE)

        # Priority 3: Citadel Lockdown -- rapid core armor refresh + counter-battery SENSE!
        if self.warden_lockdown_ticks > 0:
            if self.sensing_window is not None and self.warden_actions % 3 == 0:
                watch_off = WARDEN_WATCH_OFFSETS[self.warden_watch_idx % len(WARDEN_WATCH_OFFSETS)]
                self.warden_watch_idx += 1
                max_watch = max(0, obs.self_reach - 16)
                center = (home_mid + max(-max_watch, min(max_watch, watch_off))) % self.arena
                if self._in_reach(obs, center):
                    return AgentAction(ActionKindV2.SENSE, operand=center)
            cell = own_core[ANNEX_ORDER[self.warden_refresh_idx % core_len] % core_len]
            self.warden_refresh_idx += 1
            if self._in_reach(obs, cell):
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=CITADEL_BYTE)

        # Priority 4: Scheduled wide perimeter SENSE covering long-range approaches!
        if (
            self.sensing_window is not None
            and self.warden_actions % self.citadel_scan_interval == 0
        ):
            watch_off = WARDEN_WATCH_OFFSETS[self.warden_watch_idx % len(WARDEN_WATCH_OFFSETS)]
            self.warden_watch_idx += 1
            max_watch = max(0, obs.self_reach - 16)
            clamped_watch = max(-max_watch, min(max_watch, watch_off))
            center = (home_mid + clamped_watch) % self.arena
            if self._in_reach(obs, center):
                return AgentAction(ActionKindV2.SENSE, operand=center)

        # Priority 5: Fortify outer citadel territory curtain when calm.
        if not self.home_breached and self.curtain_queue and self.warden_actions % 2 == 1:
            while self.curtain_queue:
                c_cell = self.curtain_queue.pop(0)
                if c_cell not in own_core and self._in_reach(obs, c_cell):
                    return AgentAction(ActionKindV2.WRITE, operand=c_cell, value=CITADEL_BYTE)

        # Priority 6: Disciplined core integrity READ audit.
        cell = own_core[ANNEX_ORDER[self.warden_audit_idx % core_len] % core_len]
        self.warden_audit_idx += 1
        if self._in_reach(obs, cell):
            return AgentAction(ActionKindV2.READ, operand=cell)
        return self._move_exact_or_step(obs, post)

    def _shift_warden_post(self) -> None:
        choices = [i for i in range(len(WARDEN_POSTS)) if i != self.warden_post_idx]
        self.warden_post_idx = self.rng.choice(choices)

    def _build_citadel_curtain(
        self, obs: ObservationV2, own_core: tuple[int, ...]
    ) -> list[int]:
        radius = min(self.curtain_radius, max(8, obs.self_reach - 16))
        core_len = len(own_core)
        cells: list[int] = []
        for dist in range(1, radius + 1):
            left = (obs.own_core_base - dist) % self.arena
            right = (obs.own_core_base + core_len - 1 + dist) % self.arena
            if left not in own_core:
                cells.append(left)
            if right not in own_core and right != left:
                cells.append(right)
        return cells

    # -- Lattice Probe (Surveyor, Pylon Builder & Act II Spotter) -----------
    def _act_probe(self, obs: ObservationV2, disrupted: bool) -> AgentAction:
        own_core = self._own_core(obs)
        home_mid = (obs.own_core_base + max(1, obs.own_core_size) // 2) % self.arena

        if self.stronghold is not None:
            return self._act_probe_spotter(obs, disrupted)

        if self.probe_queue:
            while self.probe_queue:
                addr = self.probe_queue[0]
                if addr in own_core or addr in self.probe_hits:
                    self.probe_queue.pop(0)
                    continue
                if not self._in_reach(obs, addr):
                    return self._move_toward(obs, addr, standoff=min(24, max(8, obs.self_reach - 20)))
                self.probe_queue.pop(0)
                return AgentAction(ActionKindV2.READ, operand=addr)
            if self.probe_focus_contact is not None:
                self.scorched[self.probe_focus_contact] = obs.current_tick + 16
                self.probe_focus_contact = None

        away = [
            a
            for a in self._contacts_by_freshness(obs)
            if self._dist(a, home_mid) > 40 and not self._is_scorched(a)
        ]
        if away:
            contact = away[0]
            span = min(24, max(12, obs.self_reach - 16))
            if self._dist(contact, obs.self_anchor) > max(8, obs.self_reach - span):
                return self._move_toward(obs, contact, standoff=max(8, obs.self_reach - span))
            self.contacts.pop(contact, None)
            self.probe_focus_contact = contact
            self.probe_hits = {}
            self.probe_queue = self._build_stride_probes(contact, span, own_core)
            if self.probe_queue:
                first = self.probe_queue.pop(0)
                if self._in_reach(obs, first):
                    return AgentAction(ActionKindV2.READ, operand=first)

        return self._act_probe_build_wing(obs, own_core)

    def _act_probe_spotter(self, obs: ObservationV2, disrupted: bool) -> AgentAction:
        assert self.stronghold is not None
        target = self.stronghold
        core_len = len(target)
        center = target[core_len // 2]

        if self.verify_clean >= 2 and not self.verify_contested:
            for c in target:
                self.scorched[c] = obs.current_tick + SCORCH_TTL
            self.stronghold = None
            self.pinned_guard = None
            return AgentAction(ActionKindV2.MOVE, operand=MAX_MOVE_STEP * self.probe_dir)

        spot_standoff = min(24, max(10, obs.self_reach - core_len - 8))
        spot_perch = (center - self.lance_standoff_sign * spot_standoff) % self.arena

        if disrupted:
            return AgentAction(ActionKindV2.MOVE, operand=self.rng.choice((-10, 10)))

        if max(self._dist(c, obs.self_anchor) for c in target) > obs.self_reach:
            return self._move_exact_or_step(obs, spot_perch)

        if self.pinned_guard is not None and (obs.current_tick - self.pinned_guard_tick) > 2:
            self.pinned_guard = None

        # Spotter Guard-Lock: silence a freshly sensed defender once per tick!
        if (
            self.pinned_guard is not None
            and self.last_guard_stun_tick != obs.current_tick
            and self._in_reach(obs, self.pinned_guard)
        ):
            self.last_guard_stun_tick = obs.current_tick
            return AgentAction(ActionKindV2.WRITE, operand=self.pinned_guard, value=LATTICE_BYTE)

        if self.verify_queue:
            v_cell = self.verify_queue.pop(0)
            if self._in_reach(obs, v_cell):
                return AgentAction(ActionKindV2.READ, operand=v_cell)

        self.probe_spot_ticks += 1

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
            self.pinned_guard = guard
            self.pinned_guard_tick = obs.current_tick
            self.last_guard_stun_tick = obs.current_tick
            return AgentAction(ActionKindV2.WRITE, operand=guard, value=LATTICE_BYTE)

        if (
            self.sensing_window is not None
            and self.probe_spot_ticks % 4 == 1
            and self._in_reach(obs, center)
        ):
            return AgentAction(ActionKindV2.SENSE, operand=center)

        cell = target[ANNEX_ORDER[(self.probe_spot_ticks + 4) % core_len] % core_len]
        return AgentAction(ActionKindV2.WRITE, operand=cell, value=LATTICE_BYTE)

    def _act_probe_build_wing(self, obs: ObservationV2, own_core: tuple[int, ...]) -> AgentAction:
        # Drain gap-free stride-8 survey READs first so no 8-cell core is ever skipped!
        while self.probe_survey_queue:
            addr = self.probe_survey_queue.pop(0)
            if addr not in own_core and not self._is_scorched(addr) and self._in_reach(obs, addr):
                return AgentAction(ActionKindV2.READ, operand=addr)

        # Finish any in-progress luminous pylon rib cells.
        while self.probe_rib_cells:
            cell = self.probe_rib_cells.pop(0)
            if cell not in own_core and self._in_reach(obs, cell):
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=LATTICE_BYTE)

        step = self.probe_step
        self.probe_step += 1

        if step == 0:
            return AgentAction(ActionKindV2.MOVE, operand=32 * self.probe_dir)

        phase = step % 4
        if phase == 1 and self.sensing_window is not None:
            fwd = min(obs.self_reach, 48) * self.probe_dir
            return AgentAction(ActionKindV2.SENSE, operand=(obs.self_anchor + fwd) % self.arena)
        if phase == 2:
            # Queue gap-free stride-8 READs across the full 32-cell step!
            self.probe_survey_queue = [
                (obs.self_anchor + off * self.probe_dir) % self.arena
                for off in (0, 8, 16, 24)
                if (obs.self_anchor + off * self.probe_dir) % self.arena not in own_core
            ]
            if self.probe_survey_queue:
                first = self.probe_survey_queue.pop(0)
                if self._in_reach(obs, first):
                    return AgentAction(ActionKindV2.READ, operand=first)
        if phase == 3:
            half = self.rib_width // 2
            rib = [
                (obs.self_anchor + i) % self.arena
                for i in range(-half, -half + self.rib_width)
            ]
            self.probe_rib_cells = [c for c in rib if c not in own_core]
            self.pylon_centers.append(obs.self_anchor)
            if self.probe_rib_cells:
                first = self.probe_rib_cells.pop(0)
                if self._in_reach(obs, first):
                    return AgentAction(ActionKindV2.WRITE, operand=first, value=LATTICE_BYTE)

        return AgentAction(ActionKindV2.MOVE, operand=32 * self.probe_dir)

    # -- Siege Lance (Mirror Wing Builder & Act II Artillery Finisher) ------
    def _act_lance(self, obs: ObservationV2, disrupted: bool) -> AgentAction:
        own_core = self._own_core(obs)
        home_mid = (obs.own_core_base + max(1, obs.own_core_size) // 2) % self.arena

        if disrupted:
            self.lance_standoff_sign = -self.lance_standoff_sign

        # Emergency Citadel Recall when home is under heavy attack and no enemy stronghold locked.
        if (len(self.home_breached) >= 1 or self.warden_lockdown_ticks >= 3) and (
            self.stronghold is None
        ):
            intruders = [
                a
                for a in self._contacts_by_freshness(obs)
                if self._dist(a, home_mid) <= 84 and (obs.current_tick - self.contacts[a]) <= 3
            ]
            if intruders:
                intruder = intruders[0]
                if self._in_reach(obs, intruder):
                    self.contacts.pop(intruder, None)
                    return AgentAction(ActionKindV2.WRITE, operand=intruder, value=SIEGE_BYTE)
                return self._move_toward(obs, intruder, standoff=24)
            if self.home_breached:
                breached = min(self.home_breached)
                if self._in_reach(obs, breached):
                    self.home_breached.discard(breached)
                    return AgentAction(ActionKindV2.WRITE, operand=breached, value=CITADEL_BYTE)
                return self._move_toward(obs, breached, standoff=24)

        if self.stronghold is not None:
            return self._act_lance_siege(obs)

        return self._act_lance_build_wing(obs, own_core)

    def _act_lance_siege(self, obs: ObservationV2) -> AgentAction:
        assert self.stronghold is not None
        target = self.stronghold
        core_len = len(target)
        center = target[core_len // 2]

        standoff = min(40, max(14, obs.self_reach - core_len - 16))
        artillery_perch = (center + self.lance_standoff_sign * standoff) % self.arena

        if max(self._dist(c, obs.self_anchor) for c in target) > obs.self_reach:
            return self._move_exact_or_step(obs, artillery_perch)

        if self.pinned_guard is not None and (obs.current_tick - self.pinned_guard_tick) > 2:
            self.pinned_guard = None

        # Coordinated Guard-Lock backup: if spotter hasn't stunned the guard this tick, artillery does!
        if (
            self.pinned_guard is not None
            and self.last_guard_stun_tick != obs.current_tick
            and self._in_reach(obs, self.pinned_guard)
        ):
            self.last_guard_stun_tick = obs.current_tick
            return AgentAction(ActionKindV2.WRITE, operand=self.pinned_guard, value=SIEGE_BYTE)

        self.siege_writes += 1

        if self.siege_writes % 16 == 0 and not self.verify_queue:
            self.verify_clean = 0
            self.verify_contested = False
            self.verify_queue = [target[0], target[core_len // 2]]

        if self.siege_writes % 5 == 0:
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
                self.pinned_guard = guard
                self.last_guard_stun_tick = obs.current_tick
                return AgentAction(ActionKindV2.WRITE, operand=guard, value=SIEGE_BYTE)

        cell = target[ANNEX_ORDER[self.siege_writes % core_len] % core_len]
        return AgentAction(ActionKindV2.WRITE, operand=cell, value=SIEGE_BYTE)

    def _act_lance_build_wing(self, obs: ObservationV2, own_core: tuple[int, ...]) -> AgentAction:
        # Drain gap-free stride-8 survey READs along the mirror wing.
        while self.lance_survey_queue:
            addr = self.lance_survey_queue.pop(0)
            if addr not in own_core and not self._is_scorched(addr) and self._in_reach(obs, addr):
                return AgentAction(ActionKindV2.READ, operand=addr)

        while self.lance_rib_cells:
            cell = self.lance_rib_cells.pop(0)
            if cell not in own_core and self._in_reach(obs, cell):
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=SIEGE_BYTE)

        step = self.lance_step
        self.lance_step += 1

        if step == 0:
            return AgentAction(ActionKindV2.MOVE, operand=40 * self.lance_dir)

        phase = step % 4
        if phase == 1 and self.sensing_window is not None:
            fwd = min(obs.self_reach, 68) * self.lance_dir
            return AgentAction(ActionKindV2.SENSE, operand=(obs.self_anchor + fwd) % self.arena)
        if phase == 2:
            self.lance_survey_queue = [
                (obs.self_anchor + off * self.lance_dir) % self.arena
                for off in (0, 8, 16, 24, 32)
                if (obs.self_anchor + off * self.lance_dir) % self.arena not in own_core
            ]
            if self.lance_survey_queue:
                first = self.lance_survey_queue.pop(0)
                if self._in_reach(obs, first):
                    return AgentAction(ActionKindV2.READ, operand=first)
        if phase == 3:
            half = self.rib_width // 2
            rib = [
                (obs.self_anchor + i) % self.arena
                for i in range(-half, -half + self.rib_width)
            ]
            self.lance_rib_cells = [c for c in rib if c not in own_core]
            if self.lance_rib_cells:
                first = self.lance_rib_cells.pop(0)
                if self._in_reach(obs, first):
                    return AgentAction(ActionKindV2.WRITE, operand=first, value=SIEGE_BYTE)

        return AgentAction(ActionKindV2.MOVE, operand=40 * self.lance_dir)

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
        d = 7
        while d <= span:
            offsets.append(d)
            offsets.append(-d)
            d += 7
        return [
            addr
            for addr in ((contact + off) % self.arena for off in offsets)
            if addr not in own_core
        ]


def create_agent() -> LatticeArchitectAgent:
    return LatticeArchitectAgent()
