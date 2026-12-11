#!/usr/bin/env python3
"""Build data/clean/ from data/raw/, recording every exclusion.

Run this before any analysis script.  It reads only ../data/raw, writes only
../data/clean, and emits ../data/clean/exclusions.csv -- one row per dropped
rating with the reason, so every number downstream is traceable to a decision
documented here.

    python3 00_clean_data.py

The raw export is the complete record, including rows this script removes.
Nothing is ever deleted from raw/.

Exclusion rules, in order of application:

  R1  instrument_test        The project lead's 20 reviews and 20 codings,
                             submitted while building the tool and confirmed
                             by him on 2026-12-08 to be tests rather than
                             ratings.  Rater R00_TEST.
  R2  archived              Rows the application flagged is_archived.
  R3  ai_rater              AI accounts are split into a separate file rather
                             than dropped -- they are a comparison condition,
                             not noise.
  R4  no_overall_score      A review with no overall rating cannot enter any
                             reliability calculation.
  R5  rater_could_not_judge  Reviews whose own comment says the rater was
                             unable to evaluate the summary against the source
                             (truncated PDF, source in a language the rater
                             does not read, substance in unread linked media).
                             Flagged, and excluded from the primary analysis.
  R6  rater_not_independent  Reviews where the rater states they authored or
                             are a domain expert on the source.  Flagged, and
                             excluded from the primary analysis.

R5 and R6 are marked in the clean file with `confound` and `exclude_primary`
columns rather than being dropped outright, so a sensitivity analysis can put
them back with one flag.  R1-R4 are hard exclusions.
"""

from __future__ import annotations

import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "human-in-the-loop-study", "data", "raw")
CLEAN = os.path.join(HERE, "..", "human-in-the-loop-study", "data", "clean")

TEST_RATER = "R00_TEST"

# Comment themes that mean the rater could not judge the summary from the
# source they were given.  The score reflects a broken input, not the summary.
CANNOT_JUDGE_THEMES = {
    "source_defect_truncated_or_untouched",
    "language_barrier",
    "rater_effort_limits",
}

# Comment themes that mean the rater was not an independent judge.
NOT_INDEPENDENT_THEMES = {"rater_self_expertise"}

# Themes that are out of scope for summary quality but do NOT invalidate the
# rating -- the rater complained about citation metadata while still judging
# the summary.  Flagged for information only; not excluded.  All six such
# reviews come from a single rater, so this is a rater habit rather than a
# property of the articles, and dropping them would bias the rater mix.
OUT_OF_SCOPE_THEMES = {"citation_metadata_not_summary"}


def read(name, folder=RAW):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write(name, rows, fieldnames):
    os.makedirs(CLEAN, exist_ok=True)
    path = os.path.join(CLEAN, name)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return path


