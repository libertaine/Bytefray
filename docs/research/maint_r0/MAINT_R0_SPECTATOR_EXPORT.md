# MAINT-R0 Spectator export

## Legal MOVE reconstruction

The retained Mirage 0.1.0 match failed at tick 120, decision 1904. Its replay
SHA-256 is
`db5e947894c0ba6abd1d7a5877608a24265861ef516a6b3096e35a4fba132320`.
The original command requested a displacement of −79 from anchor 427.
The Active Sensing engine clamps that displacement to −64 and records
anchor 363. The previous reconstruction applied −79 directly and expected
348. The reconstruction now resolves both the movement limit and the
effective displacement from the recorded Ruleset, then wraps the result.
It still compares the computed anchor against the trace and canonical
replay. The trace keeps the original requested operand.

## Failure reporting

| Code | Meaning |
| --- | --- |
| `result_unverified` | Result or replay failed preflight, including a replay digest mismatch |
| `evidence_unverified` | Source format, trace binding, or result association could not be verified |
| `reconstruction_failed` | The recorded evidence could not reconstruct a consistent exchange after binding |
| `projection_failed` | A Spectator view could not be built from the verified exchange |
| `outcome_unverified`, `agent_view_leak`, `source_changed`, `output_failed` | Existing dedicated failures |

Designer shows the failed stage and the available detail. A verified replay
can still open through the existing Pygame fallback if Spectator export fails.

## Reproduction and compatibility

Point `bytefray spectator export --source <match> --out <new directory>`
to `agent-r0-neon-20261129/eval/e1_primary/e1_mirage-v-ph_s1105_B` under the
retained Bytefray qualification root. Run `bytefray spectator verify
--source <match> --presentation <new directory>` against the same evidence.
The 0.1.1 control is `eval/p1_mirage_v011/p1_mirage-v-ph_s1105_B` under the
same research run.

Both controls exported and passed source-bound verification and the released
Windows companion's checks for Broadcast and Agent A. All fourteen tournament
presentations re-exported with byte-identical Broadcast and Agent A documents.
Five deterministic reruns covered all ten sample agents and all three primary
arena sizes. Each matched the retained match ID, result ID, winner, duration,
termination reason, and canonical replay digest.

The contract tests replay the original displacement and cover both movement
boundaries, circular wrapping, zero displacement, malformed operands, and
source binding. A Designer GUI test checks the reconstruction message, the
diagnostic detail and the verified Pygame fallback. The full retained
qualification records are under `BATTLE2-qualification/maint-r0-20261129`.

## Persistent playfield labels (X3)

X3 remains open because it did not reproduce. The test used the shipped
Spectator 0.1.0-alpha.2 Windows executable in a disposable Windows Sandbox,
with SHA-256
`943f8ed71e23623db92dcf43469751e05e6515796fd2a80daea603c69e1928d6`.
One viewer process opened original Grand Tournament presentations 8, 2, 1
and 3 in that order through its folder picker. The run switched between
Broadcast and Agent A and restarted two replays. All eleven captures showed
the entrant titles and process labels of the loaded presentation, including
after Practice Hunter's `hunter` and `keeper`. Agent A listed only the
viewing entrant's own processes. No Spectator change was made.

The report, captures, capture manifest and Sandbox scripts are retained in
`BATTLE2-qualification/maint-r0-20261129`, starting at
`MAINT_R0_X3_VIEWER_REPORT.md`. The manifest records one viewer process and
the SHA-256 of every capture. A new attempt needs the presentation, viewer
build, and load and perspective sequence from an observed occurrence.
