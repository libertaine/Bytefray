# Reproducing AGENT-R1

Use the integrated branch in a disposable development installation. The
[protocol](protocol.json) records the exact original candidate commit,
all ten source and manifest hashes, engine file hashes, seeds and repeat
schedule. The four original agents retain their Alpha 2 bytes. The six
research implementations stay byte identical to their recorded commits.

From the Bytefray checkout root on Windows PowerShell:

```powershell
python -m pip install -e '.[dev,replay,designer]' -c tools/product-ci-constraints.txt
$evidence = 'D:\Projects\BATTLE2-qualification\agent-r1-grand-tournament-20261129'
$runner = 'tools/research/agent_r1'
python "$runner/run.py" --output $evidence --workers 12
python "$runner/run.py" --output $evidence --stage scale --workers 8
python "$runner/run.py" --output $evidence --stage repeat --workers 8
python "$runner/standings.py" $evidence
$viewer = "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray-spectator\bytefray-spectator.exe"
python "$runner/showcase.py" $evidence --spectator $viewer
& "$runner/Watch-GrandTournament.ps1" -Replay 1 -Evidence $evidence
```

Use a new output directory for a fresh reproduction. The runner resumes a
match only when its retained record matches the schedule. Save an interrupted
match’s evidence before resolving a missing ledger row. Published-input
validation normalizes text line endings for cross-platform Git checkouts.

To audit MAINT-X1 and compare both original research source locations
against the packaged agents, run `qualify.py $evidence --control <path>`.
Pass the original Mirage 0.1.0 trace named in the [maintenance backlog](AGENT_R1_MAINTENANCE_BACKLOG.md).
Keep both local research branches reachable so Git can supply their original
blobs.

## Evidence contents

- `primary.jsonl`, `scale.jsonl`, and `repeat.jsonl` hold one row per scheduled
  match. Each row includes seat order, arena, seed, starts, canonical outcome,
  duration, observations derived from both artifacts, CPU/wall time, exact
  canonical artifact hashes, and the relative paths to retained source files.
- Match directories retain `record.json`, the canonical result, replay and
  trace. `standings.json` has all result and head-to-head summaries with
  ledger SHA-256 values. `head-to-head-*.csv` contains each 10 × 10 matrix.
- `replay_inventory.json` binds each presentation to its source match,
  records archive paths, hashes, and viewer checks. `showcase/` holds the
  large Spectator artifacts. `relocation.json` and `move_export_audit.json`
  are the source-equivalence and X1 evidence.
- The preserved R0 evidence remains in the original research worktrees and
  `D:\Projects\BATTLE2-qualification\agent-r0-neon-20261129`.

## Qualification

The pinned quality environment uses Ruff 0.16.3, mypy 2.3.1 and Qt 6.11.2.
Ruff 0.17.6 also reports inherited SIM102 in the Alpha 2 exchange
reconstructor. Mypy keeps two exact module groups of existing research
diagnostics scoped to the unchanged candidate sources. Candidate source
bytes are protected by the protocol and relocation check. The release
compatibility record and 795-file frozen-science guard passed.

Run the default headless product suite with `python -m pytest`. The
display-backed suite is selected with `python -m pytest -m gui`. The
dedicated Qt roster test is in `tests/test_agent_development_test.py` under
`-m gui -k expanded_roster`. Hosted checks and Windows installer packaging
are qualification gates tracked on the PR. Native Ubuntu desktop qualification
was outside this run.
