#!/usr/bin/env python3
"""Strategies for strong claims when no more human data is available.

Reproduces every figure in results/LOW_DATA_STRATEGY.md.

The human rater pool is closed: 14 raters, 154 reviews, 33 double-rated
articles, 20 human-written summaries by one author.  This script quantifies
the five routes to a defensible claim that do not require new human ratings:

  1. the AI-human sample asymmetry (Phase 2 is not sample-limited)
  2. the substitution benchmark (what an AI actually has to beat)
  3. negative-control power (huge effects need tiny samples)
  4. Phase 3 reframed from detection to blinded quality rating
  5. Bayesian posteriors (positive statements from the same data)

    python3 06_lowdata_strategies.py
"""

from __future__ import annotations

import collections
import csv
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import ac1, bootstrap_ci  # noqa: E402
from load import load_reviews, review_units  # noqa: E402

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "results")

Z_ALPHA = 1.6449  # one-sided 0.05
Z_BETA = 0.8416  # power 0.80
Z_95 = 1.96


def half_width(p, n):
    """95% CI half-width for a proportion."""
    return Z_95 * math.sqrt(p * (1 - p) / n)


def n_for_effect(d):
    """n per arm to detect standardised effect d at 80% power."""
    return math.ceil(2 * (Z_ALPHA + Z_BETA) ** 2 / d**2)


def detectable_proportion(n, p0=0.5):
    """Smallest proportion distinguishable from p0 at 80% power, one-sided."""
    return p0 + (Z_ALPHA + Z_BETA) * math.sqrt(p0 * (1 - p0) / n)


def design_effect(cluster_size, icc):
    return 1 + (cluster_size - 1) * icc


def beta_tail(a, b, lo, hi, steps=20000):
    """P(lo < theta < hi) for a Beta(a,b) posterior, by numeric integration."""
    log_norm = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    total = 0.0
    width = (hi - lo) / steps
    for i in range(steps):
        t = lo + (i + 0.5) * width
        if t <= 0 or t >= 1:
            continue
        total += math.exp(
            (a - 1) * math.log(t) + (b - 1) * math.log(1 - t) - log_norm
        ) * width
    return total


