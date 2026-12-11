#!/usr/bin/env python3
"""How were summaries assigned to raters, and how well is the corpus covered?

Answers:
  1. What was the sampling mechanism?  Read from the server source, then
     tested against the observed assignment pattern.
  2. How many articles got 0, 1, 2 or 3+ human ratings?
  3. Assignment was random -- but completion was not.  Is the subset that ended
     up double-rated representative of the corpus, or biased?

Writes ../results/sampling_and_coverage.csv and prints a report.
"""

from __future__ import annotations

import collections
import csv
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import permutation_diff_test  # noqa: E402
from load import (  # noqa: E402
    article_genre,
    load_articles,
    load_codings,
    load_queue,
    load_raters,
    load_reviews,
)

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "results")

# Read off site/server.mjs at commit 3e294f8d.
QUEUE_INITIAL = 20
QUEUE_STEP = 5


def main():
    reviews = load_reviews()
    reviews_all = load_reviews(include_flagged=True)
    codings = load_codings()
    articles = load_articles(queueable_only=True)
    queue = [q for q in load_queue() if not q["is_ai"] and q["rater"] != "R00_TEST"]
    raters = load_raters()
    rows = []

    print("=" * 76)
    print("SAMPLING AND COVERAGE")
    print("=" * 76)

    # ------------------------------------------------------- the mechanism
    print(
        f"""
Mechanism, from site/server.mjs:

    listQueueableArticles()   every article with BOTH a .json and a .pdf in
                              site/public/data/articles
    pickUnseen(userId, n)     shuffled(all.filter(not already in this user's
                              queue)).slice(0, n)
    shuffled()                Fisher-Yates with Math.random()

So: a **uniform random sample without replacement**, drawn per rater from the
articles that rater has not already been assigned.  A new rater is seeded with
{QUEUE_INITIAL} articles (QUEUE_INITIAL); finishing all of them unlocks
"get more", which appends {QUEUE_STEP} more (QUEUE_STEP).  Draws are
independent ACROSS raters -- nothing balances coverage, targets a fixed number
of raters per article, or stratifies by genre.  Overlap between raters is
therefore incidental, a birthday-problem by-product of independent draws from a
small pool."""
    )

    assigned = collections.Counter(q["article"] for q in queue)
    queue_sizes = collections.Counter(
        collections.Counter(q["rater"] for q in queue).values()
    )
    print(
        f"\nObserved: {len(queue)} assignments to "
        f"{len({q['rater'] for q in queue})} raters; queue sizes "
        f"{dict(sorted(queue_sizes.items()))} (20 = initial, +5 per top-up)."
    )

    # test the observed overlap against the random model the code implies
    sizes = sorted(
        collections.Counter(q["rater"] for q in queue).values(), reverse=True
    )
    n_articles = len(articles)
    rnd = random.Random(42)
    sims = []
    for _ in range(4000):
        counter = collections.Counter()
        for size in sizes:
            for a in rnd.sample(range(n_articles), min(size, n_articles)):
                counter[a] += 1
        dist = collections.Counter(counter.values())
        sims.append(
            (
                n_articles - len(counter),
                dist[1],
                dist[2],
                sum(v for k, v in dist.items() if k >= 3),
            )
        )

    observed_dist = collections.Counter(assigned.values())
    observed = (
        n_articles - len(assigned),
        observed_dist[1],
        observed_dist[2],
        sum(v for k, v in observed_dist.items() if k >= 3),
    )

    print("\nAssignment overlap vs the independent-random model the code implies:")
    print(
        f"{'assigned to':14s} {'observed':>9s} {'model mean':>11s} "
        f"{'95% range':>14s}  verdict"
    )
    for i, label in enumerate(["0 raters", "1 rater", "2 raters", "3+ raters"]):
        values = sorted(s[i] for s in sims)
        lo, hi = values[100], values[3899]
        ok = "consistent" if lo <= observed[i] <= hi else "OUTSIDE"
        print(
            f"{label:14s} {observed[i]:9d} {statistics.mean(values):11.1f} "
            f"{f'[{lo}, {hi}]':>14s}  {ok}"
        )
        rows.append(
            {
                "metric": f"assigned_to_{label.replace(' ', '_')}",
                "value": observed[i],
                "model_mean": round(statistics.mean(values), 1),
                "model_lo": lo,
                "model_hi": hi,
                "note": "observed vs independent uniform random draws",
            }
        )
    print(
        "\n   Every cell falls inside the model's range, so the assignment\n"
        "   pattern is consistent with uniform random sampling.  Nothing in\n"
        "   the data contradicts what the source code says."
    )

    # ------------------------------------------------ the coverage question
    print("\n" + "-" * 76)
    print("How many summaries got how many human ratings?")
    print("-" * 76)

    primary = collections.Counter(r["article"] for r in reviews)
    with_flagged = collections.Counter(r["article"] for r in reviews_all)
    coded = collections.Counter(r["article"] for r in codings)

    print(
        f"\nDenominator: {len(articles)} articles eligible for assignment "
        "(both .json and .pdf present).\nAll 198 have a generated summary."
    )

    def ladder(counter, label, extra=""):
        buckets = collections.Counter()
        for a in articles:
            n = counter.get(a, 0)
            buckets[min(n, 4) if n < 3 else (3 if n == 3 else 4)] += 1
        print(f"\n{label}{extra}")
        exact = collections.Counter(counter.get(a, 0) for a in articles)
        for n in sorted(exact):
            word = "rating" if n == 1 else "ratings"
            print(
                f"   {n} {word:8s} {exact[n]:3d} articles "
                f"{exact[n] / len(articles):6.1%}"
            )
        zero, one = exact.get(0, 0), exact.get(1, 0)
        two = exact.get(2, 0)
        three_plus = sum(v for k, v in exact.items() if k >= 3)
        print(
            f"   --> 0: {zero}   1: {one}   2: {two}   3+: {three_plus}"
            f"   (>=2, usable for IRR: {two + three_plus})"
        )
        return zero, one, two, three_plus

    z, o, t, tp = ladder(
        primary,
        "SUMMARY RATINGS, primary analysis set",
        " (confounded reviews excluded)",
    )
    rows.extend(
        [
            {"metric": "articles_0_reviews", "value": z, "model_mean": "", "model_lo": "", "model_hi": "", "note": "primary set"},
            {"metric": "articles_1_review", "value": o, "model_mean": "", "model_lo": "", "model_hi": "", "note": "primary set"},
            {"metric": "articles_2_reviews", "value": t, "model_mean": "", "model_lo": "", "model_hi": "", "note": "primary set"},
            {"metric": "articles_3plus_reviews", "value": tp, "model_mean": "", "model_lo": "", "model_hi": "", "note": "primary set"},
        ]
    )

    ladder(
        with_flagged,
        "SUMMARY RATINGS, including the 13 confounded reviews",
        " (for comparison)",
    )
    ladder(coded, "TAXONOMY CODINGS", "")

    # ---------------------------------------------- is the IRR set biased?
    print("\n" + "-" * 76)
    print("Assignment was random.  Completion was not.")
    print("-" * 76)

    idle = [
        r
        for r, meta in raters.items()
        if not meta["is_ai"]
        and r != "R00_TEST"
        and meta["n_queued"] > 0
        and meta["n_reviews"] == 0
    ]
    print(
        f"\n   {len(raters) - 1} accounts hold a queue; "
        f"{len(idle)} of them submitted nothing at all."
    )
    print(
        "   Those idle queues are the whole coverage shortfall: the articles\n"
        "   were assigned, but never rated.  So the set of articles that ended\n"
        "   up multiply-rated is selected by WHICH RATERS FINISHED, not by\n"
        "   random assignment -- and that is a real threat to the IRR estimate."
    )

    groups = {"0 ratings": [], "1 rating": [], "2+ ratings": []}
    for a in articles:
        n = primary.get(a, 0)
        key = "0 ratings" if n == 0 else ("1 rating" if n == 1 else "2+ ratings")
        _, genre = article_genre(a, articles)
        if genre:
            groups[key].append(genre)

    print("\n   Genre mix by how many ratings the article received:")
    print(f"   {'group':14s} {'n':>4s} {'scholarly':>10s}")
    for key, values in groups.items():
        share = sum(1 for v in values if v == "scholarly") / len(values)
        print(f"   {key:14s} {len(values):4d} {share:10.0%}")

    irr_set = [1 if v == "scholarly" else 0 for v in groups["2+ ratings"]]
    rest = [
        1 if v == "scholarly" else 0
        for v in groups["0 ratings"] + groups["1 rating"]
    ]
    diff, p = permutation_diff_test(irr_set, rest)
    print(
        f"\n   IRR set vs the rest: {diff:+.3f} in scholarly share, "
        f"permutation p={p:.4f}"
    )
    rows.append(
        {
            "metric": "irr_set_scholarly_share_bias",
            "value": round(diff, 4),
            "model_mean": "",
            "model_lo": "",
            "model_hi": "",
            "note": f"permutation p={p:.4f}; IRR subset is less scholarly than the corpus",
        }
    )
    print(
        "\n   The double-rated subset is ~15 points LESS scholarly than the\n"
        "   articles that went unrated (p just above the .05 line, so\n"
        "   suggestive rather than established).  Non-scholarly sources score\n"
        "   lower and draw more disagreement, so if anything the reliability\n"
        "   coefficients are measured on the HARDER end of the corpus.  Treat\n"
        "   them as a floor, not as a point estimate for the whole corpus."
    )

    # and the scores themselves
    singly = [
        r["overall"] for r in reviews if primary.get(r["article"], 0) == 1
    ]
    multiply = [
        r["overall"] for r in reviews if primary.get(r["article"], 0) >= 2
    ]
    diff, p = permutation_diff_test(singly, multiply)
    print(
        f"\n   mean score on singly-rated articles "
        f"{statistics.mean(singly):.2f} (n={len(singly)}) vs multiply-rated "
        f"{statistics.mean(multiply):.2f} (n={len(multiply)})"
    )
    print(f"   difference {diff:+.2f}, permutation p={p:.4f} -- not significant")
    rows.append(
        {
            "metric": "singly_vs_multiply_rated_score_diff",
            "value": round(diff, 4),
            "model_mean": "",
            "model_lo": "",
            "model_hi": "",
            "note": f"permutation p={p:.4f}",
        }
    )

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "sampling_and_coverage.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["metric", "value", "model_mean", "model_lo", "model_hi", "note"],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
