"""Aggregate the completed preregistered AGENT-R1 match ledger."""

from __future__ import annotations

import argparse
import csv
import itertools
import json
from collections import Counter
from pathlib import Path
from statistics import mean, median, quantiles

from run import PROTOCOL, SEATS, read_records, schedule, sha256, write_json

DISPLAY = {
    "v6_window_scout": "Window Scout",
    "v6_watchful_keeper": "Watchful Keeper",
    "v6_roaming_reacquirer": "Roaming Reacquirer",
    "v6_practice_hunter": "Practice Hunter",
    "v6_mirage_weaver": "Mirage Weaver",
    "v6_pyre_berserker": "Pyre Berserker",
    "v6_lattice_architect": "Lattice Architect",
    "r0n_kudzu": "Kudzu",
    "r0n_mirage": "Mirage",
    "r0n_riposte": "Riposte",
}


def completed(rows):
    return [row for row in rows if row["status"] in {"completed", "forfeit"}]


def wld(rows, agent):
    counts = Counter()
    for row in rows:
        if agent not in row["agents"]:
            continue
        winner = row["winner"]
        if winner == "tie":
            counts["draws"] += 1
        elif row["agents"][SEATS.index(winner)] == agent:
            counts["wins"] += 1
        else:
            counts["losses"] += 1
    return {key: counts[key] for key in ("wins", "losses", "draws")}


def rank(rows, agents):
    records = []
    for agent in agents:
        own = [r for r in rows if agent in r["agents"]]
        counts = wld(own, agent)
        details = [
            (r["metrics"], r["metrics"]["seats"][SEATS[r["agents"].index(agent)]])
            for r in own
            if "metrics" in r
        ]
        seat_split = {
            seat: wld([r for r in own if r["agents"][i] == agent], agent)
            for i, seat in enumerate(SEATS)
        }
        n = sum(counts.values())
        records.append(
            {
                "agent": agent,
                **counts,
                "n": n,
                "win_pct": round(counts["wins"] * 100 / n, 4),
                "points": 3 * counts["wins"] + counts["draws"],
                "seat_split": seat_split,
                "ticks_median": median(r["ticks"] for r in own),
                "ticks_p10_p50_p90": [
                    int(q)
                    for i, q in enumerate(
                        quantiles([r["ticks"] for r in own], n=10, method="inclusive"), 1
                    )
                    if i in (1, 5, 9)
                ],
                "tick_limit_count": sum(r["reason"] == "tick_limit" for r in own),
                "stagnant": sum(m["longest_lull"] >= 250 for m, _ in details),
                "survived": sum(s["survival"] for _, s in details),
                "recoveries": sum(s["recoveries"] for _, s in details),
                "mean_final_core": round(mean(s["core_final"] for _, s in details), 4),
                "mean_final_territory": round(mean(s["territory_final"] for _, s in details), 4),
                "entertainment_mean": round(mean(m["entertainment"] for m, _ in details), 4),
                "measured": len(details),
            }
        )
    records.sort(key=lambda row: (-row["points"], -row["wins"], row["agent"]))
    prior, place = None, 0
    for i, row in enumerate(records, 1):
        ordering = (row["points"], row["wins"])
        if ordering != prior:
            place = i
        row["rank"], prior = place, ordering
    return records


def matrix(rows, agents):
    return {
        a: {b: (wld([r for r in rows if b in r["agents"]], a) if a != b else None) for b in agents}
        for a in agents
    }


def cycles(h2h):
    def edge(a, b):
        x = h2h[a][b]
        wins, losses, draws = x["wins"], x["losses"], x["draws"]
        return (
            wins + losses >= 20
            and wins * 5 >= 3 * (wins + losses)
            and (wins - losses) * 20 >= 3 * (wins + losses + draws)
        )

    found = []
    for ordering in itertools.combinations(sorted(h2h), 3):
        for a, b, c in (ordering, (ordering[0], ordering[2], ordering[1])):
            if edge(a, b) and edge(b, c) and edge(c, a):
                found.append([a, b, c])
    return found


def seat_summary(rows):
    values = Counter(row["winner"] for row in rows)
    return {seat: values[seat] for seat in ("A", "B", "tie")}


def wld_text(counts):
    if counts is None:
        return "—"
    return f"{counts['wins']}–{counts['losses']}–{counts['draws']}"


