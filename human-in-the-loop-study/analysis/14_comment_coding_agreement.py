#!/usr/bin/env python3
"""Inter-coder agreement on the reviewer-comment themes.

The 117 theme assignments in `data/clean/comment_themes.csv` were made by one
coder.  Single-coder categories are not evidence: nothing shows that
`inflation_false_scholarliness` meant the same thing on the fiftieth comment as
on the first.  That is the last unmeasured error term in the analysis, and it
matters because those themes carry 31 problem cases the numeric scores miss.

This computes agreement between the first pass and an independent second pass.

    python3 14_comment_coding_agreement.py

WHY PER-THEME AND NOT ONE HEADLINE NUMBER

Multi-label coding has no single meaningful kappa: a comment can carry several
themes, so "did the coders agree" is really sixteen separate yes/no questions.
Reported here as per-theme presence/absence agreement, which is what a reviewer
will ask for, plus Jaccard overlap on the full label sets as a summary of how
similarly the two coders carved up each comment.

A theme used fewer than ~5 times cannot have a stable coefficient; those are
reported with their counts and marked rather than given a number that looks
authoritative.
"""

from __future__ import annotations

import collections
import csv
import glob
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import ac1  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
WORK = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "comment_double_coding")
RESULTS = os.path.join(REPO, "human-in-the-loop-study", "output", "results")

MIN_FOR_COEFFICIENT = 5


def load_first_pass():
    """article+rater -> set of themes, from the committed coding."""
    path = os.path.join(REPO, "human-in-the-loop-study", "data", "clean", "comment_themes.csv")
    themes = collections.defaultdict(set)
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            themes[(row["article_id"], row["rater_id"])].add(row["theme"])
    return themes


def load_second_pass():
    """coding_id -> set of themes, plus the id key to map back."""
    candidates = sorted(glob.glob(os.path.join(WORK, "coder2_*.csv")))
    if not candidates:
        sys.exit("no coder2_*.csv found -- run 13_double_code_comments.py first")
    path = candidates[-1]

    key = {}
    with open(os.path.join(WORK, "coding_key.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            key[row["coding_id"]] = (row["article_id"], row["rater_id"])

    second = {}
    errors = 0
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("error"):
                errors += 1
                continue
            unit = key.get(row["coding_id"])
            if not unit:
                continue
            labels = {t for t in (row["themes"] or "").split("|") if t}
            second[unit] = labels
    return second, os.path.basename(path), errors


def main():
    first = load_first_pass()
    second, source, errors = load_second_pass()

    shared = sorted(set(first) & set(second))
    print("=" * 78)
    print("INTER-CODER AGREEMENT ON COMMENT THEMES")
    print("=" * 78)
    print(f"\nsecond pass: {source}")
    print(f"comments coded by both: {len(shared)}")
    if errors:
        print(f"second-pass failures excluded: {errors}")

    if not shared:
        sys.exit("no overlap between the two passes")

    all_themes = sorted({t for u in shared for t in first[u] | second[u]})

    # Jaccard overlap per comment: how similarly did they carve up this comment
    jaccards = []
    exact = 0
    for unit in shared:
        a, b = first[unit], second[unit]
        union = a | b
        jaccards.append(len(a & b) / len(union) if union else 1.0)
        if a == b:
            exact += 1

    print(
        f"""
LABEL-SET OVERLAP (how similarly the two coders carved up each comment)
   mean Jaccard      {statistics.mean(jaccards):.3f}
   median Jaccard    {statistics.median(jaccards):.3f}
   identical sets    {exact}/{len(shared)} ({exact / len(shared):.0%})
   zero overlap      {sum(1 for j in jaccards if j == 0)}/{len(shared)}"""
    )

    print("\nPER-THEME AGREEMENT (presence/absence across all comments)\n")
    print(
        f"   {'theme':40s} {'c1':>4s} {'c2':>4s} {'both':>5s} "
        f"{'AC1':>7s} {'raw':>7s}"
    )

    rows = []
    for theme in all_themes:
        units = [
            [1 if theme in first[u] else 0, 1 if theme in second[u] else 0]
            for u in shared
        ]
        n1 = sum(u[0] for u in units)
        n2 = sum(u[1] for u in units)
        both = sum(1 for u in units if u[0] and u[1])
        coefficient, pa, _, _ = ac1(units, [0, 1])
        rare = max(n1, n2) < MIN_FOR_COEFFICIENT
        label = "  (rare)" if rare else ""
        print(
            f"   {theme:40s} {n1:4d} {n2:4d} {both:5d} "
            f"{coefficient:7.3f} {pa:6.0%}{label}"
        )
        rows.append(
            {
                "theme": theme,
                "coder1_n": n1,
                "coder2_n": n2,
                "both_n": both,
                "ac1": round(coefficient, 4),
                "raw_agreement": round(pa, 4),
                "too_rare_for_coefficient": int(rare),
            }
        )

    common = [r for r in rows if not r["too_rare_for_coefficient"]]
    if common:
        print(
            f"""
   Across the {len(common)} themes used often enough to support a coefficient:
      mean AC1   {statistics.mean([r['ac1'] for r in common]):.3f}
      min AC1    {min(r['ac1'] for r in common):.3f}  ({min(common, key=lambda r: r['ac1'])['theme']})
      max AC1    {max(r['ac1'] for r in common):.3f}  ({max(common, key=lambda r: r['ac1'])['theme']})"""
        )

    # the decisive question: does the negative/positive split survive?
    NEGATIVE = {
        "inflation_false_scholarliness",
        "resource_list_genre_mismatch",
        "omission_missing_content",
        "overstatement_of_claims",
        "verbosity_length",
        "citation_metadata_not_summary",
        "source_defect_truncated_or_untouched",
        "factual_error_numbers",
        "attribution_authorship_error",
        "formatting_latex_artifacts",
        "language_barrier",
    }
    units = [
        [
            1 if first[u] & NEGATIVE else 0,
            1 if second[u] & NEGATIVE else 0,
        ]
        for u in shared
    ]
    coefficient, pa, _, n = ac1(units, [0, 1])
    print(
        f"""
ANY-NEGATIVE-THEME AGREEMENT -- the label the analysis actually uses
   AC1 {coefficient:.3f}, raw agreement {pa:.0%} (n={n})

   This is the one that matters. The 31 extra problem cases the comments
   surface all rest on "does this comment describe a defect", not on which
   specific defect label was chosen."""
    )
    rows.append(
        {
            "theme": "ANY_NEGATIVE",
            "coder1_n": sum(u[0] for u in units),
            "coder2_n": sum(u[1] for u in units),
            "both_n": sum(1 for u in units if u[0] and u[1]),
            "ac1": round(coefficient, 4),
            "raw_agreement": round(pa, 4),
            "too_rare_for_coefficient": 0,
        }
    )

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "comment_coding_agreement.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {out}")

    print(
        """
CAVEAT, stated plainly: the second coder here is a MODEL, not a person. This
establishes whether the codebook is applicable and where it is ambiguous; it is
not a substitute for a human second coder, which remains the standard for
publication. Its value is narrowing what a human needs to adjudicate: the
themes with low agreement below are where the codebook is underspecified."""
    )


if __name__ == "__main__":
    main()
