# AGENT-R0-N: Creative Combat Personalities — research report

**Branch:** `research/agent-r0-neon-claude` · **Baseline:** Bytefray
`v6.0.0-alpha.2` (`c27bd53`), Active Sensing (`bytefray-rules-6-alpha1`),
Spectator `0.1.0-alpha.2` (`9ac26a0`) · **Status:** stopped at the human
evaluation checkpoint. Nothing is merged, pushed, packaged or released.

## 1. Summary

Three original research agents, each built on a different axis of the game:

| Agent | Axis | One line | Architecture |
|---|---|---|---|
| **Kudzu** (`r0n_kudzu`) | space | A vine that never hunts: two fronts overgrow the ring, and every tendril strangles whatever keeps taking cells back | Growth automaton with a shared "rhizome" memory; 7 processes |
| **Mirage** (`r0n_mirage`) | information | Phantoms raise fake cores that defend themselves; a hidden dagger strikes; the illusions collapse onto the real target | Illusion director in acts: conjure, haunt, reveal, all in; 5 processes |
| **Riposte** (`r0n_riposte`) | tempo | A duelist: parries every intruder by writing on its anchor, binds the defender of the core it attacks, and follows the attacker's line home | Reactive event handlers on a fixed tempo; 3 processes |

**Headline results.** These come from 1,128 pre-registered evaluation matches,
plus a 234-match post-hoc re-run and 12 determinism repeats.

* **Every candidate is technically clean.** Across 1,398 candidate
  entrant-runs and 3,368,168 decisions there were 0 refused actions, 0
  forfeits and 0 diagnostics. 12 of 12 repeated matches were byte-identical.
  Every installed source matched its pre-registered digest.
* **They make Bytefray far more watchable than today's roster.** Practice
  Hunter, the current practice opponent, kills the teaching starters in a
  median of 6 ticks (mean spectacle 2.76). Each candidate's matches against
  Practice Hunter score 4.7-6.5 on the same pre-registered spectacle scale, and
  their matches against each other 4.6-5.9.
* **Distinct, measurable personalities** (H2, 3 of 4 pre-registered axes):
  * Kudzu holds a median 194 cells of territory, against 30 at most for
    anyone else.
  * Riposte lands a hit on an enemy anchor about once a tick: 99.9 per 100
    ticks, against 35 for the next agent.
  * Mirage moves furthest: 35 cells a tick, against 15 for the next agent.
  * Mirage's decoys also absorb 35% of Practice Hunter's writes, against 13%
    landing on its real core (a post-hoc measure).
* **The rules reward the last slot of a tick.** Each candidate dies when its
  "last word" on its own core lapses:
  * Kudzu, when its taproot is stunned (18 of 26 deaths);
  * Mirage, when its veil goes all in (46 of 70);
  * Riposte, when its lunge leaves home (64 of 64).
* **The pre-registered timing ablation (H1) did not show the effect.** Moving
  the same writes earlier changed outcomes inconsistently. Section 7.3 explains
  why the ablation was weaker than intended.
* **Defects found and reported:**
  * Two in Mirage 0.1.0, fixed in 0.1.1 and re-run post hoc.
  * One in Bytefray's Spectator exporter (X1, out of scope, not fixed): it
    ignores the engine's ±64 MOVE clamp, rejects legal matches, and Designer
    then misreports them as unverifiable evidence.

**Ranks** (pre-registered rules, section 6 of the pre-registration):

| | Entertainment (mean spectacle vs Practice Hunter and the other two) | Competitive (points vs Practice Hunter and the other two) |
|---|---|---|
| 1 | **Mirage** 5.90 (0.1.0: 5.89) | **Kudzu** 68 of 108 (0.1.0: 74) |
| 2 | **Riposte** 5.10 (5.15) | **Mirage** 62 (0.1.0: 51.5, 3rd) |
| 3 | **Kudzu** 5.05 (5.11) | **Riposte** 48.5 (52, 2nd) |

**Recommendation.** All three pass every pre-registered automated bar.
Pending the human review this round stops for, admit them in this order:

1. **Mirage 0.1.1.** The most entertaining, decisive against Practice Hunter
   (32-4, median 20 ticks), and its deception is what Active Sensing alone
   makes possible.
2. **Riposte 0.1.0.** The most recognisable moment to moment, with the longest
   swings, but 19 of 36 games against Practice Hunter run to the tick limit.
