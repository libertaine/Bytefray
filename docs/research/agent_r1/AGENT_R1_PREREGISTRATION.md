# AGENT-R1 Grand Tournament preregistration

The [protocol](protocol.json) pins the roster commit, release baseline, ruleset,
source and manifest hashes, and all seeds. The [provenance record](agent_provenance.json)
identifies the two submissions, the exact files promoted, and their research inventories.

## Primary design

- Ten official samples enter all 45 unordered pairings. Each pair plays 20
  seeds in both seat orientations at each of 256, 512 and 1,024 cells.
  The schedule contains 1,800 matches per arena and 5,400 overall.
- Generate signed-63-bit nonnegative seeds from the first eight SHA-256 bytes
  of the ASCII string recorded in the protocol, with a zero-based counter.
  Clear the high bit. Take the first 20 distinct values outside the R0 seed
  inventory. Audit the Neon schedules, official round robin, summaries and
  replay headers, and the Claude plans, results and retained match results.
- Use the same two seeded core starts in the two orientations. Call
  Bytefray's seeded placement for the arena and seed and exchange agents
  between those seats. Each agent gets both physical starts and both slots
  before pooling seeds. No self-play, preset overrides, or adaptive settings.
- Run the product's NativeMatchService, the execution boundary shared by the
  tournament command. The command's ordered per-match seed derivation cannot
  share a seed and layout across seat reversals. Trace capture is enabled for
  both sides. All sizes use 1,000 ticks, 8 action slots per entrant per tick,
  default product weights and score fallback, and Active Sensing Alpha.
- Accept the canonical winner, capture, mutual defeat and tick-limit decisions.
  Score 3 for a win, 1 for a tie and 0 for a loss. Order by points then raw
  wins. Publish a shared rank if still tied. Engine-reported agent failures
  count as forfeits using the canonical outcome. An execution failure without
  an outcome is invalid, gets no points, and remains in the schedule ledger.
  No automatic retries. Keep a match in standings when metric computation or
  Spectator export fails, with the failure separately attached to its match ID.
- The supplemental 4,096-cell study uses the same product rules, limits, and
  placement where supported. Kudzu meets each of the other nine agents on
  the first five seeds and both seats, for 90 matches outside primary results.
- Repeat a fixed cross-section across all arenas and both orientations
  without counting repeats. Compare canonical replay SHA, winner, reason
  and ticks. Compare promoted agents to the original source locations before
  claiming packaging equivalence.

## Measurements

Core integrity is ownership of the eight original core cells at tick end.
Track each side's minimum and final ownership, territory, survival, and
recoveries from at most two core cells to at least six. Lead changes count
strict switches in the core-cell lead across intervening ties. Track trace
action kinds, SENSE actions returning contacts, applied movement on the
ring, refused decisions, and replay disruption process-ticks. An engagement is
an applied write to the opposing core or a disrupted process tick. Report the
first engagement, concurrent core attacks, and longest idle interval. A
stagnant match has at least 250 consecutive ticks without engagement.
A comeback is a canonical winner with a measured completed core recovery.
Score separation and match duration are reported independently of entertainment.

## Spectator selection

Score matches for early engagement (3 by tick 25 or 1 by tick 100), core-lead
changes (up to 3), completed recoveries (2 each up to 4), comeback (3), a
finish with both cores at most two and at least one core change (3),
simultaneous core attack ticks (up to 3), and observed decoy targeting (up
to 2). Add 1 for at least seven applied action kinds across the two seats
and 1 when each side lost at least 16 territory cells. Deduct 4 for zero
engagement or 2 for a lull of at least 250 ticks. Decoy targeting requires an
opponent-owned off-core marker with byte 206 that an entrant read and
rewrote within 16 ticks. This is an observable lure proxy. It cannot infer
what the agent intended to attack. Rank each agent by the average score of
its eligible matches. Automated scores guide curation. Reserve Spectator's
Choice for human review.

For the five priority cross-submission pairs take highest-scoring verified
examples, breaking ties by shorter match then arena and schedule ID. Fill
the other showcase slots with champion play, an underdog win, a comeback,
a close finish, deception, defensive counterattack, a top agent's decisive
loss, an original-sample match and a stagnation example. Prefer distinct
matches and observable tactical beats. Record any rejected exports and use
the next eligible match. Use source-bound verification and the released
Spectator executable's headless check.

For competitive interpretation, flag head-to-head edges with at least a
60% decisive win share, at least 20 decisive results and an absolute
win-minus-loss margin of at least 15% of all valid pair matches. Look for
directed cycles in those edges, and compare per-arena cycles. Describe seat
advantage and arena effects using balanced exposures, and compare the
leaderboard with teaching opponents omitted to check for inflated records.
