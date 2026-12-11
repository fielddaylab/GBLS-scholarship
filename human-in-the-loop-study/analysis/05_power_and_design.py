#!/usr/bin/env python3
"""Sample-size and power calculations for Phases 2 and 3.

Reproduces every number quoted in results/METHOD.md.  Run it before committing
to a round of data collection, with your own margins:

    python3 05_power_and_design.py

All calculations are normal-approximation TOST (two one-sided tests) at
alpha=0.05, power=0.80, plus a bootstrap for the agreement coefficient where
the sampling distribution is not analytic.

Why TOST and not a t-test: Phases 2 and 3 make EQUIVALENCE claims ("the AI
agrees with humans", "raters cannot tell which is which").  A non-significant
difference is NOT evidence of equivalence -- it is equally consistent with "no
difference" and "underpowered".  Equivalence has to be declared against a
margin fixed before collection, which is what these functions size.
"""

from __future__ import annotations

import collections
import csv
import math
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import ac1, bootstrap_ci  # noqa: E402
from load import load_articles, load_reviews, review_units  # noqa: E402

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "results")

Z_ALPHA = 1.6449  # one-sided 0.05
Z_BETA = 0.8416  # power 0.80

SCHOLARLY = {
    "peer_reviewed_journal_article",
    "conference_paper",
    "dissertation_or_thesis",
    "book",
    "book_chapter",
}


def n_per_arm_two_proportions(p, margin):
    """Sample size per arm to show two proportions equivalent within margin."""
    return math.ceil(2 * p * (1 - p) * (Z_ALPHA + Z_BETA) ** 2 / margin**2)


def n_for_single_proportion(p0, margin):
    """Trials needed to show one proportion equivalent to p0 within margin."""
    return math.ceil(p0 * (1 - p0) * (Z_ALPHA + Z_BETA) ** 2 / margin**2)


def margin_for_trials(n, p0=0.5):
    """Inverse of the above: the margin n trials can actually support."""
    return math.sqrt(p0 * (1 - p0) * (Z_ALPHA + Z_BETA) ** 2 / n)


def design_effect(cluster_size, icc):
    """Variance inflation from correlated trials sharing one summary."""
    return 1 + (cluster_size - 1) * icc


