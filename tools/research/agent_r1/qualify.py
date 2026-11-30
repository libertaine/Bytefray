"""Verify source relocation and audit the tournament for MAINT-X1 operands."""

from __future__ import annotations

import argparse
import json
import mmap
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import run
from battle_engine.agents import agent_spec_from_dir
from battle_engine.starters import ensure_starter_agents

MOVE = re.compile(rb'^\{"action": \{"kind": "move", "operand": (-?\d+),', re.MULTILINE)


def relocation(root):
    work = root / "relocation"
    source = work / "research"
    official = work / "distribution"
    provenance = json.loads(run.PROTOCOL.with_name("agent_provenance.json").read_bytes())
    protocol = json.loads(run.PROTOCOL.read_bytes())
    installed = ensure_starter_agents(data_root=official, resource_root=run.ROOT)
    if installed.errors:
        raise RuntimeError(f"Starter installation errors: {installed.errors}")
    run.run_spec(official)
    bundled = dict(run.SPECS)
    research = dict(bundled)
    for row in provenance["candidate_agents"]:
        name = row["id"]
        folder = source / name
        folder.mkdir(exist_ok=True, parents=True)
        for filename, detail in row["files"].items():
            content = subprocess.check_output(
                ["git", "show", f"{row['commit']}:{detail['path']}"], cwd=run.ROOT
            )
            target = folder / filename
            target.write_bytes(content)
            if run.sha256(target) != detail["sha256"]:
                raise RuntimeError(f"Original source hash mismatch at {target}")
        spec = agent_spec_from_dir(folder)
        if spec is None:
            raise RuntimeError(f"Could not load {name} from committed research")
        research[name] = spec
    results = []
    against = "v6_practice_hunter"
    for i, row in enumerate(provenance["candidate_agents"]):
        name = row["id"]
        for n, arena in enumerate(protocol["arenas"]):
            seed = protocol["seeds"][(i * 3 + n) % len(protocol["seeds"])]
            for seat, agents in enumerate(((name, against), (against, name))):
                number = i * 6 + n * 2 + seat + 1
                run.SPECS = research
                before = run.play((work, "original", arena, number, seed, agents, 1000))
                run.SPECS = bundled
                after = run.play((work, "packaged", arena, number, seed, agents, 1000))
                fields = ("status", "winner", "reason", "ticks", "replay_sha256")
                verified = all(k in before and k in after and before[k] == after[k] for k in fields)
                results.append(
                    {
                        "agent": name,
                        "arena": arena,
                        "seat": run.SEATS[seat],
                        "seed": seed,
                        "id": before["id"],
                        "verified": verified,
                    }
                )
    run.write_json(root / "relocation.json", results)
    print(f"Relocation equality: {sum(r['verified'] for r in results)}/{len(results)}")
    return all(r["verified"] for r in results)


def scan(path):
    if not path.stat().st_size:
        return str(path), 0, []
    with path.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as view:
        moves = 0
        candidates = []
        for match in MOVE.finditer(view):
            moves += 1
            if abs(int(match[1])) > 64:
                end = view.find(b"\n", match.start())
                row = json.loads(view[match.start() : end if end >= 0 else len(view)])
                applied = row.get("applied_result") or {}
                if applied.get("status") == "APPLIED":
                    candidates.append(
                        {
                            "tick": row["observation"]["current_tick"],
                            "operand": int(match[1]),
                            "seat": row["agent_id"],
                        }
                    )
        return str(path), moves, candidates


def export_audit(root, control):
    stages = ("primary", "scale")
    cases = [
        root / row["evidence"] / "trace.jsonl"
        for stage in stages
        for row in run.read_records(root / f"{stage}.jsonl")
    ]
    with ThreadPoolExecutor(max_workers=8) as pool:
        scans = list(pool.map(scan, cases))
    _, original_moves, original_cases = scan(control)
    if not original_cases:
        raise RuntimeError("MAINT-X1 control scan failed to find the documented trigger.")
    summary = {
        "traces": len(scans),
        "move_decisions": sum(row[1] for row in scans),
        "overflow": {Path(file).parent.name: found for file, _, found in scans if found},
        "control_moves": original_moves,
        "control_overflow": original_cases,
    }
    run.write_json(root / "move_export_audit.json", summary)
    print(
        f"MAINT-X1 audit: {summary['traces']} traces, {summary['move_decisions']} MOVE decisions, "
        f"{len(summary['overflow'])} tournament matches with the trigger."
    )
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--control", required=True, type=Path)
    args = parser.parse_args()
    os.chdir(run.ROOT)
    relocate_passed = relocation(args.evidence.resolve())
    audit_passed = export_audit(args.evidence.resolve(), args.control.resolve())
    raise SystemExit(0 if relocate_passed and audit_passed else 1)
