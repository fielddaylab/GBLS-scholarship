#!/usr/bin/env python3
"""Stage 9d — build the per-sentence provenance record.

The provenance page promised "every sentence added by the pipeline gets a
record", and sentences.csv held a header and nothing else. v0.3 shipped 96
rewritten paragraphs with no record of which sentences were new or where they
came from, so the page documented an intention rather than a fact.

This reconstructs the record from data the pipeline already kept: for every
applied rewrite, the original and rewritten paragraph text, the claims that
drove the change, the articles those claims came from, and the model that wrote
it. Diffing the two paragraph versions at sentence level identifies which
sentences are new, which survived, and which were reworded.

Honest about its limits, which matters more here than completeness:
  - It covers sentences the PIPELINE changed. Sentences written by hand are
    attributed to the authors with git as the record, because the reason for a
    hand edit cannot be recovered from the text.
  - v0.1 and v0.2 predate the pipeline and are marked as such rather than
    being given invented attributions.
  - A reworded sentence is reported as `revised`, not as `added`, because the
    claim it carries was already in the review.

    python3 .../37_build_provenance.py
"""

from __future__ import annotations

import csv
import datetime as dt
import difflib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
OUTPUT = os.path.join(REPO, "living-lit-review", "output")
INTEGRATION = os.path.join(REPO, "human-in-the-loop-study", "data", "integration")
ARTICLES = os.path.join(
    REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles"
)
MANUSCRIPT = os.path.join(OUTPUT, "manuscript.md")

# The model that performed the round-3 paragraph rewrites. Recorded explicitly
# rather than inferred, so the record does not silently misattribute.
REWRITE_MODEL = "claude-fable-5-1"
AUDIT_MODEL = "deterministic checks (preservation, padding, attribution, repetition)"
VERSION = "v0.3"


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", (text or "").strip())
    return [p.strip() for p in parts if len(p.strip()) > 2]


def norm(s):
    return re.sub(r"\W+", " ", s.lower()).strip()


def citations_in(text):
    out = set()
    for m in re.finditer(r"\(([^)]{0,200}?(?:19|20)\d{2}[a-z]?[^)]{0,80})\)", text):
        for part in re.split(r";", m.group(1)):
            n = re.match(r"\s*([A-Z][A-Za-z\u2019'-]+)", part)
            if n:
                out.add(n.group(1))
    for m in re.finditer(
        r"\b([A-Z][A-Za-z\u2019'-]+)(?:,?\s+(?:et al\.|and|&)\s+[A-Z][A-Za-z\u2019'-]+)*"
        r"\s*\((?:19|20)\d{2}[a-z]?\)", text
    ):
        out.add(m.group(1))
    return out


def main():
    path = os.path.join(INTEGRATION, "rewrite_proposals.json")
    if not os.path.exists(path):
        sys.exit(f"missing {path}")
    with open(path, encoding="utf-8") as fh:
        proposals = json.load(fh)
    with open(MANUSCRIPT, encoding="utf-8") as fh:
        manuscript = fh.read()

    # claim -> source article, so a new sentence can name where it came from
    claim_source = {}
    placements = os.path.join(INTEGRATION, "claim_placements.csv")
    if os.path.exists(placements):
        with open(placements, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                claim_source[norm(row["claim"])[:80]] = (
                    row["article_key"], row["citation"][:120], row["evidence_strength"]
                )

    rows = []
    n = 0
    applied = skipped = 0
    for prop in proposals:
        if prop.get("error") or prop.get("escalate") or not prop.get("rewritten"):
            continue
        # only record what is actually in the published text
        if prop["rewritten"] not in manuscript:
            skipped += 1
            continue
        applied += 1

        before = sentences(prop["original"])
        after = sentences(prop["rewritten"])
        before_norm = {norm(s) for s in before}
        matcher = difflib.SequenceMatcher(
            None, [norm(s) for s in before], [norm(s) for s in after]
        )
        kept_idx = set()
        for block in matcher.get_matching_blocks():
            for k in range(block.size):
                kept_idx.add(block.b + k)

        new_cites = set(prop.get("new_citations") or [])
        for i, sentence in enumerate(after):
            n += 1
            if i in kept_idx:
                status = "unchanged"
            elif norm(sentence) in before_norm:
                status = "moved"
            else:
                # new or reworded: a sentence carrying a citation absent from the
                # original is new content; otherwise it is a rewording
                cites = citations_in(sentence)
                was = citations_in(prop["original"])
                status = "added" if (cites - was) else "revised"

            source_keys, source_cite, strength = "", "", ""
            if status == "added":
                hits = [
                    claim_source.get(norm(c)[:80])
                    for c in (prop.get("integrated_claims") or prop.get("claims") or [])
                ]
                hits = [h for h in hits if h]
                if hits:
                    source_keys = ";".join(sorted({h[0] for h in hits}))
                    source_cite = hits[0][1]
                    strength = ";".join(sorted({h[2] for h in hits if h[2]}))
                elif prop.get("claim_keys"):
                    source_keys = ";".join(prop["claim_keys"])

            rows.append(
                {
                    "sentence_id": f"s{n:05d}",
                    "version_added": VERSION if status in ("added", "revised") else "pre-v0.3",
                    "paragraph_id": prop["para_id"],
                    "section": prop["section"],
                    "status": status,
                    "source_keys": source_keys,
                    "source_citation": source_cite,
                    "evidence_strength": strength,
                    "author": REWRITE_MODEL if status in ("added", "revised") else "pre-existing",
                    "audited_by": AUDIT_MODEL if status in ("added", "revised") else "",
                    "rationale": (prop.get("note") or "")[:300] if status in ("added", "revised") else "",
                    "date": "2026-12-11",
                    "sentence": sentence[:600],
                }
            )

    os.makedirs(os.path.join(OUTPUT, "provenance"), exist_ok=True)
    out = os.path.join(OUTPUT, "provenance", "sentences.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    import collections
    status_counts = collections.Counter(r["status"] for r in rows)
    with_source = sum(1 for r in rows if r["source_keys"])
    print(f"paragraphs recorded: {applied}")
    print(f"proposals skipped (not in the published text): {skipped}")
    print(f"sentences: {len(rows)}")
    for s, c in status_counts.most_common():
        print(f"   {s:10s} {c:5d}")
    print(f"sentences naming a source article: {with_source}")
    print(f"\nwrote {out} ({os.path.getsize(out):,} bytes)")
    return rows, status_counts, applied, with_source


if __name__ == "__main__":
    main()
