"""Load the GBLS reviewer data from ../data into plain python structures.

Every analysis script imports from here so that the exclusion rules live in
exactly one place.

Exclusions applied by default:
  * AI rater rows are separated out, never silently mixed with human ratings.
  * Items rated by a single rater are kept in descriptives but dropped from
    reliability statistics (they carry no agreement information).

Note on the deleted test data: user_id 1 (the project lead) submitted 20
summary reviews and 20 codings while testing the instrument.  Those were
declared non-data and deleted at source on 2026-12-08, so they are absent
from data/ rather than filtered here.
"""

from __future__ import annotations

import csv
import json
import os
from collections import defaultdict

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

# The eight facets every rater sees.  The AI rows additionally carry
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


def _path(name):
    return os.path.join(DATA_DIR, name)


def _num(value):
    if value is None or value == "":
        return None
    return float(value)


def load_reviews(include_ai=False):
    """Summary-quality reviews.  Returns a list of dicts."""
    rows = []
    with open(_path("summary_reviews.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            is_ai = row["is_ai"] == "1"
            if is_ai and not include_ai:
                continue
            rows.append(
                {
                    "review_id": row["review_id"],
                    "rater": row["rater_id"],
                    "is_ai": is_ai,
                    "article": row["article_id"],
                    "overall": _num(row["overall"]),
                    "dims": {
                        d: _num(row[d]) for d in DIMENSIONS if _num(row[d]) is not None
                    },
                    "rubric_version": row["rubric_version"],
                    "created_at": row["created_at"],
                    "note": row["note"].strip(),
                }
            )
    return rows


def load_codings(include_ai=False):
    """Taxonomy codings.  'codes' is a dict of facet -> list of values."""
    rows = []
    with open(_path("article_codings.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            is_ai = row["is_ai"] == "1"
            if is_ai and not include_ai:
                continue
            rows.append(
                {
                    "coding_id": row["coding_id"],
                    "rater": row["rater_id"],
                    "is_ai": is_ai,
                    "article": row["article_id"],
                    "had_issues": row["had_issues"] == "1",
                    "created_at": row["created_at"],
                    "codes": json.loads(row["codes_json"]),
                    "note": row["note"].strip(),
                }
            )
    return rows


def load_articles():
    """article_id -> {source_type, n_human_reviews, n_human_codings}."""
    out = {}
    with open(_path("articles.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["article_id"]] = {
                "source_type": row["source_type_human_majority"],
                "n_human_reviews": int(row["n_human_reviews"]),
                "n_human_codings": int(row["n_human_codings"]),
            }
    return out


def load_comment_themes():
    """(article, rater) -> list of theme names, plus theme -> list of keys."""
    by_key = defaultdict(list)
    by_theme = defaultdict(list)
    valence = {}
    with open(_path("comment_themes.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            key = (row["article_id"], row["rater_id"])
            by_key[key].append(row["theme"])
            by_theme[row["theme"]].append(key)
            valence[row["theme"]] = row["valence"]
    return dict(by_key), dict(by_theme), valence


def load_raters():
    out = {}
    with open(_path("raters.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["rater_id"]] = {
                "is_ai": row["is_ai"] == "1",
                "n_reviews": int(row["n_summary_reviews"]),
                "n_codings": int(row["n_codings"]),
            }
    return out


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
