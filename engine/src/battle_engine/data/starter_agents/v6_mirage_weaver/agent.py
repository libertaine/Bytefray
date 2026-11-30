"""Mirage Weaver -- Active Sensing Phantom & Decoy Trickster.

COMBAT PERSONALITY
    Under bytefray-rules-6-alpha1, SENSE returns only anonymous process anchor
    addresses -- never roles, never identities, and never core locations.
    Mirage Weaver turns that fog of war into an active weapon:

    - ``decoy_scout`` (reach 48, 25% quota): Vaults away from home on tick 1
      and weaves gleaming 8-cell ``0xCE`` "mirage cores" in empty sectors while
      running wide radar sweeps. Whenever an enemy approaches its illusion or
      takes a shot at it, it vanishes with a full-stride leap to a new sector
      and relays the hunter's anchor to ``phantom_blade``.
    - ``phantom_blade`` (reach 80, 50% quota): Sweeps the opposite hemisphere,
      converges on shared sightings, pinpoints real 8-cell enemy cores with
      compact stride-7 probes (and gap-free stride-8 sweeps against roamers),
      and attacks using "flicker-step" repositioning paired with guard-lock
      disruption bursts: silencing a defender at tick start before hammering
      the core and blinking to fresh firing angles.
    - ``veil_warden`` (reach 64, 25% quota): Never sits on ``own_core_base``!
      Hides on distant shadow perches (+-44..+-52 cells from core, still within
      reach of all 8 core cells) so any hunter scanning the warden finds empty
      memory instead of Mirage Weaver's true core. On detecting a real breach,
      it enters Phantom Lockdown -- rapidly refreshing core cells and scanning
      for the intruder to disrupt it before blinking to the opposite shadow.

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

DECOY_ID = "decoy_scout"
BLADE_ID = "phantom_blade"
WARDEN_ID = "veil_warden"

BASE_DECOY_REACH = 48
BASE_BLADE_REACH = 80
BASE_WARDEN_REACH = 64

DECOY_SHARE = 0.25
BLADE_SHARE = 0.50
WARDEN_SHARE = 0.25

MAX_MOVE_STEP = 64
MIRAGE_BYTE = 0xCE
BLADE_BYTE = 0xA9
WARDEN_BYTE = 0xA7

DEFAULT_FLICKER_CADENCE = 3
DEFAULT_MIRAGE_CLUSTER_SIZE = 8
DEFAULT_VEIL_SCAN_INTERVAL = 4

# Distant shadow perches: far enough that probing around the warden misses the real core,
# yet close enough (<= 64 - 8 = 56) that all 8 core cells remain inside warden reach!
SHADOW_PERCHES = (-44, 48, -50, 54)
CORE_AUDIT_ORDER = (0, 4, 2, 6, 1, 5, 3, 7)
BLADE_ANGLE_OFFSETS = (-54, 54, -36, 36, -62, 62)
WARDEN_SCAN_OFFSETS = (0, 32, -32)
CONTACT_TTL = 26
SCORCH_TTL = 38


def _clamp_reach(desired: int, arena: int) -> int:
    if arena <= 16:
        return max(1, arena - 1)
    return max(8, min(desired, arena // 2 - 1, arena - 1))


class MirageWeaverAgent(AgentV2):
    """Three-process Active Sensing trickster: decoy mirages, flicker assassin, shadow warden."""

    def __init__(self) -> None:
        self.arena: int = 512
        self.agent_id: str = "A"
        self.sensing_window: int | None = None
        self.rng: random.Random = random.Random(0)

        self.flicker_cadence: int = DEFAULT_FLICKER_CADENCE
        self.mirage_cluster_size: int = DEFAULT_MIRAGE_CLUSTER_SIZE
        self.veil_scan_interval: int = DEFAULT_VEIL_SCAN_INTERVAL

        self.decoy_dir: int = 1
        self.blade_dir: int = -1

        # Per-process action memory and callback-gap tracking.
        self.last_action: dict[str, tuple[ActionKindV2, int | None]] = {}
        self.last_seen_tick: dict[str, int] = {}

        # Shared intelligence (legitimate delivered SENSE and READ facts only).
        self.contacts: dict[int, int] = {}  # enemy anchor -> sample tick
        self.scorched: dict[int, int] = {}  # address -> expiry tick
        self.mirage_cells: set[int] = set()

        # Decoy state.
        self.decoy_phase: str = "deploy"
        self.decoy_target_site: int | None = None
        self.decoy_paint_index: int = 0
        self.decoy_steps: int = 0
        self.decoy_just_sensed: bool = False

        # Blade state.
        self.blade_search_step: int = 0
        self.blade_sweep_reads: bool = False
        self.blade_sweep_queue: list[int] = []
        self.blade_probes: list[int] = []
        self.blade_probe_anchor: int | None = None
        self.blade_read_hits: dict[int, bool] = {}
        self.blade_target_core: list[int] | None = None
        self.blade_siege_writes: int = 0
        self.blade_angle_idx: int = 0
        self.blade_verify_queue: list[int] = []
        self.blade_verify_clean: int = 0
        self.blade_verify_contested: bool = False
        self.blade_flicker_needed: bool = False
        self.blade_pinned_guard: int | None = None
        self.blade_pinned_guard_tick: int = -999
        self.blade_last_guard_stun_tick: int = -1

        # Warden state.
        self.warden_actions: int = 0
        self.warden_perch_idx: int = 0
        self.warden_scan_idx: int = 0
        self.warden_audit_idx: int = 0
        self.warden_repairs: list[int] = []
        self.home_breached_cells: set[int] = set()
        self.warden_lockdown_ticks: int = 0
        self.warden_refresh_cursor: int = 0
        self.warden_need_hop: bool = False

    def reset(self, context: MatchContextV2) -> None:
        self.__init__()
        self.arena = context.arena_size
        self.agent_id = context.agent_id
        self.sensing_window = context.sensing_window
        self.rng = context.rng

        params = getattr(context, "parameters", {}) or {}
        self.flicker_cadence = int(params.get("flicker_cadence", DEFAULT_FLICKER_CADENCE))
        self.mirage_cluster_size = int(
            params.get("mirage_cluster_size", DEFAULT_MIRAGE_CLUSTER_SIZE)
        )
        self.veil_scan_interval = int(
            params.get("veil_scan_interval", DEFAULT_VEIL_SCAN_INTERVAL)
        )

        self.decoy_dir = 1 if self.rng.random() < 0.5 else -1
        self.blade_dir = -self.decoy_dir
        self.warden_perch_idx = self.rng.randrange(len(SHADOW_PERCHES))
        self.blade_angle_idx = self.rng.randrange(len(BLADE_ANGLE_OFFSETS))

    def declare_processes(self) -> list[ProcessDeclaration]:
        return [
            ProcessDeclaration(
                id=DECOY_ID,
                reach=_clamp_reach(BASE_DECOY_REACH, self.arena),
                share=DECOY_SHARE,
            ),
            ProcessDeclaration(
                id=BLADE_ID,
                reach=_clamp_reach(BASE_BLADE_REACH, self.arena),
                share=BLADE_SHARE,
            ),
            ProcessDeclaration(
                id=WARDEN_ID,
                reach=_clamp_reach(BASE_WARDEN_REACH, self.arena),
                share=WARDEN_SHARE,
            ),
        ]

    def act(self, observation: ObservationV2) -> AgentAction:
        disrupted = self._ingest_feedback(observation)
        pid = observation.self_process_id
        if pid == DECOY_ID:
            action = self._act_decoy(observation, disrupted)
        elif pid == WARDEN_ID:
            action = self._act_warden(observation, disrupted)
        else:
            action = self._act_blade(observation, disrupted)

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
            if self.blade_target_core is not None:
                center = self.blade_target_core[len(self.blade_target_core) // 2]
                near_target = [
                    a for a in obs.previous_sense_anchors if self._dist(a, center) <= 32
                ]
                if near_target:
                    self.blade_pinned_guard = min(
                        near_target, key=lambda a: (self._dist(a, center), a)
                    )
                    self.blade_pinned_guard_tick = obs.previous_action_tick
                elif prev_addr is not None and self._dist(prev_addr, center) <= 8:
                    self.blade_pinned_guard = None

        if prev_kind is ActionKindV2.READ and prev_addr is not None and obs.previous_action_applied:
            owner = obs.previous_read_owner
            if prev_addr in own_core:
                if owner != self.agent_id:
                    self.home_breached_cells.add(prev_addr)
                    self.warden_lockdown_ticks = max(self.warden_lockdown_ticks, 6)
                    if prev_addr not in self.warden_repairs:
                        self.warden_repairs.insert(0, prev_addr)
                else:
                    self.home_breached_cells.discard(prev_addr)
            else:
                is_enemy = owner not in (None, self.agent_id)
                if self.blade_target_core is not None and prev_addr in self.blade_target_core:
                    if is_enemy:
                        self.blade_verify_contested = True
                        self.blade_verify_clean = 0
                    else:
                        self.blade_verify_clean += 1
                else:
                    self.blade_read_hits[prev_addr] = is_enemy
                    if is_enemy and self.blade_target_core is None:
                        self._lock_or_refine_hit(obs, prev_addr)

        horizon = obs.current_tick - CONTACT_TTL
        self.contacts = {a: t for a, t in self.contacts.items() if t >= horizon}
        self.scorched = {a: exp for a, exp in self.scorched.items() if exp > obs.current_tick}
        return disrupted

    def _lock_or_refine_hit(self, obs: ObservationV2, hit_addr: int) -> None:
        own_core = self._own_core(obs)
        core_size = max(1, obs.own_core_size)
        run = self._find_enemy_run(core_size)
        if run is not None:
            self._commit_target(run)
            return
        boundary_probes: list[int] = []
        for step in range(1, core_size):
            for sign in (-1, 1):
                cand = (hit_addr + sign * step) % self.arena
                if cand not in own_core and cand not in self.blade_read_hits:
                    boundary_probes.append(cand)
        if boundary_probes:
            self.blade_probes = boundary_probes + [
                p for p in self.blade_probes if p not in boundary_probes
            ]
        else:
            left = hit_addr
            steps = 0
            while steps < core_size and self.blade_read_hits.get((left - 1) % self.arena, False):
                left = (left - 1) % self.arena
                steps += 1
            right = hit_addr
            rsteps = 0
            while rsteps < core_size and self.blade_read_hits.get((right + 1) % self.arena, False):
                right = (right + 1) % self.arena
                rsteps += 1
            if 1 + steps + rsteps >= 4:
                window = [(left + i) % self.arena for i in range(core_size)]
                if not any(c in own_core for c in window):
                    self._commit_target(window)
            else:
                # Ignore stray 1-3 cell warpath marks so phantom_blade doesn't waste time.
                self.scorched[hit_addr] = obs.current_tick + 12

    def _find_enemy_run(self, core_size: int) -> list[int] | None:
        enemy_cells = sorted(a for a, owned in self.blade_read_hits.items() if owned)
        for start in enemy_cells:
            if self.blade_read_hits.get((start - 1) % self.arena, False):
                continue
            run = [start]
            while (
                len(run) < core_size
                and self.blade_read_hits.get((run[-1] + 1) % self.arena, False)
            ):
                run.append((run[-1] + 1) % self.arena)
            if len(run) >= core_size:
                return run[:core_size]
        return None

    def _commit_target(self, cells: list[int]) -> None:
        base = cells[0]
        if base in self.scorched:
            return
        self.blade_target_core = list(cells)
        self.blade_probes = []
        self.blade_read_hits = {}
        self.blade_siege_writes = 0
        self.blade_verify_queue = []
        self.blade_verify_clean = 0
        self.blade_verify_contested = False
        self.blade_flicker_needed = False
        self.blade_pinned_guard = None
        self.blade_pinned_guard_tick = -999
        self.blade_last_guard_stun_tick = -1

    # -- Decoy Scout (Phantom Illusionist, Recon & Shadow-Snap Flanker) -----
    def _act_decoy(self, obs: ObservationV2, disrupted: bool) -> AgentAction:
        own_core = self._own_core(obs)
        home_mid = (obs.own_core_base + max(1, obs.own_core_size) // 2) % self.arena
        safe_home_dist = min(64, max(40, self.arena // 8))

        # Shadow-Snap Ambush: once phantom_blade locks onto a contested enemy core
        # (and we have already woven at least one mirage), snap in from the flank to
        # spot, disrupt defenders, and finish the assassination!
        if (
            self.blade_target_core is not None
            and len(self.mirage_cells) >= self.mirage_cluster_size
            and (self.blade_verify_contested or self.blade_siege_writes >= 4)
        ):
            target = self.blade_target_core
            center = target[len(target) // 2]
            if max(self._dist(c, obs.self_anchor) for c in target) > obs.self_reach:
                return self._move_toward(obs, center, standoff=min(18, max(8, obs.self_reach - 14)))
            self.decoy_steps += 1
            if (
                self.sensing_window is not None
                and self.decoy_steps % 3 == 1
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
                self.blade_pinned_guard = guard
                self.blade_pinned_guard_tick = obs.current_tick
                return AgentAction(ActionKindV2.WRITE, operand=guard, value=BLADE_BYTE)
            cell = target[CORE_AUDIT_ORDER[(self.decoy_steps + 3) % len(target)] % len(target)]
            return AgentAction(ActionKindV2.WRITE, operand=cell, value=BLADE_BYTE)

        # Vanish immediately if rattled or if a hunter closed in on our mirage!
        nearby_threat = any(
            self._dist(a, obs.self_anchor) <= 42 and (obs.current_tick - t) <= 2
            for a, t in self.contacts.items()
        )
        if disrupted or (nearby_threat and self.decoy_phase == "weave"):
            self.decoy_phase = "relocate"
            self.decoy_target_site = None
            self.decoy_paint_index = 0
            leap = MAX_MOVE_STEP * self.decoy_dir
            if self.rng.random() < 0.25:
                self.decoy_dir = -self.decoy_dir
                leap = MAX_MOVE_STEP * self.decoy_dir
            return AgentAction(ActionKindV2.MOVE, operand=leap)

        # Sprint off own core on tick 1 so the first mirage appears far away quickly.
        if self._dist(obs.self_anchor, home_mid) < safe_home_dist:
            self.decoy_phase = "deploy"
            return AgentAction(ActionKindV2.MOVE, operand=MAX_MOVE_STEP * self.decoy_dir)

        # Fire regular wide radar sweeps while weaving illusions to feed phantom_blade.
        self.decoy_steps += 1
        if (
            self.sensing_window is not None
            and not self.decoy_just_sensed
            and self.decoy_steps % 3 == 1
        ):
            scan_offset = min(obs.self_reach, 40) * self.decoy_dir
            scan_center = (obs.self_anchor + scan_offset) % self.arena
            if self._in_reach(obs, scan_center):
                self.decoy_just_sensed = True
                return AgentAction(ActionKindV2.SENSE, operand=scan_center)
        self.decoy_just_sensed = False

        # Plant a contiguous 0xCE fake-core cluster right at our decoy anchor!
        if self.decoy_target_site is None:
            candidate = obs.self_anchor
            cluster = [(candidate + i) % self.arena for i in range(self.mirage_cluster_size)]
            if any(c in own_core for c in cluster):
                return AgentAction(ActionKindV2.MOVE, operand=MAX_MOVE_STEP * self.decoy_dir)
            self.decoy_target_site = candidate
            self.decoy_paint_index = 0
            self.decoy_phase = "weave"

        if self.decoy_paint_index < self.mirage_cluster_size:
            cell = (self.decoy_target_site + self.decoy_paint_index) % self.arena
            self.decoy_paint_index += 1
            if cell not in own_core and self._in_reach(obs, cell):
                self.mirage_cells.add(cell)
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=MIRAGE_BYTE)

        # Mirage complete: vanish to a fresh sector!
        self.decoy_target_site = None
        self.decoy_paint_index = 0
        self.decoy_phase = "relocate"
        return AgentAction(ActionKindV2.MOVE, operand=MAX_MOVE_STEP * self.decoy_dir)

    # -- Phantom Blade (Flicker-Step Assassin) ------------------------------
    def _act_blade(self, obs: ObservationV2, disrupted: bool) -> AgentAction:
        own_core = self._own_core(obs)
        home_mid = (obs.own_core_base + max(1, obs.own_core_size) // 2) % self.arena

        if disrupted:
            self.blade_flicker_needed = True

        # Emergency shadow counter-ambush if home is breached and we have no core lock.
        if (len(self.home_breached_cells) >= 1 or self.warden_lockdown_ticks > 0) and (
            self.blade_target_core is None
        ):
            intruders = [
                a
                for a in self._contacts_by_freshness(obs)
                if self._dist(a, home_mid) <= 76 and (obs.current_tick - self.contacts[a]) <= 3
            ]
            if intruders:
                intruder = intruders[0]
                if self._in_reach(obs, intruder):
                    self.contacts.pop(intruder, None)
                    return AgentAction(ActionKindV2.WRITE, operand=intruder, value=BLADE_BYTE)
                return self._move_toward(obs, intruder, standoff=24)
            if self.home_breached_cells:
                breached = min(self.home_breached_cells)
                if self._in_reach(obs, breached):
                    self.home_breached_cells.discard(breached)
                    return AgentAction(ActionKindV2.WRITE, operand=breached, value=WARDEN_BYTE)
                return self._move_toward(obs, breached, standoff=24)

        # Mode A: Active Flicker-Step Siege & Guard-Lock Assassination.
        if self.blade_target_core is not None:
            return self._blade_siege(obs)

        # Mode B: Pinpoint Probing around a fresh contact.
        if self.blade_probes:
            while self.blade_probes:
                probe = self.blade_probes[0]
                if probe in own_core or probe in self.blade_read_hits:
                    self.blade_probes.pop(0)
                    continue
                if not self._in_reach(obs, probe):
                    return self._move_toward(obs, probe, standoff=max(8, obs.self_reach - 24))
                self.blade_probes.pop(0)
                return AgentAction(ActionKindV2.READ, operand=probe)
            if self.blade_probe_anchor is not None:
                self.scorched[self.blade_probe_anchor] = obs.current_tick + 18
                self.blade_probe_anchor = None
            self.blade_sweep_reads = True

        # Mode C: Select freshest away-from-home, non-scorched contact.
        candidates = [
            a
            for a in self._contacts_by_freshness(obs)
            if self._dist(a, home_mid) > 36 and not self._is_scorched(a)
        ]
        if candidates:
            contact = candidates[0]
            probe_span = min(28, max(12, obs.self_reach - 16))
            if self._dist(contact, obs.self_anchor) > max(8, obs.self_reach - probe_span):
                return self._move_toward(obs, contact, standoff=max(8, obs.self_reach - probe_span))
            self.contacts.pop(contact, None)
            self.blade_probe_anchor = contact
            self.blade_read_hits = {}
            self.blade_probes = self._build_stride_probes(contact, probe_span, own_core)
            if self.blade_probes:
                first_probe = self.blade_probes.pop(0)
                if self._in_reach(obs, first_probe):
                    return AgentAction(ActionKindV2.READ, operand=first_probe)

        # Mode D: Shadow Hunt along opposite hemisphere (with gap-free stride-8 fallback).
        return self._blade_search(obs, own_core)

    def _blade_siege(self, obs: ObservationV2) -> AgentAction:
        assert self.blade_target_core is not None
        target = self.blade_target_core
        core_len = len(target)
        center = target[core_len // 2]

        # Abandon fake decoys / dead territory if 2 verification READs come back uncontested.
        if self.blade_verify_clean >= 2 and not self.blade_verify_contested:
            for c in target:
                self.scorched[c] = obs.current_tick + SCORCH_TTL
            self.blade_target_core = None
            self.blade_pinned_guard = None
            self.blade_sweep_reads = True
            return AgentAction(ActionKindV2.MOVE, operand=MAX_MOVE_STEP * self.blade_dir)

        # Ensure every cell of the target core is comfortably inside reach.
        max_cell_dist = max(self._dist(c, obs.self_anchor) for c in target)
        if max_cell_dist > obs.self_reach:
            return self._move_toward(obs, center, standoff=min(28, max(8, obs.self_reach - 16)))

        # Expire stale pinned guard so we never waste shots on a hopping defender's old perch.
        if (
            self.blade_pinned_guard is not None
            and (obs.current_tick - self.blade_pinned_guard_tick) > 2
        ):
            self.blade_pinned_guard = None

        # Guard-Lock Assassin Stun: once per tick, silence a freshly sensed guard first!
        if (
            self.blade_pinned_guard is not None
            and self.blade_last_guard_stun_tick != obs.current_tick
            and self._in_reach(obs, self.blade_pinned_guard)
        ):
            self.blade_last_guard_stun_tick = obs.current_tick
            return AgentAction(ActionKindV2.WRITE, operand=self.blade_pinned_guard, value=BLADE_BYTE)

        # Drain verification READs when scheduled.
        if self.blade_verify_queue:
            v_cell = self.blade_verify_queue.pop(0)
            if self._in_reach(obs, v_cell):
                return AgentAction(ActionKindV2.READ, operand=v_cell)

        # Signature Flicker-Step: blink to a new firing angle when cadence triggers
        # (unless we currently have a stationary guard stunned mid-finish!).
        if self.blade_flicker_needed and self.blade_pinned_guard is None:
            self.blade_flicker_needed = False
            self.blade_angle_idx = (self.blade_angle_idx + 1) % len(BLADE_ANGLE_OFFSETS)
            raw_off = BLADE_ANGLE_OFFSETS[self.blade_angle_idx]
            max_safe_off = max(12, obs.self_reach - core_len - 4)
            clamped_off = max(-max_safe_off, min(max_safe_off, raw_off))
            desired_anchor = (center + clamped_off) % self.arena
            delta = self._shortest_delta(desired_anchor, obs.self_anchor)
            if delta != 0:
                return AgentAction(ActionKindV2.MOVE, operand=self._clamp_move(delta))
        elif self.blade_flicker_needed and self.blade_siege_writes % (self.flicker_cadence * 2) == 0:
            # Even with a guard pinned, blink occasionally to stay slippery!
            self.blade_flicker_needed = False
            self.blade_angle_idx = (self.blade_angle_idx + 1) % len(BLADE_ANGLE_OFFSETS)
            raw_off = BLADE_ANGLE_OFFSETS[self.blade_angle_idx]
            max_safe_off = max(12, obs.self_reach - core_len - 4)
            clamped_off = max(-max_safe_off, min(max_safe_off, raw_off))
            desired_anchor = (center + clamped_off) % self.arena
            delta = self._shortest_delta(desired_anchor, obs.self_anchor)
            if delta != 0:
                return AgentAction(ActionKindV2.MOVE, operand=self._clamp_move(delta))

        # Periodic SENSE over the target to detect or refresh any enemy defender!
        if (
            self.sensing_window is not None
            and self.blade_siege_writes in (1, 7, 13)
            or (
                self.sensing_window is not None
                and self.blade_siege_writes > 13
                and self.blade_siege_writes % 6 == 0
            )
        ) and self._in_reach(obs, center):
            self.blade_siege_writes += 1
            return AgentAction(ActionKindV2.SENSE, operand=center)

        # Disrupt any freshly sensed guard within reach.
        guards = [
            a
            for a in self._contacts_by_freshness(obs)
            if self._dist(a, center) <= 32
            and (obs.current_tick - self.contacts[a]) <= 2
            and self._in_reach(obs, a)
        ]
        if guards:
            guard = guards[0]
            self.contacts.pop(guard, None)
            self.blade_pinned_guard = guard
            self.blade_pinned_guard_tick = obs.current_tick
            self.blade_last_guard_stun_tick = obs.current_tick
            return AgentAction(ActionKindV2.WRITE, operand=guard, value=BLADE_BYTE)

        # Interleaved core strike burst.
        cell = target[CORE_AUDIT_ORDER[self.blade_siege_writes % core_len] % core_len]
        self.blade_siege_writes += 1

        if self.blade_siege_writes % self.flicker_cadence == 0:
            self.blade_flicker_needed = True

        # Every 16 writes, schedule 2 verification READs to avoid decoy lock-in.
        if self.blade_siege_writes % 16 == 0:
            self.blade_verify_clean = 0
            self.blade_verify_contested = False
            self.blade_verify_queue = [target[0], target[core_len // 2]]

        return AgentAction(ActionKindV2.WRITE, operand=cell, value=BLADE_BYTE)

    def _blade_search(self, obs: ObservationV2, own_core: tuple[int, ...]) -> AgentAction:
        # Drain gap-free stride-8 sweep READs when hunting roaming opponents.
        while self.blade_sweep_queue:
            addr = self.blade_sweep_queue.pop(0)
            if addr not in own_core and not self._is_scorched(addr) and self._in_reach(obs, addr):
                return AgentAction(ActionKindV2.READ, operand=addr)

        step = self.blade_search_step
        self.blade_search_step += 1

        if step == 0:
            return AgentAction(ActionKindV2.MOVE, operand=MAX_MOVE_STEP * self.blade_dir)

        phase = step % 3
        if self.sensing_window is not None and phase == 1:
            fwd = min(obs.self_reach, 56) * self.blade_dir
            return AgentAction(ActionKindV2.SENSE, operand=(obs.self_anchor + fwd) % self.arena)
        if self.sensing_window is not None and phase == 2:
            back = min(obs.self_reach, 48) * (-self.blade_dir)
            return AgentAction(ActionKindV2.SENSE, operand=(obs.self_anchor + back) % self.arena)

        # Every step while sweep_reads is active, queue stride-8 reads covering the full 56-cell stride!
        if self.blade_sweep_reads:
            self.blade_sweep_queue = [
                (obs.self_anchor + off) % self.arena
                for off in (-24, -16, -8, 0, 8, 16, 24)
                if (obs.self_anchor + off) % self.arena not in own_core
            ]
            step_size = 56
        else:
            step_size = MAX_MOVE_STEP

        lap_moves = max(2, self.arena // step_size)
        if (step // 3) > 0 and (step // 3) % lap_moves == 0:
            self.blade_dir = -self.blade_dir
            self.blade_sweep_reads = True
        return AgentAction(ActionKindV2.MOVE, operand=step_size * self.blade_dir)

    # -- Veil Warden (Shadow-Perch Core Defender) ---------------------------
    def _act_warden(self, obs: ObservationV2, disrupted: bool) -> AgentAction:
        own_core = self._own_core(obs)
        core_len = len(own_core)
        home_mid = (obs.own_core_base + core_len // 2) % self.arena
        self.warden_actions += 1

        if disrupted:
            self.warden_need_hop = True
            self.warden_lockdown_ticks = max(self.warden_lockdown_ticks, 5)

        if self.warden_lockdown_ticks > 0 and self.last_seen_tick.get(WARDEN_ID, 0) < obs.current_tick:
            self.warden_lockdown_ticks -= 1

        # Distant shadow perch: far from own core so sensing the warden hides the core!
        max_perch_off = max(9, obs.self_reach - core_len - 2)
        raw_perch = SHADOW_PERCHES[self.warden_perch_idx]
        clamped_perch = max(-max_perch_off, min(max_perch_off, raw_perch))
        perch = (obs.own_core_base + clamped_perch) % self.arena

        # Leave core immediately on tick 1 (and blink shadow perches when rattled).
        if obs.self_anchor in own_core or (self.warden_need_hop and obs.self_anchor != perch):
            if self.warden_need_hop and obs.self_anchor == perch:
                self._choose_next_perch()
                raw_perch = SHADOW_PERCHES[self.warden_perch_idx]
                clamped_perch = max(-max_perch_off, min(max_perch_off, raw_perch))
                perch = (obs.own_core_base + clamped_perch) % self.arena
            self.warden_need_hop = False
            delta = self._shortest_delta(perch, obs.self_anchor)
            if delta != 0:
                return AgentAction(ActionKindV2.MOVE, operand=self._clamp_move(delta))

        # Priority 1: Immediately repair any proven breached core cell!
        while self.warden_repairs:
            cell = self.warden_repairs.pop(0)
            if self._in_reach(obs, cell):
                self.home_breached_cells.discard(cell)
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=WARDEN_BYTE)

        # Priority 2: Counter-disrupt any fresh intruder anchor within reach, then blink perch!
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
            self._choose_next_perch()
            self.warden_need_hop = True
            return AgentAction(ActionKindV2.WRITE, operand=target, value=WARDEN_BYTE)

        # Priority 3: Phantom Lockdown -- when under active siege, rapidly refresh core cells
        # and sweep wide SENSE fans to catch long-range hunters!
        if self.warden_lockdown_ticks > 0:
            if self.sensing_window is not None and self.warden_actions % 2 == 0:
                scan_off = WARDEN_SCAN_OFFSETS[self.warden_scan_idx % len(WARDEN_SCAN_OFFSETS)]
                self.warden_scan_idx += 1
                center = (home_mid + scan_off) % self.arena
                if self._in_reach(obs, center):
                    return AgentAction(ActionKindV2.SENSE, operand=center)
            cell = own_core[
                CORE_AUDIT_ORDER[self.warden_refresh_cursor % core_len] % core_len
            ]
            self.warden_refresh_cursor += 1
            if self._in_reach(obs, cell):
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=WARDEN_BYTE)

        # Priority 4: Scheduled perimeter SENSE sweep around home.
        if (
            self.sensing_window is not None
            and self.warden_actions % self.veil_scan_interval == 0
        ):
            scan_off = WARDEN_SCAN_OFFSETS[self.warden_scan_idx % len(WARDEN_SCAN_OFFSETS)]
            self.warden_scan_idx += 1
            center = (home_mid + scan_off) % self.arena
            if self._in_reach(obs, center):
                return AgentAction(ActionKindV2.SENSE, operand=center)

        # Priority 5: Interleaved core READ audit.
        cell = own_core[CORE_AUDIT_ORDER[self.warden_audit_idx % core_len] % core_len]
        self.warden_audit_idx += 1
        if self._in_reach(obs, cell):
            return AgentAction(ActionKindV2.READ, operand=cell)
        return self._move_toward(obs, perch, standoff=0)

    def _choose_next_perch(self) -> None:
        choices = [i for i in range(len(SHADOW_PERCHES)) if i != self.warden_perch_idx]
        self.warden_perch_idx = self.rng.choice(choices)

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

    def _move_toward(self, obs: ObservationV2, target: int, *, standoff: int) -> AgentAction:
        delta = self._shortest_delta(target, obs.self_anchor)
        step = max(1, min(MAX_MOVE_STEP, abs(delta) - standoff)) if abs(delta) > standoff else 0
        if step == 0:
            step = self._clamp_move(delta)
        else:
            step = step if delta >= 0 else -step
        return AgentAction(ActionKindV2.MOVE, operand=step)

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
        dist = 7
        while dist <= span:
            offsets.append(dist)
            offsets.append(-dist)
            dist += 7
        return [
            addr
            for addr in ((contact + off) % self.arena for off in offsets)
            if addr not in own_core
        ]


def create_agent() -> MirageWeaverAgent:
    return MirageWeaverAgent()
