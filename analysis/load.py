"""Load the cleaned GBLS reviewer data for analysis.

Reads ../data/clean, which 00_clean_data.py produces from ../data/raw.  Run
that script first; this module raises if you have not.

Exclusion rules live in 00_clean_data.py, not here, so that every dropped
rating is recorded once in data/clean/exclusions.csv with a reason.  This
module only chooses which of the *flagged* rows a given analysis sees:

    load_reviews()                        primary set, confounded rows excluded
    load_reviews(include_flagged=True)    sensitivity set, everything
    load_reviews(include_ai=True)         adds the AI reviews

A review is flagged when the rater's own comment says they could not judge the
summary from the source they were given (truncated PDF, unreadable language,
substance in unread linked media), or that they authored or are an expert on
the source.  Those scores measure a broken input or a non-independent judge,
not summary quality.
"""

from __future__ import annotations

import csv
import json
import os
from collections import defaultdict

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
CLEAN_DIR = os.path.join(DATA_DIR, "clean")
RAW_DIR = os.path.join(DATA_DIR, "raw")

# The eight facets every human coder sees.  The AI rows additionally carry
# Conceptual_Theme, Evidence_Confidence and Service_Conditions_Addressed,
# which no human instrument ever presented -- they are not comparable and are
# excluded from agreement statistics.
SHARED_FACETS = [
    "Source_Type",
    "Evidence_Type",
    "Primary_Methodology",
    "Library_Context",
    "Game_Format",
    "Service_Area",
    "Audience",
    "Intended_Outcome",
]

AI_ONLY_FACETS = [
    "Conceptual_Theme",
    "Evidence_Confidence",
    "Service_Conditions_Addressed",
]

DIMENSIONS = ["accuracy", "coverage", "clarity"]

SCHOLARLY_SOURCE_TYPES = {
    "peer_reviewed_journal_article",
    "conference_paper",
    "dissertation_or_thesis",
    "book",
    "book_chapter",
}

# Which comment themes indict the summary, and in which direction.  Used by
# the fabrication-versus-omission analysis.
FABRICATION_THEMES = {
    "inflation_false_scholarliness",
    "overstatement_of_claims",
    "factual_error_numbers",
    "attribution_authorship_error",
}

OMISSION_THEMES = {"omission_missing_content"}


def _require_clean():
    if not os.path.isdir(CLEAN_DIR) or not os.listdir(CLEAN_DIR):
        raise SystemExit(
            "data/clean is missing or empty.\n"
            "Build it first:  python3 analysis/00_clean_data.py"
        )


def _path(name, folder=None):
    _require_clean()
    return os.path.join(folder or CLEAN_DIR, name)


def _num(value):
    if value is None or value == "":
        return None
    return float(value)


