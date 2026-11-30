"""Export source-bound Spectator packages from preregistered AGENT-R1 results."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from battle_client.spectator_export import SpectatorExportError, export_presentation
from battle_client.spectator_export import main as spectator
from run import SEATS, read_records, sha256, write_json
from standings import DISPLAY

PRIORITY = (
    ("v6_pyre_berserker", "r0n_riposte", "Watch the twin strikers meet a defensive duelist."),
    ("v6_mirage_weaver", "r0n_mirage", "Compare the two ways of putting fake cores on the ring."),
    (
        "v6_lattice_architect",
        "r0n_kudzu",
        "Follow the boundary where a lattice meets spreading tendrils.",
    ),
    (
        "v6_lattice_architect",
        "r0n_mirage",
        "Follow the surveyors as they test what the markers mean.",
    ),
    ("v6_pyre_berserker", "r0n_kudzu", "Watch both flanks and keep an eye on the spreading front."),
)


def winning_agent(row):
    return row["agents"][SEATS.index(row["winner"])] if row["winner"] in SEATS else None


def losing_agent(row):
    return row["agents"][1 - SEATS.index(row["winner"])] if row["winner"] in SEATS else None


def decoys(row):
    return sum(s["verified_decoy_write_addresses"] for s in row["metrics"]["seats"].values())


def tried_by(row, agent):
    return row["metrics"]["seats"][SEATS[row["agents"].index(agent)]]


def retaliation(row):
    if winning_agent(row) != "r0n_riposte":
        return False
    own = tried_by(row, "r0n_riposte")["first_attack_tick"]
    other = tried_by(row, losing_agent(row))["first_attack_tick"]
    return own is not None and other is not None and other < own


def best(rows, condition, feature=None):
    return sorted(
        (row for row in rows if condition(row)),
        key=lambda row: (
            -feature(row) if feature else 0,
            -row["metrics"]["entertainment"],
            row["ticks"],
            row["arena"],
            row["id"],
        ),
    )


def categories(rows, standings):
    overall = standings["divisions"]["overall"]
    leader = overall["standings"][0]["agent"]
    h2h = overall["head_to_head"]
    original = set(standings["agents"][:4])

    def winner_share(row):
        winner, loser = winning_agent(row), losing_agent(row)
        if winner is None:
            return 1
        counts = h2h[winner][loser]
        return counts["wins"] / (counts["wins"] + counts["losses"])

    for a, b, hint in PRIORITY:
        yield "Priority pairing", hint, best(rows, lambda r, pair={a, b}: set(r["agents"]) == pair)

    yield (
        "Champion play",
        "Watch how the pressure builds before either side commits to a core.",
        best(rows, lambda r: winning_agent(r) == leader),
    )
    yield (
        "Underdog win",
        "Watch the shifting balance of the matchup, especially in the opening.",
        best(rows, lambda r: winner_share(r) <= 0.25, lambda r: 1 - winner_share(r)),
    )
    yield (
        "Comeback",
        "Watch what happens when a core drops to a few cells.",
        best(rows, lambda r: r["metrics"]["comeback"]),
    )
    yield (
        "Close finish",
        "Keep both core counters in view in the final exchange.",
        best(rows, lambda r: r["metrics"]["close"] or r["reason"] == "mutual_defeat"),
    )
    yield (
        "Decoy targeting",
        "Watch which apparent core draws a follow-up write.",
        best(rows, lambda r: decoys(r) > 0, decoys),
    )
    yield (
        "Defensive counterattack",
        "Follow the direction of the first attack and the response.",
        best(rows, retaliation),
    )
    yield (
        "Leader's decisive loss",
        "Watch the first committed attack and the state of the opposite core.",
        best(
            rows,
            lambda r: (
                losing_agent(r) == leader
                and r["ticks"] <= 100
                and tried_by(r, winning_agent(r))["core_final"] >= 6
            ),
        ),
    )
    yield (
        "Original sample",
        "Compare the sample agent’s opening to the opponent’s first contact.",
        best(rows, lambda r: bool(set(r["agents"]) & original)),
    )
    yield (
        "Stagnation",
        "Skip ahead after the first encounter to see how the pattern develops.",
        best(
            rows,
            lambda r: (
                r["metrics"]["longest_lull"] >= 250 and r["metrics"]["first_engagement"] is not None
            ),
            lambda r: r["metrics"]["longest_lull"],
        ),
    )


def audition(root, viewer, row, number, failures):
    source = root / row["evidence"]
    target = root / "showcase" / f"{number:02d}-{row['id']}" / "presentation"
    target.parent.mkdir(exist_ok=True, parents=True)
    try:
        manifest = (
            export_presentation(source, target)
            if not target.exists()
            else json.loads((target / "manifest.json").read_text(encoding="utf-8"))
        )
    except SpectatorExportError as exc:
        failures.append({"id": row["id"], "stage": "export", "detail": str(exc)})
        return None
    if spectator(["verify", "--presentation", str(target), "--source", str(source)]) != 0:
        failures.append({"id": row["id"], "stage": "source verification"})
        return None
    checked = subprocess.run(
        [str(viewer), "--headless", "--", f"--fixture={target}", "--check"],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    if checked.returncode != 0 or "PRESENTATION OK" not in checked.stdout:
        failures.append(
            {"id": row["id"], "stage": "viewer", "detail": checked.stdout + checked.stderr}
        )
        return None
    return {
        "presentation": target.relative_to(root).as_posix(),
        "manifest_sha256": sha256(target / "manifest.json"),
        "viewer_output": checked.stdout.strip(),
        "schema_version": manifest["schema_version"],
    }


def select(root, viewer):
    rows = [
        r
        for r in read_records(root / "primary.jsonl")
        if r["status"] == "completed" and "metrics" in r
    ]
    standings = json.loads((root / "standings.json").read_text(encoding="utf-8"))
    clips, failed, missing = [], [], []
    used = set()
    for category, hint, candidates in categories(rows, standings):
        for row in candidates:
            if row["id"] in used:
                continue
            number = len(clips) + 1
            checked = audition(root, viewer, row, number, failed)
            if checked is not None:
                used.add(row["id"])
                clips.append(
                    {
                        "number": number,
                        "category": category,
                        "hint": hint,
                        "match": row,
                        **checked,
                        "speed": 12 if row["ticks"] >= 750 else 4 if row["ticks"] >= 150 else 1,
                    }
                )
                break
        else:
            missing.append(category)
    inventory = {
        "replays": clips,
        "export_failures": failed,
        "unfilled_categories": missing,
        "spectator_sha256": sha256(viewer),
    }
    write_json(root / "replay_inventory.json", inventory)
    guide = [
        "# AGENT-R1 Spectator viewing guide",
        "",
        "From the Bytefray worktree, run `.\\tools\\research\\agent_r1\\Watch-GrandTournament.ps1 -Replay 1`. Replace 1 with the replay number. Spectator opens in Broadcast.",
        "Press Tab in Spectator to switch to the restricted perspective of the first agent listed.",
        "Press Space to play or pause. The [separate results key](AGENT_R1_REPLAY_RESULTS.md) contains outcomes.",
        "",
        "| # | Seat A vs. Seat B | Cells | Seed | Ticks | Speed | Replay path | What to watch |",
        "| ---: | --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    key = ["# AGENT-R1 showcase results key", ""]
    for clip in clips:
        r = clip["match"]
        matchup = " vs. ".join(DISPLAY[a] for a in r["agents"])
        metrics = r["metrics"]
        guide.append(
            f"| {clip['number']} | {matchup} | {r['arena']} | {r['seed']} | {r['ticks']} | "
            f"{clip['speed']}× | "
            + chr(96)
            + clip["presentation"]
            + chr(96)
            + f" | {clip['hint']} |"
        )
        winner = DISPLAY[winning_agent(r)] if winning_agent(r) is not None else "Draw"
        key.extend(
            [
                f"## {clip['number']}. {matchup}",
                "",
                f"{clip['category']}. {winner} finished after {r['ticks']} ticks ({r['reason']}).",
                (
                    f"First engagement {metrics['first_engagement']}, {metrics['lead_changes']} core-lead "
                    f"changes, {metrics['simultaneous_core_attack_ticks']} joint core-attack ticks, and "
                    f"{metrics['longest_lull']} ticks in the longest lull."
                ),
                "",
            ]
        )
        for seat, agent in zip(SEATS, r["agents"], strict=True):
            s = metrics["seats"][seat]
            key.append(
                f"- {DISPLAY[agent]} held {s['core_final']}/8 core cells at the finish and "
                f"{s['territory_final']} territory cells. Minimum core {s['core_min']}/8, "
                f"{s['recoveries']} recoveries, {s['attack_ticks']} attacking ticks, and "
                f"{s['verified_decoy_write_addresses']} observed decoy destinations."
            )
        key.append("")
    for name, lines in (("VIEWING_GUIDE", guide), ("REPLAY_RESULTS", key)):
        (root / f"AGENT_R1_{name}.md").write_text(
            "\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n"
        )
    print(
        f"Showcase: {len(clips)} verified, {len(failed)} rejected exports, {len(missing)} missing categories"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--spectator", required=True, type=Path)
    arguments = parser.parse_args()
    select(arguments.evidence.resolve(), arguments.spectator.resolve())
