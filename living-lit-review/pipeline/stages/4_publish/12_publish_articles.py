#!/usr/bin/env python3
"""Publish coded articles to the review site so humans can rate them.

The review app reads `site/public/data/articles/<ZOTERO_KEY>.json` plus two
indexes, `manifest.json` and `catalog.json`.  138 articles have been summarised
and coded but never published, so no rater can see them.  This script builds
their JSON from the coded markdown and the source text, and rebuilds both
indexes.

    python3 12_publish_articles.py --dry-run
    python3 12_publish_articles.py

DESIGN NOTES

* **Idempotent.** Existing article JSON is left alone unless `--force`.  The
  113 already-rated summaries are tied to the exact text raters saw; silently
  rewriting them would orphan 154 human ratings.  That is the one unrecoverable
  mistake available here, so the default refuses to touch them.
* **Generator provenance is recorded per article.** The corpus now holds
  summaries from two different generators, and no human-derived finding
  transfers between them, so `generator` and `auditedBy` ride along in the JSON
  rather than living only in the markdown.
* Articles without a source text are skipped: raters need the source to judge
  faithfulness, and a summary with nothing to check against is worse than no
  summary.
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
CODED = os.path.join(REPO, "living-lit-review", "sources", "coded")
SOURCES = os.path.join(REPO, "living-lit-review", "sources", "human", "source_texts")
OUT = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
DATA = os.path.join(REPO, "site", "public", "data")

ZOTERO_KEY = re.compile(r"\(([A-Z0-9]{8})\)")
MIN_SUMMARY_CHARS = 400


def field(text, name):
    match = re.search(rf"^{re.escape(name)}:\s*(.+)$", text, re.M)
    if not match:
        return None
    value = match.group(1).strip()
    # the template ships bracketed placeholders; treat them as absent
    return None if value.startswith("[") else value


def section(text, name):
    match = re.search(rf"^#+\s*{re.escape(name)}\s*$(.*?)(^#+\s|\Z)", text, re.M | re.S)
    return match.group(1).strip() if match else ""


def citation_from(text):
    """The template's first line is the full citation."""
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            return line
        if line.startswith("# ") and len(line) > 40:
            return line[2:].strip()
    return ""


def evidence_block(text):
    """Collect Evidence: lines keyed by the section they sit in."""
    evidence = {}
    current = None
    for line in text.splitlines():
        heading = re.match(r"^#+\s*(.+?)\s*$", line)
        if heading:
            current = heading.group(1)
            continue
        quote = re.match(r"^Evidence:\s*(.+)$", line)
        if quote and current:
            evidence.setdefault(current, []).append({"quote": quote.group(1).strip()})
    return evidence


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite existing article JSON (DANGEROUS: orphans human ratings)",
    )
    args = parser.parse_args()

    existing = {
        os.path.basename(p)[:-5] for p in glob.glob(os.path.join(OUT, "*.json"))
    }
    print(f"already published: {len(existing)}")

    sources = {}
    for path in glob.glob(os.path.join(SOURCES, "*")):
        key = ZOTERO_KEY.search(os.path.basename(path))
        if key:
            sources[key.group(1)] = path

    published, skipped = [], []

    for path in sorted(glob.glob(os.path.join(CODED, "*.md"))):
        name = os.path.basename(path)
        key_match = ZOTERO_KEY.search(name)
        if not key_match:
            continue
        key = key_match.group(1)

        if key in existing and not args.force:
            continue

        with open(path, encoding="utf-8") as fh:
            text = fh.read()

        summary = section(text, "Summary")
        if len(summary) < MIN_SUMMARY_CHARS:
            skipped.append((key, f"summary too short ({len(summary)} chars)"))
            continue

        source_path = sources.get(key)
        if not source_path:
            skipped.append((key, "no source text -- raters cannot check faithfulness"))
            continue
        with open(source_path, encoding="utf-8", errors="replace") as fh:
            source_text = fh.read()
        if len(source_text.strip()) < 500:
            skipped.append((key, f"source text too short ({len(source_text)} chars)"))
            continue

        record = {
            "id": key,
            "citation": citation_from(text),
            "summary": ("# Summary\n\n" + summary) if not summary.startswith("#") else summary,
            "sourceText": source_text,
            "evidence": evidence_block(text),
            "referenceMetadata": {
                "Citation_Key": field(text, "Citation_Key"),
                "Year": field(text, "Year"),
                "Zotero_Item_Key": key,
            },
            # Provenance travels with the article: two generators are now in the
            # corpus and findings do not transfer between them.
            "generator": field(text, "Coded_By"),
            "auditedBy": field(text, "Audited_By"),
            "publishedAt": dt.date.today().isoformat(),
        }

        if not args.dry_run:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, f"{key}.json"), "w", encoding="utf-8") as fh:
                json.dump(record, fh, ensure_ascii=False, indent=1)
        published.append((key, record["citation"][:60], record["generator"]))

    print(f"\nto publish: {len(published)}")
    print(f"skipped: {len(skipped)}")
    for key, reason in skipped[:12]:
        print(f"   {key}: {reason}")
    if len(skipped) > 12:
        print(f"   ... and {len(skipped) - 12} more")

    by_generator = {}
    for _, _, generator in published:
        by_generator[generator] = by_generator.get(generator, 0) + 1
    print("\nby generator:")
    for generator, count in sorted(by_generator.items(), key=lambda x: -x[1]):
        print(f"   {str(generator)[:56]:56s} {count}")

    if args.dry_run:
        print("\n--dry-run: nothing written")
        return

    # rebuild both indexes from whatever is on disk now
    articles = []
    for path in sorted(glob.glob(os.path.join(OUT, "*.json"))):
        with open(path, encoding="utf-8") as fh:
            record = json.load(fh)
        year = (record.get("referenceMetadata") or {}).get("Year")
        try:
            year = int(str(year)[:4])
        except (TypeError, ValueError):
            year = None
        articles.append(
            {
                "id": record["id"],
                "citation": record.get("citation", ""),
                "wordCount": len((record.get("summary") or "").split()),
                "year": year,
            }
        )

    with open(os.path.join(DATA, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(
            {
                "generatedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
                "articles": [
                    {k: a[k] for k in ("id", "citation", "wordCount")} for a in articles
                ],
            },
            fh,
            ensure_ascii=False,
            indent=1,
        )
    with open(os.path.join(DATA, "catalog.json"), "w", encoding="utf-8") as fh:
        json.dump(
            {
                "articles": [
                    {k: a[k] for k in ("id", "citation", "year")} for a in articles
                ]
            },
            fh,
            ensure_ascii=False,
            indent=1,
        )

    print(f"\npublished {len(published)} articles; indexes rebuilt over {len(articles)} total")
    print(
        "\nNOTE: the 113 already-rated summaries were not touched. Their text is\n"
        "tied to 154 human ratings; rewriting it would orphan them."
    )


if __name__ == "__main__":
    main()
