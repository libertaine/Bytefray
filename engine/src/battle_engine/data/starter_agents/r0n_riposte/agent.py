"""Riposte -- an AGENT-R0-N research candidate (not a starter, not shipped).

PERSONALITY
    Riposte is a duelist. It waits en garde at home and lets you come. Every
    intruder it senses near its core is parried: a WRITE on the exact cell the
    intruder stands on suppresses every process standing there for the rest of
    the tick, and a hunter that stands still to besiege a core gets parried
    again and again. Riposte remembers where the first intruder of an attack
    came from, and as soon as it has parried, its lunge follows that line back
    out across the ring to find the attacker's own home. Against an opponent
    that never comes, its patience runs out and it goes looking anyway.

ARCHITECTURE: a reactive duelist on a fixed tempo
    Three processes share one object:

    guard  (reach 24, two actions a tick)    parks off the core, READs a core
                                             cell and then repairs it or
                                             refreshes another.
    parry  (reach 128, three actions a tick) the sentinel: sweeps SENSE
                                             windows around home and WRITEs on
                                             the nearest intruder it was just
                                             shown.
    lunge  (reach 96, three actions a tick)  en garde it watches the far
                                             approaches; on a riposte or a feint
                                             it searches out along a line and
                                             strikes the core it finds.

    Round-robin selection with this roster settles into one of two tempos and
    keeps it until a hit shifts the rotation: guard on the entrant's slots 0
    and 3, parry on 1, 4 and 6, lunge on 2, 5 and 7; or the same rotation
    started at the lunge (lunge 0/3/6, guard 1/4, parry 2/5/7). In both a
    parry can SENSE and then strike what it saw three slots later, while the
    opponent's processes are mid-tick, and in both the last two slots belong
    to the parry and the lunge. Those slots carry the late guard duty: the
    lunge, while en garde, and the parry whenever the core is under attack,
    rewrite a shuffled core cell at the very end of Riposte's turn. The duty
    is keyed to the slot, not to a process, so it survives a phase shift.

    Every decision is an event handler with a fixed priority: repair proof of
    loss, parry a fresh contact, late duty, then the role's own plan.

WHAT THIS AGENT IS ALLOWED TO KNOW
    Only ObservationV2 and MatchContextV2: its own anchors, reach and core,
    and the delayed results of its own READ and SENSE actions. It never uses
    the seed, the opponent's identity or placement, or any engine state. It
    assumes only public rules: a core is as wide as its own, and an attacker's
    processes started on the attacker's own core. context.rng only chooses
    parking spots, repair order and the first feint direction.
"""

from __future__ import annotations

from battle_engine.agent_api import (
    ActionKindV2,
    AgentAction,
    AgentV2,
    MatchContextV2,
    ObservationV2,
    ProcessDeclaration,
)

