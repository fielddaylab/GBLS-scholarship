#!/usr/bin/env python3
"""Stage 1b — screen the corpus against the published exclusion criteria.

Implements E1-E5 from `living-lit-review/output/exclusion-criteria.md` and
writes the per-source decision record.

IT FLAGS; IT DOES NOT DELETE. Removing a source the published review cites
breaks a published claim, and removing a rated source orphans ratings tied to
the exact summary text raters were shown. A reader assessing the review's
boundary needs to see what was considered and set aside.

THE APPLICABILITY TEST RUNS BEFORE E4. Measured on this corpus, a keyword
screen for library terms flags 73 of 349 sources, of which 57 are already cited
in the published review and 25 carry human ratings -- including Homo Ludens and
Nguyen's "Games and the Art of Agency". So E4 cannot be decided by keyword, and
this script does not pretend otherwise: it emits CANDIDATES for E1, E2, E4 and
E5 with the evidence that triggered them, and marks them `needs_human`. Only E3
is decided mechanically, because "is there a retrievable source text" is a fact
about the file.

    python3 .../38_screen_exclusions.py
    python3 .../38_screen_exclusions.py --json
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
CODED = os.path.join(REPO, "living-lit-review", "sources", "coded")
ARTICLES = os.path.join(
    REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles"
)
CLEAN = os.path.join(REPO, "human-in-the-loop-study", "data", "clean")
MANUSCRIPT = os.path.join(REPO, "living-lit-review", "output", "manuscript.md")
OUTPUT = os.path.join(REPO, "living-lit-review", "output")

# E1: producers whose commercial interest in the conclusion is direct.
VENDOR_HINTS = re.compile(
    r"\b(newzoo|statista|gartner|forrester|nielsen|press release|white ?paper|"
    r"product (brief|sheet)|our (product|platform)|case study by)\b", re.I
)
# E2: no editorial or peer review.
SELFPUB_TYPES = {"blog_or_web_article", "unpublished_document"}
SELFPUB_HINTS = re.compile(
    r"\b(blog|medium\.com|substack|wordpress|self-?published|"
    r"linkedin|personal (website|site))\b", re.I
)
# E3: no retrievable text of record. Decidable.
NONTEXT_HINTS = re.compile(
    r"\b(youtube|vimeo|podcast|webinar|\[video\]|\[audio\]|"
    r"recorded (talk|session|presentation)|video recording|episode \d+)\b", re.I
)
# Scope vocabulary for the applicability test.
GAME_TERMS = re.compile(
    r"\bgam(e|es|ing|er|ers|ified|ification|eful)\b|\bplay\b|\bplayful|\besports\b|"
    r"\bttrpg\b|role-?play|board ?game|card ?game|video ?game|tabletop", re.I
)
LIB_TERMS = re.compile(
    r"\blibrar(y|ies|ian|ians|ianship)\b|\bLIS\b|\barchiv(e|es|al|ist)\b|"
    r"\bcatalog|\bMARC\b|\bOPAC\b|circulat|\bpatron", re.I
)
# E5: single-game appraisal.
SINGLE_GAME_HINTS = re.compile(
    r"\b(review of|a review|game review|design analysis of|"
    r"close reading of|critical analysis of)\b", re.I
)
# Foundational grounding: the scope clause that rescues non-library sources.
FOUNDATIONAL = re.compile(
    r"\b(theor(y|ies|etical)|concept(ual)?|framework|philosoph|ontolog|"
    r"magic circle|homo ludens|definition|taxonom|motivation|"
    r"self-?determination|intrinsic|learning (outcome|science)|pedagog|"
    r"cultural (artifact|artefact|heritage|value)|literacy)\b", re.I
)


def load():
    arts = {}
    path = os.path.join(CLEAN, "articles.csv")
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as fh:
            arts = {r["article_id"]: r for r in csv.DictReader(fh)}

    rated = set()
    rpath = os.path.join(CLEAN, "summary_reviews.csv")
    if os.path.exists(rpath):
        with open(rpath, newline="", encoding="utf-8") as fh:
            rated = {
                r["article_id"] for r in csv.DictReader(fh)
                if r["is_ai"] == "0" and r["exclude_primary"] == "0"
            }

    with open(MANUSCRIPT, encoding="utf-8") as fh:
        text = fh.read()
    cut = text.lower().rfind("# references")
    prose = text[:cut] if cut > 0 else text

    out = {}
    for p in sorted(glob.glob(os.path.join(CODED, "*.md"))):
        m = re.search(r"\(([A-Z0-9]{8})\)", os.path.basename(p))
        if not m:
            continue
        key = m.group(1)
        body = open(p, encoding="utf-8").read()
        heads = [l for l in body.split("\n") if l.strip().startswith("# ")]
        citation = (heads[0][2:].strip() if heads else "")[:300]
        genre = re.search(r"^Source_Genre:[ \t]*([^\n]*)$", body, re.M)
        summary = ""
        jp = os.path.join(ARTICLES, f"{key}.json")
        if os.path.exists(jp):
            try:
                summary = (json.load(open(jp, encoding="utf-8")).get("summary") or "")[:6000]
            except (json.JSONDecodeError, OSError):
                pass
        surname = (re.match(r"^([A-Z][A-Za-z\u2019'-]+)", citation) or [None, ""])[1] \
            if re.match(r"^([A-Z][A-Za-z\u2019'-]+)", citation) else ""
        out[key] = {
            "key": key,
            "citation": citation,
            "genre": (genre.group(1).strip() if genre else ""),
            "source_type": (arts.get(key, {}).get("source_type_human_majority")
                            or arts.get(key, {}).get("source_type_ai") or ""),
            "summary": summary,
            "rated": key in rated,
            "cited_in_review": bool(
                surname and re.search(rf"\b{re.escape(surname)}\b", prose)
            ),
            "has_text": os.path.exists(jp) and len(summary) > 100,
        }
    return out


def screen(r):
    """Return a list of (criterion, decidable, evidence) candidate flags."""
    blob = f"{r['citation']} {r['summary'][:2500]}"
    flags = []

    hit = VENDOR_HINTS.search(blob)
    if hit:
        flags.append(("E1", False, f"producer/marketing language: '{hit.group(0)}'"))

    if r["source_type"] in SELFPUB_TYPES:
        flags.append(("E2", False, f"source type: {r['source_type']}"))
    else:
        hit = SELFPUB_HINTS.search(r["citation"])
        if hit:
            flags.append(("E2", False, f"venue looks self-published: '{hit.group(0)}'"))

    hit = NONTEXT_HINTS.search(r["citation"])
    if hit:
        # E3 is decidable: no text of record means it cannot be audited
        flags.append(("E3", not r["has_text"], f"non-textual format: '{hit.group(0)}'"))

    has_game = bool(GAME_TERMS.search(blob))
    has_lib = bool(LIB_TERMS.search(blob))
    if not (has_game and has_lib):
        foundational = bool(FOUNDATIONAL.search(blob))
        missing = []
        if not has_game:
            missing.append("no games/play vocabulary")
        if not has_lib:
            missing.append("no library/LIS vocabulary")
        note = "; ".join(missing)
        if foundational:
            note += " — BUT reads as foundational grounding, so the scope clause may apply"
        flags.append(("E4", False, note))

    hit = SINGLE_GAME_HINTS.search(r["citation"])
    if hit and not has_lib:
        flags.append(("E5", False, f"appraisal language, no library context: '{hit.group(0)}'"))

    return flags


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    recs = load()
    rows = []
    for r in recs.values():
        for crit, decidable, evidence in screen(r):
            rows.append({
                "article_key": r["key"],
                "citation": r["citation"][:200],
                "criterion": crit,
                "evidence": evidence,
                "source_type": r["source_type"] or "(none recorded)",
                "decided_by": "script" if decidable else "needs_human",
                "status": "excluded" if decidable else "candidate",
                "cited_in_review": int(r["cited_in_review"]),
                "has_human_ratings": int(r["rated"]),
                "protected": int(r["cited_in_review"] or r["rated"]),
                "date": dt.date.today().isoformat(),
            })

    out = os.path.join(OUTPUT, "exclusion-screen.csv")
    if rows:
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    by_crit = collections.Counter(r["criterion"] for r in rows)
    protected = [r for r in rows if r["protected"]]
    decided = [r for r in rows if r["status"] == "excluded"]
    flagged_keys = {r["article_key"] for r in rows}

    if args.json:
        print(json.dumps({
            "corpus": len(recs),
            "sources_flagged": len(flagged_keys),
            "flags": len(rows),
            "by_criterion": dict(by_crit),
            "mechanically_decided": len(decided),
            "protected_flags": len(protected),
        }, indent=1))
        return

    print(f"corpus screened: {len(recs)} sources")
    print(f"sources carrying at least one flag: {len(flagged_keys)}")
    print(f"total flags: {len(rows)}\n")
    for crit, n in sorted(by_crit.items()):
        print(f"  {crit}  {n:4d}")
    print(f"\nmechanically decidable (E3 only): {len(decided)}")
    print(f"flags on PROTECTED sources (cited in the review or human-rated): "
          f"{len(protected)}")
    print(f"  of which cited in the review: {sum(1 for r in protected if r['cited_in_review'])}")
    print(f"  of which human-rated:         {sum(1 for r in protected if r['has_human_ratings'])}")
    print(f"\nwrote {out}")
    print("""
Nothing was removed. Every flag above is a candidate for a human decision, and
flags on protected sources exist to be reviewed, not acted on: the published
review cites them, or human raters scored their summaries.""")


if __name__ == "__main__":
    main()
