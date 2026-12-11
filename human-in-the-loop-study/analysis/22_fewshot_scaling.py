#!/usr/bin/env python3
"""E6: few-shot scaling and threshold tuning on the one judge that showed signal.

The sweep's only real positive: showing Fable four real human-rejected
summaries WITH the raters' own comments moved its correlation with human
judgement from +0.126 (zero-shot, p=0.20) to +0.308 (p=0.0002), while its
agreement stayed at AC1 0.335 against a 0.55 bar.

That pattern is a CALIBRATION gap, not a perception gap: the judge ranks
summaries roughly as humans do but puts its accept/reject cut in the wrong
place. The two have different remedies, and calibration is the tractable one.

This experiment tests both halves of the remedy:

  1. SCALING   -- does correlation keep climbing with 4, 8, 16 examples?
  2. THRESHOLD -- what is the best achievable agreement at ANY cut-point,
                  rather than the model's own?

Threshold tuning is evaluated with leave-one-out so the reported agreement is
out-of-sample. Picking the best threshold on all the data and reporting the
agreement at that threshold is the standard way to fool yourself here, and it
is explicitly avoided.

    python3 22_fewshot_scaling.py --dry-run
    python3 22_fewshot_scaling.py --shots 4,8,16 --reps 2
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as futures
import csv
import glob
import importlib.util
import json
import math
import os
import random
import re
import statistics
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import ac1, bootstrap_ci  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "fewshot_scaling")
RESULTS = os.path.join(REPO, "human-in-the-loop-study", "output", "results")
GATEWAY = "http://10.130.0.208:8000/v1"

# Anthropic only: the Alibaba relay was down when this was written, and Fable
# is the judge that showed the effect worth chasing.
JUDGE = "class:code.paid.advanced"

SOURCE_HEAD = 14000
SOURCE_TAIL = 5000

RUBRIC = """Rate this summary of a scholarly or professional source, 1-5.

  1 Unusable -- substantially misrepresents the source
  2 Poor -- significant errors or omissions limit reliability
  3 Adequate -- accurate on main points but omits important detail or context
  4 Good -- accurately captures major arguments, methods, findings
  5 Excellent -- highly accurate, comprehensive and clear

