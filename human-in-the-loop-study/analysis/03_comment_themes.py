#!/usr/bin/env python3
"""What the reviewer comments say about why a summary scored low or high.

The themes in ../data/comment_themes.csv were assigned by reading all 73
free-text notes.  A note can carry several themes.  This script does not
re-interpret the text; it tests whether each theme is actually associated with
a different score, and it separates the themes that blame the summary from the
themes that blame the source document or the review conditions.

Writes ../results/comment_themes.csv and prints a report.
"""

from __future__ import annotations

import collections
import csv
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from irr import permutation_diff_test, permutation_subset_test  # noqa: E402
from load import (  # noqa: E402
    FABRICATION_THEMES,
    OMISSION_THEMES,
    article_genre,
    load_articles,
    load_comment_themes,
    load_comment_themes_raw,
    load_reviews,
)

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "results")

# Who or what the theme indicts.  This is the distinction that decides whether
# a low score is a fixable pipeline defect or a corpus-intake problem.
BLAME = {
    "inflation_false_scholarliness": "summary_fabricates",
    "overstatement_of_claims": "summary_fabricates",
    "factual_error_numbers": "summary_fabricates",
    "attribution_authorship_error": "summary_fabricates",
    "omission_missing_content": "summary_omits",
    "verbosity_length": "summary_style",
    "wording_style_nit": "summary_style",
    "formatting_latex_artifacts": "pipeline_formatting",
    "source_defect_truncated_or_untouched": "source_defect",
    "language_barrier": "review_conditions",
    "rater_effort_limits": "review_conditions",
    "rater_self_expertise": "review_conditions",
    "citation_metadata_not_summary": "out_of_scope",
    "resource_list_genre_mismatch": "genre_mismatch",
    "praise_accurate_captures_source": "praise",
    "praise_saves_reading_time": "praise",
}

HUMAN_READABLE = {
    "inflation_false_scholarliness": "imposes a research-paper frame on a source that has none",
    "overstatement_of_claims": "overstates what the source actually claims",
    "factual_error_numbers": "gets a specific number or statistic wrong",
    "attribution_authorship_error": "misattributes authorship or roles",
    "omission_missing_content": "leaves out content the rater wanted",
    "verbosity_length": "too long, padded, or longer than the source",
    "wording_style_nit": "wording or phrasing nitpick",
    "formatting_latex_artifacts": "LaTeX/italics artifacts leak into the text",
    "source_defect_truncated_or_untouched": "source PDF truncated, or linked media never read",
    "language_barrier": "rater could not read the source language",
    "rater_effort_limits": "source too long or hard to review properly",
    "rater_self_expertise": "rater is an author or domain expert on this source",
    "citation_metadata_not_summary": "citation metadata wrong (not a summary fault)",
    "resource_list_genre_mismatch": "source is a link list / resource guide, not a paper",
    "praise_accurate_captures_source": "praised as accurate and faithful",
    "praise_saves_reading_time": "praised as a time-saver over reading the source",
}


