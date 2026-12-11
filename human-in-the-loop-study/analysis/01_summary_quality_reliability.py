#!/usr/bin/env python3
"""Reliability of the summary-quality ratings, and of alternative scale collapses.

Answers three questions:
  1. How reliable is the 1-5 overall score, and each of its three dimensions?
  2. Where on the scale do raters actually agree?  Tested cut by cut.
  3. Does a 3-level not-acceptable / acceptable / excellent scale work?

Writes ../results/summary_quality_reliability.csv and prints a report.
"""

from __future__ import annotations

import collections
import csv
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import (  # noqa: E402
    D_NOMINAL,
    ac1,
    bootstrap_ci,
    icc1,
    kripp,
    ordinal_metric,
    pearson,
    spearman_brown_raters_needed,
    variance_split,
)
from load import DIMENSIONS, load_reviews, multi_rated, review_units  # noqa: E402

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "results")

# The overall-quality scale as presented in the review UI
# (site/public/app.js, renderOverallQualityForm).
SCALE_LABELS = {
    1: "Unusable",
    2: "Poor",
    3: "Adequate",
    4: "Good",
    5: "Excellent",
}

# Candidate collapses of the 1-5 scale.  'NAE' is the three-level scheme the
# project lead proposed: not acceptable (1-3) / acceptable (4) / excellent (5).
COLLAPSES = {
    "raw_5_point": (lambda v: int(v), [1, 2, 3, 4, 5]),
    "NAE_3_level_123_4_5": (
        lambda v: 0 if v <= 3 else (1 if v == 4 else 2),
        [0, 1, 2],
    ),
    "binary_acceptable_ge4": (lambda v: 1 if v >= 4 else 0, [0, 1]),
    "binary_excellent_eq5": (lambda v: 1 if v >= 5 else 0, [0, 1]),
    "three_level_12_34_5": (
        lambda v: 0 if v <= 2 else (1 if v <= 4 else 2),
        [0, 1, 2],
    ),
    "four_level_12_3_4_5": (
        lambda v: 0 if v <= 2 else (1 if v == 3 else (2 if v == 4 else 3)),
        [0, 1, 2, 3],
    ),
}


def alpha_ordinal(units):
    flat = [v for u in units for v in u]
    return kripp(units, ordinal_metric(flat))[0]


