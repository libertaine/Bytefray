# AGENT-R1 Grand Tournament

**Lattice Architect** won overall with 861 wins, 217 losses, two draws, and
2,585 points. **Kudzu** won at 256 cells and led the automated entertainment
ranking at 8.051 points per match. Lattice Architect won at 512 and 1,024.

The ten-agent roster ran at `b08ea36e39e18f5b5a3d5be9b1909cf60e8d0fef`.
All 5,400 primary matches, 90 supplemental matches, and 36 deterministic
repeats completed. All repeats matched the original canonical replay hash,
winner, termination reason and duration. There were 535 primary ties,
including 34 mutual defeats. There were 745 tick-limit finishes. All 5,400
primary outcomes had the full set of recorded measurements.

## Competitive outcomes

| Arena | Winner | Runner-up | Winner's W–L–D |
| --- | --- | --- | --- |
| 256 | Kudzu | Lattice Architect | 302–57–1 |
| 512 | Lattice Architect | Kudzu | 287–73–0 |
| 1,024 | Lattice Architect | Kudzu | 294–65–1 |
| Overall | Lattice Architect | Kudzu | 861–217–2 |

Practice Hunter was the champion’s strongest counter at 87–32–1, including
a winning record at every arena size. The champion still finished 63–56–1
against Kudzu, its closest competitive rival. Kudzu swept Pyre Berserker
120–0. Lattice Architect beat Pyre 102–18. Mirage 0.1.1 beat Practice Hunter
102–18 despite finishing seventh overall. Those results show that the best
strategy depends on the opposition.

Four directed cycles met the preregistered thresholds overall. For example,
Lattice Architect beat Pyre Berserker 102–18, Pyre beat Practice Hunter
65–28–27, and Practice Hunter beat Lattice Architect 87–32–1. Another cycle
ran Mirage → Practice Hunter → Lattice Architect → Mirage. The 1,024-cell
division had nine qualifying cycles. See the [standings and matrices](AGENT_R1_STANDINGS.md)
and [machine-readable breakdown](standings.json).

Seat A won 2,456 matches and Seat B won 2,409. Among decisive matches, Seat
A’s share was 50.48%. Practice Hunter won 335 matches from A and 312 from
B. The aggregate winner was nearly seat-even at 431 and 430. Every agent
played the same seed and layout in both orientations against each opponent.

Kudzu’s overall performance was the biggest surprise after the earlier
research reported a losing record against Practice Hunter on its original
512-cell study. Kudzu’s primary win rate declined from 83.89% at 256 to
73.06% at 1,024. Mirage rose from 47.50% to 59.72% across the same sizes.
At 4,096, Kudzu went 72–18 overall and 42–18 against the six other competitive
opponents. It was 3–7 against Practice Hunter and 4–6 against Mirage Weaver.
The larger-arena result shows matchup-specific limits. The supplemental
sample used five seeds and is excluded from the primary ranking.

The three teaching agents had zero wins. Excluding them leaves Lattice
Architect first and Kudzu second. Pyre Berserker passes Practice Hunter for
third, with 946 points against 940. Several mid-table margins depended on
how reliably the agents converted the same teaching games.
Practice Hunter’s overall median was 11 ticks, Pyre’s 15, Lattice Architect’s
24, and Kudzu’s 107. Duration and stagnation are reported separately.

Neon’s agents won the direct inter-submission comparison **618–450–12**.
Neon supplied the overall champion. Claude supplied second place, a
division winner and the two highest automated entertainment scores. These
are the same protocol and settings for both submissions.

## Spectator entertainment and provisional distinctions

Kudzu led with a mean of 8.051. Riposte was second at 7.828 and Mirage
Weaver third at 7.703. A high score can come from a loss with a recovery,
a contested finish, or a believable decoy. Every score is shared by the
two participants. The [viewing guide](AGENT_R1_VIEWING_GUIDE.md) keeps
outcomes in a separate [results key](AGENT_R1_REPLAY_RESULTS.md).

| Distinction | Agent | Evidence |
| --- | --- | --- |
| Grand Tournament Champion | Lattice Architect | 2,585 points and two arena wins |
| Most Original Agent | Kudzu | Two spreading fronts and independent last-slot core repair sustained a distinct territorial strategy |
| Best Tactical Intelligence | Mirage | Beat Practice Hunter 102–18 and recorded 1,091 completed core recoveries, with observable decoy targeting |
| Best Offensive Agent | Pyre Berserker | 638 wins with two committed strikers and zero core recoveries |
| Best Defensive Agent | Riposte | 54–16–50 against Practice Hunter and 416 completed core recoveries across all pairings |
| Biggest Underdog | Practice Hunter | The original practice opponent finished third and was the champion’s strongest counter |
| Automated Entertainment Leader | Kudzu | Highest mean score under the common heuristic |

Spectator’s Choice is reserved for human evaluation.

## Provenance and product status

GitHub’s stable `main` and the Alpha 2 line diverged at
`82549f9c3ccbdb2e13b8165b32afef00def4a8f2`. The owner approved Alpha 2’s
`development/post-5.1-alpha` as the integration base and PR target. The
published tag and both research branches share `c27bd53` as the Alpha 2
baseline. The [provenance file](agent_provenance.json) records all source
and manifest hashes, the committed file inventories, and the original
starter hashes. The preserved collision backup contains divergent copies
of some Claude files. The six official implementations came from the
verified research commits, including corrected Mirage 0.1.1. All six
promoted Python files match the research blobs byte for byte. Only display
names and descriptions changed in the manifests. Original reports are
preserved [for Neon](original/neon/AGENT_R0_NEON_REPORT.md) and
[for Claude](original/claude/AGENT_R0_NEON_REPORT.md).

Thirty-six source-location checks matched after installing and running each
new candidate in both seats at all three sizes against Practice Hunter.
Discovery and the product tournament command exercised all ten agents.
Windows Qt tests covered the Agent Development, match, and tournament
selectors. See [reproduction and qualification](REPRODUCTION.md), the
[maintenance backlog](AGENT_R1_MAINTENANCE_BACKLOG.md), and the integration
PR’s check runs for the merge gate.
