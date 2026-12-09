#!/usr/bin/env python3
"""Extract the paired weak/strong summaries that replace Phase 3.

Phase 3 needed a comparison condition.  Human-written summaries were going to
supply it and were never written.  The project already contains a better one:
84 summaries were drafted by a small local model and then revised by
claude-opus-5 in commits c7a0efd2 and dd8ba7b2, and BOTH versions survive in
git history.

That gives a paired, within-article contrast -- same source document, weak
model versus frontier model -- at zero authoring cost.  It supports the test
the study currently lacks entirely: does the rubric detect a KNOWN quality
difference, or does it rate everything acceptable?

    python3 07_extract_paired_summaries.py

Writes data/raw/paired_summaries/<zotero_key>/{weak,strong}.md plus a manifest
with per-pair text-similarity, and prints a summary.  Requires git history
(run inside the repository).
"""

from __future__ import annotations

import csv
import difflib
import json
import os
import re
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..")
OUT = os.path.join(REPO, "data", "raw", "paired_summaries")

# The two commits in which claude-opus-5 revised local-model drafts.
AUDIT_COMMITS = ["c7a0efd2", "dd8ba7b2"]

# Narrative sections of a coded summary, in order.  The provenance and coding
# blocks are excluded -- only the prose a rater would read is compared.
NARRATIVE_SECTIONS = [
    "Purpose",
    "Method",
    "Population and Data",
    "Findings",
    "Implications",
]

ZOTERO_KEY = re.compile(r"\(([A-Z0-9]{8})\)")


def git(*args):
    result = subprocess.run(
        ["git", *args], cwd=REPO, capture_output=True, text=True
    )
    return result.stdout if result.returncode == 0 else ""


def changed_files(commit):
    out = git("show", "--name-only", "--pretty=format:", commit)
    return [
        line.strip()
        for line in out.splitlines()
        if line.strip().endswith(".md") and ZOTERO_KEY.search(line)
    ]


def narrative(text):
    """Just the prose sections, concatenated."""
    parts = []
    for section in NARRATIVE_SECTIONS:
        match = re.search(
            rf"## {re.escape(section)}\s*\n(.*?)(\n## |\Z)", text, re.S
        )
        if match:
            parts.append(match.group(1).strip())
    return "\n\n".join(parts)


def rated_articles():
    """Articles that already carry a human rating, to flag overlap."""
    path = os.path.join(REPO, "data", "clean", "summary_reviews.csv")
    if not os.path.exists(path):
        return set()
    with open(path, newline="", encoding="utf-8") as fh:
        return {
            row["article_id"]
            for row in csv.DictReader(fh)
            if row["is_ai"] == "0" and row["exclude_primary"] == "0"
        }


def main():
    if not git("rev-parse", "--git-dir").strip():
        sys.exit("not a git repository -- this script reads pre-audit text from history")

    targets = {}
    for commit in AUDIT_COMMITS:
        for path in changed_files(commit):
            # first commit that touched a file holds its pre-audit parent
            targets.setdefault(path, commit)

    print(f"Opus-revised summary files found: {len(targets)}")

    already_rated = rated_articles()
    manifest = []
    skipped = []

    for path, commit in sorted(targets.items()):
        match = ZOTERO_KEY.search(path)
        if not match:
            continue
        key = match.group(1)
        weak_full = git("show", f"{commit}^:{path}")
        strong_full = git("show", f"HEAD:{path}")

        if not weak_full or not strong_full:
            skipped.append((key, "missing one side in git history"))
            continue

        weak, strong = narrative(weak_full), narrative(strong_full)
        if not weak or not strong:
            skipped.append((key, "no narrative sections"))
            continue

        similarity = difflib.SequenceMatcher(None, weak, strong).ratio()
        if similarity > 0.999:
            skipped.append((key, "revision did not change the prose"))
            continue

        pair_dir = os.path.join(OUT, key)
        os.makedirs(pair_dir, exist_ok=True)
        with open(os.path.join(pair_dir, "weak.md"), "w", encoding="utf-8") as fh:
            fh.write(weak)
        with open(os.path.join(pair_dir, "strong.md"), "w", encoding="utf-8") as fh:
            fh.write(strong)

        manifest.append(
            {
                "article_id": key,
                "source_file": path,
                "weak_model": "local draft (pre-audit)",
                "strong_model": "claude-opus-5 (revised)",
                "audit_commit": commit,
                "weak_chars": len(weak),
                "strong_chars": len(strong),
                "similarity": round(similarity, 4),
                "already_human_rated": int(key in already_rated),
            }
        )

    os.makedirs(OUT, exist_ok=True)
    manifest_path = os.path.join(OUT, "manifest.csv")
    with open(manifest_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(manifest[0].keys()))
        writer.writeheader()
        writer.writerows(manifest)

    sims = [m["similarity"] for m in manifest]
    overlap = sum(m["already_human_rated"] for m in manifest)

    print(f"\nusable pairs written: {len(manifest)}")
    print(f"skipped: {len(skipped)}")
    for key, reason in skipped:
        print(f"   {key}: {reason}")

    print(
        f"""
text similarity between the two versions:
   median {statistics.median(sims):.3f}
   min    {min(sims):.3f}
   max    {max(sims):.3f}

   A median near 0.5 means these are substantively different summaries of the
   same article, not copy-edits -- which is what makes the contrast usable.

growth: weak median {statistics.median([m['weak_chars'] for m in manifest]):.0f} chars """
        f"-> strong median {statistics.median([m['strong_chars'] for m in manifest]):.0f} chars"
    )

    print(f"\npairs whose article already has a human rating: {overlap}")
    if overlap == 0:
        print(
            "   None -- so these ratings will be fresh rather than contaminated by\n"
            "   prior exposure, but the arm needs its own ratings (~20 pairs x 2\n"
            "   versions = 40 ratings, blind and counterbalanced)."
        )

    print(f"\nwrote {manifest_path}")
    print(f"wrote {len(manifest)} pair directories under data/raw/paired_summaries/")
    print(
        "\nNext: no rater may see both versions of one article.  Split the pairs\n"
        "across raters and randomise which version each rater sees."
    )


if __name__ == "__main__":
    main()
