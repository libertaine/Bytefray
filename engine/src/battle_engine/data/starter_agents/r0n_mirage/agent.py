"""Mirage -- an AGENT-R0-N research candidate (not a starter, not shipped).

PERSONALITY
    Mirage wins by being somewhere else. Three phantoms leave home at once and
    raise fake cores out on the ring: eight contiguous cells carrying the
    same byte every core starts with, with the phantom parked on the first
    cell, exactly where a real process stands on a real core at spawn. A
    hunter that finds a phantom finds what looks like a defended core, and the
    phantom keeps it looking defended: it rewrites every cell it sees taken.
    The real core carries no beacon, has no process on it, and is quietly
    rewritten by a veil parked off to one side. Meanwhile a lone dagger
    searches for the opponent's home. When it finds one, every illusion
    collapses at once and all four processes converge on that core.
    A phantom that is left alone for long enough vanishes and raises a new
    fake core somewhere else.

ARCHITECTURE: an illusion director
    Five processes share one object:

    dagger     (reach 128, two actions a tick) searches with SENSE, probes
               contacts with READ, and strikes the first cell it finds the
               opponent owns away from Mirage's own home and fakes.
    phantom_1  (reach 48, one action a tick) builds and haunts fake cores
               clockwise of home.
    phantom_2  (reach 48, one action a tick) the same, counter-clockwise.
    phantom_3  (reach 48, one action a tick) the same, on the far side.
    veil       (reach 24, three actions a tick) parks off the real core. It
               READs a core cell on its first slot of the tick and rewrites
               on the others: exactly the cell it saw taken, or a shuffled one.

    The veil has strictly the largest share, and round-robin selection always
    gives the process with the most actions left the entrant's last slot. So
    the veil holds Mirage's eighth slot in every tick, however earlier hits
    have shifted the rotation, and slots 5, 7 and 8 (indices 4, 6, 7) in
    every tick that follows an undisturbed one. Its two writes are the last
    word Mirage has on its own core each tick.

    The director's acts: CONJURE (travel, raise the fakes), HAUNT (defend
    the fakes so a siege never ends, drift elsewhere when left alone) and
    REVEAL (once the dagger holds evidence of an opponent core, the phantoms
    abandon the fakes and join the strike). A strike narrows its window as
    evidence arrives: every 8-cell core that contains every cell seen owned
    by the opponent lies inside one bounded window.

WHAT THIS AGENT IS ALLOWED TO KNOW
    Only ObservationV2 and MatchContextV2: its own anchors, reach and core,
    and the delayed results of its own READ and SENSE actions. It never uses
    the seed, the opponent's identity or placement, or any engine state. It
    assumes only public rules any agent may: a core is as wide as its own,
    starts on the byte its own did, and a process starts on its core base.
    context.rng only chooses fake-core sites, repair order and parking spots.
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

DAGGER = "dagger"
PHANTOMS = ("phantom_1", "phantom_2", "phantom_3")
VEIL = "veil"
DAGGER_REACH = 128
PHANTOM_REACH = 48
VEIL_REACH = 24
#: Each phantom raises its fakes on one side of home, within these distances.
PHANTOM_SITES = {"phantom_1": (1, 96, 176), "phantom_2": (-1, 96, 176), "phantom_3": (1, 190, 240)}
#: The byte every core starts on; fakes carry it, the real core does not.
BEACON = 0xCE
VEIL_VALUE = 0x3D
STRIKE_VALUE = 0x4D
#: Parking spots for the veil relative to its core base: outside a band of
#: seven cells either side of any core cell, still in reach of every one.
PARK_OFFSETS = (-11, -14, 18, 21)
VEIL_HOP_TICKS = 11
#: A phantom left alone this many ticks vanishes and raises a fake elsewhere.
DRIFT_AFTER = 45
#: A haunting phantom SENSEs around its fake on one action in this many.
HAUNT_SENSE_EVERY = 5
#: Dagger search: SENSE these offsets from its anchor, then MOVE one step.
SEARCH_OFFSETS = (81, 27, -27, -81)
SEARCH_STEP = 64
#: Probe a contact at these offsets, nearest first.
PROBE_OFFSETS = (0, 8, -8, 16, -16, 24, -24)
#: Close until every probe and strike cell is comfortably in reach.
APPROACH = 64
STRIKE_SPAN = 7
STRIKE_FOCUS = 16
VERIFY_EVERY = 4
RELEASE_AFTER = 8
#: Opponent cells this close to Mirage's own core or one of its fakes are
#: the opponent's attack, not the opponent's core.
HOME_RADIUS = 40
#: After this many ticks of searching without evidence, the dagger also READs
#: the ground it passes, at this stride.
SWEEP_AFTER = 16
SWEEP_STRIDE = 8
#: Actions each process is allotted per undisturbed tick.
QUOTA = {"dagger": 2, "phantom_1": 1, "phantom_2": 1, "phantom_3": 1, "veil": 3}
#: How far the dagger slips aside after it was cut short by a hit.
SIDESTEP = (9, 21)
#: A strike is made from this many cells short of the target, not on it.
STAND_OFF = 20
#: A strike that has resisted this many ticks pulls the veil off the real
#: core to join it: the last illusion falls, and Mirage is all in.
ALL_IN_AFTER = 12


class MirageAgent(AgentV2):
    """Fake cores that defend themselves, a hidden dagger, and a reveal."""

    def reset(self, context: MatchContextV2) -> None:
        self.arena = context.arena_size
        self.me = context.agent_id
        self.rng = context.rng
        self.sensing = context.sensing_window is not None
        # Research ablation only (agent.yaml): when in its tick the veil writes.
        self.veil_timing = str(context.parameters.get("veil_timing", "late"))
        self.core: tuple[int, ...] = ()
        self.core_set: frozenset[int] = frozenset()
        self.parks: tuple[int, ...] = ()
        self.pending: dict[str, tuple[ActionKindV2, int] | None] = {}
        self.counts: dict[str, int] = {}
        # Phantom state, per phantom.
        self.sites: dict[str, int] = {}
        self.built: dict[str, int] = {}
        self.taken: dict[str, list[int]] = {name: [] for name in PHANTOMS}
        self.last_haunted: dict[str, int] = {}
        self.fake_cells: set[int] = set()
        # Dagger state.
        self.search_plan: list[tuple[ActionKindV2, int]] = []
        self.search_direction = 1
        self.search_moves = 0
        self.search_since = 0
        self.slipped = False
        self.tick_actions: dict[str, tuple[int, int]] = {}
        self.cut_short: dict[str, int] = {}
        self.contacts: list[int] = []
        self.probes: list[int] = []
        self.probed: set[int] = set()
        # Strike state, shared by every process once revealed.
        self.strike: list[int] = []
        self.strike_center = 0
        self.evidence: dict[int, int] = {}
        self.strike_quiet = 0
        self.strike_cursor = 0
        self.revealed = False
        self.strike_started = 0
        # Veil state.
        self.veil_order: list[int] = []
        self.veil_park = 0
        self.veil_parked = False
        self.veil_next_hop = 0
        self.veil_cursor = 0
        self.veil_repair: list[int] = []
        self.veil_alarm = -1000

    def declare_processes(self) -> list[ProcessDeclaration]:
        phantoms = [ProcessDeclaration(id=name, reach=PHANTOM_REACH, share=0.125) for name in PHANTOMS]
        return [
            ProcessDeclaration(id=DAGGER, reach=DAGGER_REACH, share=0.25),
            *phantoms,
            ProcessDeclaration(id=VEIL, reach=VEIL_REACH, share=0.375),
        ]

    # -- entry -----------------------------------------------------------------
    def act(self, observation: ObservationV2) -> AgentAction:
        if not self.core:
            self._setup(observation)
        pid = observation.self_process_id
        self._learn(pid, observation)
        self._tally(pid, observation.current_tick)
        self.counts[pid] = self.counts.get(pid, 0) + 1
        if pid == VEIL:
            action = self._veil(observation)
        elif pid == DAGGER:
            action = self._dagger(observation)
        else:
            action = self._phantom(observation, pid)
        if action.kind in (ActionKindV2.READ, ActionKindV2.SENSE):
            self.pending[pid] = (action.kind, int(action.operand or 0) % self.arena)
        else:
            self.pending[pid] = None
        return action

    def _setup(self, observation: ObservationV2) -> None:
        size = max(1, observation.own_core_size)
        base = observation.own_core_base
        self.core = tuple((base + i) % self.arena for i in range(size))
        self.core_set = frozenset(self.core)
        self.parks = tuple((base + offset) % self.arena for offset in PARK_OFFSETS)
        for name in PHANTOMS:
            self.sites[name] = self._new_site(name, base)
            self.built[name] = 0
        self.search_direction = self.rng.choice((1, -1))

    def _tally(self, pid: str, tick: int) -> None:
        """Infer from callback counts alone whether a hit cut this process short."""

        last_tick, actions = self.tick_actions.get(pid, (0, QUOTA[pid]))
        if tick != last_tick:
            if last_tick and (last_tick < tick - 1 or actions < QUOTA[pid]):
                self.cut_short[pid] = tick
            self.tick_actions[pid] = (tick, 1)
        else:
            self.tick_actions[pid] = (tick, actions + 1)

    def _new_site(self, pid: str, origin: int) -> int:
        side, low, high = PHANTOM_SITES[pid]
        high = max(low, min(high, self.arena // 2 - len(self.core) * 2))
        distance = self.rng.randint(low, high)
        return (origin + side * distance) % self.arena

    # -- feedback ----------------------------------------------------------------
    def _learn(self, pid: str, observation: ObservationV2) -> None:
        pending = self.pending.get(pid)
        self.pending[pid] = None
        if pending is None or observation.previous_action_applied is not True:
            return
        kind, address = pending
        if kind == ActionKindV2.SENSE:
            sensed = tuple(observation.previous_sense_anchors or ())
            if pid in PHANTOMS and sensed:
                self.last_haunted[pid] = observation.current_tick
            if pid == DAGGER:
                for anchor in sensed:
                    self._note_contact(anchor)
            return
        owner = observation.previous_read_owner
        mine = owner is None or owner == self.me
        if address in self.core_set:
            if not mine:
                self.veil_alarm = observation.current_tick
                if address not in self.veil_repair:
                    self.veil_repair.append(address)
            return
        if pid in PHANTOMS and address in self._fake(pid):
            if not mine:
                self.last_haunted[pid] = observation.current_tick
                if address not in self.taken[pid]:
                    self.taken[pid].append(address)
            return
        if mine:
            if self.strike and address in self.strike:
                self.strike_quiet += 1
                if self.strike_quiet >= RELEASE_AFTER:
                    self.strike = []
                    self.evidence = {}
                    self.revealed = False
            return
        if address in self.core_set or self._near_own_ground(address):
            return
        self._evidence(address, observation.current_tick)

    def _note_contact(self, anchor: int) -> None:
        if self._near_own_ground(anchor):
            return
        if anchor not in self.contacts:
            self.contacts.append(anchor)
        for offset in PROBE_OFFSETS:
            cell = (anchor + offset) % self.arena
            if cell not in self.probed and not self._near_own_ground(cell):
                self.probed.add(cell)
                self.probes.append(cell)

    def _evidence(self, address: int, tick: int) -> None:
        if self.strike and self._distance(address, self.strike_center) > STRIKE_FOCUS:
            if self.strike_quiet < RELEASE_AFTER // 2:
                return
            self.strike = []
            self.evidence = {}
        self.strike_quiet = 0
        self.evidence[address] = self.evidence.get(address, 0) + 1
        if not self.strike:
            self.strike_center = address
            self.strike_started = tick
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
        self.revealed = True

    # -- the strike, shared ----------------------------------------------------------
    def _strike(self, observation: ObservationV2, pid: str) -> AgentAction:
        order = sorted(self.strike, key=lambda cell: (-self.evidence.get(cell, 0), self.strike.index(cell)))
        reachable = [cell for cell in order if self._in_reach(observation, cell)]
        if len(reachable) < len(order):
            # Strike from a stand-off point, never from on top of the target,
            # and never so far off that this process cannot reach every cell.
            far = max(self._distance(cell, self.strike_center) for cell in order)
            stand_off = max(0, min(STAND_OFF, observation.self_reach - far - 1))
            side = 1 if self._delta(observation.self_anchor, self.strike_center) >= 0 else -1
            goal = (self.strike_center + side * stand_off) % self.arena
            step = self._step(observation.self_anchor, goal)
            if step != 0 or not reachable:
                return AgentAction(ActionKindV2.MOVE, operand=step)
        self.strike_cursor += 1
        cell = reachable[self.strike_cursor % len(reachable)]
        if self.counts[pid] % VERIFY_EVERY == 0:
            return AgentAction(ActionKindV2.READ, operand=cell)
        return AgentAction(ActionKindV2.WRITE, operand=cell, value=STRIKE_VALUE)

    # -- dagger -------------------------------------------------------------------------
    def _dagger(self, observation: ObservationV2) -> AgentAction:
        tick = observation.current_tick
        if not self.slipped:
            # Slip off the core base before anyone can sense a process on it.
            self.slipped = True
            self.search_since = tick
            return AgentAction(ActionKindV2.MOVE, operand=self.search_direction * SEARCH_STEP)
        if self.cut_short.get(DAGGER) == tick and (self.strike or self.probes):
            # Someone hit the dagger last tick: slip aside, keep the target.
            self.cut_short.pop(DAGGER)
            low, high = SIDESTEP
            return AgentAction(ActionKindV2.MOVE, operand=self.rng.choice((-1, 1)) * self.rng.randint(low, high))
        if self.strike:
            self.search_since = tick
            return self._strike(observation, DAGGER)
        if self.probes:
            target = self.probes[0]
            if self._distance(target, observation.self_anchor) > APPROACH:
                return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, target))
            for cell in list(self.probes):
                if self._in_reach(observation, cell):
                    self.probes.remove(cell)
                    return AgentAction(ActionKindV2.READ, operand=cell)
        if not self.sensing:
            return AgentAction(ActionKindV2.READ, operand=observation.self_anchor)
        if not self.search_plan:
            self.search_plan = [(ActionKindV2.SENSE, offset) for offset in SEARCH_OFFSETS]
            if tick - self.search_since > SWEEP_AFTER:
                half = SEARCH_STEP // 2
                self.search_plan += [(ActionKindV2.READ, offset) for offset in range(-half, half, SWEEP_STRIDE)]
            lap = max(1, -(-self.arena // SEARCH_STEP))
            if self.search_moves and self.search_moves % lap == 0:
                self.search_direction = -self.search_direction
            self.search_moves += 1
            self.search_plan.append((ActionKindV2.MOVE, self.search_direction * SEARCH_STEP))
        while self.search_plan:
            kind, offset = self.search_plan.pop(0)
            if kind == ActionKindV2.MOVE:
                return AgentAction(ActionKindV2.MOVE, operand=offset)
            cell = (observation.self_anchor + offset) % self.arena
            if kind == ActionKindV2.READ and (cell in self.core_set or self._near_own_ground(cell)):
                continue
            return AgentAction(kind, operand=cell)
        return AgentAction(ActionKindV2.MOVE, operand=self.search_direction * SEARCH_STEP)

    # -- phantoms -------------------------------------------------------------------------
    def _fake(self, pid: str) -> tuple[int, ...]:
        site = self.sites[pid]
        return tuple((site + i) % self.arena for i in range(len(self.core)))

    def _phantom(self, observation: ObservationV2, pid: str) -> AgentAction:
        if self.revealed and self.strike:
            return self._strike(observation, pid)
        site = self.sites[pid]
        fake = self._fake(pid)
        if self.built[pid] < len(fake):
            if observation.self_anchor != site:
                return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, site))
            cell = fake[self.built[pid]]
            self.built[pid] += 1
            self.fake_cells.add(cell)
            if self.built[pid] == len(fake):
                self.last_haunted[pid] = observation.current_tick
            return AgentAction(ActionKindV2.WRITE, operand=cell, value=BEACON)
        if observation.self_anchor != site:
            return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, site))
        # Haunt: defend the illusion so a siege on it never ends.
        if self.taken[pid]:
            cell = self.taken[pid].pop(0)
            return AgentAction(ActionKindV2.WRITE, operand=cell, value=BEACON)
        if observation.current_tick - self.last_haunted.get(pid, 0) > DRIFT_AFTER:
            return self._drift(observation, pid)
        count = self.counts[pid]
        if self.sensing and count % HAUNT_SENSE_EVERY == 0:
            return AgentAction(ActionKindV2.SENSE, operand=site)
        return AgentAction(ActionKindV2.READ, operand=fake[count % len(fake)])

    def _drift(self, observation: ObservationV2, pid: str) -> AgentAction:
        """Vanish: leave this fake behind and raise a new one further round."""

        for cell in self._fake(pid):
            self.fake_cells.discard(cell)
        self.sites[pid] = self._new_site(pid, self.sites[pid])
        self.built[pid] = 0
        self.taken[pid] = []
        self.last_haunted[pid] = observation.current_tick
        return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, self.sites[pid]))

    # -- veil -------------------------------------------------------------------------------
    def _veil(self, observation: ObservationV2) -> AgentAction:
        tick = observation.current_tick
        if (
            self.strike
            and tick - self.strike_started >= ALL_IN_AFTER
            and tick - self.veil_alarm >= ALL_IN_AFTER
        ):
            # The last illusion falls -- but only from a home nobody is touching.
            return self._strike(observation, VEIL)
        if not self.veil_parked or observation.current_tick >= self.veil_next_hop:
            choices = [park for park in self.parks if park != observation.self_anchor]
            self.veil_park = self.rng.choice(choices)
            self.veil_parked = True
            self.veil_next_hop = observation.current_tick + VEIL_HOP_TICKS + self.rng.randint(0, 5)
            step = self._step(observation.self_anchor, self.veil_park)
            if step != 0:
                return AgentAction(ActionKindV2.MOVE, operand=step)
        nth = self.tick_actions.get(VEIL, (tick, 1))[1]
        inspect = nth == 1 if self.veil_timing == "late" else nth == QUOTA[VEIL]
        if inspect:
            # By design the veil inspects on its first slot of the tick, so its
            # later, last-word slots repair exactly what it saw taken. The
            # ablation inspects last instead, keeping the same number of writes.
            cell = self.core[self.veil_cursor % len(self.core)]
            self.veil_cursor += 1
            if self._in_reach(observation, cell):
                return AgentAction(ActionKindV2.READ, operand=cell)
        while self.veil_repair:
            cell = self.veil_repair.pop(0)
            if self._in_reach(observation, cell):
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=VEIL_VALUE)
        if not self.veil_order:
            self.veil_order = list(self.core)
            self.rng.shuffle(self.veil_order)
        cell = self.veil_order.pop()
        if not self._in_reach(observation, cell):
            return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, self.veil_park))
        return AgentAction(ActionKindV2.WRITE, operand=cell, value=VEIL_VALUE)

    # -- geometry -------------------------------------------------------------------------------
    def _near_own_ground(self, address: int) -> bool:
        if min(self._distance(address, cell) for cell in self.core) <= HOME_RADIUS:
            return True
        return any(self._distance(address, site) <= len(self.core) + 8 for site in self.sites.values())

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


def create_agent() -> MirageAgent:
    return MirageAgent()
