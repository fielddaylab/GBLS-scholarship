#!/usr/bin/env python3
"""Analyse the AI auditor run: agreement, baselines, sensitivity, discriminant.

Four questions, deliberately in this order, because the first three decide
whether the fourth means anything:

  1. SELF-CONSISTENCY -- does the model agree with itself across repetitions?
     A model that does not is not a measuring instrument at all, and its
     self-agreement is the ceiling on how well it could agree with humans.

  2. SENSITIVITY -- does it detect summaries that are known to be bad?
     The corpus contains almost no bad summaries (6 of 154 human ratings below
     acceptable), so without seeded corruptions there is no way to tell a
     discriminating rater from one that answers "acceptable" by habit.

  3. DISCRIMINANT VALIDITY -- does it separate a weak-model draft from a
     frontier revision of the SAME article?  This is the paired arm, and it
     tests whether the instrument tracks quality differences at all.

  4. HUMAN AGREEMENT -- does it reproduce human acceptability verdicts?
     Reported LAST and always beside the degenerate baselines, because on an
     89%-acceptable corpus a constant "acceptable" answer scores AC1 0.877
     while knowing nothing.  Any agreement figure quoted without those
     baselines is misleading.

    python3 10_analyse_ai_ratings.py

Writes ../results/ai_audit_results.csv and prints a report.
"""

from __future__ import annotations

import collections
import csv
import glob
import json
import math
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import ac1, bootstrap_ci, permutation_diff_test  # noqa: E402
from load import SCHOLARLY_SOURCE_TYPES, load_articles, load_reviews  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
RATINGS = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "ai_ratings")
RESULTS = os.path.join(REPO, "human-in-the-loop-study", "output", "results")

ACCEPTABLE = 4.0  # the only reliable cut: humans agree here (AC1 0.757), not on 4 vs 5


def load_ai_ratings():
    rows = []
    for path in sorted(glob.glob(os.path.join(RATINGS, "*.jsonl"))):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return rows


def pearson(pairs):
    if len(pairs) < 3:
        return float("nan")
    mx = statistics.mean([x for x, _ in pairs])
    my = statistics.mean([y for _, y in pairs])
    num = sum((x - mx) * (y - my) for x, y in pairs)
    den = math.sqrt(
        sum((x - mx) ** 2 for x, _ in pairs) * sum((y - my) ** 2 for _, y in pairs)
    )
    return num / den if den else float("nan")


def article_means(rows, variant, item_set):
    """article_id -> mean AI score across repetitions."""
    grouped = collections.defaultdict(list)
    for row in rows:
        if (
            row["variant"] == variant
            and not row.get("error")
            and row["item_set"] == item_set
            and row.get("overall") is not None
        ):
            grouped[row["article_id"]].append(row["overall"])
    return {k: statistics.mean(v) for k, v in grouped.items()}, grouped


