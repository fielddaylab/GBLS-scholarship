#!/usr/bin/env python3
"""Reliability of the taxonomy facets, and the AI coder measured against humans.

Answers:
  1. How reliable is each of the eight facets?
  2. Is multi-select the cause of the low facets, or is the disagreement
     conceptual?  Tested by collapsing each facet to a single label.
  3. Is the AI coder interchangeable with a human coder, facet by facet?

Writes ../results/taxonomy_reliability.csv and prints a report.
"""

from __future__ import annotations

import collections
import csv
import itertools
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import D_JACCARD, D_NOMINAL, ac1, bootstrap_ci, kripp  # noqa: E402
from load import (  # noqa: E402
    SHARED_FACETS,
    ai_codes_by_article,
    coding_units,
    load_codings,
    multi_rated,
)

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "results")

# Conventional reading of chance-corrected agreement (Landis & Koch bands,
# applied to alpha with the usual caution).
def band(value):
    if value != value:
        return "n/a"
    if value < 0.20:
        return "poor"
    if value < 0.40:
        return "fair"
    if value < 0.60:
        return "moderate"
    if value < 0.80:
        return "substantial"
    return "almost perfect"


def main():
    codings = load_codings()
    rows = []

    print("=" * 78)
    print("TAXONOMY -- facet reliability among human coders")
    print("=" * 78)
    print(
        f"\n{len(codings)} human codings / "
        f"{len({c['rater'] for c in codings})} coders / "
        f"{len({c['article'] for c in codings})} articles"
    )
    coverage = collections.Counter(
        collections.Counter(c["article"] for c in codings).values()
    )
    print(f"coders per article: {dict(sorted(coverage.items()))}")

    print(
        f"\n{'facet':24s} {'units':>5s} {'a_set':>7s} {'95% CI':>15s} "
        f"{'a_nom':>7s} {'AC1':>7s} {'exact':>6s} {'ovlp':>6s} {'sel':>5s}  band"
    )
    for facet in SHARED_FACETS:
        units = multi_rated(coding_units(codings, facet))
        flat = [v for u in units for v in u]

        a_set, n_units, n_ratings = kripp(units, D_JACCARD)
        lo, hi = bootstrap_ci(units, lambda s: kripp(s, D_JACCARD)[0], n_boot=1500)
        a_nom = kripp(units, D_NOMINAL)[0]
        coefficient, _, _, _ = ac1(units, sorted(set(flat)))

        exact = statistics.mean([1 if len(set(u)) == 1 else 0 for u in units])
        overlap = statistics.mean(
            [
                1
                if all(set(a) & set(b) for a, b in itertools.combinations(u, 2))
                else 0
                for u in units
            ]
        )
        mean_sel = statistics.mean([len(v) for v in flat])

        for measure, value in [
            ("krippendorff_alpha_setdist", a_set),
            ("krippendorff_alpha_nominal", a_nom),
            ("gwet_ac1", coefficient),
        ]:
            rows.append(
                {
                    "facet": facet,
                    "comparison": "human_vs_human",
                    "measure": measure,
                    "value": round(value, 4),
                    "ci_low": round(lo, 4) if measure.endswith("setdist") else "",
                    "ci_high": round(hi, 4) if measure.endswith("setdist") else "",
                    "n_units": n_units,
                    "n_ratings": n_ratings,
                }
            )

        print(
            f"{facet:24s} {n_units:5d} {a_set:7.3f} [{lo:6.2f},{hi:6.2f}] "
            f"{a_nom:7.3f} {coefficient:7.3f} {exact:6.0%} {overlap:6.0%} "
            f"{mean_sel:5.2f}  {band(a_set)}"
        )

    pooled = []
    for facet in SHARED_FACETS:
        pooled.extend(multi_rated(coding_units(codings, facet)))
    print(
        f"\npooled across all eight facets: a_set="
        f"{kripp(pooled, D_JACCARD)[0]:.3f}  "
        f"a_nom={kripp(pooled, D_NOMINAL)[0]:.3f}  units={len(pooled)}"
    )
    print(
        "\n   a_set credits partial overlap between multi-select answers;\n"
        "   a_nom demands an identical set.  exact = share of articles where\n"
        "   every coder picked the identical set, ovlp = share where every\n"
        "   pair shared at least one value, sel = mean selections per coding."
    )

    # ------------------------------------------- is multi-select the problem?
    print("\n" + "-" * 78)
    print("Is multi-select the cause?  Same facets collapsed to a single label")
    print("-" * 78)
    print(f"{'facet':24s} {'a_set (multi)':>14s} {'a_nom (single)':>15s} {'change':>8s}")
    for facet in SHARED_FACETS:
        multi = kripp(multi_rated(coding_units(codings, facet)), D_JACCARD)[0]
        single = kripp(
            multi_rated(coding_units(codings, facet, as_set=False)), D_NOMINAL
        )[0]
        rows.append(
            {
                "facet": facet,
                "comparison": "human_vs_human_single_label",
                "measure": "krippendorff_alpha_nominal",
                "value": round(single, 4),
                "ci_low": "",
                "ci_high": "",
                "n_units": len(
                    multi_rated(coding_units(codings, facet, as_set=False))
                ),
                "n_ratings": "",
            }
        )
        print(
            f"{facet:24s} {multi:14.3f} {single:15.3f} {single - multi:+8.3f}"
        )
    print(
        "\n   If forcing a single choice barely moves the coefficient, the\n"
        "   disagreement is conceptual -- coders read the facet's meaning\n"
        "   differently -- and a select-one widget will not fix it."
    )

    # ---------------------------------------------------- the AI as a coder
    print("\n" + "-" * 78)
    print("The AI coder measured against the humans")
    print("-" * 78)
    print(
        f"{'facet':24s} {'humans':>8s} {'+AI':>8s} {'AI vs human':>12s} "
        f"{'verdict':>22s}"
    )
    for facet in SHARED_FACETS:
        human_units = coding_units(codings, facet)
        ai_codes = ai_codes_by_article(facet)

        humans_only = kripp(multi_rated(human_units), D_JACCARD)[0]

        with_ai = {a: list(v) for a, v in human_units.items()}
        for article, values in ai_codes.items():
            if article in with_ai:
                with_ai[article].append(values)
        including_ai = kripp(multi_rated(with_ai), D_JACCARD)[0]

        cross = [
            [tuple(sorted(c["codes"][facet])), ai_codes[c["article"]]]
            for c in codings
            if c["codes"].get(facet) and c["article"] in ai_codes
        ]
        ai_vs_human = kripp(cross, D_JACCARD)[0]

        rows.append(
            {
                "facet": facet,
                "comparison": "ai_vs_human",
                "measure": "krippendorff_alpha_setdist",
                "value": round(ai_vs_human, 4),
                "ci_low": "",
                "ci_high": "",
                "n_units": len(cross),
                "n_ratings": 2 * len(cross),
            }
        )
        rows.append(
            {
                "facet": facet,
                "comparison": "humans_plus_ai",
                "measure": "krippendorff_alpha_setdist",
                "value": round(including_ai, 4),
                "ci_low": "",
                "ci_high": "",
                "n_units": len(multi_rated(with_ai)),
                "n_ratings": "",
            }
        )

        drop = ai_vs_human - humans_only
        verdict = (
            "interchangeable"
            if drop > -0.08
            else ("degraded" if drop > -0.15 else "NOT usable")
        )
        print(
            f"{facet:24s} {humans_only:8.3f} {including_ai:8.3f} "
            f"{ai_vs_human:12.3f} {verdict:>22s}"
        )
    print(
        "\n   'humans' is the human-only baseline, '+AI' adds the AI as one more\n"
        "   coder, 'AI vs human' uses only AI-human pairs.  A facet where the\n"
        "   AI-human figure sits inside the human-human range means the model\n"
        "   disagrees with humans no more than humans disagree with each other."
    )

    # ------------------------------------------- where the AI differs, and how
    print("\n   systematic AI-human differences (top confusions per facet):")
    for facet in ["Audience", "Library_Context", "Evidence_Type"]:
        ai_codes = ai_codes_by_article(facet)
        confusion = collections.Counter()
        for c in codings:
            human = c["codes"].get(facet)
            if not human or c["article"] not in ai_codes:
                continue
            human_set = tuple(sorted(human))
            ai_set = ai_codes[c["article"]]
            if human_set != ai_set:
                confusion[(",".join(ai_set), ",".join(human_set))] += 1
        print(f"\n   {facet}:")
        for (ai_value, human_value), n in confusion.most_common(3):
            print(f"      AI={ai_value}")
            print(f"      human={human_value}   x{n}")

    # --------------------------------------------------- had_issues validity
    print("\n" + "-" * 78)
    print("Does the coder's had_issues flag predict a low summary score?")
    print("-" * 78)
    from load import load_reviews  # noqa: E402

    review_lookup = {
        (r["rater"], r["article"]): r["overall"] for r in load_reviews()
    }
    flagged, clean = [], []
    for c in codings:
        score = review_lookup.get((c["rater"], c["article"]))
        if score is None:
            continue
        (flagged if c["had_issues"] else clean).append(score)
    print(
        f"   flagged had_issues: n={len(flagged):3d} "
        f"mean summary score={statistics.mean(flagged):.2f}"
    )
    print(
        f"   not flagged:        n={len(clean):3d} "
        f"mean summary score={statistics.mean(clean):.2f}"
    )
    rows.append(
        {
            "facet": "had_issues",
            "comparison": "flag_vs_summary_score",
            "measure": "mean_score_difference",
            "value": round(statistics.mean(clean) - statistics.mean(flagged), 4),
            "ci_low": "",
            "ci_high": "",
            "n_units": len(flagged) + len(clean),
            "n_ratings": "",
        }
    )

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "taxonomy_reliability.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "facet",
                "comparison",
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
