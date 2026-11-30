# AGENT-R1 maintenance backlog

## Product maintenance

| Priority | Issue | Disposition |
| --- | --- | --- |
| P1 | MAINT-X1 — Legal MOVE rejected during Spectator export | Reproduced against the original Mirage 0.1.0 trace. The result and replay digest verified. Spectator exchange reconstruction rejected the legal move at tick 120, decision 1904. The live engine anchor was 363 and the reconstructed anchor was 348. Corrected Mirage 0.1.1 exported and verified for the matching seed and seat. The bounded scan covered 5,490 tournament traces and 599,832 MOVE decisions. Zero applied MOVE operands outside ±64 were found in the integrated matches. |
| P1 with X1 | MAINT-X2 — Designer reports mismatched trace and replay | The exporter returns `evidence_unverified` for the X1 reconstruction error. Designer’s `unavailable_message` maps that status to “The match trace and replay did not verify against each other.” The message is downstream of X1 in this reproduction. A regression should distinguish bad source binding from a reconstruction failure on bound evidence. |
| P2 | MAINT-X3 — Persistent hunter and keeper playfield labels | Practice Hunter declares `hunter` and `keeper` as process IDs. Expanded-roster fixtures show their own distinct process IDs, for example `guard`, `lunge`, `parry`, `fury_lance`, and `rage_blade` in replay 1. Mirage and Mirage Weaver declare `dagger`/phantoms/`veil` and `decoy_scout`/`phantom_blade`/`veil_warden` respectively in replay 2. The released renderer receives entrant names from match metadata. The reported persistent labels still need a reproduction tied to the original presentation and perspective or an exact viewer capture. |

For X1, use the retained research match
`agent-r0-neon-20261129/eval/e1_primary/e1_mirage-v-ph_s1105_B` as the
source directory in `bytefray spectator export`. The original replay SHA-256
is `db5e947894c0ba6abd1d7a5877608a24265861ef516a6b3096e35a4fba132320`.
The corresponding corrected source is
`agent-r0-neon-20261129/eval/p1_mirage_v011/p1_mirage-v-ph_s1105_B`.
The scan is a trigger audit. It does not exercise export for every match.

[Captured presentation labels](spectator_label_examples.json) show both the canonical
entrant identities and first-frame process IDs for replays 1, 2, and 13.

### MAINT-R0 status (2026-11-29)

| Issue | Status |
| --- | --- |
| MAINT-X1 | Fixed in MAINT-R0. Reconstruction applies the recorded Ruleset's movement limit, effective displacement and circular wrap before it compares each anchor with the trace and replay. See the [MAINT-R0 notes](../maint_r0/MAINT_R0_SPECTATOR_EXPORT.md). |
| MAINT-X2 | Fixed in MAINT-R0. Bound-evidence reconstruction failures report `reconstruction_failed`, and view-building failures report `projection_failed`. `evidence_unverified` is kept for source format, binding and association failures. Designer names the failed stage and keeps the verified Pygame fallback. |
| MAINT-X3 | Open, not reproduced. A released Spectator 0.1.0-alpha.2 process loaded four original Grand Tournament presentations in sequence, switched perspectives and restarted replays. Every one of the eleven captures showed the labels of the presentation that was loaded. No Spectator change was made. A new attempt needs the presentation, viewer build, and the load and perspective sequence from an observed occurrence. |

## Agent research backlog

- Mirage Weaver’s prior symmetric-start Pyre Berserker disruption loop.
  Reproduce the original antipodal separation of 256 cells on the 512-cell
  arena before testing a relocation cooldown.
- Riposte’s defensive disengagement. Against Practice Hunter the integrated
  roster produced 50 draws in 120 games. Identify the observable causes
  before comparing mitigations.
- Kudzu’s large-arena coverage. Prioritize Practice Hunter and Mirage
  Weaver in an expanded 4,096-cell study. Retain the current match
  settings and do not pool the supplement into the primary standings.
- Pyre Berserker’s 0–120 record against Kudzu and zero overall core
  recoveries quantify the cost of committing both strikers. A later study
  can test whether the opening still plays distinctly under adverse starts.
- Mirage’s 102–18 record against Practice Hunter contrasts with its losing
  records against expansion-heavy opponents. Use the current decoy
  targeting and core pressure evidence to study those matchups.