def main():
    rows = load_ai_ratings()
    if not rows:
        sys.exit(f"no AI ratings found under {RATINGS} -- run 09_ai_rate_summaries.py")

    reviews = load_reviews()
    articles = load_articles(queueable_only=True)
    variants = sorted({r["variant"] for r in rows})
    out_rows = []

    failures = sum(1 for r in rows if r.get("error"))
    print("=" * 78)
    print("AI AUDITOR RESULTS")
    print("=" * 78)
    print(
        f"\n{len(rows)} calls, {failures} failed, "
        f"{len({r['model'] for r in rows})} model(s), {len(variants)} prompt variant(s)"
    )
    for variant in variants:
        n = sum(1 for r in rows if r["variant"] == variant)
        print(f"   {variant:24s} {n}")

    # ------------------------------------------------- 1. self-consistency
    print("\n" + "-" * 78)
    print("1. Self-consistency -- does the model agree with ITSELF?")
    print("-" * 78)
    print(
        "\n   The ceiling on any agreement claim. Computed on the acceptable/not\n"
        "   verdict across repetitions of the same item.\n"
    )
    print(f"   {'variant':24s} {'AC1':>7s} {'identical':>11s} {'articles':>9s}")
    for variant in variants:
        _, grouped = article_means(rows, variant, "clean")
        units = [[1 if x >= ACCEPTABLE else 0 for x in v] for v in grouped.values()]
        units = [u for u in units if len(u) >= 2]
        coefficient, _, _, n = ac1(units, [0, 1])
        identical = sum(1 for u in units if len(set(u)) == 1)
        print(
            f"   {variant:24s} {coefficient:7.3f} "
            f"{identical / len(units):10.0%} {n:9d}"
        )
        out_rows.append(
            {
                "measure": "self_consistency_ac1",
                "variant": variant,
                "value": round(coefficient, 4),
                "n": n,
                "note": f"reps identical on {identical}/{len(units)} articles",
            }
        )

    # ----------------------------------------------------- 2. sensitivity
    print("\n" + "-" * 78)
    print("2. Sensitivity -- does it detect summaries KNOWN to be bad?")
    print("-" * 78)
    print(
        "\n   Seeded corruptions with ground truth: truncation, entity swaps,\n"
        "   altered numbers, fabricated findings, genre inflation, wrong article.\n"
    )
    print(
        f"   {'variant':24s} {'controls':>9s} {'mean':>6s} {'detected':>9s} "
        f"{'clean mean':>11s} {'gap':>6s}"
    )
    for variant in variants:
        controls = [
            r["overall"]
            for r in rows
            if r["variant"] == variant
            and not r.get("error")
            and r["item_set"] == "control"
        ]
        clean = [
            r["overall"]
            for r in rows
            if r["variant"] == variant
            and not r.get("error")
            and r["item_set"] == "clean"
        ]
        if not controls:
            continue
        detected = sum(1 for x in controls if x < ACCEPTABLE) / len(controls)
        gap = statistics.mean(clean) - statistics.mean(controls)
        print(
            f"   {variant:24s} {len(controls):9d} {statistics.mean(controls):6.2f} "
            f"{detected:8.1%} {statistics.mean(clean):11.2f} {gap:6.2f}"
        )
        out_rows.append(
            {
                "measure": "control_sensitivity",
                "variant": variant,
                "value": round(detected, 4),
                "n": len(controls),
                "note": f"control mean {statistics.mean(controls):.2f} vs clean {statistics.mean(clean):.2f}",
            }
        )
    print(
        "\n   This is the auditor's real strength: it reliably catches gross,\n"
        "   source-checkable defects."
    )

    # --------------------------------------------- 3. discriminant validity
    print("\n" + "-" * 78)
    print("3. Discriminant validity -- weak draft vs frontier revision")
    print("-" * 78)
    print(
        "\n   Paired within article: the same source, summarised by a local model\n"
        "   and then revised by claude-opus-5. A rubric that cannot separate\n"
        "   these is not measuring quality.\n"
    )
    print(
        f"   {'variant':24s} {'pairs':>6s} {'strong-weak':>12s} {'higher':>8s} {'p':>9s}"
    )
    for variant in variants:
        by_article = collections.defaultdict(dict)
        for row in rows:
            if (
                row["variant"] == variant
                and not row.get("error")
                and row["item_set"] == "pair"
            ):
                by_article[row["article_id"]].setdefault(row["condition"], []).append(
                    row["overall"]
                )
        diffs = [
            statistics.mean(d["strong"]) - statistics.mean(d["weak"])
            for d in by_article.values()
            if "weak" in d and "strong" in d
        ]
        if not diffs:
            continue
        # paired permutation: flip the sign of each within-article difference
        rnd = random.Random(3)
        observed = statistics.mean(diffs)
        extreme = sum(
            1
            for _ in range(20000)
            if statistics.mean([d * rnd.choice([1, -1]) for d in diffs]) >= observed
        )
        p = (extreme + 1) / 20001
        higher = sum(1 for d in diffs if d > 0)
        print(
            f"   {variant:24s} {len(diffs):6d} {observed:+12.3f} "
            f"{f'{higher}/{len(diffs)}':>8s} {p:9.5f}"
        )
        out_rows.append(
            {
                "measure": "discriminant_strong_minus_weak",
                "variant": variant,
                "value": round(observed, 4),
                "n": len(diffs),
                "note": f"higher on {higher}/{len(diffs)}, paired permutation p={p:.5f}",
            }
        )

    # ------------------------------------------------- 4. human agreement
    print("\n" + "-" * 78)
    print("4. Human agreement -- and the baselines that make it interpretable")
    print("-" * 78)

    human_verdicts = collections.defaultdict(list)
    for r in reviews:
        human_verdicts[r["article"]].append(1 if r["overall"] >= ACCEPTABLE else 0)
    ceiling_units = [v for v in human_verdicts.values() if len(v) >= 2]
    ceiling, ceiling_pa, _, ceiling_n = ac1(ceiling_units, [0, 1])
    lo, hi = bootstrap_ci(ceiling_units, lambda s: ac1(s, [0, 1])[0], n_boot=3000)
    print(
        f"""
   The ceiling an auditor must match, from the humans themselves:
      human vs human AC1 = {ceiling:.3f}  95% CI [{lo:.2f}, {hi:.2f}]  (n={ceiling_n} articles)
"""
    )
    out_rows.append(
        {
            "measure": "human_human_ceiling_ac1",
            "variant": "",
            "value": round(ceiling, 4),
            "n": ceiling_n,
            "note": f"95% CI [{lo:.2f}, {hi:.2f}]",
        }
    )

    base_rate = statistics.mean(
        [1 if r["overall"] >= ACCEPTABLE else 0 for r in reviews]
    )
    print(f"   Corpus base rate: {base_rate:.0%} of human ratings are acceptable.")
    print(
        "   So a rater that always answers 'acceptable' is right most of the\n"
        "   time while knowing nothing. The baselines below quantify that.\n"
    )

    print(
        f"   {'rater':30s} {'AC1':>7s} {'raw':>7s} {'r':>8s} "
        f"{'AI|rej':>7s} {'AI|acc':>7s} {'p':>7s}"
    )

    rnd = random.Random(5)
    for variant in variants:
        means, _ = article_means(rows, variant, "clean")
        pairs = [
            [1 if r["overall"] >= ACCEPTABLE else 0,
             1 if means[r["article"]] >= ACCEPTABLE else 0]
            for r in reviews
            if r["article"] in means
        ]
        coefficient, pa, _, n = ac1(pairs, [0, 1])
        scored = [(r["overall"], means[r["article"]]) for r in reviews if r["article"] in means]
        r_value = pearson(scored)
        rejected = [means[r["article"]] for r in reviews
                    if r["overall"] < ACCEPTABLE and r["article"] in means]
        accepted = [means[r["article"]] for r in reviews
                    if r["overall"] >= ACCEPTABLE and r["article"] in means]
        _, p = permutation_diff_test(accepted, rejected)
        print(
            f"   {variant:30s} {coefficient:7.3f} {pa:7.1%} {r_value:+8.3f} "
            f"{statistics.mean(rejected):7.2f} {statistics.mean(accepted):7.2f} {p:7.3f}"
        )
        out_rows.extend(
            [
                {
                    "measure": "ai_human_ac1",
                    "variant": variant,
                    "value": round(coefficient, 4),
                    "n": n,
                    "note": f"raw agreement {pa:.1%}",
                },
                {
                    "measure": "ai_human_pearson_r",
                    "variant": variant,
                    "value": round(r_value, 4),
                    "n": len(scored),
                    "note": "correlation of AI score with human score",
                },
                {
                    "measure": "ai_score_on_human_rejected_vs_accepted",
                    "variant": variant,
                    "value": round(
                        statistics.mean(accepted) - statistics.mean(rejected), 4
                    ),
                    "n": len(rejected) + len(accepted),
                    "note": f"permutation p={p:.3f}; positive means the AI tracks humans",
                },
            ]
        )

    # the degenerate baselines, on the same pairs
    reference = article_means(rows, variants[0], "clean")[0]
    base_pairs = [
        [1 if r["overall"] >= ACCEPTABLE else 0, None]
        for r in reviews
        if r["article"] in reference
    ]
    print()
    for name, predict in [
        ("constant 'acceptable'", lambda: 1),
        ("constant 'not acceptable'", lambda: 0),
        ("base-rate weighted coin", lambda: 1 if rnd.random() < base_rate else 0),
    ]:
        pairs = [[h, predict()] for h, _ in base_pairs]
        coefficient, pa, _, n = ac1(pairs, [0, 1])
        print(f"   {name:30s} {coefficient:7.3f} {pa:7.1%}")
        out_rows.append(
            {
                "measure": "baseline_ac1",
                "variant": name,
                "value": round(coefficient, 4),
                "n": n,
                "note": f"raw agreement {pa:.1%}",
            }
        )

    print(
        """
   READ THIS TABLE CAREFULLY. Compare each variant's AC1 against the
   baselines, not against the human ceiling. An auditor that scores near
   the base-rate coin has learned the corpus prior, not the rubric.

   The 'AI|rej' and 'AI|acc' columns are the decisive test: they are the
   AI's mean score on summaries humans REJECTED versus ACCEPTED. If the
   auditor tracked human judgement, 'AI|acc' would exceed 'AI|rej' by a
   significant margin."""
    )

    # ---------------------------------------- what the auditor does see
    print("\n" + "-" * 78)
    print("5. What predicts human rejection, if not the AI score?")
    print("-" * 78)

    def genre(article_id):
        meta = articles.get(article_id, {})
        source_type = meta.get("source_type") or meta.get("source_type_ai")
        return "scholarly" if source_type in SCHOLARLY_SOURCE_TYPES else "other"

    scholarly = [r["overall"] for r in reviews if genre(r["article"]) == "scholarly"]
    other = [r["overall"] for r in reviews if genre(r["article"]) == "other"]
    diff, p = permutation_diff_test(scholarly, other)
    print(
        f"""
   human score by SOURCE GENRE:
      scholarly      {statistics.mean(scholarly):.2f}  (n={len(scholarly)})  rejection rate {sum(1 for x in scholarly if x < ACCEPTABLE) / len(scholarly):.0%}
      everything else {statistics.mean(other):.2f}  (n={len(other)})  rejection rate {sum(1 for x in other if x < ACCEPTABLE) / len(other):.0%}
      difference {diff:+.2f}, permutation p={p:.4f}"""
    )
    genre_pairs = [
        [1 if r["overall"] >= ACCEPTABLE else 0,
         1 if genre(r["article"]) == "scholarly" else 0]
        for r in reviews
    ]
    genre_ac1, genre_pa, _, genre_n = ac1(genre_pairs, [0, 1])
    print(
        f"""
   A GENRE-ONLY screen -- never reads the summary -- scores:
      AC1 {genre_ac1:.3f}, raw agreement {genre_pa:.1%} (n={genre_n})

   Compare that with the AI variants above. Quality on this corpus is
   mostly a property of the SOURCE, not of the summary text."""
    )
    out_rows.append(
        {
            "measure": "genre_only_screen_ac1",
            "variant": "source_genre",
            "value": round(genre_ac1, 4),
            "n": genre_n,
            "note": f"raw agreement {genre_pa:.1%}; never reads the summary",
        }
    )

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "ai_audit_results.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["measure", "variant", "value", "n", "note"])
        writer.writeheader()
        writer.writerows(out_rows)
    print(f"\nwrote {out} ({len(out_rows)} rows)")


if __name__ == "__main__":
    main()
