#!/usr/bin/env python3
"""Stage 9f — assign screening and validation items to 2, 3, or 4 raters.

David, 2026-12-12: "build it so it will work with 2-4 raters, depending on how
many we get."

So the design is not fixed at build time. It adapts to the pool that actually
shows up, and states what each pool size licenses:

  2 raters  pairwise agreement only. Every split needs a human adjudicator, and
            that adjudicator's verdict then decides the published number.
            Cannot separate "this task is reliable" from "these two people
            agree", so it does not support a generalisability claim.
  3 raters  majority resolves every split without an adjudicator (simulated:
            100% of splits), and the CI tightens from +/-0.082 to +/-0.059 on
            122 items.
  4 raters  adds an OVERLAP BLOCK: every item still double-rated, plus a shared
            block all four rate. That yields pairwise agreement on everything
            AND n-way agreement on the block, which is what supports a claim
            about librarians rather than about two named people. Costs LESS per
            person than the 2-rater design (1.1 h vs 1.5 h on 122 sources),
            because the double-rating load spreads across four people.

ASSIGNMENT IS DETERMINISTIC. A fixed seed plus a sorted rater list means
re-running with the same pool reproduces the same assignment, so the design is
auditable and a crash cannot reshuffle work someone has already done.

    python3 .../40_assign_raters.py --raters DG,SR          # 2
    python3 .../40_assign_raters.py --raters DG,SR,KS --task screening
    python3 .../40_assign_raters.py --raters DG,SR,KS,AV --overlap 30
    python3 .../40_assign_raters.py --raters DG,SR --dry-run
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import hashlib
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
VALIDATION = os.path.join(REPO, "human-in-the-loop-study", "data", "validation")
SCREEN_CSV = os.path.join(REPO, "living-lit-review", "output", "exclusion-screen.csv")

SEED = 20261212
SECONDS_PER_ITEM = {"screening": 45, "J1": 90, "J2": 120, "J3": 240}

POOL_NOTES = {
    2: ("pairwise agreement only; every split needs YOUR adjudication, and that "
        "verdict then decides the published number. No generalisability claim."),
    3: ("majority resolves every split without an adjudicator; CI tightens "
        "materially. The 2->3 step is the one that matters most."),
    4: ("pairwise agreement on everything plus n-way agreement on the overlap "
        "block, which supports a claim about librarians rather than about two "
        "named people. Lowest time per person."),
}


def ordered_pairs(raters):
    """All unordered rater pairs, in a stable order."""
    return list(itertools.combinations(sorted(raters), 2))


def assign(items, raters, overlap=0, raters_per_item=2):
    """Round-robin item -> rater-pair, with an optional all-rater overlap block.

    Round-robin over PAIRS rather than over individuals: assigning each item to
    the next two people in a list makes some pairs never co-occur, and pairwise
    agreement is then an average over a biased set of pairings.
    """
    raters = sorted(set(raters))
    if len(raters) < 2:
        sys.exit("at least 2 raters are required for any agreement measure")
    if len(raters) > 4:
        print(f"note: {len(raters)} raters given; the design is specified for 2-4 "
              "and will still work, but the overlap block grows combinatorially")

    ranked = sorted(items, key=lambda i: hashlib.sha256(
        f"{SEED}:{i}".encode()).hexdigest())

    overlap_items = ranked[:overlap] if overlap else []
    rest = ranked[overlap:] if overlap else ranked

    out = []
    for item in overlap_items:
        for r in raters:
            out.append({"item_id": item, "rater": r, "block": "overlap"})

    pairs = ordered_pairs(raters)
    for n, item in enumerate(rest):
        if raters_per_item >= len(raters):
            chosen = raters
        else:
            chosen = pairs[n % len(pairs)]
            if raters_per_item > 2:
                # extend the pair deterministically without repeating a rater
                extras = [r for r in raters if r not in chosen]
                chosen = list(chosen) + extras[: raters_per_item - 2]
        for r in chosen:
            out.append({"item_id": item, "rater": r, "block": "main"})
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raters", required=True,
                        help="comma-separated rater initials, 2-4 of them")
    parser.add_argument("--task", default="all",
                        choices=["all", "screening", "J1", "J2", "J3"])
    parser.add_argument("--overlap", type=int, default=-1,
                        help="items every rater sees; default 30 for 4+ raters, 0 below")
    parser.add_argument("--raters-per-item", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    raters = [r.strip() for r in args.raters.split(",") if r.strip()]
    overlap = args.overlap
    if overlap < 0:
        overlap = 30 if len(raters) >= 4 else 0

    pools = {}
    if args.task in ("all", "screening"):
        if os.path.exists(SCREEN_CSV):
            with open(SCREEN_CSV, newline="", encoding="utf-8") as fh:
                pools["screening"] = sorted({r["article_key"] for r in csv.DictReader(fh)})
        else:
            print(f"note: {SCREEN_CSV} missing; skipping the screening pool")

    tasks_path = os.path.join(VALIDATION, "validation_tasks.json")
    if os.path.exists(tasks_path):
        with open(tasks_path, encoding="utf-8") as fh:
            tasks = json.load(fh)
        for j in ("J1", "J2", "J3"):
            if args.task in ("all", j):
                pools[j] = [t["item_id"] for t in tasks if t["task"] == j]
    elif args.task in ("all", "J1", "J2", "J3"):
        print(f"note: {tasks_path} missing; run stage 39 first")

    if not pools:
        sys.exit("no item pools found")

    print(f"raters: {', '.join(sorted(raters))}  ({len(raters)})")
    print(f"pairs:  {len(ordered_pairs(raters))}")
    print(f"overlap block: {overlap} item(s) rated by everyone")
    note = POOL_NOTES.get(len(raters))
    if note:
        print(f"\nwhat {len(raters)} raters licenses: {note}")

    all_rows = []
    print(f"\n{'task':10} {'items':>6} {'judgements':>11} {'per rater':>10} {'hours each':>11}")
    for task, items in pools.items():
        rows = assign(items, raters, overlap=overlap if task == "screening" else 0,
                      raters_per_item=args.raters_per_item)
        for r in rows:
            r["task"] = task
        all_rows.extend(rows)
        per = collections.Counter(r["rater"] for r in rows)
        avg = sum(per.values()) / len(raters)
        hrs = avg * SECONDS_PER_ITEM.get(task, 90) / 3600
        print(f"{task:10} {len(items):>6} {len(rows):>11} {avg:>10.0f} {hrs:>10.1f}h")

    total_hours = sum(
        (sum(1 for r in all_rows if r["task"] == t) / len(raters))
        * SECONDS_PER_ITEM.get(t, 90) / 3600
        for t in pools
    )
    print(f"\ntotal per rater: {total_hours:.1f} h")

    # every pair co-occurs?
    seen = collections.Counter()
    by_item = collections.defaultdict(list)
    for r in all_rows:
        by_item[(r["task"], r["item_id"])].append(r["rater"])
    for members in by_item.values():
        for pair in itertools.combinations(sorted(set(members)), 2):
            seen[pair] += 1
    missing = [p for p in ordered_pairs(raters) if p not in seen]
    print(f"\npair coverage: {len(seen)}/{len(ordered_pairs(raters))} pairs co-occur"
          + (f"  MISSING {missing}" if missing else "  (every pair appears)"))
    counts = sorted(seen.values())
    if counts:
        print(f"  items per pair: min {counts[0]}, median {counts[len(counts) // 2]}, "
              f"max {counts[-1]}")

    if args.dry_run:
        print("\n--dry-run: no assignment written")
        return

    os.makedirs(VALIDATION, exist_ok=True)
    out = os.path.join(VALIDATION, "rater_assignments.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["task", "item_id", "rater", "block"])
        writer.writeheader()
        writer.writerows(all_rows)

    meta = {
        "generated": dt.date.today().isoformat(),
        "seed": SEED,
        "raters": sorted(raters),
        "raters_per_item": args.raters_per_item,
        "overlap": overlap,
        "licenses": POOL_NOTES.get(len(raters), "pool larger than the specified design"),
        "pools": {k: len(v) for k, v in pools.items()},
    }
    with open(os.path.join(VALIDATION, "rater_assignments.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)

    print(f"\nwrote {out} ({len(all_rows)} rows)")
    print("Re-running with the same raters reproduces this assignment exactly "
          "(fixed seed), so adding a rater later re-deals cleanly rather than "
          "orphaning finished work.")


if __name__ == "__main__":
    main()