GUARD = "guard"
PARRY = "parry"
LUNGE = "lunge"
GUARD_REACH = 24
PARRY_REACH = 128
LUNGE_REACH = 96
GUARD_VALUE = 0xCE
PARRY_VALUE = 0x70
STRIKE_VALUE = 0x72
#: Off-core posts relative to the core base: outside a band of seven cells
#: either side of any core cell, still in reach of every core cell.
PARK_OFFSETS = (-11, -14, 18, 21)
GUARD_HOP_TICKS = 10
#: Where the parry and the lunge stand en garde, relative to the core base.
PARRY_POST = -9
LUNGE_POST = 33
#: Parry SENSE window centers relative to the middle of the core.
WATCH = (0, 54, -54, 100, -100)
#: The lunge, en garde, watches the far approaches: SENSE centers relative to
#: its own post, both inside its reach.
FAR_WATCH = (90, -90)
#: Intruders this close to the core are parried and start an engagement.
THREAT_RADIUS = 100
#: A contact sensed at the same cell in this many receipts is standing post,
#: most likely on its own core: the lunge goes and presses it.
POST_SIGHTINGS = 3
#: An engagement is over after this many ticks without a contact near home.
ENGAGEMENT_GAP = 20
#: The core counts as under attack for this many ticks after proof of loss.
ALARM_TICKS = 12
#: With no intruder for this long, the lunge goes looking (a feint).
PATIENCE = 24
FEINT_TICKS = 90
#: Searching, the lunge READs the cells it passes at this stride.
SWEEP_STRIDE = 8
SEARCH_OFFSETS = (81, 27, -27, -81)
SEARCH_STEP = 64
PROBE_OFFSETS = (0, 8, -8, 16, -16, 24, -24)
APPROACH = 48
STRIKE_SPAN = 7
STRIKE_FOCUS = 16
VERIFY_EVERY = 4
RELEASE_AFTER = 8
HOME_RADIUS = 48
#: The parry joins a strike once no intruder has been near home this long.
FLECHE_CLEAR = 10
#: Outnumbered: this many distinct intruders near home within SWARM_TICKS
#: means parrying cannot keep up, and the parry joins the strike instead.
SWARM_SIZE = 3
SWARM_TICKS = 6
#: The lunge slips aside at most once in this many ticks.
SIDESTEP_COOLDOWN = 4
#: A strike is made from this many cells short of the target, not on it.
STAND_OFF = 20
#: How far the lunge slips aside after a hit cut it short.
SIDESTEP = (9, 21)
#: Actions the lunge is allotted per undisturbed tick.
LUNGE_QUOTA = 3
#: The lunge re-SENSEs the core it strikes on one action in this many.
BIND_REFRESH = 6