3. **Kudzu 0.1.0.** The strongest and most visual on a 512-cell arena, but it
   loses Practice Hunter's territory war (16-20) and does not scale to 4,096
   cells.

Section 9 has the details and the conditions.

## 2. Scope, baseline and isolation

The published alpha.2 baseline is tag `v6.0.0-alpha.2` → `c27bd53`, which is
also the tip of `origin/development/post-5.1-alpha`. `main` is a separate
documentation line. The qualified Spectator is `0.1.0-alpha.2` at public
`main` `9ac26a0`; the Windows build used for every viewer check has the
SHA-256 `SPECTATOR_BUILD.json` pins (`943f8ed7…28d6`).

**Isolation incident.** The brief names the branch `research/agent-r0-neon`.
A second, non-Claude agent working the same brief created that branch and
worktree seconds before this work did, and both wrote into it for about 40
minutes before the collision was noticed. Nothing of either was lost or
overwritten. With the owner's approval this work moved to its own branch,
`research/agent-r0-neon-claude`, from the same commit, and left
`research/agent-r0-neon` (which now holds the other agent's commit `786c7e2`)
untouched. The two are independent submissions to compare.

**Unchanged:**

* the engine and Ruleset;
* the four sample agents;
* Spectator;
* packaging, the starter roster (`STARTER_AGENT_NAMES`), the Designer and
  versions.

The candidates live in `tools/research/agent_r0_neon/agents/`. That follows the
precedent of `tools/research/v5/agents/`: no product path can reach them, and
a test checks it.

## 3. What the battlefield rewards

These are properties of the published engine that the designs build on. None
is a Ruleset change, and each is confirmed in the matches below.

1. **The last slot of a tick is the most valuable action in the game.** An
   entrant dies when it owns none of its eight core cells at the end of a
   tick. Each tick interleaves the entrants' eight actions two at a time
   (`A A B B A A B B …`), and the first mover alternates every tick. A
   defender whose final action of the tick rewrites its own core cannot be
   captured in any tick in which it moves last. No such capture happened in
   any match here, as the rule guarantees. In a tick where it moves first, the
   attacker's last two writes must hit exactly the cells it just rewrote: about
   one chance in 28 when two shuffled cells are rewritten.
2. **The roster decides which process gets which slot.** Round-robin
   selection hands out slots in declaration order and skips processes whose
   share is spent. A two-action keeper beside a six-action hunter therefore
   always acts in the first half of the tick, *before* the attacker's last
   writes. That explains why the earlier Q01/R02 "warden" defence measured no
   protection.

   The rotation cursor also persists across ticks, so a hit that skips a
   process can shift a whole roster's tempo indefinitely. A roster with equal
   shares never re-phases at all. One structural rule makes a role robust:
   **the process with strictly the most actions always receives the
   entrant's last slot**, from any cursor state. This was shown by exhaustive
   simulation and is tested in real matches.
3. **A hit only costs the victim actions if it hits every process.** A WRITE
   on an enemy anchor stuns the processes standing there for the rest of the
   tick, but their share is redistributed to the entrant's other eligible
   processes. Two well-placed hits silence two-process Practice Hunter; a hit
   on a seven-process swarm moves one action to a sibling.
4. **Cores are found by ownership, never by being told.** `READ` returns an
   owner. Every core starts as eight `0xCE` cells, and every process starts on
   its core base, so a process standing still beside an owned eight-cell run
   is the strongest legal evidence there is. Both facts can be faked.
5. **Reach is free.** Any reach up to arena size − 1 costs nothing. Every
   candidate keeps reach at or below 128, as the samples do, so that position
   still matters.
6. **Territory decides timeouts.** At the tick limit the score is ticks alive
   plus one point a tick per 64 cells owned.

## 4. The candidates

Source: `tools/research/agent_r0_neon/agents/`. Every agent imports only
`battle_engine.agent_api`. None reads the seed, the tick limit or passive
visibility, names an opponent or a seat, or uses randomness other than
`context.rng`.

### 4.1 Kudzu: the vine that does not hunt

*Personality.* Slow, organic, inexorable. Kudzu never looks for you. Two arcs
creep out of its home, clockwise and counter-clockwise, up to three cells a
tick each, painting everything. An unguarded core is simply overgrown. A
guarded one gives itself away, because its owner keeps taking cells back, and
then every tendril stops growing and converges to strangle it.

*Architecture.* Processes: `tendril_1`-`tendril_6` (reach 32, one action a
tick each) and `taproot` (reach 24, two actions a tick).

* Each front is a shared counter that any tendril of that direction advances.
* Tendrils "weed" by READing cells they already painted. A cell away from
  home that has been retaken is evidence. The strangle window narrows to the
  cells that every eight-cell core containing all the evidence must lie in.
* Opponent paint within 48 cells of home counts as siege, not as a target:
  it is regrown, never strangled.
* The taproot has strictly the most actions, so it holds the entrant's last
  slot every tick, and slots 6 and 7 after any undisturbed tick. It parks off
  its core, outside the band an attacker writes around a found core cell. At
  the very end of Kudzu's turn it rewrites two shuffled core cells.

*Strengths.*

* Hardest to kill (3 deaths in 36 games against Practice Hunter).
* Overgrows every teaching starter (108-0).
* Usually wins timeouts on territory; Practice Hunter is the exception.
* Hard counter to Mirage (28-8).
* Its paint stuns whatever stands in it.

*Weaknesses.*

* Its strangles all land early in the tick.
* Practice Hunter repaints its territory faster than it grows, and its
  retaken-cell heuristic is fooled by that repainting (section 7.1).
* It is breakable by binding the taproot (Riposte), or by the 1-in-28 lottery.
* It is too slow for a 4,096-cell arena.

### 4.2 Mirage: the honeypot and the knife

*Personality.* Misdirection. Three phantoms leave home on the first tick and
raise fake cores around the ring: eight contiguous `0xCE` cells with the
phantom parked on the first, exactly how a real process stands on a real core
at spawn.

A hunter that finds one sees a defended core, and the phantom keeps it
looking defended by rewriting every cell it sees taken, so a siege of a fake
never ends. Phantoms left alone vanish and raise a fake somewhere else. The
real core carries no beacon and has no process on it. A lone dagger hunts.
When it finds a core, the illusions collapse onto it, and if the strike
resists while home is quiet, the veil itself goes all in.

*Architecture.* Processes: `dagger` (reach 128, two actions), `phantom_1`-
`phantom_3` (reach 48, one each) and `veil` (reach 24, three).

* The veil has strictly the most actions, so it holds the last slot every
  tick. It inspects on its first slot and repairs, with the last word, on the
  later ones.
* The dagger notices from its own callback counts when a hit cut it short,
  and sidesteps.
* After a fruitless search, the dagger READ-sweeps the ground it passes.

*Strengths.*

* Devastating against contact-and-ownership hunters (Practice Hunter 32-4).
* Quick, decisive heists: median 20 ticks.
* A well-defended real core.
* Scales to large arenas.

*Weaknesses.*

* No answer to an opponent that never hunts: Kudzu, 8-28.
* Illusions are wasted on passive opponents.
* The all-in leaves home naked; the veil was away in 46 of its 70 deaths.

### 4.3 Riposte: the duelist

*Personality.* Patient, sharp, reactive. Riposte waits en garde and lets you
come. Every intruder near home is parried: a WRITE on the exact cell it stands
on stuns it for the rest of the tick. A hunter that stands still to besiege a
core is parried tick after tick.

Riposte remembers where an attack first appeared, and after a parry its lunge
follows that line home. There it *binds* the defender standing on the target
core, hitting it first thing every tick, and strikes. A contact that never
moves is pressed as a probable core. Against an opponent that never comes, its
patience runs out and it feints.

*Architecture.* Processes: `guard` (reach 24, two actions), `parry` (reach 128,
three) and `lunge` (reach 96, three). The roster settles into one of two
tempos, and in both the parry and the lunge own the last two slots.

* The parry senses early and strikes what it saw three slots later, and
  speculatively hits a target that stood still last tick.
* Guard duty is keyed to the last two slots: the lunge takes it en garde, and
  the parry whenever the core is alarmed.
* When three or more intruders are near at once, the parry abandons parrying
  and joins the strike.

*Strengths.*

* Dismantles two-process attackers.
* The most recognisable agent in any frame (a hit almost every tick).
* Long, swinging duels: median 14 swings against Practice Hunter.

*Weaknesses.*

* Parrying a swarm only moves the lost action to a sibling (Kudzu 12-24).
* Its late duty lapses whenever the lunge leaves home (all 64 deaths).
* Against Practice Hunter it often settles into a 1000-tick stalemate.

## 5. Method

The pre-registration (`PREREGISTRATION.md`, committed as `05cd7cc` before any
evaluation match ran) fixed the candidate sources, matrix, measures,
hypotheses and decision rules.

* **Seeds.** Development used only seeds 7001-7004. Evaluation used the
  Q01/R02 seeds 101-606, for comparability, and twelve fresh seeds,
  1101-1112. Both seat orders unless noted.
* **Matches.** Every match is an ordinary `bytefray run` subprocess with an
  isolated `BYTEFRAY_ROOT`, writing replay, trace and result
  (`tools/research/agent_r0_neon/harness.py`).
* **Measures** come from those artifacts only. The spectacle score (0-10) adds
  points for:
  * a decisive finish;
  * a watchable length (20-400 ticks);
  * swings (crises and recoveries);
  * lead changes;
  * a comeback;
  * a two-way fight;

  and subtracts points for a stagnation over 200 ticks. It ranks matches for
  review; it is not a measure of enjoyment.

| Set | What | Matches |
|---|---|---|
| E0 | The current roster: Practice Hunter vs each teaching starter, and its mirror | 126 |
| E1 | Each candidate vs the four samples, vs each other, and its mirror; arena 512, 1000 ticks | 594 |
| E2 | Real 200-tick runs (Designer default) checking E1 re-read at tick 200 | 18 |
| E3 | Arenas 1024 and 4096 | 126 |
| E4 | Explicit cores 64, 128, 192, 256 cells apart | 48 |
| E5 | Determinism repeats of E1 matches | 12 |
| E6 | Timing ablations (Mirage `veil_timing=early`, Riposte `duty_timing=early`) | 216 |
| P1 (post hoc) | Mirage 0.1.1 re-run of every E1 Mirage match | 234 |

## 6. Results

Full tables: `results/preregistered_pairings.md` (the candidates as frozen)
and `results/current_pairings.md` (Mirage 0.1.1). All numbers:
`results/agent_r0_neon_results.json`.

### 6.1 The current roster (E0)

Practice Hunter kills Window Scout, Watchful Keeper and Roaming Reacquirer in
a median of 4, 6 and 17 ticks; its mirror lasts a median 3.5 ticks. Mean
spectacle is 2.75 overall and 2.76 against the starters.

### 6.2 The candidates (E1; Mirage 0.1.1 where noted)

| Candidate vs | Window Scout | Watchful Keeper | Roaming Reacq. | Practice Hunter | Kudzu | Mirage 0.1.1 | Riposte |
|---|---|---|---|---|---|---|---|
| **Kudzu** W-L-T | 36-0-0 | 36-0-0 | 36-0-0 | 16-20-0 | (mirror 9-3-6) | 28-8-0 | 24-12-0 |
| median ticks | 93 | 122 | 97.5 | 853.5 | 1000 | 1000 | 173.5 |
| **Mirage 0.1.1** W-L-T | 36-0-0 | 34-0-2 | 36-0-0 | **32-4-0** | 8-28-0 | (mirror 4-10-4) | 22-14-0 |
| median ticks | 76.5 | 27 | 70.5 | 20 | 1000 | 1000 | 23 |
| **Riposte** W-L-T | 35-0-1 | 34-0-2 | 36-0-0 | 13-4-19 | 12-24-0 | 14-22-0 | (mirror 7-10-1) |
| median ticks | 43 | 45 | 29 | 1000 | 173.5 | 23 | 1000 |

In mirrors, W-L-T is seat A's record. The frozen Mirage 0.1.0 went 31-5
against Practice Hunter, 2-34 against Kudzu, 18-17-1 against Riposte and
7-9-2 in its mirror.

* **Against the teaching starters** every candidate wins essentially
  everything, but in 27-122 ticks rather than 4-17. Kudzu takes longest
  because it grows over them.
* **Against Practice Hunter** each candidate produces a different kind of
  match:
  * Mirage: quick heists (median 20 ticks, 97% decisive).
  * Kudzu: long sieges and territory wars (median 853.5, median 8.5 swings).
  * Riposte: duels (median 14 swings), more than half of which reach the tick
    limit.
* **Between themselves:** Kudzu > Mirage (28-8), Kudzu > Riposte (24-12), and
  Mirage > Riposte (22-14). It is a hierarchy, not a cycle. Kudzu is the
  counter to both, for the reasons in §4.

### 6.3 Pacing and spectacle (H3: partly supported)

| Pairing | Mean spectacle (E0 = 2.75) | Median ticks | Decisive |
|---|---|---|---|
| Mirage 0.1.1 vs Practice Hunter | **6.45** | 20 | 97% |
| Riposte vs Practice Hunter | 5.34 | 1000 | 47% |
| Kudzu vs Practice Hunter | 4.69 | 853.5 | 53% |
| Kudzu vs Mirage 0.1.1 | 5.88 | 1000 | 44% |
| Mirage 0.1.1 vs Riposte | 5.37 | 23 | 100% |
| Kudzu vs Riposte | 4.59 | 173.5 | 72% |

Every pairing beats E0 by at least 1.8 points. Two of the six do not keep
their median inside the pre-registered 20-400 tick band: Kudzu and Riposte
against Practice Hunter, both long stalemates. So H3 is supported on spectacle
and not on length.

### 6.4 Personality signatures (H2: 3 of 4 pre-registered axes)

Medians over each agent's E1 matches:

| | Kudzu | Mirage | Riposte | Practice Hunter | Watchful Keeper | Window Scout | Roaming Reacq. |
|---|---|---|---|---|---|---|---|
| Territory (mean cells) | **194** | 29.6 | 14.4 | 24 | 7 | 8 | 8 |
| Hits inflicted per 100 ticks | 3.0 | 2.3 | **99.9** | 4.8 | 35.4 | 3.2 | 4.8 |
| Distance moved per tick | 14.8 | **34.7** | 10.8 | 1.6 | 0 | 2.1 | 8.7 |
| Opponent writes off the true core | 1.00 | 0.97 | 0.93 | 0.78 | 0.69 | 0.95 | 0.93 |
| Action mix (sense / read / write / move) | 3 / 18 / 75 / 4 % | 7 / 26 / 51 / 11 % | 22 / 19 / 53 / 4 % | 2 / 54 / 42 / 0 % | — | — | — |

Kudzu, Riposte and Mirage each lead on their pre-registered axis of
territory, hits and movement. The fourth axis fails: Mirage was predicted to
lead on "opponent writes off the true core", but Kudzu does, because its
opponents rarely reach its core at all. That measure was too blunt. A
post-hoc measure of what the decoys actually absorb is unambiguous:

| Mirage 0.1.0 vs | Opponent writes on Mirage's fake cores | on its real core | games where the opponent hit a fake first |
|---|---|---|---|
| Practice Hunter | **35.1%** | 13.0% | 4 of 21 |
| Riposte | 23.8% | 8.7% | 24 of 24 |
| Watchful Keeper | 79.7% | 0.0% | 9 of 9 |
| Kudzu | 7.1% | 24.5% | 31 of 31 |

### 6.5 Robustness (H4: supported)

| Check | Result |
|---|---|
| Refused actions | 0 of 3,368,168 candidate decisions, across E0-E6 |
| Forfeits and diagnostics | 0 of 1,398 candidate entrant-runs |
| Determinism (E5) | 12/12 identical replay bytes, trace (excluding wall time), `match_id` and `result_id` |
| Source digests | Every run's installed copy matched the pre-registered digest |
| P1 (Mirage 0.1.1) | 581,632 decisions, 0 refused, 0 diagnostics |

### 6.6 At Designer's default 200 ticks (E2)

No agent reads the tick limit, so ticks 1-200 of a 1000-tick match are
identical to a 200-tick match. All 18 real 200-tick runs reproduced their
twins' tick streams and outcomes exactly.

Re-read at tick 200, with W-L-T and the share decided by elimination:

* **Mirage 0.1.0 vs Practice Hunter: 28-6-2.**
* **Riposte vs Practice Hunter: 12-4-20.** 20 ties: the duel needs longer than
  200 ticks.
* **Kudzu vs Practice Hunter: 13-23-0.** Practice Hunter leads the territory
  score at tick 200.
* Against the teaching starters every candidate is at least 32-0. Most games
  are decided by elimination inside 200 ticks.

### 6.7 Arenas (E3) and layouts (E4)

**Arena 1024** keeps every pattern. Mirage stays 6-0 against Practice Hunter
(spectacle 6.4); Kudzu goes 0-6 against it (all timeouts).

**Arena 4096 breaks Kudzu.** Its matches against Practice Hunter and the
other candidates become 1000-tick territory timeouts with spectacle 0-1.2:
the vine cannot cover the ring. Mirage scales best (5-1 against Practice
Hunter at 4096, spectacle 6.9). Riposte vs Practice Hunter goes 3-0-3.

**Close cores** (64 cells apart) give the fastest, most spectacular games
(spectacle 5.4-8.2), and favour Riposte against Mirage (2-0). At 192 and 256
cells Mirage beats Riposte 4-0.

## 7. Analysis

### 7.1 How each candidate actually dies

A defender that moves last in a tick and rewrites its own core with its last
action cannot be captured that tick, and none was. So each death shows *how*
the last word lapsed. These are deaths across E1, E3 and E4 (post hoc):

| Candidate | Deaths | Guard stunned in the fatal tick | Guard unit away from home | Victim had moved first |
|---|---|---|---|---|
| Kudzu | 26 | **18** (taproot) | — | 12 |
| Mirage 0.1.0 | 70 | 15 (veil) | **46** (veil all-in) | 42 |
| Riposte | 64 | 5 | **64** (lunge out; 7 with the parry also out) | 47 |

Each candidate's main vulnerability is one mechanism:

* **Kudzu's taproot gets stunned.** Riposte's bind does this, as does paint
  landing on its parking cell.
* **Mirage's all-in strips its home.**
* **Riposte's lunge leaves home.**

Each points to a specific next step (§9).

Kudzu's 16-20 against Practice Hunter is a different failure: the
**territory war**. In the 17 games that reached the limit, Practice Hunter
ended with 150-300 cells to Kudzu's 24-166. Its band takeovers repaint Kudzu's
ground faster than six one-action tendrils regrow it. Kudzu's "retaken cell
means a defended core" heuristic then reads the repainting as evidence and
strangles enemy paint instead of growing. Its own core never fell in those
games (minimum 1-2 cells held, through 350-1,478 hits).

### 7.2 Counterplay between the personalities

Hits on a multi-process agent redistribute rather than remove its actions
(§3.3), so Riposte's parry, its signature, is decisive only against Practice
Hunter. Against Kudzu, Riposte hit all six tendrils five ticks running and
still lost (replay 08). Kudzu's indifference to anchors is likewise why
Mirage's decoys fail against it: it paints everything and targets nothing.
The 35%-of-writes absorption against Practice Hunter becomes 7% against Kudzu.

### 7.3 The timing ablation (H1: not supported as tested)

The ablations kept the number of core writes and moved them earlier. E6 was
compared with the identical E1 matches: same seed, seat and opponent.

| Candidate vs | Design: deaths, median min core | Ablated: deaths, median min core |
|---|---|---|
| Mirage vs Practice Hunter | 2, 2.0 | 3, 2.0 |
| Mirage vs Kudzu | 23, 0.0 | 22, 0.0 |
| Mirage vs Riposte | 17, 0.5 | 12, 2.0 |
| Riposte vs Practice Hunter | 4, 4.0 | 3, 4.0 |
| Riposte vs Kudzu | 14, 1.5 | 16, 1.0 |
| Riposte vs Mirage | 18, 0.0 | 17, 1.0 |

There is no consistent effect. The main reason is the ablation design.
Mirage's "early" veil writes on slots 4 and 6, but **slots 6 and 7 are one
two-action chunk**, so one write still lands in the final chunk with the last
word. Riposte's variant moves duty to slots 0-2, a genuine move. It shows
slightly more deaths against Kudzu and none against the others, because its
lunge is so often away (§7.1) that slot-7 duty rarely ran.

The tick-structure argument of §3.1 still holds as a rule (§7.1 shows it
working), but this round did not measure what it is worth. A clean test would
move *every* core write out of the final chunk, for an agent that stays home.

### 7.4 Defects found

| ID | Where | What | Status |
|---|---|---|---|
| D1 | Mirage 0.1.0 | The all-in veil (reach 24) stood off 20 cells from a strike window up to 14 cells wide, so it could not reach every cell and issued `MOVE 0` instead: 31,254 wasted actions in 81 of 234 E1 matches. | Fixed in 0.1.1: the stand-off is bounded by the process's reach. |
| D2 | Mirage 0.1.0 | The veil's park-hop MOVE was not clamped. That is legal (the engine clamps to ±64) but triggers X1: 40 of 234 E1 matches cannot be exported. | Fixed in 0.1.1: every Mirage MOVE is clamped. Regression test `test_mirage_moves_stay_within_the_engine_clamp_and_still_export` fails on 0.1.0 and passes on 0.1.1. |
| X1 | **Bytefray** `battle_engine/sensing_playback.py` (used by `bytefray spectator export` and Designer's View Last Match) | Exchange reconstruction applies a MOVE's raw operand (`new_pos = current_anchor + delta`) without the engine's ±64 clamp, which `AGENT_API_V2.md` §F documents. A legal match with any MOVE beyond ±64 fails with `evidence_unverified: … MOVE applied normalized_address 363 does not match reconstructed anchor 348`. Designer's View Last Match then reports "The match trace and replay did not verify against each other", which wrongly suggests corrupt evidence. The four samples always clamp, so the product never triggers it. Reproduce with Mirage 0.1.0 (`git show 05cd7cc:…/r0n_mirage/agent.py`), PH vs Mirage, seed 1105. | **Not fixed** (out of scope). Recommended for a product fix. |
| L1 | Kudzu, Riposte | Their taproot and guard park hops are also unclamped. Geometry bounds them to 35 cells (parks lie within ±21 of the core base) and none exceeded 64 in any of the 1,128 matches. | Left as frozen; clamp in any future revision. |

Before the freeze, development found and fixed three more:

* the veil chose READ or WRITE by the parity of its action count, so a single
  MOVE flipped its late write into a READ;
* Riposte's far-watch centre was out of the lunge's reach, so it silently
  refreshed instead;
* equal-share rosters drifted out of phase after a hit (§3.2), which led to
  Mirage's 2/1/1/1/3 roster.

The existing Window Scout starter made 21,890 `REJECTED_OUT_OF_REACH`
refusals in a single 120-match development run. That is its known, deferred
defect, not touched here.

### 7.5 Development history (seeds 7001-7004 only)

1. **v1 sketches.**
   * Kudzu went 25-7. It strangled the opponent's siege paint near its own
     home; fixed by the 48-cell home radius and by probing contacts.
   * Riposte never found passive starters: a stationary keeper counted as a
     permanent "threat", so its patience never ran out. Fixed by the
     stationary-post and sweep logic.
2. **v3: speculative parry and persistent bind.** These turned Riposte
   against Practice Hunter from 1000-tick stalemates into wins (4-1-3).
3. **The round-robin investigation (§3.2).** This produced the
   largest-share rule and the five-process Mirage.
4. **Freeze.** The candidates were frozen, the evaluation was
   pre-registered, and neither was changed again, except Mirage's post-hoc
   defect fix.

The development numbers generalised poorly in one place. Kudzu beat Practice
Hunter 7-1 on four development seeds and 16-20 on the eighteen evaluation
seeds, which is why the evaluation was held out.

## 8. Replays

Thirteen verified Spectator packages (82.8 MB) are in
`D:\Projects\BATTLE2-qualification\agent-r0-neon-20261129\replays\`. They are
not committed: the matches are deterministic, and
`harness showcase` regenerates byte-identical presentations (26/26 checked).

`VIEWING_GUIDE.md` lists each one with its recorded beats, what to watch for,
and the questions for the reviewer. Every package passed the export, `verify
--source`, and the shipped Spectator build's own `--check`.

## 9. Recommendations

**For the official sample roster** (all after human review of the replays):

1. **Add Mirage 0.1.1 first.**
   * The most entertaining, and decisive.
   * Its decoys teach what Active Sensing hides and reveals.
   * It gives Practice Hunter a real opponent: 32-4, median 20 ticks.

   Condition: if it ships, fix X1 first, or keep its clamp test. Otherwise a
   future variant can produce matches Designer cannot open in Spectator.
2. **Add Riposte second.**
   * Every frame is recognisably Riposte.
   * It shows why disruption timing matters.

   Before admission, address the stalemate (19 of 36 games against Practice
   Hunter, and 20 of 36 at the 200-tick default). The evidence points to one
   change: keep a late-duty unit home while the lunge is out, since every
   death came with the lunge away.
3. **Keep Kudzu as the "boss" research agent for now.** It is the strongest
   and most visual on 512 cells, but it loses the territory war to Practice
   Hunter and does not scale. Next steps:
   * require repeated retakes of the same cell before strangling, so that
     repainting stops looking like a defended core;
   * let tendrils regrow their own front instead of chasing enemy paint.

**For the product (not done here):**

* Fix X1.
* Consider documenting the largest-share/last-slot rule in
  `AGENT_API_V2.md`. It is the most useful defensive fact an author can be
  told, and it explains why the R02 warden failed.

**For the next research round:** a clean last-chunk ablation (§7.3); the
three fixes above; and human-rated watchability of the shortlist against the
spectacle score, to see whether the score predicts anything.

## 10. Limitations

* **No human has watched any of these matches.** "Readable in Spectator" is
  unverified; the spectacle score is a pre-registered heuristic.
* **Samples.** 18 seeds per pairing per seat order at 512. Arenas and layouts
  were sampled thinly (3 seeds; 1 seed per separation).
* **Mirage 0.1.1 results are post hoc,** on the same seeds that exposed its
  defects. They are bug fixes with no tuning, but not a held-out test.
* **Process slots tie the candidates to this scheduler.** Their tempo claims
  hold for `bytefray-rules-6-alpha1`'s chunked, round-robin scheduler, and
  are tested against it.

## 11. Verification run for this branch

| Check | Result |
|---|---|
| `python -m pytest engine/tests/test_r0n_research_candidates.py` | 24 passed |
| `python -m pytest` (full product suite, Python 3.13.14, Windows) | Exit 0, no failures or errors: 7,752 tests selected, with 1,520 deselected by design (the frozen-science inventory and `gui`). A few skips were visible; the doubled `-q` hid the exact count. |
| `ruff check tools/research/agent_r0_neon engine/tests/test_r0n_research_candidates.py` | clean |
| `ruff check .` (ruff 0.17.6) | 1 finding, SIM102 in `engine/src/battle_engine/sensing_playback.py:1360`, a product file this branch does not change. It is pre-existing at `c27bd53` under this unpinned ruff (`ruff>=0.6`) and was left alone. |
| Showcase regeneration | 13/13 export, verify and Spectator `--check`; 26/26 documents byte-identical |
| Integrity since the pre-registration (`05cd7cc`) | `aggregate.py`, `plans.py`, Kudzu and Riposte byte-identical. In `harness.py`, measurement (`analyze_match`) is unchanged: the only removed line is the broken `spectator verify` call; everything else is additive (`match_fingerprint`, `outcome_at`, `showcase`). Mirage changed only by the D1/D2 fixes (0.1.1). |

## 12. Artifacts

| What | Where |
|---|---|
| Candidates | `tools/research/agent_r0_neon/agents/` |
| Harness, aggregation, plans, timelines, results | `tools/research/agent_r0_neon/` |
| Tests (24) | `engine/tests/test_r0n_research_candidates.py` |
| Pre-registration and plans | `docs/research/agent_r0_neon/PREREGISTRATION.md`, `plans/` |
| Result tables | `docs/research/agent_r0_neon/results/` |
| Viewing guide | `docs/research/agent_r0_neon/VIEWING_GUIDE.md` |
| Every match (replay, trace, result, metrics), analyses, replay packages | `D:\Projects\BATTLE2-qualification\agent-r0-neon-20261129\` (outside the repository) |

Source SHA-256 (LF, as committed):

| Agent | Version | `agent.py` |
|---|---|---|
| Kudzu | 0.1.0 | `49cf98c1aa6251ac0e3664df6bc5e0aab8d342d3d1be9675a0e936b91d02723b` |
| Riposte | 0.1.0 | `904e5443cae45a42559dcf7f73abd311e045d6209198b219d55bb8366f8e2218` |
| Mirage | 0.1.0 (pre-registered) | `037719a4f8ac4a3ca20237a8184bc7e492057eb01e5bef839aeffb4a1287f8f4` |
| Mirage | 0.1.1 (current) | `19d9e307f4e7dcc7661352cd5dc6076524082a833032ea0620c338e00dc9e181` |