def main():
    reviews = load_reviews()
    rows = []

    print("=" * 74)
    print("SUMMARY QUALITY -- scale, distribution, reliability")
    print("=" * 74)

    scores = [r["overall"] for r in reviews]
    raters = {r["rater"] for r in reviews}
    articles = {r["article"] for r in reviews}
    print(
        f"\n{len(reviews)} human reviews / {len(raters)} raters / "
        f"{len(articles)} articles"
    )
    print(
        f"mean {statistics.mean(scores):.2f}  median {statistics.median(scores)}  "
        f"sd {statistics.pstdev(scores):.2f}"
    )
    dist = collections.Counter(int(v) for v in scores)
    print("\nthe scale is a 1-5 ordinal rubric with named levels:")
    for s in range(1, 6):
        n = dist.get(s, 0)
        bar = "#" * round(40 * n / len(scores))
        print(
            f"   {s} {SCALE_LABELS[s]:<10s} n={n:3d} "
            f"{n / len(scores):5.1%} {bar}"
        )
    print(
        f"\n   ceiling: {sum(dist.get(s, 0) for s in (4, 5)) / len(scores):.0%} "
        "of all ratings are 4 or 5"
    )

    coverage = collections.Counter(
        len(v) for v in review_units(reviews).values()
    )
    print(f"\n   raters per article: {dict(sorted(coverage.items()))}")
    print(
        f"   articles usable for reliability (>=2 raters): "
        f"{sum(n for k, n in coverage.items() if k >= 2)}"
    )

    # ---------------------------------------------------------------- overall
    print("\n" + "-" * 74)
    print("Reliability of the raw 1-5 scores")
    print("-" * 74)
    print(
        f"{'target':10s} {'units':>5s} {'rtgs':>5s} {'a_ord':>7s} "
        f"{'95% CI':>15s} {'ICC(1)':>7s} {'ICC(1,k)':>8s} {'btwn var':>8s}"
    )
    for field in ["overall"] + DIMENSIONS:
        units = multi_rated(review_units(reviews, field))
        flat = [v for u in units for v in u]
        a_ord, n_units, n_ratings = kripp(units, ordinal_metric(flat))
        lo, hi = bootstrap_ci(units, alpha_ordinal, n_boot=1500)
        icc = icc1(units)
        rows.append(
            {
                "target": field,
                "scheme": "raw_5_point",
                "measure": "krippendorff_alpha_ordinal",
                "value": round(a_ord, 4),
                "ci_low": round(lo, 4),
                "ci_high": round(hi, 4),
                "n_units": n_units,
                "n_ratings": n_ratings,
            }
        )
        rows.append(
            {
                "target": field,
                "scheme": "raw_5_point",
                "measure": "icc1_single_rater",
                "value": round(icc["icc1"], 4),
                "ci_low": "",
                "ci_high": "",
                "n_units": n_units,
                "n_ratings": n_ratings,
            }
        )
        print(
            f"{field:10s} {n_units:5d} {n_ratings:5d} {a_ord:7.3f} "
            f"[{lo:6.2f},{hi:6.2f}] {icc['icc1']:7.3f} {icc['icc1k']:8.3f} "
            f"{variance_split(units):8.2f}"
        )

    print(
        "\n   A negative coefficient means two raters on the SAME summary agree\n"
        "   less than two raters on randomly chosen different summaries."
    )

    units_overall = multi_rated(review_units(reviews))
    icc = icc1(units_overall)
    for target in (0.70, 0.80):
        needed = spearman_brown_raters_needed(icc["icc1"], target)
        print(
            f"   Spearman-Brown: reaching reliability {target:.2f} on the raw "
            f"scale needs ~{needed:.0f} raters per article"
        )

    # dimension collinearity -- are the three dimensions separate constructs?
    paired = [r for r in reviews if len(r["dims"]) == 3]
    print(f"\n   dimension collinearity (n={len(paired)} reviews with all three):")
    for a, b in [
        ("accuracy", "coverage"),
        ("accuracy", "clarity"),
        ("coverage", "clarity"),
    ]:
        r = pearson([x["dims"][a] for x in paired], [x["dims"][b] for x in paired])
        print(f"      r({a}, {b}) = {r:.3f}")
    identical = sum(1 for x in paired if len(set(x["dims"].values())) == 1)
    print(
        f"      all three identical in {identical}/{len(paired)} "
        f"({identical / len(paired):.0%}) of reviews"
    )

    # --------------------------------------------------- where raters agree
    print("\n" + "-" * 74)
    print("Where on the scale do raters agree?  One binary cut at a time")
    print("-" * 74)
    print(
        f"{'cut':26s} {'Pa':>5s} {'Pe':>5s} {'AC1':>7s} {'95% CI':>15s} "
        f"{'alpha':>7s} {'base':>6s}"
    )
    for cut in (1.5, 2.5, 3.5, 4.5):
        units = multi_rated(
            review_units(reviews, transform=lambda v, c=cut: 1 if v >= c else 0)
        )
        coefficient, pa, pe, _ = ac1(units, [0, 1])
        lo, hi = bootstrap_ci(units, lambda s: ac1(s, [0, 1])[0], n_boot=2000)
        alpha = kripp(units, D_NOMINAL)[0]
        base = sum(v for u in units for v in u) / sum(len(u) for u in units)
        label = f"{int(cut - 0.5)} and below vs {int(cut + 0.5)}+"
        rows.append(
            {
                "target": "overall",
                "scheme": f"binary_cut_ge{cut}",
                "measure": "gwet_ac1",
                "value": round(coefficient, 4),
                "ci_low": round(lo, 4),
                "ci_high": round(hi, 4),
                "n_units": len(units),
                "n_ratings": sum(len(u) for u in units),
            }
        )
        print(
            f"{label:26s} {pa:5.2f} {pe:5.2f} {coefficient:7.3f} "
            f"[{lo:6.2f},{hi:6.2f}] {alpha:7.3f} {base:6.0%}"
        )
    print(
        "\n   Pa = observed agreement, Pe = chance agreement, base = share of\n"
        "   ratings on the upper side of the cut.  Where Pe is high the alpha\n"
        "   coefficient collapses by construction; AC1 is the honest statistic."
    )

    # ------------------------------------------------------ scale collapses
    print("\n" + "-" * 74)
    print("Does a collapsed scale work better?")
    print("-" * 74)
    print(
        f"{'scheme':24s} {'levels':>6s} {'a_nom':>7s} {'a_ord':>7s} "
        f"{'AC1':>7s} {'95% CI':>15s} {'Pa':>5s}"
    )
    for name, (transform, categories) in COLLAPSES.items():
        units = multi_rated(review_units(reviews, transform=transform))
        flat = [v for u in units for v in u]
        present = sorted(set(flat))
        a_nom = kripp(units, D_NOMINAL)[0]
        a_ord = alpha_ordinal(units) if len(present) > 2 else a_nom
        coefficient, pa, pe, _ = ac1(units, present)
        lo, hi = bootstrap_ci(units, lambda s: ac1(s, present)[0], n_boot=2000)
        rows.append(
            {
                "target": "overall",
                "scheme": name,
                "measure": "gwet_ac1",
                "value": round(coefficient, 4),
                "ci_low": round(lo, 4),
                "ci_high": round(hi, 4),
                "n_units": len(units),
                "n_ratings": sum(len(u) for u in units),
            }
        )
        rows.append(
            {
                "target": "overall",
                "scheme": name,
                "measure": "krippendorff_alpha_ordinal",
                "value": round(a_ord, 4),
                "ci_low": "",
                "ci_high": "",
                "n_units": len(units),
                "n_ratings": sum(len(u) for u in units),
            }
        )
        print(
            f"{name:24s} {len(present):6d} {a_nom:7.3f} {a_ord:7.3f} "
            f"{coefficient:7.3f} [{lo:6.2f},{hi:6.2f}] {pa:5.2f}"
        )

    # the NAE scheme in detail, since it is the one under consideration
    print("\n   The 3-level not-acceptable / acceptable / excellent scheme:")
    units = multi_rated(
        review_units(
            reviews, transform=lambda v: 0 if v <= 3 else (1 if v == 4 else 2)
        )
    )
    names = {0: "NotAcceptable", 1: "Acceptable", 2: "Excellent"}
    pairs = collections.Counter()
    for u in units:
        for a, b in __import__("itertools").combinations(sorted(u), 2):
            pairs[(a, b)] += 1
    total = sum(pairs.values())
    agreed = sum(n for (a, b), n in pairs.items() if a == b)
    adjacent = sum(n for (a, b), n in pairs.items() if abs(a - b) == 1)
    for (a, b), n in sorted(pairs.items()):
        print(f"      {names[a]:<14s} / {names[b]:<14s} {n:3d}  {n / total:5.0%}")
    print(f"      same level: {agreed / total:.0%}")
    print(f"      off by one: {adjacent / total:.0%}")
    print(f"      off by two: {1 - agreed / total - adjacent / total:.0%}")

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "summary_quality_reliability.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "target",
                "scheme",
                "measure",
                "value",
                "ci_low",
                "ci_high",
                "n_units",
                "n_ratings",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
