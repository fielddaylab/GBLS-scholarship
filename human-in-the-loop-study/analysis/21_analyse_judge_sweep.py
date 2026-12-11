#!/usr/bin/env python3
"""Analyse the judge sweep against the pre-registered decision rule.

The rule was fixed in `results/OVERNIGHT_PLAN_2026-12-09.md` BEFORE any of this
data existed, so the conclusion cannot be selected after the fact:

  A judge CLEARS THE BAR only if all three hold on the primary label
  (score-or-comment problem, 38% positive):

    1. AC1 >= 0.55
    2. lower bootstrap CI bound > 0.470   (the genre-only screen)
    3. point-biserial r >= 0.25 at p < 0.05

Every coefficient is reported beside four comparators, because on a skewed
corpus agreement alone is uninformative:

    constant-yes, constant-no, base-rate coin, and the genre-only screen that
    never reads the summary (AC1 0.470).

    python3 21_analyse_judge_sweep.py

Writes results/judge_sweep_results.csv.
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

from irr import ac1, bootstrap_ci  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
SWEEP = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "judge_sweep")
RESULTS = os.path.join(REPO, "human-in-the-loop-study", "output", "results")

# pre-registered thresholds
AC1_FLOOR = 0.55
GENRE_SCREEN = 0.470
R_FLOOR = 0.25
P_CEILING = 0.05


def point_biserial(labels, values):
    """Correlation between a binary label and a continuous score."""
    pairs = [(x, y) for x, y in zip(labels, values) if y is not None]
    if len(pairs) < 5:
        return float("nan"), 1.0
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in pairs)
    den = math.sqrt(
        sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)
    )
    if den == 0:
        return float("nan"), 1.0
    r = num / den
    # permutation test: shuffle the labels
    rnd = random.Random(17)
    observed = abs(r)
    extreme = 0
    trials = 4000
    for _ in range(trials):
        shuffled = xs[:]
        rnd.shuffle(shuffled)
        m2 = statistics.mean(shuffled)
        n2 = sum((a - m2) * (y - my) for a, y in zip(shuffled, ys))
        d2 = math.sqrt(
            sum((a - m2) ** 2 for a in shuffled) * sum((y - my) ** 2 for y in ys)
        )
        if d2 and abs(n2 / d2) >= observed:
            extreme += 1
    return r, (extreme + 1) / (trials + 1)


def main():
    files = sorted(glob.glob(os.path.join(SWEEP, "*.jsonl")))
    if not files:
        sys.exit(f"no sweep data under {SWEEP}")

    rows = []
    for path in files:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    print("=" * 84)
    print("JUDGE SWEEP -- against the pre-registered decision rule")
    print("=" * 84)
    print(
        f"""
{len(rows)} calls, {sum(1 for r in rows if r.get('error'))} failed

Pre-registered bar (fixed before the data existed):
   AC1 >= {AC1_FLOOR}, lower CI > {GENRE_SCREEN} (genre-only screen),
   point-biserial r >= {R_FLOOR} at p < {P_CEILING}