def load_reviews(include_ai=False, include_flagged=False):
    """Summary-quality reviews from the clean set."""
    rows = []
    files = ["summary_reviews.csv"]
    if include_ai:
        files.append("summary_reviews_ai.csv")

    for name in files:
        with open(_path(name), newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if not include_flagged and row["exclude_primary"] == "1":
                    continue
                rows.append(
                    {
                        "review_id": row["review_id"],
                        "rater": row["rater_id"],
                        "is_ai": row["is_ai"] == "1",
                        "article": row["article_id"],
                        "overall": _num(row["overall"]),
                        "dims": {
                            d: _num(row[d])
                            for d in DIMENSIONS
                            if _num(row[d]) is not None
                        },
                        "rubric_version": row["rubric_version"],
                        "created_at": row["created_at"],
                        "note": row["note"].strip(),
                        "confound": row["confound"],
                        "flagged": row["exclude_primary"] == "1",
                    }
                )
    return rows


def load_codings(include_ai=False):
    """Taxonomy codings.  'codes' is a dict of facet -> list of values."""
    rows = []
    files = ["article_codings.csv"]
    if include_ai:
        files.append("article_codings_ai.csv")

    for name in files:
        with open(_path(name), newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                rows.append(
                    {
                        "coding_id": row["coding_id"],
                        "rater": row["rater_id"],
                        "is_ai": row["is_ai"] == "1",
                        "article": row["article_id"],
                        "had_issues": row["had_issues"] == "1",
                        "created_at": row["created_at"],
                        "codes": json.loads(row["codes_json"]),
                        "note": row["note"].strip(),
                    }
                )
    return rows


def load_articles(queueable_only=True):
    """The article inventory, including articles that received no ratings.

    queueable_only=True restricts to the 198 articles eligible for assignment
    (both a .json and a .pdf present), which is the denominator for every
    coverage figure in the report.
    """
    out = {}
    with open(_path("articles.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if queueable_only and row["queueable"] != "1":
                continue
            out[row["article_id"]] = {
                "source_type": row["source_type_human_majority"] or None,
                "source_type_ai": row["source_type_ai"] or None,
                "has_summary": row["has_summary"] == "1",
                "queueable": row["queueable"] == "1",
                "n_raters_assigned": int(row["n_raters_assigned"]),
                "n_reviews": int(row["n_human_reviews_primary"]),
                "n_reviews_incl_flagged": int(row["n_human_reviews_clean"]),
                "n_codings": int(row["n_human_codings_clean"]),
                "usable_for_review_irr": row["usable_for_review_irr"] == "1",
                "usable_for_coding_irr": row["usable_for_coding_irr"] == "1",
            }
    return out


def article_genre(article_id, articles):
    """Source type and scholarly/other, preferring human coding over the AI's.

    The AI coded all 198 articles, so genre is known even for articles no human
    ever rated -- which is what makes the coverage-bias check possible.
    """
    meta = articles.get(article_id)
    if not meta:
        return None, None
    source_type = meta["source_type"] or meta["source_type_ai"]
    if not source_type:
        return None, None
    return source_type, (
        "scholarly" if source_type in SCHOLARLY_SOURCE_TYPES else "other"
    )


def load_comment_themes(folder=None):
    """(article, rater) -> themes, theme -> keys, theme -> valence.

    Defaults to the clean set (themes attached to excluded reviews removed).
    """
    by_key = defaultdict(list)
    by_theme = defaultdict(list)
    valence = {}
    with open(
        _path("comment_themes.csv", folder), newline="", encoding="utf-8"
    ) as fh:
        for row in csv.DictReader(fh):
            key = (row["article_id"], row["rater_id"])
            by_key[key].append(row["theme"])
            by_theme[row["theme"]].append(key)
            valence[row["theme"]] = row["valence"]
    return dict(by_key), dict(by_theme), valence


def load_comment_themes_raw():
    """All themes, including those on reviews the primary analysis excludes.

    Needed to report what the exclusions removed rather than hiding it.
    """
    return load_comment_themes(folder=RAW_DIR)


def load_exclusions():
    """The exclusion ledger written by 00_clean_data.py."""
    with open(_path("exclusions.csv"), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_raters():
    """Per-rater activity counts, read from the raw export."""
    out = {}
    with open(_path("raters.csv", RAW_DIR), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["rater_id"]] = {
                "is_ai": row["is_ai"] == "1",
                "n_reviews": int(row["n_summary_reviews"]),
                "n_codings": int(row["n_codings"]),
                "n_queued": int(row["n_queued"]),
            }
    return out


def load_queue():
    """Queue assignments -- what each rater was given, whether rated or not."""
    with open(
        _path("user_article_queue.csv", RAW_DIR), newline="", encoding="utf-8"
    ) as fh:
        return [
            {
                "rater": row["rater_id"],
                "is_ai": row["is_ai"] == "1",
                "article": row["article_id"],
                "position": int(row["position"]),
            }
            for row in csv.DictReader(fh)
        ]


# --------------------------------------------------------------------------
# shaping helpers: turn rows into the per-item rating lists IRR needs
# --------------------------------------------------------------------------


def review_units(reviews, field="overall", transform=None):
    """Group review scores by article.

    field: 'overall' or one of DIMENSIONS.
    transform: optional callable applied to each score (used for the collapse
               experiments, e.g. mapping 1-5 onto not-acceptable/acceptable).
    """
    grouped = defaultdict(list)
    for r in reviews:
        value = r["overall"] if field == "overall" else r["dims"].get(field)
        if value is None:
            continue
        grouped[r["article"]].append(transform(value) if transform else value)
    return grouped


def coding_units(codings, facet, as_set=True):
    """Group one facet's selections by article.

    as_set=True yields a sorted tuple per coding so multi-select answers can be
    compared with a set distance.  as_set=False yields a single label (the
    alphabetically first selection), used to test whether multi-select is what
    drives disagreement.
    """
    grouped = defaultdict(list)
    for c in codings:
        values = c["codes"].get(facet)
        if not values:
            continue
        grouped[c["article"]].append(
            tuple(sorted(values)) if as_set else sorted(values)[0]
        )
    return grouped


def multi_rated(grouped, minimum=2):
    """Keep only the items with enough raters to measure agreement."""
    return [v for v in grouped.values() if len(v) >= minimum]


def ai_codes_by_article(facet):
    """The AI coder's selections for one facet, for AI-vs-human comparison."""
    out = {}
    for c in load_codings(include_ai=True):
        if not c["is_ai"]:
            continue
        values = c["codes"].get(facet)
        if values:
            out[c["article"]] = tuple(sorted(values))
    return out