class RiposteAgent(AgentV2):
    """Parry intruders, keep the late slots, then follow the attacker home."""

    def reset(self, context: MatchContextV2) -> None:
        self.arena = context.arena_size
        self.me = context.agent_id
        self.rng = context.rng
        self.sensing = context.sensing_window is not None
        # Research ablation only (agent.yaml): which slots carry the guard duty.
        self.duty_early = context.parameters.get("duty_timing", "late") == "early"
        self.core: tuple[int, ...] = ()
        self.core_set: frozenset[int] = frozenset()
        self.middle = 0
        self.parks: tuple[int, ...] = ()
        self.pending: dict[str, tuple[ActionKindV2, int] | None] = {}
        self.counts: dict[str, int] = {}
        self.tick = -1
        self.slot = 0
        # Guard.
        self.guard_cursor = 0
        self.guard_order: list[int] = []
        self.guard_repair: list[int] = []
        self.guard_park = 0
        self.guard_parked = False
        self.guard_next_hop = 0
        self.alarm_until = 0
        # Parry.
        self.watch_cursor = 0
        self.fresh: dict[str, tuple[int, ...]] = {}
        self.last_threat_tick = -1000
        self.last_threat = 0
        self.engagement_origin: int | None = None
        self.engagement_tick = -1000
        self.parries = 0
        self.last_parry_tick = -1000
        self.sightings: dict[int, int] = {}
        self.post: int | None = None
        self.pressed: set[int] = set()
        # Lunge.
        self.mode = "en_garde"
        self.mode_since = 0
        self.line_direction = 1
        self.feint_direction = 1
        self.far_cursor = 0
        self.search_plan: list[tuple[ActionKindV2, int]] = []
        self.probes: list[int] = []
        self.probed: set[int] = set()
        self.strike: list[int] = []
        self.strike_center = 0
        self.evidence: dict[int, int] = {}
        self.strike_quiet = 0
        self.strike_cursor = 0
        self.bind_anchor: int | None = None
        self.lunge_tick = (0, LUNGE_QUOTA)
        self.lunge_cut_short = -1
        self.last_sidestep = -1000
        self.intruders: dict[int, int] = {}
        self.parry_first_tick = -1

    def declare_processes(self) -> list[ProcessDeclaration]:
        return [
            ProcessDeclaration(id=GUARD, reach=GUARD_REACH, share=0.25),
            ProcessDeclaration(id=PARRY, reach=PARRY_REACH, share=0.375),
            ProcessDeclaration(id=LUNGE, reach=LUNGE_REACH, share=0.375),
        ]

    # -- entry -------------------------------------------------------------------
    def act(self, observation: ObservationV2) -> AgentAction:
        if observation.current_tick != self.tick:
            self.tick = observation.current_tick
            self.slot = 0
        else:
            self.slot += 1
        if not self.core:
            size = max(1, observation.own_core_size)
            base = observation.own_core_base
            self.core = tuple((base + i) % self.arena for i in range(size))
            self.core_set = frozenset(self.core)
            self.middle = (base + size // 2) % self.arena
            self.parks = tuple((base + offset) % self.arena for offset in PARK_OFFSETS)
            self.feint_direction = self.rng.choice((1, -1))
        pid = observation.self_process_id
        self._learn(pid, observation)
        self.counts[pid] = self.counts.get(pid, 0) + 1
        if pid == GUARD:
            action = self._guard(observation)
        elif pid == PARRY:
            action = self._parry(observation)
        else:
            action = self._lunge(observation)
        if action.kind in (ActionKindV2.READ, ActionKindV2.SENSE):
            self.pending[pid] = (action.kind, int(action.operand or 0) % self.arena)
        else:
            self.pending[pid] = None
        return action

    # -- feedback --------------------------------------------------------------------
    def _learn(self, pid: str, observation: ObservationV2) -> None:
        pending = self.pending.get(pid)
        self.pending[pid] = None
        self.fresh.pop(pid, None)
        if pending is None or observation.previous_action_applied is not True:
            return
        kind, address = pending
        tick = observation.current_tick
        if kind == ActionKindV2.SENSE:
            sensed = tuple(observation.previous_sense_anchors or ())
            if self.strike and self._distance(address, self.strike_center) <= STRIKE_SPAN:
                # A bind: whoever stands on the core under attack is hit first
                # thing every tick until a fresh look shows nobody there.
                self.bind_anchor = min(
                    sensed, key=lambda anchor: (self._distance(anchor, self.strike_center), anchor), default=None
                )
            near = tuple(anchor for anchor in sensed if self._home_distance(anchor) <= THREAT_RADIUS)
            if near:
                self.fresh[pid] = near
                closest = min(near, key=lambda anchor: (self._home_distance(anchor), anchor))
                if tick - self.last_threat_tick > ENGAGEMENT_GAP:
                    # A new attack: remember where it was first seen.
                    self.engagement_origin = max(near, key=lambda anchor: (self._home_distance(anchor), anchor))
                    self.engagement_tick = tick
                self.last_threat_tick = tick
                self.last_threat = closest
                for anchor in near:
                    self.intruders[anchor] = tick
            for anchor in sensed:
                if anchor in near or self._home_distance(anchor) <= HOME_RADIUS:
                    continue
                self.sightings[anchor] = self.sightings.get(anchor, 0) + 1
                if self.sightings[anchor] >= POST_SIGHTINGS and anchor not in self.pressed:
                    self.post = anchor
                if pid == LUNGE and self.mode != "en_garde":
                    self._note_contact(anchor)
            return
        owner = observation.previous_read_owner
        mine = owner is None or owner == self.me
        if address in self.core_set:
            if not mine:
                self.alarm_until = tick + ALARM_TICKS
                if address not in self.guard_repair:
                    self.guard_repair.append(address)
            return
        if mine:
            if self.strike and address in self.strike:
                self.strike_quiet += 1
                if self.strike_quiet >= RELEASE_AFTER:
                    self.strike = []
                    self.evidence = {}
                    self.bind_anchor = None
            return
        if self._home_distance(address) <= HOME_RADIUS:
            return
        self._evidence(address)

    def _note_contact(self, anchor: int) -> None:
        if self._home_distance(anchor) <= HOME_RADIUS:
            return
        for offset in PROBE_OFFSETS:
            cell = (anchor + offset) % self.arena
            if cell not in self.probed and self._home_distance(cell) > HOME_RADIUS:
                self.probed.add(cell)
                self.probes.append(cell)

    def _evidence(self, address: int) -> None:
        if self.strike and self._distance(address, self.strike_center) > STRIKE_FOCUS:
            if self.strike_quiet < RELEASE_AFTER // 2:
                return
            self.strike = []
            self.evidence = {}
            self.bind_anchor = None
        self.strike_quiet = 0
        self.evidence[address] = self.evidence.get(address, 0) + 1
        if not self.strike:
            self.strike_center = address
        cells = sorted(self.evidence, key=lambda cell: self._delta(cell, self.strike_center))
        low, high = cells[0], cells[-1]
        spread = self._delta(high, low)
        size = len(self.core)
        if spread < size:
            first = (high - (size - 1)) % self.arena
            width = 2 * size - 1 - spread
        else:
            first = (self.strike_center - STRIKE_SPAN) % self.arena
            width = 2 * STRIKE_SPAN + 1
        window = [(first + offset) % self.arena for offset in range(width)]
        self.strike = [cell for cell in window if cell not in self.core_set]

    # -- guard ---------------------------------------------------------------------------
    def _guard(self, observation: ObservationV2) -> AgentAction:
        if not self.guard_parked or observation.current_tick >= self.guard_next_hop:
            choices = [park for park in self.parks if park != observation.self_anchor]
            self.guard_park = self.rng.choice(choices)
            self.guard_parked = True
            self.guard_next_hop = observation.current_tick + GUARD_HOP_TICKS + self.rng.randint(0, 5)
            delta = self._delta(self.guard_park, observation.self_anchor)
            if delta != 0:
                return AgentAction(ActionKindV2.MOVE, operand=delta)
        while self.guard_repair:
            cell = self.guard_repair.pop(0)
            if self._in_reach(observation, cell):
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=GUARD_VALUE)
        if self.counts[GUARD] % 2:
            cell = self.core[self.guard_cursor % len(self.core)]
            self.guard_cursor += 1
            if self._in_reach(observation, cell):
                return AgentAction(ActionKindV2.READ, operand=cell)
        return self._refresh(observation) or AgentAction(
            ActionKindV2.MOVE, operand=self._step(observation.self_anchor, self.guard_park)
        )

    def _refresh(self, observation: ObservationV2) -> AgentAction | None:
        if not self.guard_order:
            self.guard_order = list(self.core)
            self.rng.shuffle(self.guard_order)
        cell = self.guard_order[-1]
        if not self._in_reach(observation, cell):
            return None
        self.guard_order.pop()
        return AgentAction(ActionKindV2.WRITE, operand=cell, value=GUARD_VALUE)

    # -- parry ------------------------------------------------------------------------------
    def _parry(self, observation: ObservationV2) -> AgentAction:
        tick = observation.current_tick
        if self.parry_first_tick != tick:
            self.parry_first_tick = tick
            if tick - self.last_threat_tick <= 1 and self._in_reach(observation, self.last_threat):
                # Speculative parry: a threat that stood still last tick is hit
                # before it can act this tick; the SENSE that follows re-fixes it.
                self.parries += 1
                self.last_parry_tick = tick
                return AgentAction(ActionKindV2.WRITE, operand=self.last_threat, value=PARRY_VALUE)
        fresh = self.fresh.get(PARRY)
        if fresh:
            target = min(
                (anchor for anchor in fresh if self._in_reach(observation, anchor)),
                key=lambda anchor: (self._home_distance(anchor), anchor),
                default=None,
            )
            if target is not None:
                self.parries += 1
                self.last_parry_tick = tick
                return AgentAction(ActionKindV2.WRITE, operand=target, value=PARRY_VALUE)
        if self._duty_slot() and tick < self.alarm_until:
            late = self._refresh(observation)
            if late is not None:
                return late
        if self.strike and len(self.evidence) >= 2 and (self._clear(tick) or self._outnumbered(tick)):
            # Fleche: the coast is clear, or parrying cannot keep up with a
            # swarm. Either way the lunge has a core, so go all in.
            return self._strike(observation, PARRY)
        post = (self.core[0] + PARRY_POST) % self.arena
        if self._distance(observation.self_anchor, post) > 4:
            return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, post))
        if not self.sensing:
            return self._refresh(observation) or AgentAction(ActionKindV2.READ, operand=observation.self_anchor)
        if observation.current_tick - self.last_threat_tick <= 2:
            # Re-fix the last threat so the next action can strike it.
            center = self.last_threat
        else:
            center = (self.middle + WATCH[self.watch_cursor % len(WATCH)]) % self.arena
            self.watch_cursor += 1
        if not self._in_reach(observation, center):
            center = (self.middle + WATCH[0]) % self.arena
        return AgentAction(ActionKindV2.SENSE, operand=center)

    # -- lunge ----------------------------------------------------------------------------------
    def _lunge(self, observation: ObservationV2) -> AgentAction:
        tick = observation.current_tick
        first_of_tick = self.lunge_tick[0] != tick
        if first_of_tick:
            last_tick, actions = self.lunge_tick
            if last_tick and (last_tick < tick - 1 or actions < LUNGE_QUOTA):
                self.lunge_cut_short = tick
            self.lunge_tick = (tick, 1)
        else:
            self.lunge_tick = (tick, self.lunge_tick[1] + 1)
        self._update_mode(tick)
        if self.mode != "en_garde" and self.strike:
            if self.lunge_cut_short == tick and first_of_tick and tick - self.last_sidestep >= SIDESTEP_COOLDOWN:
                self.last_sidestep = tick
                low, high = SIDESTEP
                step = self.rng.choice((-1, 1)) * self.rng.randint(low, high)
                return AgentAction(ActionKindV2.MOVE, operand=step)
            anchor = self.bind_anchor
            if first_of_tick and anchor is not None and self._in_reach(observation, anchor):
                return AgentAction(ActionKindV2.WRITE, operand=anchor, value=PARRY_VALUE)
        if self.mode == "en_garde":
            return self._en_garde(observation)
        if self.strike:
            return self._strike(observation, LUNGE)
        if self.probes:
            target = self.probes[0]
            if self._distance(target, observation.self_anchor) > APPROACH:
                return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, target))
            for cell in list(self.probes):
                if self._in_reach(observation, cell):
                    self.probes.remove(cell)
                    return AgentAction(ActionKindV2.READ, operand=cell)
        return self._search(observation)

    def _update_mode(self, tick: int) -> None:
        if self.mode == "en_garde":
            engaged = tick - self.last_parry_tick <= ENGAGEMENT_GAP
            if self.post is not None:
                # Press: a contact standing post is most likely on its core.
                post, self.post = self.post, None
                self.pressed.add(post)
                self.mode = "press"
                self.mode_since = tick
                side = self._delta(post, self.middle)
                self.line_direction = 1 if side >= 0 else -1
                self.probes = [(post + offset) % self.arena for offset in PROBE_OFFSETS] + self.probes
                self.search_plan = []
            elif engaged and self.engagement_origin is not None:
                # Riposte: follow the line the first intruder came in on.
                self.mode = "riposte"
                self.mode_since = tick
                side = self._delta(self.engagement_origin, self.middle)
                self.line_direction = 1 if side >= 0 else -1
                self.search_plan = []
            elif tick - max(self.last_parry_tick, self.mode_since) > PATIENCE:
                self.mode = "feint"
                self.mode_since = tick
                self.line_direction = self.feint_direction
                self.feint_direction = -self.feint_direction
                self.search_plan = []
        elif not self.strike and tick - self.mode_since > FEINT_TICKS:
            # A feint or riposte that found nothing comes back en garde.
            self.mode = "en_garde"
            self.mode_since = tick

    def _en_garde(self, observation: ObservationV2) -> AgentAction:
        if self._duty_slot():
            late = self._refresh(observation)
            if late is not None:
                return late
        post = (self.core[0] + LUNGE_POST) % self.arena
        if self._distance(observation.self_anchor, post) > 4:
            return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, post))
        if self.sensing:
            center = (post + FAR_WATCH[self.far_cursor % len(FAR_WATCH)]) % self.arena
            self.far_cursor += 1
            if self._in_reach(observation, center):
                return AgentAction(ActionKindV2.SENSE, operand=center)
        return self._refresh(observation) or AgentAction(ActionKindV2.READ, operand=self.core[0])

    def _search(self, observation: ObservationV2) -> AgentAction:
        if not self.sensing:
            return AgentAction(ActionKindV2.MOVE, operand=self.line_direction * SEARCH_STEP)
        if not self.search_plan:
            # Sense ahead along the line, READ the ground underfoot, step on.
            ahead = [self.line_direction * offset for offset in SEARCH_OFFSETS[:2]]
            self.search_plan = [(ActionKindV2.SENSE, offset) for offset in ahead]
            half = SEARCH_STEP // 2
            self.search_plan += [(ActionKindV2.READ, offset) for offset in range(-half, half, SWEEP_STRIDE)]
            self.search_plan.append((ActionKindV2.MOVE, self.line_direction * SEARCH_STEP))
        while self.search_plan:
            kind, offset = self.search_plan.pop(0)
            if kind == ActionKindV2.MOVE:
                return AgentAction(ActionKindV2.MOVE, operand=offset)
            cell = (observation.self_anchor + offset) % self.arena
            if kind == ActionKindV2.READ and self._home_distance(cell) <= HOME_RADIUS:
                continue
            return AgentAction(kind, operand=cell)
        return AgentAction(ActionKindV2.MOVE, operand=self.line_direction * SEARCH_STEP)

    def _strike(self, observation: ObservationV2, pid: str) -> AgentAction:
        order = sorted(self.strike, key=lambda cell: (-self.evidence.get(cell, 0), self.strike.index(cell)))
        reachable = [cell for cell in order if self._in_reach(observation, cell)]
        if len(reachable) < len(order):
            return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, self._stand_off(observation)))
        self.strike_cursor += 1
        cell = reachable[self.strike_cursor % len(reachable)]
        count = self.counts[pid]
        if pid == LUNGE and self.sensing and count % BIND_REFRESH == 0:
            return AgentAction(ActionKindV2.SENSE, operand=self.strike_center)
        if count % VERIFY_EVERY == 0:
            return AgentAction(ActionKindV2.READ, operand=cell)
        return AgentAction(ActionKindV2.WRITE, operand=cell, value=STRIKE_VALUE)

    def _duty_slot(self) -> bool:
        """Whether this entrant slot carries guard duty: the last two, by design."""

        return self.slot <= 2 if self.duty_early else self.slot >= 6

    def _clear(self, tick: int) -> bool:
        return tick - self.last_threat_tick > FLECHE_CLEAR and tick >= self.alarm_until

    def _outnumbered(self, tick: int) -> bool:
        recent = sum(1 for seen in self.intruders.values() if tick - seen <= SWARM_TICKS)
        return recent >= SWARM_SIZE

    def _stand_off(self, observation: ObservationV2) -> int:
        """A point short of the strike, on the side this process approaches from."""

        side = 1 if self._delta(observation.self_anchor, self.strike_center) >= 0 else -1
        return (self.strike_center + side * STAND_OFF) % self.arena

    # -- geometry ------------------------------------------------------------------------------------
    def _home_distance(self, address: int) -> int:
        return min(self._distance(address, cell) for cell in self.core)

    def _in_reach(self, observation: ObservationV2, address: int) -> bool:
        return self._distance(address, observation.self_anchor) <= observation.self_reach

    def _distance(self, a: int, b: int) -> int:
        delta = (a - b) % self.arena
        return min(delta, self.arena - delta)

    def _delta(self, target: int, anchor: int) -> int:
        forward = (target - anchor) % self.arena
        backward = forward - self.arena
        return backward if abs(backward) < abs(forward) else forward

    def _step(self, anchor: int, goal: int) -> int:
        return max(-64, min(64, self._delta(goal, anchor)))


def create_agent() -> RiposteAgent:
    return RiposteAgent()