def main():
    reviews = load_reviews()
    articles = load_articles()
    by_key, by_theme, valence = load_comment_themes()
    rows = []

    scored = {(r["article"], r["rater"]): r for r in reviews}
    noted = [r for r in reviews if r["note"]]
    silent = [r for r in reviews if not r["note"]]
    note_scores = [r["overall"] for r in noted]

    print("=" * 78)
    print("WHY SUMMARIES SCORED LOW OR HIGH -- themes in the reviewer comments")
    print("=" * 78)
    print(
        f"\n{len(noted)} of {len(reviews)} reviews carry a free-text note "
        f"({len(noted) / len(reviews):.0%}), covering "
        f"{len({r['article'] for r in noted})} articles."
    )

    # ------------------------------------------------ leaving a note at all
    diff, p = permutation_diff_test(
        [r["overall"] for r in silent], note_scores
    )
    print("\n" + "-" * 78)
    print("The act of commenting is itself a signal")
    print("-" * 78)
    print(
        f"   wrote a note:  n={len(noted):3d}  mean={statistics.mean(note_scores):.2f}"
    )
    print(
        f"   wrote nothing: n={len(silent):3d}  "
        f"mean={statistics.mean([r['overall'] for r in silent]):.2f}"
    )
    print(f"   difference {diff:+.2f} points, permutation p={p:.4f}")

    lengths = [math.log(len(r["note"])) for r in noted]
    from irr import pearson  # noqa: E402

    print(
        f"   correlation between log(note length) and score: "
        f"r={pearson(lengths, note_scores):.3f}"
    )
    print(
        "\n   Raters comment when something is wrong and write at greater length\n"
        "   the worse it is.  Silence is closer to approval than to indifference."
    )
    rows.append(
        {
            "theme": "_wrote_any_note",
            "blame": "meta",
            "n_notes": len(noted),
            "mean_score": round(statistics.mean(note_scores), 3),
            "delta_vs_noted_corpus": 0.0,
            "p_permutation": round(p, 4),
            "description": "reviews carrying a free-text note",
        }
    )

    # ------------------------------------------------------- theme by theme
    print("\n" + "-" * 78)
    print("Themes ranked by the mean score of the reviews that contain them")
    print("-" * 78)
    print(
        f"{'theme':40s} {'n':>3s} {'mean':>5s} {'delta':>6s} {'p':>7s}  blame"
    )
    ranked = []
    for theme, keys in by_theme.items():
        scores = [scored[k]["overall"] for k in keys if k in scored]
        if not scores:
            continue
        observed, p = permutation_subset_test(scores, note_scores)
        ranked.append(
            (
                theme,
                len(scores),
                statistics.mean(scores),
                statistics.mean(scores) - statistics.mean(note_scores),
                p,
            )
        )
    for theme, n, mean, delta, p in sorted(ranked, key=lambda r: r[2]):
        star = " *" if p < 0.05 else ""
        print(
            f"{theme:40s} {n:3d} {mean:5.2f} {delta:+6.2f} {p:7.4f}{star}  "
            f"{BLAME.get(theme, '?')}"
        )
        rows.append(
            {
                "theme": theme,
                "blame": BLAME.get(theme, ""),
                "n_notes": n,
                "mean_score": round(mean, 3),
                "delta_vs_noted_corpus": round(delta, 3),
                "p_permutation": round(p, 4),
                "description": HUMAN_READABLE.get(theme, ""),
            }
        )
    print(
        f"\n   delta is against the {len(noted)}-note mean of "
        f"{statistics.mean(note_scores):.2f}, not the overall mean, so these\n"
        "   compare commented reviews with commented reviews.  * = p < 0.05."
    )

    # -------------------------------------- the finding that matters most
    print("\n" + "-" * 78)
    print("Fabrication costs more than omission")
    print("-" * 78)
    # sorted() is load-bearing: these are sets of string keys, and Python
    # randomises string hashing per process, so unsorted iteration would feed
    # the permutation test a different pool order on every run and the p-value
    # would wobble between runs.
    fabricate = sorted(
        {
            k
            for theme, keys in by_theme.items()
            if theme in FABRICATION_THEMES
            for k in keys
        }
    )
    omit = sorted(
        {
            k
            for theme, keys in by_theme.items()
            if theme in OMISSION_THEMES
            for k in keys
        }
        - set(fabricate)
    )

    fab_scores = [scored[k]["overall"] for k in fabricate if k in scored]
    omit_scores = [scored[k]["overall"] for k in omit if k in scored]
    diff, p = permutation_diff_test(omit_scores, fab_scores)
    print(
        f"   summary ADDS something not in the source: n={len(fab_scores):3d} "
        f"mean={statistics.mean(fab_scores):.2f}"
    )
    print(
        f"   summary LEAVES something out:             n={len(omit_scores):3d} "
        f"mean={statistics.mean(omit_scores):.2f}"
    )
    print(f"   omission scores {diff:+.2f} points higher, permutation p={p:.4f}")
    print(
        "\n   Raters forgive an incomplete summary and punish an invented one.\n"
        "   Precision matters more than recall for this instrument."
    )
    rows.append(
        {
            "theme": "_fabrication_vs_omission",
            "blame": "meta",
            "n_notes": len(fab_scores) + len(omit_scores),
            "mean_score": round(statistics.mean(fab_scores), 3),
            "delta_vs_noted_corpus": round(diff, 3),
            "p_permutation": round(p, 4),
            "description": "omission-type criticism minus fabrication-type criticism",
        }
    )

    # ----------------------------------------------------- the genre effect
    print("\n" + "-" * 78)
    print("The real driver: source genre, not summary skill")
    print("-" * 78)
    by_source = collections.defaultdict(list)
    for r in reviews:
        source_type, _ = article_genre(r["article"], articles)
        by_source[source_type or "unknown"].append(r["overall"])
    print(f"{'source type':38s} {'n':>4s} {'mean':>5s}")
    for source_type, scores in sorted(
        by_source.items(), key=lambda kv: statistics.mean(kv[1])
    ):
        if len(scores) >= 4:
            print(f"{source_type:38s} {len(scores):4d} {statistics.mean(scores):5.2f}")
    small = {k: len(v) for k, v in by_source.items() if len(v) < 4}
    print(f"   (groups with n<4, not shown: {small})")

    scholarly = [
        r["overall"]
        for r in reviews
        if article_genre(r["article"], articles)[1] == "scholarly"
    ]
    other = [
        r["overall"]
        for r in reviews
        if article_genre(r["article"], articles)[1] == "other"
    ]
    diff, p = permutation_diff_test(scholarly, other)
    print(
        f"\n   scholarly sources (journal article, conference paper, book, thesis):"
        f" n={len(scholarly):3d} mean={statistics.mean(scholarly):.2f}"
    )
    print(
        f"   everything else (toolkits, blogs, link lists, news, trade press): "
        f"n={len(other):3d} mean={statistics.mean(other):.2f}"
    )
    print(f"   difference {diff:+.2f} points, permutation p={p:.4f}")

    note_rate_scholarly = sum(
        1
        for r in reviews
        if r["note"] and article_genre(r["article"], articles)[1] == "scholarly"
    ) / max(len(scholarly), 1)
    note_rate_other = sum(
        1
        for r in reviews
        if r["note"] and article_genre(r["article"], articles)[1] == "other"
    ) / max(len(other), 1)
    print(
        f"   note-leaving rate: {note_rate_scholarly:.0%} on scholarly sources "
        f"vs {note_rate_other:.0%} on everything else"
    )
    rows.append(
        {
            "theme": "_scholarly_vs_other_source",
            "blame": "meta",
            "n_notes": len(scholarly) + len(other),
            "mean_score": round(statistics.mean(scholarly), 3),
            "delta_vs_noted_corpus": round(diff, 3),
            "p_permutation": round(p, 4),
            "description": "scholarly source types minus all other source types",
        }
    )

    # ----------------------------------------------- not the summary's fault
    print("\n" + "-" * 78)
    print("The excluded reviews: low scores that are not the summary's fault")
    print("-" * 78)
    print(
        "   These 13 reviews are flagged exclude_primary=1 by 00_clean_data.py\n"
        "   and are ABSENT from every figure above.  Shown here from the\n"
        "   sensitivity set so the exclusion is visible rather than silent."
    )

    sensitivity = load_reviews(include_flagged=True)
    scored_all = {(r["article"], r["rater"]): r for r in sensitivity}
    all_by_key, all_by_theme, _ = load_comment_themes_raw()

    not_summary = [
        t
        for t, b in BLAME.items()
        if b in {"source_defect", "review_conditions", "out_of_scope"}
    ]
    affected = {k for t in not_summary for k in all_by_theme.get(t, [])}
    affected_scores = [scored_all[k]["overall"] for k in affected if k in scored_all]
    print(
        f"\n   {len(affected_scores)} reviews blame the source document, the review\n"
        f"   conditions, or something out of scope; mean score "
        f"{statistics.mean(affected_scores):.2f} against an overall mean of "
        f"{statistics.mean([r['overall'] for r in sensitivity]):.2f}."
    )
    print(f"\n   {'theme':42s} {'n':>2s} {'mean':>5s}  excluded?")
    for theme in sorted(
        not_summary, key=lambda t: len(all_by_theme.get(t, [])), reverse=True
    ):
        keys = all_by_theme.get(theme, [])
        if not keys:
            continue
        scores = [scored_all[k]["overall"] for k in keys if k in scored_all]
        excluded = (
            "yes"
            if theme
            in {
                "source_defect_truncated_or_untouched",
                "language_barrier",
                "rater_effort_limits",
                "rater_self_expertise",
            }
            else "no (kept)"
        )
        print(
            f"   {theme:42s} {len(scores):2d} {statistics.mean(scores):5.2f}  "
            f"{excluded}"
        )
        rows.append(
            {
                "theme": theme,
                "blame": BLAME.get(theme, ""),
                "n_notes": len(scores),
                "mean_score": round(statistics.mean(scores), 3),
                "delta_vs_noted_corpus": "",
                "p_permutation": "",
                "description": "EXCLUDED FROM PRIMARY: "
                + HUMAN_READABLE.get(theme, "")
                if excluded == "yes"
                else HUMAN_READABLE.get(theme, ""),
            }
        )

    print(
        "\n   Why these three groups are treated differently:\n"
        "\n   * source defect / language barrier / effort limits (9 reviews,\n"
        "     mean 2.78) -- the rater says outright they could not evaluate the\n"
        "     summary against the source.  A PDF containing only page one, a\n"
        "     Spanish-language article no available rater reads, a document\n"
        "     whose substance is in an unwatched Twitch VOD.  The score\n"
        "     measures a broken input.  EXCLUDED.\n"
        "\n   * rater is an author or domain expert (4 reviews, mean 4.50) --\n"
        "     not an independent judge, and the direction of the bias is\n"
        "     upward.  EXCLUDED.\n"
        "\n   * citation metadata complaint (6 reviews, mean 3.83) -- out of\n"
        "     scope for summary quality, but the rater still judged the\n"
        "     summary.  All six come from one rater, so dropping them would\n"
        "     remove that rater's voice and bias the rater mix.  KEPT, flagged\n"
        "     in the confound column."
    )

    # sensitivity check: does excluding them change the headline?
    primary_mean = statistics.mean([r["overall"] for r in reviews])
    sensitivity_mean = statistics.mean([r["overall"] for r in sensitivity])
    print(
        f"\n   Sensitivity: mean overall is {primary_mean:.2f} on the primary set\n"
        f"   ({len(reviews)} reviews) and {sensitivity_mean:.2f} with all "
        f"{len(sensitivity)} included --\n"
        f"   a {primary_mean - sensitivity_mean:+.2f} shift.  The exclusions "
        "remove mostly\n   low scores, so they move the headline up slightly; "
        "every reliability\n   figure is reported on the primary set."
    )

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "comment_themes.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "theme",
                "blame",
                "n_notes",
                "mean_score",
                "delta_vs_noted_corpus",
                "p_permutation",
                "description",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