def render_standings(report):
    lines = [
        "# AGENT-R1 standings",
        "",
        "Cells show wins–losses–draws from the row agent’s perspective.",
        "",
    ]
    agents = report["agents"]
    for key, division in report["divisions"].items():
        title = "Overall" if key == "overall" else f"{int(key):,} cells"
        lines += [
            f"## {title}",
            "",
            "| Rank | Agent | W–L–D | Win % | Points | Ticks p10/p50/p90 | Stagnant | Survived | Recoveries |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in division["standings"]:
            ticks = "/".join(map(str, row["ticks_p10_p50_p90"]))
            lines.append(
                f"| {row['rank']} | {DISPLAY[row['agent']]} | {wld_text(row)} | "
                f"{row['win_pct']:.2f} | {row['points']} | {ticks} | {row['stagnant']} | "
                f"{row['survived']} | {row['recoveries']} |"
            )
        seats = division["seat_winners"]
        lines += [
            "",
            f"Seat A won {seats['A']:,}, Seat B won {seats['B']:,}, and {seats['tie']:,} ended tied.",
            "",
            "| Agent | " + " | ".join(DISPLAY[a] for a in agents) + " |",
            "| --- |" + " ---: |" * len(agents),
        ]
        for a in agents:
            lines.append(
                "| "
                + DISPLAY[a]
                + " | "
                + " | ".join(wld_text(division["head_to_head"][a][b]) for b in agents)
                + " |"
            )
        lines += [""]
    lines += [
        "## Automated entertainment",
        "",
        "| Rank | Agent | Mean match score |",
        "| ---: | --- | ---: |",
    ]
    for i, row in enumerate(report["entertainment"], 1):
        lines.append(f"| {i} | {DISPLAY[row['agent']]} | {row['entertainment_mean']:.3f} |")
    lines += [
        "",
        "The same match score applies to both entrants. Spectator’s Choice awaits human viewing.",
        "",
    ]
    return "\n".join(lines)


def validate_ledger(rows, expected):
    if len(rows) != len(expected):
        raise ValueError(f"Expected {len(expected)} rows. Found {len(rows)}.")
    for row, (_, stage, arena, number, seed, agents, ticks) in zip(rows, expected, strict=True):
        identity = (
            row["stage"],
            row["arena"],
            row["id"],
            row["seed"],
            row["agents"],
            row["tick_limit"],
        )
        if identity != (stage, arena, f"{arena}-{number:04d}", seed, list(agents), ticks):
            raise ValueError(f"Schedule mismatch at {row['id']}")


def analyze(root):
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    agents = protocol["agents"]
    primary = list(read_records(root / "primary.jsonl"))
    scale = list(read_records(root / "scale.jsonl"))
    repeats = list(read_records(root / "repeat.jsonl"))
    for rows, stage in ((primary, "primary"), (scale, "scale"), (repeats, "repeat")):
        validate_ledger(rows, list(schedule(root, stage, protocol)))
    valid = completed(primary)
    fields = ("winner", "reason", "ticks", "replay_sha256")
    originals = {row["id"]: row for row in primary}
    repeat_checks = [
        {
            "id": row["id"],
            "match": all(
                field in row and row[field] == originals[row["id"]].get(field) for field in fields
            ),
        }
        for row in repeats
    ]
    divisions = {}
    for label, rows in (
        ("overall", valid),
        *((str(sz), [r for r in valid if r["arena"] == sz]) for sz in protocol["arenas"]),
    ):
        pairs = matrix(rows, agents)
        divisions[label] = {
            "standings": rank(rows, agents),
            "head_to_head": pairs,
            "seat_winners": seat_summary(rows),
            "cycles": cycles(pairs),
            "termination_reasons": dict(Counter(r["reason"] for r in rows)),
        }
        with (root / f"head-to-head-{label}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["Agent", *agents])
            for agent in agents:
                writer.writerow([agent, *(wld_text(pairs[agent][b]) for b in agents)])
    competitive = agents[3:]
    teaching_excluded = rank(
        [r for r in valid if all(a in competitive for a in r["agents"])], competitive
    )
    cross = [
        r
        for r in valid
        if any(a in agents[4:7] for a in r["agents"]) and any(a in agents[7:] for a in r["agents"])
    ]
    report = {
        "agents": agents,
        "primary_statuses": dict(Counter(r["status"] for r in primary)),
        "scale_statuses": dict(Counter(r["status"] for r in scale)),
        "metrics_error_ids": [r["id"] for r in primary + scale if "metrics_error" in r],
        "divisions": divisions,
        "scale_kudzu": {
            a: wld([r for r in completed(scale) if a in r["agents"]], "r0n_kudzu")
            for a in agents
            if a != "r0n_kudzu"
        },
        "standings_without_teaching_opponents": teaching_excluded,
        "submission_head_to_head": {
            submission: dict(sum((Counter(wld(cross, a)) for a in population), Counter()))
            for submission, population in (("Neon", agents[4:7]), ("Claude", agents[7:]))
        },
        "entertainment": sorted(
            divisions["overall"]["standings"], key=lambda r: (-r["entertainment_mean"], r["agent"])
        ),
        "repeat_checks": repeat_checks,
        "primary_recorded_source_bytes": sum(
            source["bytes"] for row in primary for source in row["source_files"].values()
        ),
        "ledger_sha256": {
            p.name: sha256(p)
            for p in (root / f"{stage}.jsonl" for stage in ("primary", "scale", "repeat"))
        },
    }
    write_json(root / "standings.json", report)
    (root / "AGENT_R1_STANDINGS.md").write_text(
        render_standings(report), encoding="utf-8", newline="\n"
    )
    print("Primary:", report["primary_statuses"], "Scalability:", report["scale_statuses"])
    for label, division in divisions.items():
        print(label, [(r["agent"], r["points"], wld_text(r)) for r in division["standings"]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    analyze(parser.parse_args().evidence.resolve())