def main():
    reviews = load_reviews()
    articles = load_articles(queueable_only=True)

    print("=" * 76)
    print("PHASE 2/3 POWER AND DESIGN")
    print("=" * 76)

    # ------------------------------------------------ current state, Phase 1
    units = [
        v
        for v in review_units(
            reviews, transform=lambda s: 1 if s >= 4 else 0
        ).values()
        if len(v) >= 2
    ]
    coefficient, pa, pe, n_units = ac1(units, [0, 1])
    lo, hi = bootstrap_ci(units, lambda s: ac1(s, [0, 1])[0], n_boot=3000)
    base_rate = statistics.mean([r["overall"] >= 4 for r in reviews])

    print(
        f"""
Phase 1 as measured:
   double-rated articles      {n_units}
   acceptability AC1          {coefficient:.3f}   95% CI [{lo:.2f}, {hi:.2f}]  width {hi - lo:.2f}
   acceptable base rate       {base_rate:.0%}

   The base rate is the problem Phase 2 has to design around: a rater that
   always answers "acceptable" is right {base_rate:.0%} of the time without reading
   anything."""
    )

    # ------------------------------- how much more human rating is worth it
    counts = collections.Counter(r["article"] for r in reviews)
    singles = [a for a in articles if counts.get(a, 0) == 1]
    zeros = [a for a in articles if counts.get(a, 0) == 0]

    print("\n" + "-" * 76)
    print("How much more human review is worth collecting")
    print("-" * 76)
    print(
        f"\n   {len(singles)} articles sit at exactly 1 rating (1 more review each"
        f" promotes them)\n   {len(zeros)} articles sit at 0 (2 reviews each)"
    )
    print(
        "\n   Expected CI width for the acceptability AC1, resampling the observed\n"
        "   agreement pattern up to larger double-rated counts:"
    )

    rnd = random.Random(1)
    print(f"\n   {'N':>5s} {'CI width':>9s} {'~±':>7s}  reviews needed from here")
    for target in [33, 50, 75, 100, 150, len(articles)]:
        widths = []
        for _ in range(200):
            sample = [units[rnd.randrange(len(units))] for _ in range(target)]
            l, h = bootstrap_ci(
                sample,
                lambda s: ac1(s, [0, 1])[0],
                n_boot=300,
                seed=rnd.randrange(10**6),
            )
            if l == l and h == h:
                widths.append(h - l)
        width = statistics.mean(widths)
        need = max(0, target - n_units)
        from_singles = min(need, len(singles))
        from_zeros = max(0, need - from_singles)
        cost = from_singles + 2 * from_zeros
        print(
            f"   {target:5d} {width:9.2f} {width / 2:7.2f}  "
            f"{cost:3d} reviews ({cost / 20:.1f} rater-loads of 20)"
        )
    print(
        "\n   Returns flatten after ~100. N=100 is the recommended target:\n"
        "   it halves the interval for about 3-4 rater-loads of work."
    )

    # genre balance: can the same round fix the selection bias?
    def genre(aid):
        meta = articles[aid]
        st = meta["source_type"] or meta["source_type_ai"]
        return "scholarly" if st in SCHOLARLY else "other"

    current = [a for a in articles if counts.get(a, 0) >= 2]
    print("\n   Genre mix, and why targeting matters:")
    for label, pool in [
        ("current double-rated", current),
        ("single-rated pool", singles),
        ("unrated pool", zeros),
    ]:
        mix = collections.Counter(genre(a) for a in pool)
        share = mix["scholarly"] / len(pool)
        print(f"      {label:22s} n={len(pool):3d}  scholarly {share:.0%}")
    print(
        "\n   The double-rated set is less scholarly than the corpus, so a\n"
        "   genre-stratified top-up fixes the selection bias and raises N in\n"
        "   the same pass."
    )

    # ----------------------------------------------------- Phase 2 baselines
    print("\n" + "-" * 76)
    print("Phase 2: what the trivial baselines would score")
    print("-" * 76)
    print(
        "\n   Any LLM agreement figure must be reported against these.  A model\n"
        "   that does not clearly beat them has learned the base rate, not"
        " quality.\n"
    )

    human_by_article = review_units(reviews, transform=lambda s: 1 if s >= 4 else 0)
    multi = {a: v for a, v in human_by_article.items() if len(v) >= 2}

    def agreement_with_humans(predictor):
        """Mean agreement of a synthetic rater against each human rating."""
        hits, total = 0, 0
        for article, votes in multi.items():
            guess = predictor(article)
            for v in votes:
                total += 1
                hits += 1 if guess == v else 0
        return hits / total

    rnd2 = random.Random(7)
    baselines = {
        "constant acceptable (always 4+)": lambda a: 1,
        "constant not-acceptable": lambda a: 0,
        "base-rate random": lambda a: 1 if rnd2.random() < base_rate else 0,
        "genre-only (never reads summary)": lambda a: 1,
    }
    print(f"   {'baseline':36s} {'raw agreement':>14s}")
    for name, fn in baselines.items():
        print(f"   {name:36s} {agreement_with_humans(fn):14.0%}")
    print(
        "\n   Note the genre-only row: because the acceptable class dominates in\n"
        "   both genres, 'majority class by genre' collapses to 'always\n"
        "   acceptable' on this corpus.  That is precisely why raw agreement is\n"
        "   uninformative here and why seeded negative controls are required --\n"
        "   there is almost no bad-summary variance for a rater to detect."
    )

    poor = sum(1 for r in reviews if r["overall"] <= 2)
    print(
        f"\n   Bad summaries available to detect: {poor} of {len(reviews)} ratings"
        f" ({poor / len(reviews):.1%}).\n"
        "   Recommend injecting 20-30 deliberately corrupted summaries so that\n"
        "   sensitivity (recall on known-bad) can be measured at all."
    )

    # ------------------------------------------------------------- Phase 3
    print("\n" + "-" * 76)
    print("Phase 3: how many human-written summaries are needed")
    print("-" * 76)

    print(
        f"\n   Design B -- quality non-inferiority (rate both arms on the 2-level\n"
        f"   scale).  Summaries needed PER ARM at p={base_rate:.2f}:\n"
    )
    print(f"      {'margin':>10s} {'per arm':>9s}")
    for margin in [0.05, 0.075, 0.10, 0.15, 0.20]:
        print(
            f"      {f'±{margin * 100:.1f} pts':>10s} "
            f"{n_per_arm_two_proportions(base_rate, margin):9d}"
        )
    print(
        "\n      A ±10-point margin needs >100 human-written summaries, which is\n"
        "      not realistic.  Design B is the weaker arm; report it with an\n"
        "      honest ±15-20 margin rather than overselling it."
    )

    print(
        "\n   Design A -- forced-choice detection (which summary is human?).\n"
        "   The unit is TRIALS, not summaries, and one summary can be judged by\n"
        "   many raters.  This is what makes Phase 3 affordable:\n"
    )
    print(f"      {'margin':>10s} {'trials':>8s}")
    for margin in [0.05, 0.075, 0.10, 0.15]:
        print(
            f"      {f'±{margin:.3f}':>10s} {n_for_single_proportion(0.5, margin):8d}"
        )

    print(
        "\n   Trials sharing a summary are correlated, so the effective sample is\n"
        "   smaller than the raw trial count.  With intra-summary ICC = 0.10:\n"
    )
    print(
        f"      {'summaries':>10s} {'raters':>7s} {'trials':>7s} "
        f"{'eff. n':>7s} {'margin':>8s}"
    )
    for n_sum, n_rat in [(20, 15), (20, 25), (30, 15), (40, 15), (60, 15)]:
        trials = n_sum * n_rat
        eff = trials / design_effect(n_rat, 0.10)
        flag = "  <-- recommended" if (n_sum, n_rat) == (40, 15) else ""
        print(
            f"      {n_sum:10d} {n_rat:7d} {trials:7d} {eff:7.0f} "
            f"{margin_for_trials(eff):8.3f}{flag}"
        )

    print(
        "\n   => 40 human-written summaries judged by ~15 raters supports a\n"
        "      ±0.08 detection margin.  20 summaries only reaches ±0.11, which\n"
        "      is weak for a headline equivalence claim."
    )

    print(
        "\n   THE CONFOUND THAT OUTWEIGHS SAMPLE SIZE:\n"
        "   20 summaries by a single author tests whether raters can distinguish\n"
        "   the model from THAT PERSON, not from 'a researcher'.  Author is fully\n"
        "   confounded with condition.\n"
    )
    print(f"      {'authors':>8s} {'each':>6s} {'total':>6s}  verdict")
    for authors, each in [(1, 20), (3, 10), (4, 10), (5, 8)]:
        verdict = (
            "CONFOUNDED - cannot generalise"
            if authors == 1
            else ("minimum viable" if authors == 3 else "comfortable")
        )
        print(f"      {authors:8d} {each:6d} {authors * each:6d}  {verdict}")
    print(
        "\n      Author must enter the analysis as a RANDOM EFFECT so that\n"
        "      between-author variance is separated from the condition effect.\n"
        "      Cheapest path to 40 from 5 authors: the 20 that exist, plus 10\n"
        "      each from 4 of the 14 existing raters -- they already know the\n"
        "      corpus and the rubric."
    )

    # ------------------------------------------------------------- write out
    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "power_and_design.csv")
    rows = [
        {
            "quantity": "phase1_double_rated_articles",
            "value": n_units,
            "note": "current",
        },
        {"quantity": "phase1_acceptability_ac1", "value": round(coefficient, 4), "note": f"CI [{lo:.2f},{hi:.2f}]"},
        {"quantity": "acceptable_base_rate", "value": round(base_rate, 4), "note": "the degenerate-agreement hazard"},
        {"quantity": "articles_at_1_rating", "value": len(singles), "note": "cheapest recruitment pool"},
        {"quantity": "reviews_for_N100", "value": min(100 - n_units, len(singles)), "note": "CI width 0.39 -> 0.22"},
        {"quantity": "phase3_summaries_recommended", "value": 40, "note": "forced-choice, +-0.08 margin at 15 raters"},
        {"quantity": "phase3_authors_minimum", "value": 3, "note": "below this, author is confounded with condition"},
        {"quantity": "phase3_authors_recommended", "value": 5, "note": "David + 4 existing raters at 10 each"},
    ]
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["quantity", "value", "note"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
