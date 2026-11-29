"""Run the preregistered Bytefray AGENT-R1 match schedule via NativeMatchService."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import time
import traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from battle_engine.agent_parameters import resolve_entrant_parameters
from battle_engine.agents import discover_agents
from battle_engine.config import Config
from battle_engine.match_service import MatchEntrant, MatchRequest, NativeMatchService
from battle_engine.placement import seeded_seat_starts
from battle_engine.rules import BYTEFRAY_RULESET_V6_ALPHA1_ID
from battle_engine.starters import STARTER_AGENT_NAMES, ensure_starter_agents

ROOT = Path(__file__).resolve().parents[3]
PROTOCOL = ROOT / "docs/research/agent_r1/protocol.json"
SEATS = ("A", "B")
OTHER = {"A": "B", "B": "A"}
SPECS = {}


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def text_sha256(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def write_json(path, obj):
    temporary = path.with_suffix(".tmp")
    temporary.write_bytes((json.dumps(obj, sort_keys=True) + "\n").encode())
    os.replace(temporary, path)


def read_records(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def run_spec(root):
    global SPECS
    SPECS = discover_agents(root)
    if set(SPECS) != set(STARTER_AGENT_NAMES):
        raise RuntimeError(f"Unexpected discovery set: {sorted(SPECS)}")


def entrant(seat, agent_id, start):
    spec = SPECS[agent_id]
    params = resolve_entrant_parameters(
        api_version=spec.api_version,
        schema=spec.parameter_schema,
        legacy_defaults=spec.defaults,
        path=spec.dir,
    )
    return MatchEntrant.python(seat, agent_id, start, spec, params)


def measure(match, starts, arena, result):
    """Derive game and presentation-selection metrics from canonical artifacts."""
    core = {
        side: {(start + d) % arena for d in range(8)}
        for side, start in zip(SEATS, starts, strict=True)
    }
    core_side = {cell: side for side, cells in core.items() for cell in cells}
    side_stats = {
        side: {
            "core_final": 0,
            "core_min": 8,
            "territory_final": 0,
            "survival": result.agents_by_id[side].alive,
            "crisis_count": 0,
            "recoveries": 0,
            "disrupted_process_ticks": 0,
            "territory_gains": 0,
            "territory_losses": 0,
            "score": result.agents_by_id[side].score,
        }
        for side in SEATS
    }
    owners = [None] * arena
    held = Counter()
    territory = Counter()
    crisis = dict.fromkeys(SEATS, False)
    core_changes, disruption_ticks = set(), set()
    previous_held = (0, 0)
    last_leader = 0
    lead_changes = 0
    for row in read_records(match / "replay.jsonl"):
        if row["record_type"] != "tick":
            continue
        tick = row["tick"]
        for diff in row["memory_diffs"]:
            new = diff["owner"]
            for offset in range(diff["length"]):
                cell = (diff["address"] + offset) % arena
                old = owners[cell]
                if old == new:
                    continue
                owners[cell] = new
                owner_core = core_side.get(cell)
                if old in SEATS:
                    territory[old] -= 1
                    held[old] -= int(owner_core == old)
                    side_stats[old]["territory_losses"] += int(tick != 0)
                if new in SEATS:
                    territory[new] += 1
                    held[new] += int(owner_core == new)
                    side_stats[new]["territory_gains"] += int(tick != 0)
        current_held = (held["A"], held["B"])
        if tick and current_held != previous_held:
            core_changes.add(tick)
        previous_held = current_held
        leader = int(held["A"] > held["B"]) - int(held["A"] < held["B"])
        if leader:
            lead_changes += int(last_leader == -leader)
            last_leader = leader
        for side in SEATS:
            stats = side_stats[side]
            stats["core_final"] = held[side]
            stats["core_min"] = min(stats["core_min"], held[side])
            stats["territory_final"] = territory[side]
            if held[side] <= 2 and not crisis[side]:
                crisis[side] = True
                stats["crisis_count"] += 1
            elif held[side] >= 6 and crisis[side]:
                crisis[side] = False
                stats["recoveries"] += 1
        for process in row["processes"]:
            if tick and process["disrupted"]:
                disruption_ticks.add(tick)
                side_stats[process["entrant_id"]]["disrupted_process_ticks"] += 1

    assaults = {side: set() for side in SEATS}
    false_markers = {side: {} for side in SEATS}
    decoy_attacks = {side: set() for side in SEATS}
    decisions = {side: Counter() for side in SEATS}
    refused = {side: Counter() for side in SEATS}
    contacts = dict.fromkeys(SEATS, 0)
    movements = dict.fromkeys(SEATS, 0)
    for decision in read_records(match / "trace.jsonl"):
        if decision["record_type"] != "decision_v2":
            continue
        side = decision["agent_id"]
        rival = OTHER[side]
        tick = decision["observation"]["current_tick"]
        action = decision.get("action") or {}
        applied = decision.get("applied_result") or {}
        status = applied.get("status")
        if status != "APPLIED":
            refused[side][str(status)] += 1
            continue
        kind = action["kind"]
        decisions[side][kind] += 1
        address = applied["normalized_address"]
        if kind == "read" and applied["read_owner"] == rival:
            if applied["read_value"] == 206 and address not in core[rival]:
                false_markers[side][address] = tick
        elif kind == "write":
            if address in core[rival]:
                assaults[side].add(tick)
            if address in false_markers[side] and 0 <= tick - false_markers[side][address] <= 16:
                decoy_attacks[rival].add(address)
        elif kind == "sense":
            contacts[side] += int(bool(applied["sensed_anchors"]))
        elif kind == "move" and address is not None:
            delta = (address - decision["observation"]["self_anchor"]) % arena
            movements[side] += min(delta, arena - delta)
    for side in SEATS:
        side_stats[side].update(
            action_kinds=dict(decisions[side]),
            refused=dict(refused[side]),
            contact_actions=contacts[side],
            move_distance=movements[side],
            attack_ticks=len(assaults[side]),
            first_attack_tick=min(assaults[side], default=None),
            verified_decoy_write_addresses=len(decoy_attacks[side]),
        )

    ticks = result.ticks_run
    engagement = sorted({0, ticks + 1} | assaults["A"] | assaults["B"] | disruption_ticks)
    longest_lull = max((b - a - 1) for a, b in itertools.pairwise(engagement))
    first_engagement = engagement[1] if len(engagement) > 2 else None
    recoveries = sum(stats["recoveries"] for stats in side_stats.values())
    comeback = bool(result.winner in SEATS and side_stats[result.winner]["recoveries"])
    close = max(current_held) <= 2 and bool(core_changes)
    both_attacking = len(assaults["A"] & assaults["B"])
    diversity = sum(len(counts) for counts in decisions.values())
    transfers = min(side_stats["A"]["territory_losses"], side_stats["B"]["territory_losses"])
    decoys = sum(len(addresses) for addresses in decoy_attacks.values())
    entertainment = (
        (
            3
            if first_engagement is not None and first_engagement <= 25
            else 1
            if first_engagement is not None and first_engagement <= 100
            else 0
        )
        + min(3, lead_changes)
        + 2 * min(2, recoveries)
        + 3 * int(comeback)
        + 3 * int(close)
        + min(3, both_attacking)
        + min(2, decoys)
        + int(diversity >= 7)
        + int(transfers >= 16)
        - (4 if first_engagement is None else 2 if longest_lull >= 250 else 0)
    )
    return {
        "seats": side_stats,
        "first_engagement": first_engagement,
        "core_change_ticks": len(core_changes),
        "longest_lull": longest_lull,
        "lead_changes": lead_changes,
        "comeback": comeback,
        "close": close,
        "simultaneous_core_attack_ticks": both_attacking,
        "tactical_diversity": diversity,
        "entertainment": entertainment,
    }


def play(task):
    output, stage, arena, number, seed, agents, ticks = task
    key = f"{arena}-{number:04d}"
    starts = seeded_seat_starts(2, arena, seed)
    match = output / stage / "matches" / key
    record = match / "record.json"
    row = {
        "id": key,
        "stage": stage,
        "arena": arena,
        "seed": seed,
        "agents": agents,
        "starts": starts,
        "tick_limit": ticks,
        "evidence": match.relative_to(output).as_posix(),
    }
    if match.exists():
        if not record.is_file():
            raise RuntimeError(f"Inspect interrupted match evidence before proceeding: {match}")
        previous = json.loads(record.read_text(encoding="utf-8"))
        if any(
            previous[field] != list(value) if isinstance(value, tuple) else previous[field] != value
            for field, value in row.items()
        ):
            raise RuntimeError(f"Stored match does not match schedule: {match}")
        return previous
    match.mkdir(parents=True)
    before = time.monotonic()
    cpu = time.process_time()
    try:
        match_result = NativeMatchService().run(
            MatchRequest(
                config=Config(arena_size=arena, seed=seed),
                entrants=tuple(
                    entrant(seat, agent, start)
                    for seat, agent, start in zip(SEATS, agents, starts, strict=True)
                ),
                max_ticks=ticks,
                replay_path=match / "replay.jsonl",
                trace_path=match / "trace.jsonl",
                verbose=False,
                ruleset_id=BYTEFRAY_RULESET_V6_ALPHA1_ID,
            )
        )
    except Exception:
        row.update(status="execution_error", error=traceback.format_exc())
    else:
        diagnostics = [agent.agent_id for agent in match_result.agents if agent.diagnostic]
        row.update(
            status="forfeit" if diagnostics else "completed",
            forfeiting_seats=diagnostics,
            winner=match_result.winner,
            reason=match_result.termination_reason,
            ticks=match_result.ticks_run,
            match_id=match_result.match_id,
            result_id=match_result.result_id,
            replay_sha256=match_result.replay_sha256,
        )
        try:
            row["metrics"] = measure(match, starts, arena, match_result)
        except Exception:
            row["metrics_error"] = traceback.format_exc()
    row.update(
        seconds=round(time.monotonic() - before, 5), cpu_seconds=round(time.process_time() - cpu, 5)
    )
    row["source_files"] = {
        file.name: {"bytes": file.stat().st_size, "sha256": sha256(file)}
        for file in sorted(match.iterdir())
        if file.is_file()
    }
    write_json(record, row)
    return row


def schedule(output, stage, protocol):
    if stage == "repeat":
        for task in schedule(output, "primary", protocol):
            if task[3] in protocol["repeat_schedule_numbers"]:
                yield (task[0], "repeat", *task[2:])
        return
    agents = protocol["agents"]
    arenas = protocol["arenas"] if stage == "primary" else [4096]
    used_seeds = protocol["seeds"] if stage == "primary" else protocol["seeds"][:5]
    for arena in arenas:
        pairs = list(itertools.combinations(agents, 2))
        if stage == "scale":
            pairs = [pair for pair in pairs if "r0n_kudzu" in pair]
        slate = (
            (seed, order) for pair in pairs for seed in used_seeds for order in (pair, pair[::-1])
        )
        for number, (seed, order) in enumerate(slate, 1):
            yield output, stage, arena, number, seed, order, protocol["tick_limit"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--stage", choices=("primary", "scale", "repeat"), default="primary")
    args = parser.parse_args()
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    if list(STARTER_AGENT_NAMES) != protocol["agents"]:
        raise RuntimeError("Product roster differs from the protocol")
    for filename, expected in protocol["pinned_engine_files"].items():
        if text_sha256(ROOT / filename) != expected:
            raise RuntimeError(f"Protocol engine file changed: {filename}")
    for name, files in protocol["pinned_agent_files"].items():
        path = ROOT / "engine/src/battle_engine/data/starter_agents" / name
        for filename, expected in files.items():
            if text_sha256(path / filename) != expected:
                raise RuntimeError(f"Protocol hash mismatch: {path / filename}")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    frozen = output / "protocol.json"
    if frozen.exists() and frozen.read_bytes() != PROTOCOL.read_bytes():
        raise RuntimeError(f"Output root already has a different protocol: {output}")
    if not frozen.exists():
        frozen.write_bytes(PROTOCOL.read_bytes())
    data = output / "data"
    if ensure_starter_agents(data_root=data, resource_root=ROOT).errors:
        raise RuntimeError("Could not install the starter roster into the experiment data root")
    for name, files in protocol["pinned_agent_files"].items():
        for filename, expected in files.items():
            if text_sha256(data / "agents" / name / filename) != expected:
                raise RuntimeError(
                    f"Installed roster file does not match protocol: {name}/{filename}"
                )
    tasks = list(schedule(output, args.stage, protocol))
    index = output / f"{args.stage}.jsonl"
    temporary = index.with_suffix(".tmp")
    with (
        temporary.open("w", encoding="utf-8", newline="\n") as stream,
        ProcessPoolExecutor(
            max_workers=args.workers, initializer=run_spec, initargs=(data,)
        ) as workers,
    ):
        statuses = Counter()
        for i, row in enumerate(workers.map(play, tasks, chunksize=4), 1):
            stream.write(json.dumps(row, sort_keys=True) + "\n")
            statuses[row["status"]] += 1
            if i % 100 == 0 or i == len(tasks):
                stream.flush()
                print(f"{args.stage}: {i}/{len(tasks)} {dict(statuses)}", flush=True)
    os.replace(temporary, index)


if __name__ == "__main__":
    main()