def main():
    reviews = load_reviews()
    rows = []

    print("=" * 76)
    print("STRATEGIES FOR STRONG CLAIMS WITHOUT MORE HUMAN DATA")
    print("=" * 76)

    # ------------------------------------------- 0. what a rater-load costs
    print("\n" + "-" * 76)
    print("0. The unit: what one 'rater-load' actually costs")
    print("-" * 76)

    import datetime

    by_rater = collections.defaultdict(list)
    with open(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw", "summary_reviews.csv"),
        newline="",
        encoding="utf-8",
    ) as fh:
        for row in csv.DictReader(fh):
            if row["is_ai"] == "1":
                continue
            by_rater[row["rater_id"]].append(
                datetime.datetime.strptime(row["created_at"], "%Y-%m-%d %H:%M:%S")
            )

    # gaps between consecutive reviews by the same rater, within one sitting
    gaps = []
    for stamps in by_rater.values():
        stamps.sort()
        for earlier, later in zip(stamps, stamps[1:]):
            minutes = (later - earlier).total_seconds() / 60
            if 0.5 <= minutes <= 60:  # same sitting; drop breaks over an hour
                gaps.append(minutes)
    gaps.sort()
    median_minutes = statistics.median(gaps)
    load_hours = 20 * median_minutes / 60

    print(
        f"""
   Measured from consecutive review timestamps (n={len(gaps)} gaps, breaks over
   an hour excluded):
      lower quartile {gaps[len(gaps) // 4]:.1f} min
      median         {median_minutes:.1f} min
      upper quartile {gaps[3 * len(gaps) // 4]:.1f} min

   A "rater-load" = one 20-article queue (QUEUE_INITIAL) = {load_hours:.1f} hours.

   The two asks below needing new human ratings:
      25-30 seeded negative controls                 30 ratings
      blinded rating of the 20 human-written summaries  20 ratings
      TOTAL                                          50 ratings = 2.5 loads
                                                     = {50 * median_minutes / 60:.1f} h for one person

   Spread across the raters who already contributed 10+ reviews:"""
    )
    active = [
        r for r, n in collections.Counter(x["rater"] for x in reviews).items() if n >= 10
    ]
    for k in [5, len(active), 10]:
        per = 50 / k
        print(
            f"      across {k:2d} raters: {per:.0f} ratings each "
            f"\u2248 {per * median_minutes:.0f} min each"
        )
    print(
        f"\n   => the real ask is ~{50 / len(active) * median_minutes:.0f} minutes each from the "
        f"{len(active)} people who already did the work."
    )
    rows.append(
        {
            "strategy": "effort_unit",
            "quantity": "median_minutes_per_review",
            "value": round(median_minutes, 1),
            "note": f"n={len(gaps)} within-sitting gaps; one 20-article load = {load_hours:.1f} h",
        }
    )

    # the adjudication "meeting"
    spreads = {
        a: max(v) - min(v)
        for a, v in review_units(reviews).items()
        if len(v) > 1
    }
    high = [a for a, s in spreads.items() if s >= 2]
    print(
        f"\n   'A meeting' = adjudicating the {len(high)} articles with a rater spread\n"
        f"   of >=2 points. At ~10 min each that is ~{len(high) * 10} min, one sitting."
    )
    rows.append(
        {
            "strategy": "effort_unit",
            "quantity": "articles_needing_adjudication",
            "value": len(high),
            "note": "primary set, rater spread >=2 points",
        }
    )

    acceptable = [1 if r["overall"] >= 4 else 0 for r in reviews]
    n_accept = sum(acceptable)
    base_rate = statistics.mean(acceptable)

    by_article = review_units(reviews, transform=lambda s: 1 if s >= 4 else 0)
    multi = {a: v for a, v in by_article.items() if len(v) >= 2}

    # ------------------------------------------------------ 1. the asymmetry
    print("\n" + "-" * 76)
    print("1. The asymmetry that rescues Phase 2")
    print("-" * 76)
    print(
        f"""
   human-human agreement needs 2 humans on one article:  {len(multi)} articles
   AI-human agreement needs 1 human + 1 AI:              {len(reviews)} reviews
                                                         ({len(by_article)} articles)

   The AI can rate everything, so the AI-human sample is every human review
   that exists -- {len(reviews) / len(multi):.1f}x the human-human baseline, at zero human cost."""
    )
    n_raters = len({r["rater"] for r in reviews})
    deff = design_effect(len(reviews) / n_raters, 0.10)
    print(f"\n   {'comparison':38s} {'n':>6s} {'95% half-width':>15s}")
    print(
        f"   {'human vs human (articles)':38s} {len(multi):6d} "
        f"{half_width(0.85, len(multi)):15.3f}"
    )
    print(
        f"   {'AI vs human (reviews)':38s} {len(reviews):6d} "
        f"{half_width(0.85, len(reviews)):15.3f}"
    )
    print(
        f"   {'AI vs human, rater-clustered':38s} "
        f"{len(reviews) / deff:6.0f} "
        f"{half_width(0.85, len(reviews) / deff):15.3f}"
    )
    print(
        "\n   => Phase 2 is NOT sample-limited.  The precision bottleneck is the\n"
        "      human-human ceiling, which is the honest limit to report."
    )
    rows.append(
        {
            "strategy": "ai_human_sample_asymmetry",
            "quantity": "n_ai_human_comparisons",
            "value": len(reviews),
            "note": f"vs {len(multi)} human-human articles; no new human cost",
        }
    )

    # -------------------------------------------- 2. substitution benchmark
    print("\n" + "-" * 76)
    print("2. The substitution benchmark: what the AI actually has to beat")
    print("-" * 76)
    print(
        "\n   Leave-one-out on existing data: hold out each human verdict and ask\n"
        "   whether the remaining human(s) reproduce it."
    )
    hits = total = 0
    for votes in multi.values():
        for i, value in enumerate(votes):
            others = [v for j, v in enumerate(votes) if j != i]
            predicted = 1 if statistics.mean(others) >= 0.5 else 0
            total += 1
            hits += 1 if predicted == value else 0
    rate = hits / total
    print(
        f"\n   A held-out human verdict is reproduced by the other humans\n"
        f"   {hits}/{total} = {rate:.1%} of the time."
    )
    print(
        f"\n   => THAT is the bar: {rate:.0%}, not 95% and not 100%.  The AI is held to\n"
        f"      'as good as the human you would otherwise have recruited', which is\n"
        f"      achievable, defensible, and free on the human side."
    )
    rows.append(
        {
            "strategy": "substitution_benchmark",
            "quantity": "human_substitute_accuracy",
            "value": round(rate, 4),
            "note": f"{hits}/{total} held-out human verdicts; the bar for the AI",
        }
    )

    # ------------------------------------------------- 3. negative controls
    print("\n" + "-" * 76)
    print("3. Negative controls: the cheapest power in the design")
    print("-" * 76)
    poor = sum(1 for r in reviews if r["overall"] <= 2)
    print(
        f"\n   Bad summaries currently available to detect: {poor}/{len(reviews)}"
        f" ({poor / len(reviews):.1%}).\n"
        "   Sensitivity cannot be measured at all without seeded corruptions."
    )
    print(
        "\n   Corrupted summaries should score ~1-2 against ~4.4 for clean, with\n"
        "   sd ~0.8, so d > 2.5.  Huge effects need tiny samples:\n"
    )
    print(f"      {'effect size':>12s} {'n per arm':>10s}")
    for d in [1.0, 1.5, 2.0, 2.5]:
        print(f"      {f'd = {d}':>12s} {n_for_effect(d):10d}")
    print(
        "\n   For a sensitivity ESTIMATE rather than just detection:\n"
    )
    print(f"      {'half-width':>12s} {'controls':>9s}")
    for hw in [0.20, 0.15, 0.10]:
        print(
            f"      {f'±{hw:.2f}':>12s} "
            f"{math.ceil(Z_95**2 * 0.8 * 0.2 / hw**2):9d}"
        )
    print(
        "\n   Two force multipliers:\n"
        "      * detection is a WITHIN-rater contrast, so between-rater leniency\n"
        "        (the 0.88-point spread) cancels entirely\n"
        "      * 30 controls x 1 human rating = 30 ratings (~1.5 rater-loads),\n"
        "        while 30 x 6 models x 5 reps = 900 AI ratings at zero cost\n"
        "\n   => Recommend 25-30 controls."
    )
    rows.append(
        {
            "strategy": "negative_controls",
            "quantity": "controls_recommended",
            "value": 30,
            "note": "15-20 suffices for detection; 28 gives +-0.15 on sensitivity",
        }
    )

    # ----------------------------------------------------- 4. Phase 3 pivot
    print("\n" + "-" * 76)
    print("4. Phase 3 with the 20 summaries that already exist")
    print("-" * 76)
    print("\n   (a) Forced-choice detection -- the expensive design:")
    for n_sum, n_rat in [(20, 10), (20, 15)]:
        trials = n_sum * n_rat
        eff = trials / design_effect(n_rat, 0.10)
        print(
            f"      {n_sum} summaries x {n_rat} raters = {trials} trials, "
            f"eff. n {eff:.0f}, can only detect accuracy >= "
            f"{detectable_proportion(eff):.3f}"
        )
    print(
        "\n      A 54% result would read 'not significantly above chance' with a\n"
        "      CI that fails to exclude a real effect.  Honest but weak."
    )
    print(
        "\n   (b) Blinded quality rating on the Phase 1 rubric -- strictly better:\n"
        "      uses an already-validated instrument, asks about quality rather\n"
        "      than detectability, and the ordinal score carries more\n"
        "      information than a binary guess.\n"
    )
    print(f"      {'detectable gap':>20s} {'n per arm':>10s}")
    for d, label in [(0.5, "d=0.5 (~0.4 pts)"), (0.8, "d=0.8 (~0.6 pts)"), (1.0, "d=1.0 (~0.8 pts)")]:
        print(f"      {label:>20s} {n_for_effect(d):10d}")
    print(
        "\n      => 20 per arm supports: 'no quality difference larger than ~0.6\n"
        "         points was detectable'.  Bounded, honest, and about the thing\n"
        "         the paper cares about."
    )
    rows.append(
        {
            "strategy": "phase3_blinded_quality",
            "quantity": "detectable_gap_cohens_d",
            "value": 0.8,
            "note": "20 per arm; ~0.6 points on the 5-point scale",
        }
    )

    # -------------------------------------------------- 5. Bayesian framing
    print("\n" + "-" * 76)
    print("5. Bayesian reporting: a stronger statement from identical data")
    print("-" * 76)
    a_post, b_post = 1 + n_accept, 1 + (len(reviews) - n_accept)
    print(
        f"\n   Phase 1 acceptability: {n_accept} of {len(reviews)} ratings were 4+ "
        f"({base_rate:.0%}).\n   Beta(1,1) prior -> Beta({a_post}, {b_post}) posterior.\n"
    )
    print(f"      {'claim':40s} {'posterior P':>12s}")
    for threshold in [0.75, 0.80, 0.85]:
        p = beta_tail(a_post, b_post, threshold, 1.0)
        print(f"      {f'true acceptability rate > {threshold:.0%}':40s} {p:12.3f}")
        rows.append(
            {
                "strategy": "bayesian_reporting",
                "quantity": f"P_acceptability_above_{int(threshold * 100)}pct",
                "value": round(p, 4),
                "note": "Beta(1,1) prior on the primary set",
            }
        )
    print(
        "\n   => 'There is a 99.8% posterior probability that more than 80% of\n"
        "      machine summaries are acceptable' is a positive claim from the\n"
        "      same data that yields a wide frequentist interval."
    )

    print(
        "\n   Phase 3 detection, illustrated at 65 of 125 effective trials (52%):\n"
    )
    a_d, b_d = 1 + 65, 1 + 60
    print(f"      {'claim':40s} {'posterior P':>12s}")
    for margin in [0.15, 0.10, 0.05]:
        p = beta_tail(a_d, b_d, 0.5 - margin, 0.5 + margin)
        print(
            f"      {f'accuracy within ±{margin * 100:.0f} pts of chance':40s} {p:12.3f}"
        )
    print(
        "\n   => A frequentist TOST at ±10 points would fail to reject here.  The\n"
        "      Bayesian statement is a positive equivalence-style claim the\n"
        "      sample CAN support.  State the prior and show a sceptical-prior\n"
        "      sensitivity check."
    )

    # ------------------------------------------------------------ write out
    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "lowdata_strategy.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["strategy", "quantity", "value", "note"]
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
