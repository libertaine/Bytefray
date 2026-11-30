"""Kudzu -- an AGENT-R0-N research candidate (not a starter, not shipped).

PERSONALITY
    Kudzu does not hunt. It grows. Two contiguous fronts creep out of its
    home core, one clockwise and one counter-clockwise, painting every cell
    they pass. Whatever lies in the path is overgrown: an unguarded core is
    simply swallowed by the vine, and a guarded one gives itself away because
    its owner keeps taking cells back. Kudzu then stops growing and strangles
    that spot with every tendril it has, and resumes growing afterwards. It
    is slow, inexorable and hard to kill, and it owns most of the board when
    the bell rings.

ARCHITECTURE: a growth automaton with a shared rhizome
    Seven processes share one object, so ordinary attributes are the rhizome
    every tendril reads and writes:

    tendril_1..tendril_3   (reach 32, one action a tick each) grow clockwise.
    tendril_4..tendril_6   (reach 32, one action a tick each) grow
                           counter-clockwise. The first tendril of each trio
                           is the runner: it also SENSEs ahead of its front.
    taproot                (reach 24, two actions a tick) guards the core.

    Each front is one shared counter. Any tendril of that direction paints the
    next cell and advances it, so a front advances up to three cells a tick.
    Tendrils sometimes READ cells the front already painted ("weeding"). A
    painted cell away from home that comes back owned by the opponent was
    taken back by someone who cares about it, which is how Kudzu tells a
    defended core from empty ground. A contact that a runner senses away from
    home is probed with READs for the same reason. On evidence, every tendril
    converges and strangles that spot, rewriting the cells seen retaken first.
    Opponent paint close to Kudzu's own core is the opponent's siege, not its
    core: it is quietly regrown and never strangled.

    Round-robin selection with this exact roster (six one-action tendrils
    and the two-action taproot, which has strictly the most actions) always
    gives the taproot the entrant's last slot, however earlier hits have
    shifted the rotation, and the last two slots of every tick that follows
    an undisturbed one. It parks a
    little way off its core, outside the band an attacker writes around a
    found core cell, and blindly rewrites two shuffled core cells at the very
    end of each of Kudzu's turns. An attacker must retake exactly those cells
    afterwards without knowing which they were. When Kudzu moves last in a
    tick, nobody can.

WHAT THIS AGENT IS ALLOWED TO KNOW
    Only ObservationV2 and MatchContextV2: its own anchors, reach and core,
    and the delayed results of its own READ and SENSE actions. It never uses
    the seed, the opponent's identity or placement, or any engine state. The
    only rule it assumes is the public one every agent may: an opponent's core
    is as wide as its own. context.rng only shuffles repair order and picks
    parking spots.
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

CLOCKWISE = 1
COUNTER = -1
TENDRILS = (
    ("tendril_1", CLOCKWISE, 0),
    ("tendril_2", CLOCKWISE, 1),
    ("tendril_3", CLOCKWISE, 2),
    ("tendril_4", COUNTER, 0),
    ("tendril_5", COUNTER, 1),
    ("tendril_6", COUNTER, 2),
)
ROLES = {name: (direction, rank) for name, direction, rank in TENDRILS}
TAPROOT = "taproot"
TENDRIL_REACH = 32
TAPROOT_REACH = 24
TENDRIL_SHARE = 0.125
#: Parking spots for the taproot, relative to its core base. Each is outside
#: the cells an attacker writes when it takes over a band of seven cells either
#: side of a found core cell, and each still reaches every core cell.
PARK_OFFSETS = (-11, -14, 18, 21)
TAPROOT_HOP_TICKS = 9
GROW_VALUE = 0x6B
ROOT_VALUE = 0xCE
#: The runner SENSEs ahead of its front on one action in this many.
RUNNER_SENSE_EVERY = 3
#: Growers READ an already painted cell on one action in this many.
WEED_EVERY = 4
#: A strangling tendril READs one target cell on one action in this many.
VERIFY_EVERY = 4
#: Verification READs in a row that find nothing taken back before the
#: strangle is released and growth resumes.
RELEASE_AFTER = 8
#: Strangle windows: cells either side of the first cell seen retaken.
STRANGLE_SPAN = 7
#: Evidence further than this from the current strangle starts a new one only
#: once the current one has gone quiet.
STRANGLE_FOCUS = 16
#: Opponent-owned cells this close to Kudzu's own core are the opponent's
#: siege, not the opponent's core: they are regrown, never strangled.
HOME_RADIUS = 48
#: Contact probes: READ the contact and the cells one core width either side.
PROBE_OFFSETS = (0, 8, -8)
SENSE_HALF = 27


class KudzuAgent(AgentV2):
    """Territorial growth with a late-tick taproot and a strangling rhizome."""

    def reset(self, context: MatchContextV2) -> None:
        self.arena = context.arena_size
        self.me = context.agent_id
        self.rng = context.rng
        self.sensing = context.sensing_window is not None
        self.core: tuple[int, ...] = ()
        self.core_set: frozenset[int] = frozenset()
        self.parks: tuple[int, ...] = ()
        self.front = {CLOCKWISE: 0, COUNTER: 0}
        self.grown_out = False
        self.painted: set[int] = set()
        # Strangle state: candidate cells and the cells seen retaken in them.
        self.prey: list[int] = []
        self.prey_center = 0
        self.evidence: dict[int, int] = {}
        self.prey_quiet = 0
        self.prey_cursor = 0
        # Cells to READ around contacts sensed away from home, and cells to
        # regrow (opponent paint Kudzu has seen on its own ground).
        self.probes: list[int] = []
        self.probed: set[int] = set()
        self.regrow: list[int] = []
        self.weed_cursor = {CLOCKWISE: 0, COUNTER: 0}
        self.pending: dict[str, tuple[ActionKindV2, int] | None] = {}
        self.counts: dict[str, int] = {}
        self.tick = -1
        self.slot = 0
        self.root_order: list[int] = []
        self.root_park = 0
        self.root_parked = False
        self.root_next_hop = 0

    def declare_processes(self) -> list[ProcessDeclaration]:
        roster = [ProcessDeclaration(id=name, reach=TENDRIL_REACH, share=TENDRIL_SHARE) for name, _, _ in TENDRILS]
        roster.append(ProcessDeclaration(id=TAPROOT, reach=TAPROOT_REACH, share=1.0 - TENDRIL_SHARE * len(TENDRILS)))
        return roster

    # -- entry -------------------------------------------------------------
    def act(self, observation: ObservationV2) -> AgentAction:
        if observation.current_tick != self.tick:
            self.tick = observation.current_tick
            self.slot = 0
        else:
            self.slot += 1
        if not self.core:
            size = max(1, observation.own_core_size)
            self.core = tuple((observation.own_core_base + i) % self.arena for i in range(size))
            self.core_set = frozenset(self.core)
            self.parks = tuple((observation.own_core_base + offset) % self.arena for offset in PARK_OFFSETS)
        pid = observation.self_process_id
        self._learn(pid, observation)
        self.counts[pid] = self.counts.get(pid, 0) + 1
        action = self._taproot(observation) if pid == TAPROOT else self._tendril(observation, pid)
        if action.kind in (ActionKindV2.READ, ActionKindV2.SENSE):
            self.pending[pid] = (action.kind, int(action.operand or 0) % self.arena)
        else:
            self.pending[pid] = None
        return action

    # -- feedback ------------------------------------------------------------
    def _learn(self, pid: str, observation: ObservationV2) -> None:
        pending = self.pending.get(pid)
        self.pending[pid] = None
        if pending is None or observation.previous_action_applied is not True:
            return
        kind, address = pending
        if kind == ActionKindV2.SENSE:
            for anchor in observation.previous_sense_anchors or ():
                self._note_contact(anchor)
            return
        owner = observation.previous_read_owner
        if owner is None or owner == self.me:
            if self.prey and address in self.prey:
                self.prey_quiet += 1
                if self.prey_quiet >= RELEASE_AFTER:
                    self.prey = []
                    self.evidence = {}
            return
        if address in self.core_set:
            return
        if self._home_distance(address) <= HOME_RADIUS:
            if address not in self.regrow:
                self.regrow.append(address)
            return
        # An opponent owns a cell away from home: a core it defends, or its
        # territory. Either way it is worth strangling.
        self._evidence(address)

    def _note_contact(self, anchor: int) -> None:
        if self._home_distance(anchor) <= HOME_RADIUS:
            return
        for offset in PROBE_OFFSETS:
            cell = (anchor + offset) % self.arena
            if cell not in self.probed and cell not in self.core_set:
                self.probed.add(cell)
                self.probes.append(cell)

    def _evidence(self, address: int) -> None:
        if self.prey and self._distance(address, self.prey_center) > STRANGLE_FOCUS:
            if self.prey_quiet < RELEASE_AFTER // 2:
                return
            self.prey = []
            self.evidence = {}
        self.prey_quiet = 0
        self.evidence[address] = self.evidence.get(address, 0) + 1
        if not self.prey:
            self.prey_center = address
        cells = sorted(self.evidence, key=lambda cell: self._delta(cell, self.prey_center))
        low, high = cells[0], cells[-1]
        spread = self._delta(high, low)
        size = len(self.core)
        if spread < size:
            # Every core containing all the evidence lies in [high-7, low+7].
            first = (high - (size - 1)) % self.arena
            width = 2 * size - 1 - spread
        else:
            first = (self.prey_center - STRANGLE_SPAN) % self.arena
            width = 2 * STRANGLE_SPAN + 1
        window = [(first + offset) % self.arena for offset in range(width)]
        self.prey = [cell for cell in window if cell not in self.core_set and cell not in self.parks]

    # -- tendrils --------------------------------------------------------------
    def _tendril(self, observation: ObservationV2, pid: str) -> AgentAction:
        direction, rank = ROLES[pid]
        count = self.counts[pid]
        if self.slot >= 6:
            late = self._late_duty(observation)
            if late is not None:
                return late
        if self.prey:
            return self._strangle(observation, pid)
        probe = self._probe(observation, rank)
        if probe is not None:
            return probe
        if rank == 0 and self.sensing and not self.grown_out and count % RUNNER_SENSE_EVERY == 1:
            center = (self._front_cell(direction) + direction * SENSE_HALF) % self.arena
            if self._in_reach(observation, center):
                return AgentAction(ActionKindV2.SENSE, operand=center)
        regrow = self._regrow(observation, count)
        if regrow is not None:
            return regrow
        if count % WEED_EVERY == 0:
            weed = self._weed_target(observation, direction)
            if weed is not None:
                return AgentAction(ActionKindV2.READ, operand=weed)
        if self.grown_out:
            return self._wander(observation, pid)
        return self._grow(observation, direction, rank)

    def _probe(self, observation: ObservationV2, rank: int) -> AgentAction | None:
        for cell in list(self.probes):
            if self._in_reach(observation, cell):
                self.probes.remove(cell)
                return AgentAction(ActionKindV2.READ, operand=cell)
        if self.probes and rank == 0:
            # The runner chases the oldest probe it cannot yet reach.
            return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, self.probes[0]))
        return None

    def _regrow(self, observation: ObservationV2, count: int) -> AgentAction | None:
        if not self.regrow or count % 2:
            return None
        for cell in list(self.regrow):
            if self._in_reach(observation, cell):
                self.regrow.remove(cell)
                self.painted.add(cell)
                return AgentAction(ActionKindV2.WRITE, operand=cell, value=GROW_VALUE)
        return None

    def _grow(self, observation: ObservationV2, direction: int, rank: int) -> AgentAction:
        target = self._next_growth_cell(direction)
        if target is None:
            self.grown_out = True
            return self._wander(observation, "")
        if self._in_reach(observation, target):
            self.front[direction] += 1
            self.painted.add(target)
            return AgentAction(ActionKindV2.WRITE, operand=target, value=GROW_VALUE)
        lead = TENDRIL_REACH - 2 - 5 * rank
        goal = (target + direction * lead) % self.arena
        return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, goal))

    def _next_growth_cell(self, direction: int) -> int | None:
        free = self.arena - len(self.core)
        while self.front[CLOCKWISE] + self.front[COUNTER] < free:
            cell = self._front_cell(direction)
            if cell in self.parks:
                self.front[direction] += 1
                continue
            return cell
        return None

    def _front_cell(self, direction: int) -> int:
        base = self.core[0]
        if direction == CLOCKWISE:
            return (base + len(self.core) + self.front[CLOCKWISE]) % self.arena
        return (base - 1 - self.front[COUNTER]) % self.arena

    def _weed_target(self, observation: ObservationV2, direction: int) -> int | None:
        """A painted cell behind this tendril's front, within its reach."""

        grown = self.front[direction]
        if grown <= 2:
            return None
        self.weed_cursor[direction] = (self.weed_cursor[direction] + 5) % grown
        depth = self.weed_cursor[direction]
        base = self.core[0]
        if direction == CLOCKWISE:
            cell = (base + len(self.core) + depth) % self.arena
        else:
            cell = (base - 1 - depth) % self.arena
        if cell in self.parks or not self._in_reach(observation, cell):
            # Weed the near edge of what this tendril can reach instead.
            cell = (observation.self_anchor - direction * (observation.self_reach - 1)) % self.arena
            if cell not in self.painted:
                return None
        return cell

    def _wander(self, observation: ObservationV2, pid: str) -> AgentAction:
        """After the fronts meet, patrol: READ around, then move on."""

        if self.counts.get(pid, 0) % 3:
            offset = self.rng.randint(-observation.self_reach, observation.self_reach)
            cell = (observation.self_anchor + offset) % self.arena
            if cell not in self.parks and cell not in self.core_set:
                return AgentAction(ActionKindV2.READ, operand=cell)
        return AgentAction(ActionKindV2.MOVE, operand=self.rng.choice((-1, 1)) * observation.self_reach)

    def _strangle(self, observation: ObservationV2, pid: str) -> AgentAction:
        order = sorted(self.prey, key=lambda cell: (-self.evidence.get(cell, 0), self.prey.index(cell)))
        reachable = [cell for cell in order if self._in_reach(observation, cell)]
        if not reachable:
            center = order[len(order) // 2]
            return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, center))
        self.prey_cursor += 1
        cell = reachable[self.prey_cursor % len(reachable)]
        if self.counts[pid] % VERIFY_EVERY == 0:
            return AgentAction(ActionKindV2.READ, operand=cell)
        self.painted.add(cell)
        return AgentAction(ActionKindV2.WRITE, operand=cell, value=GROW_VALUE)

    # -- taproot -----------------------------------------------------------------
    def _taproot(self, observation: ObservationV2) -> AgentAction:
        if not self.root_parked or observation.current_tick >= self.root_next_hop:
            choices = [park for park in self.parks if park != observation.self_anchor]
            self.root_park = self.rng.choice(choices)
            self.root_parked = True
            self.root_next_hop = observation.current_tick + TAPROOT_HOP_TICKS + self.rng.randint(0, 4)
            delta = self._delta(self.root_park, observation.self_anchor)
            if delta != 0:
                return AgentAction(ActionKindV2.MOVE, operand=delta)
        cell = self._next_root_cell()
        if not self._in_reach(observation, cell):
            return AgentAction(ActionKindV2.MOVE, operand=self._step(observation.self_anchor, self.root_park))
        return AgentAction(ActionKindV2.WRITE, operand=cell, value=ROOT_VALUE)

    def _next_root_cell(self) -> int:
        if not self.root_order:
            self.root_order = list(self.core)
            self.rng.shuffle(self.root_order)
        return self.root_order.pop()

    def _late_duty(self, observation: ObservationV2) -> AgentAction | None:
        """A tendril still at home covers the last slots when the taproot cannot.

        With this roster a tendril is offered slot 6 or 7 only when the
        taproot was disrupted earlier in the tick and its share was
        redistributed, so any tendril that can reach the core rewrites a cell.
        """

        cell = self.core[self.rng.randrange(len(self.core))]
        if self._in_reach(observation, cell):
            return AgentAction(ActionKindV2.WRITE, operand=cell, value=ROOT_VALUE)
        return None

    # -- geometry -------------------------------------------------------------------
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


def create_agent() -> KudzuAgent:
    return KudzuAgent()