"""
    )

    out_rows = []
    combos = sorted({(r["judge"], r["framing"]) for r in rows})

    print(
        f"{'judge':12s} {'framing':9s} {'fam':10s} {'n':>4s} {'AC1':>7s} "
        f"{'CI low':>7s} {'r':>7s} {'p':>7s} {'verdict':>9s}"
    )
    print("-" * 84)

    for judge, framing in combos:
        subset = [
            r
            for r in rows
            if r["judge"] == judge and r["framing"] == framing and not r.get("error")
        ]
        if not subset:
            continue
        family = subset[0].get("family", "")

        # per-article: majority verdict across reps, and mean score
        verdicts = collections.defaultdict(list)
        scores = collections.defaultdict(list)
        labels = {}
        for r in subset:
            article = r["article_id"]
            labels[article] = r["human_problem"]
            if framing == "defect":
                flagged = any(
                    bool(r.get(k))
                    for k in ("genre_inflation", "invented_content", "overclaiming")
                )
                verdicts[article].append(1 if flagged else 0)
                # a continuous proxy: how many of the three fired
                scores[article].append(
                    sum(
                        1
                        for k in ("genre_inflation", "invented_content", "overclaiming")
                        if bool(r.get(k))
                    )
                )
            else:
                overall = r.get("overall")
                if overall is None:
                    continue
                verdicts[article].append(1 if float(overall) <= 3 else 0)
                # invert: higher = more likely a problem
                scores[article].append(5 - float(overall))

        articles = sorted(a for a in verdicts if verdicts[a])
        if len(articles) < 20:
            continue

        units = [
            [labels[a], 1 if statistics.mean(verdicts[a]) >= 0.5 else 0]
            for a in articles
        ]
        coefficient, pa, _, n = ac1(units, [0, 1])
        lo, hi = bootstrap_ci(units, lambda s: ac1(s, [0, 1])[0], n_boot=2000)
        r_value, p_value = point_biserial(
            [labels[a] for a in articles],
            [statistics.mean(scores[a]) for a in articles],
        )

        clears = (
            coefficient >= AC1_FLOOR
            and lo > GENRE_SCREEN
            and not math.isnan(r_value)
            and r_value >= R_FLOOR
            and p_value < P_CEILING
        )
        verdict = "CLEARS" if clears else "fails"

        print(
            f"{judge:12s} {framing:9s} {family:10s} {n:4d} {coefficient:7.3f} "
            f"{lo:7.3f} {r_value:+7.3f} {p_value:7.3f} {verdict:>9s}"
        )
        out_rows.append(
            {
                "judge": judge,
                "framing": framing,
                "family": family,
                "weights": subset[0].get("weights", ""),
                "n_articles": n,
                "ac1": round(coefficient, 4),
                "ci_low": round(lo, 4),
                "ci_high": round(hi, 4),
                "raw_agreement": round(pa, 4),
                "point_biserial_r": None if math.isnan(r_value) else round(r_value, 4),
                "p_value": round(p_value, 4),
                "clears_preregistered_bar": int(clears),
            }
        )

    # ------------------------------------------------------- comparators
    any_label = {}
    for r in rows:
        any_label[r["article_id"]] = r["human_problem"]
    articles = sorted(any_label)
    base_rate = statistics.mean([any_label[a] for a in articles])

    print("\n" + "-" * 84)
    print("COMPARATORS on the same articles -- a judge must beat these")
    print("-" * 84 + "\n")
    rnd = random.Random(5)
    for name, predict in [
        ("constant 'problem'", lambda: 1),
        ("constant 'no problem'", lambda: 0),
        ("base-rate coin", lambda: 1 if rnd.random() < base_rate else 0),
    ]:
        units = [[any_label[a], predict()] for a in articles]
        coefficient, pa, _, n = ac1(units, [0, 1])
        print(f"   {name:26s} AC1 {coefficient:7.3f}  raw {pa:6.1%}")
        out_rows.append(
            {
                "judge": name,
                "framing": "baseline",
                "family": "",
                "weights": "",
                "n_articles": n,
                "ac1": round(coefficient, 4),
                "ci_low": None,
                "ci_high": None,
                "raw_agreement": round(pa, 4),
                "point_biserial_r": None,
                "p_value": None,
                "clears_preregistered_bar": 0,
            }
        )
    print(
        f"   {'genre-only screen':26s} AC1 {GENRE_SCREEN:7.3f}  "
        f"(never reads the summary)"
    )
    print(f"\n   corpus base rate: {base_rate:.0%} of articles carry a human problem")

    # ------------------------------------------------------- the verdict
    clearing = [r for r in out_rows if r["clears_preregistered_bar"]]
    print("\n" + "=" * 84)
    if clearing:
        print("RESULT: at least one judge clears the pre-registered bar")
        for r in clearing:
            print(
                f"   {r['judge']} / {r['framing']} -- AC1 {r['ac1']}, "
                f"CI low {r['ci_low']}, r {r['point_biserial_r']}"
            )
        print(
            "\n   Per the decision rule: adopt the best-clearing judge, and\n"
            "   generator flexibility unlocks."
        )
    else:
        print("RESULT: NO judge clears the pre-registered bar.")
        print(
            """
   Per the decision rule, this is the strong negative finding: LLM judges
   fail at reproducing human summary-quality judgement on this corpus across
   MULTIPLE FAMILIES and MULTIPLE FRAMINGS, not just for one model.

   That is more publishable than a single model's failure. The fallback is
   already specified: genre screen plus stratified human sampling that
   oversamples non-scholarly sources, where rejection runs 22% against 4%."""
        )
    print("=" * 84)

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "judge_sweep_results.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()))
        writer.writeheader()
        writer.writerows(out_rows)
    print(f"\nwrote {out} ({len(out_rows)} rows)")


if __name__ == "__main__":
    main()