Respond with ONLY JSON: {"overall": n, "note": "one sentence"}"""


def clip(text):
    text = (text or "").strip()
    if len(text) <= SOURCE_HEAD + SOURCE_TAIL:
        return text
    return text[:SOURCE_HEAD] + "\n\n[... middle omitted ...]\n\n" + text[-SOURCE_TAIL:]


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(HERE, "09_ai_rate_summaries.py")
    )
    if spec is None or spec.loader is None:
        sys.exit("cannot load 09_ai_rate_summaries.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_labels_and_items():
    """Per-article human problem label plus the rater comments behind it."""
    themes = collections.defaultdict(set)
    with open(
        os.path.join(REPO, "human-in-the-loop-study", "data", "clean", "comment_themes.csv"),
        newline="",
        encoding="utf-8",
    ) as fh:
        for row in csv.DictReader(fh):
            themes[(row["article_id"], row["rater_id"])].add(row["theme"])

    negative = {
        "inflation_false_scholarliness",
        "resource_list_genre_mismatch",
        "omission_missing_content",
        "overstatement_of_claims",
        "verbosity_length",
        "citation_metadata_not_summary",
        "source_defect_truncated_or_untouched",
        "factual_error_numbers",
        "attribution_authorship_error",
    }

    labels = collections.defaultdict(list)
    comments = collections.defaultdict(list)
    with open(
        os.path.join(REPO, "human-in-the-loop-study", "data", "clean", "summary_reviews.csv"),
        newline="",
        encoding="utf-8",
    ) as fh:
        for row in csv.DictReader(fh):
            if row["is_ai"] != "0" or row["exclude_primary"] != "0":
                continue
            unit = (row["article_id"], row["rater_id"])
            problem = float(row["overall"]) <= 3 or bool(themes.get(unit, set()) & negative)
            labels[row["article_id"]].append(1 if problem else 0)
            if problem and (row.get("note") or "").strip():
                comments[row["article_id"]].append(row["note"].strip())

    items = []
    for article, votes in labels.items():
        path = os.path.join(ARTICLES, f"{article}.json")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        summary = (data.get("summary") or "").strip()
        if not summary:
            continue
        items.append(
            {
                "article_id": article,
                "summary": summary,
                "source": clip(data.get("sourceText")),
                "label": max(votes),
                "comments": comments.get(article, []),
            }
        )
    return items


def build_prompt(item, shots):
    if not shots:
        preamble = ""
    else:
        blocks = []
        for ex in shots:
            comment = ex["comments"][0] if ex["comments"] else "(no comment)"
            blocks.append(
                f"EXAMPLE -- expert librarian reviewers judged this summary "
                f"PROBLEMATIC.\nTheir reason: {comment[:260]}\n"
                f"Summary extract: {ex['summary'][:450]}\n"
            )
        preamble = (
            "Calibrate to the standard of expert librarian reviewers. Here are "
            f"{len(shots)} real summaries they flagged as problematic, with "
            "their reasons.\n\n" + "\n".join(blocks) + "\n"
        )
    return (
        f"{preamble}{RUBRIC}\n\n--- SOURCE ---\n{item['source']}\n\n"
        f"--- SUMMARY TO RATE ---\n{item['summary']}\n\nReturn the JSON."
    )


def pearson(xs, ys):
    if len(xs) < 5:
        return float("nan")
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = math.sqrt(
        sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)
    )
    return num / den if den else float("nan")


def loo_threshold_ac1(articles, scores, labels):
    """Leave-one-out threshold selection, so agreement is out-of-sample.

    For each held-out article, pick the threshold that maximises AC1 on the
    OTHER articles, then apply it to the held-out one. Reporting the best
    in-sample threshold would be the classic way to manufacture a result.
    """
    candidates = [1.5, 2.5, 3.5, 4.5]
    predictions = []
    for i, held in enumerate(articles):
        rest = [a for j, a in enumerate(articles) if j != i]
        best, best_score = candidates[0], -2.0
        for threshold in candidates:
            units = [[labels[a], 1 if scores[a] <= threshold else 0] for a in rest]
            coefficient, _, _, _ = ac1(units, [0, 1])
            if coefficient > best_score:
                best, best_score = threshold, coefficient
        predictions.append(1 if scores[held] <= best else 0)
    units = [[labels[a], p] for a, p in zip(articles, predictions)]
    return ac1(units, [0, 1]), predictions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shots", default="0,4,8,16")
    parser.add_argument("--reps", type=int, default=2)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--model", default=JUDGE)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    items = load_labels_and_items()
    if args.limit:
        items = items[: args.limit]
    shot_counts = [int(s) for s in args.shots.split(",")]

    pool = [i for i in items if i["label"] == 1 and i["comments"]]
    print(f"articles: {len(items)}, problem-labelled: {sum(i['label'] for i in items)}")
    print(f"few-shot pool (problem + comment): {len(pool)}")
    print(f"shot counts: {shot_counts} x {args.reps} reps")
    print(f"= {len(items) * len(shot_counts) * args.reps} calls on {args.model}")

    if max(shot_counts) > len(pool) - 1:
        print(
            f"\nNOTE: the pool holds {len(pool)} examples, so the largest shot "
            f"count is capped at {len(pool) - 1} after leave-one-out."
        )

    if args.dry_run:
        print("\n--dry-run. Sample 4-shot prompt head:\n")
        shots = [p for p in pool if p["article_id"] != items[0]["article_id"]][:4]
        print(build_prompt(items[0], shots)[:1500])
        return

    harness = load_harness()
    os.makedirs(OUT, exist_ok=True)
    rnd = random.Random(29)

    for k in shot_counts:
        path = os.path.join(OUT, f"fable__shots{k}.jsonl")
        seen = set()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        row = json.loads(line)
                        seen.add((row["article_id"], row["rep"]))
                    except (json.JSONDecodeError, KeyError):
                        continue
        jobs = [
            (item, rep)
            for rep in range(1, args.reps + 1)
            for item in items
            if (item["article_id"], rep) not in seen
        ]
        if not jobs:
            print(f"shots={k}: complete")
            continue
        print(f"\nshots={k}: {len(jobs)} calls", flush=True)

        lock = threading.Lock()
        counter = collections.Counter()
        t0 = time.time()

        def one(job, _k=k):
            item, rep = job
            # leave-one-out: the judged article never appears in its own prompt
            available = [p for p in pool if p["article_id"] != item["article_id"]]
            rnd_local = random.Random(hash((item["article_id"], rep)) & 0xFFFF)
            shots = rnd_local.sample(available, min(_k, len(available))) if _k else []
            started = time.time()
            try:
                reply = harness.call_model(
                    GATEWAY,
                    args.model,
                    build_prompt(item, shots),
                    max_tokens=1200,
                    timeout=600,
                )
                match = re.search(r"\{.*\}", reply, re.S)
                parsed = json.loads(match.group(0)) if match else None
                overall = float(parsed["overall"]) if parsed and "overall" in parsed else None
                error = None if overall is not None else "unparseable"
            except Exception as exc:  # noqa: BLE001
                overall, error = None, f"{type(exc).__name__}: {exc}"[:120]
            return {
                "article_id": item["article_id"],
                "rep": rep,
                "shots": _k,
                "label": item["label"],
                "overall": overall,
                "elapsed_s": round(time.time() - started, 2),
                "error": error,
            }

        with open(path, "a", encoding="utf-8") as out:
            with futures.ThreadPoolExecutor(max_workers=args.workers) as pool_ex:
                for record in pool_ex.map(one, jobs):
                    with lock:
                        out.write(json.dumps(record) + "\n")
                        out.flush()
                        counter["n"] += 1
                        if record["error"]:
                            counter["err"] += 1
                        if counter["n"] % 40 == 0:
                            print(
                                f"   {counter['n']}/{len(jobs)} "
                                f"({counter['err']} failed) "
                                f"{time.time() - t0:.0f}s",
                                flush=True,
                            )
        print(
            f"shots={k}: {counter['n']} calls, {counter['err']} failed, "
            f"{time.time() - t0:.0f}s"
        )

    # ------------------------------------------------------------- analysis
    print("\n" + "=" * 80)
    print("FEW-SHOT SCALING -- does more calibration help?")
    print("=" * 80)
    print(
        f"\n{'shots':>6s} {'n':>4s} {'mean score':>11s} {'r':>8s} "
        f"{'AC1 own cut':>12s} {'AC1 tuned (LOO)':>16s}"
    )

    out_rows = []
    for k in shot_counts:
        path = os.path.join(OUT, f"fable__shots{k}.jsonl")
        if not os.path.exists(path):
            continue
        by_article = collections.defaultdict(list)
        labels = {}
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                row = json.loads(line)
                if row.get("error") or row.get("overall") is None:
                    continue
                by_article[row["article_id"]].append(float(row["overall"]))
                labels[row["article_id"]] = row["label"]
        articles = sorted(by_article)
        if len(articles) < 20:
            continue
        scores = {a: statistics.mean(by_article[a]) for a in articles}

        # correlation: higher label (problem) should pair with LOWER score
        r_value = pearson(
            [labels[a] for a in articles], [-scores[a] for a in articles]
        )
        own = [[labels[a], 1 if scores[a] <= 3 else 0] for a in articles]
        own_ac1, _, _, n = ac1(own, [0, 1])
        (tuned_ac1, _, _, _), _ = loo_threshold_ac1(articles, scores, labels)

        print(
            f"{k:6d} {n:4d} {statistics.mean(list(scores.values())):11.2f} "
            f"{r_value:+8.3f} {own_ac1:12.3f} {tuned_ac1:16.3f}"
        )
        out_rows.append(
            {
                "shots": k,
                "n_articles": n,
                "mean_score": round(statistics.mean(list(scores.values())), 3),
                "pearson_r": round(r_value, 4),
                "ac1_own_threshold": round(own_ac1, 4),
                "ac1_tuned_loo": round(tuned_ac1, 4),
            }
        )

    if out_rows:
        os.makedirs(RESULTS, exist_ok=True)
        out = os.path.join(RESULTS, "fewshot_scaling_results.csv")
        with open(out, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()))
            writer.writeheader()
            writer.writerows(out_rows)
        best = max(out_rows, key=lambda r: r["ac1_tuned_loo"])
        print(
            f"""
   best tuned agreement: AC1 {best['ac1_tuned_loo']} at {best['shots']} shots
   pre-registered bar:   AC1 0.55, and must exceed the 0.470 genre screen

   {"CLEARS the bar" if best['ac1_tuned_loo'] >= 0.55 else "still FAILS the bar"}

   Thresholds are selected leave-one-out, so these are out-of-sample numbers.
   Reporting the best in-sample threshold would inflate them."""
        )
        print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