def main():
    reviews = read("summary_reviews.csv")
    codings = read("article_codings.csv")
    themes = read("comment_themes.csv")
    articles = read("articles.csv")
    queue = read("user_article_queue.csv")

    # themes indexed by the review they belong to
    by_review = collections.defaultdict(set)
    for row in themes:
        by_review[(row["article_id"], row["rater_id"])].add(row["theme"])

    exclusions = []

    def drop(kind, row, rule, reason):
        exclusions.append(
            {
                "record_type": kind,
                "record_id": row.get("review_id") or row.get("coding_id", ""),
                "rater_id": row["rater_id"],
                "article_id": row["article_id"],
                "score": row.get("overall", ""),
                "rule": rule,
                "reason": reason,
            }
        )

    # ------------------------------------------------------------- reviews
    human_reviews, ai_reviews = [], []
    for row in reviews:
        if row["rater_id"] == TEST_RATER:
            drop(
                "summary_review",
                row,
                "R1_instrument_test",
                "submitted by the project lead while testing the instrument; "
                "confirmed not real data and deleted from production 2026-12-08",
            )
            continue
        if row["is_archived"] == "1":
            drop("summary_review", row, "R2_archived", "flagged is_archived by the app")
            continue
        if not row["overall"]:
            drop(
                "summary_review",
                row,
                "R4_no_overall_score",
                "no overall rating recorded",
            )
            continue

        key = (row["article_id"], row["rater_id"])
        found = by_review.get(key, set())
        cannot = sorted(found & CANNOT_JUDGE_THEMES)
        not_indep = sorted(found & NOT_INDEPENDENT_THEMES)
        out_scope = sorted(found & OUT_OF_SCOPE_THEMES)

        confounds = []
        if cannot:
            confounds.append("rater_could_not_judge")
        if not_indep:
            confounds.append("rater_not_independent")
        if out_scope:
            confounds.append("out_of_scope_complaint")

        row = dict(row)
        row["confound"] = ";".join(confounds)
        row["confound_themes"] = ";".join(cannot + not_indep + out_scope)
        # only R5 and R6 remove a review from the primary analysis
        row["exclude_primary"] = "1" if (cannot or not_indep) else "0"

        if row["is_ai"] == "1":
            ai_reviews.append(row)
        else:
            human_reviews.append(row)
            if cannot:
                drop(
                    "summary_review",
                    row,
                    "R5_rater_could_not_judge",
                    "rater's own comment says they could not evaluate the "
                    f"summary against the source ({', '.join(cannot)}); kept in "
                    "clean file, flagged exclude_primary=1",
                )
            elif not_indep:
                drop(
                    "summary_review",
                    row,
                    "R6_rater_not_independent",
                    "rater states they authored or are a domain expert on this "
                    "source; kept in clean file, flagged exclude_primary=1",
                )

    # ------------------------------------------------------------- codings
    human_codings, ai_codings = [], []
    for row in codings:
        if row["rater_id"] == TEST_RATER:
            drop(
                "article_coding",
                row,
                "R1_instrument_test",
                "submitted by the project lead while testing the instrument; "
                "confirmed not real data and deleted from production 2026-12-08",
            )
            continue
        if row["is_archived"] == "1":
            drop("article_coding", row, "R2_archived", "flagged is_archived by the app")
            continue
        (ai_codings if row["is_ai"] == "1" else human_codings).append(dict(row))

    # -------------------------------------------------- rating-count ladder
    review_counts = collections.Counter(r["article_id"] for r in human_reviews)
    primary_counts = collections.Counter(
        r["article_id"] for r in human_reviews if r["exclude_primary"] == "0"
    )
    coding_counts = collections.Counter(r["article_id"] for r in human_codings)

    article_rows = []
    for row in articles:
        row = dict(row)
        aid = row["article_id"]
        row["n_human_reviews_clean"] = review_counts.get(aid, 0)
        row["n_human_reviews_primary"] = primary_counts.get(aid, 0)
        row["n_human_codings_clean"] = coding_counts.get(aid, 0)
        row["usable_for_review_irr"] = int(primary_counts.get(aid, 0) >= 2)
        row["usable_for_coding_irr"] = int(coding_counts.get(aid, 0) >= 2)
        article_rows.append(row)

    # ----------------------------------------------------------- write out
    review_fields = [
        "review_id",
        "rater_id",
        "is_ai",
        "article_id",
        "overall",
        "accuracy",
        "coverage",
        "clarity",
        "rubric_id",
        "rubric_version",
        "created_at",
        "confound",
        "confound_themes",
        "exclude_primary",
        "note",
    ]
    coding_fields = [
        "coding_id",
        "rater_id",
        "is_ai",
        "article_id",
        "had_issues",
        "created_at",
        "codes_json",
        "note",
    ]
    article_fields = list(articles[0].keys()) + [
        "n_human_reviews_clean",
        "n_human_reviews_primary",
        "n_human_codings_clean",
        "usable_for_review_irr",
        "usable_for_coding_irr",
    ]

    write("summary_reviews.csv", human_reviews, review_fields)
    write("summary_reviews_ai.csv", ai_reviews, review_fields)
    write("article_codings.csv", human_codings, coding_fields)
    write("article_codings_ai.csv", ai_codings, coding_fields)
    write("articles.csv", article_rows, article_fields)
    write(
        "exclusions.csv",
        exclusions,
        ["record_type", "record_id", "rater_id", "article_id", "score", "rule", "reason"],
    )

    # long-format facet values, human rows only
    long_rows = []
    for row in human_codings:
        for facet, values in json.loads(row["codes_json"]).items():
            for value in values if isinstance(values, list) else [values]:
                long_rows.append(
                    {
                        "coding_id": row["coding_id"],
                        "rater_id": row["rater_id"],
                        "article_id": row["article_id"],
                        "facet": facet,
                        "value": value,
                    }
                )
    write(
        "coding_values_long.csv",
        long_rows,
        ["coding_id", "rater_id", "article_id", "facet", "value"],
    )

    # themes, minus any attached to an excluded review
    kept_keys = {(r["article_id"], r["rater_id"]) for r in human_reviews}
    theme_rows = [
        r for r in themes if (r["article_id"], r["rater_id"]) in kept_keys
    ]
    write(
        "comment_themes.csv",
        theme_rows,
        ["article_id", "rater_id", "theme", "valence"],
    )

    # ------------------------------------------------------------- report
    print("=" * 72)
    print("CLEANING data/raw -> data/clean")
    print("=" * 72)
    print(
        f"\nsummary reviews: {len(reviews)} raw -> {len(human_reviews)} human "
        f"+ {len(ai_reviews)} AI"
    )
    print(
        f"article codings: {len(codings)} raw -> {len(human_codings)} human "
        f"+ {len(ai_codings)} AI"
    )

    by_rule = collections.Counter(e["rule"] for e in exclusions)
    print(f"\nexclusions recorded ({len(exclusions)} rows):")
    for rule, n in sorted(by_rule.items()):
        print(f"   {rule:28s} {n:3d}")

    flagged = sum(1 for r in human_reviews if r["exclude_primary"] == "1")
    print(
        f"\nhuman reviews flagged exclude_primary: {flagged} "
        f"-> primary analysis set = {len(human_reviews) - flagged}"
    )
    confound_counts = collections.Counter(
        c for r in human_reviews if r["confound"] for c in r["confound"].split(";")
    )
    for name, n in sorted(confound_counts.items()):
        print(f"   {name:26s} {n:3d}")

    print("\nhuman summary ratings per article (all 198 queueable articles):")
    queueable = [r for r in article_rows if r["queueable"] == "1"]
    ladder = collections.Counter(int(r["n_human_reviews_primary"]) for r in queueable)
    for n in sorted(ladder):
        label = f"{n} rating" + ("" if n == 1 else "s")
        print(
            f"   {label:10s} {ladder[n]:3d} articles "
            f"({ladder[n] / len(queueable):5.1%})"
        )
    usable = sum(1 for r in queueable if r["usable_for_review_irr"] == 1)
    print(f"   usable for review IRR (>=2 raters): {usable}")

    print(f"\nwrote {len(os.listdir(CLEAN))} files to data/clean/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
