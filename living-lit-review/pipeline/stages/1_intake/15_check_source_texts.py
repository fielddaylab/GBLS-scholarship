#!/usr/bin/env python3
"""Reject unusable source texts before a model ever reads them.

The integrity screen found two published summaries built on **raw PDF bytes**:
`6AY5Q2NZ` (2.3 MB starting `%PDF-1.7`) and `Q5AX7AWD` (31 MB of the same).
Text extraction had failed silently, the generator received a binary stream,
and it produced a fluent, detailed, entirely invented summary. One of them
asserts specific Newzoo market figures that exist nowhere in the input.

That is the worst failure mode available: no source signal at all, maximum
confident output. It is also the cheapest to prevent, because it needs no
model — the input is detectably broken before anything is spent on it.

    python3 15_check_source_texts.py              # report
    python3 15_check_source_texts.py --quarantine # move failures aside

Checks, cheapest first:

* **PDF magic bytes** — a source text beginning `%PDF` is an extraction
  failure, not a document.
* **Binary markers** — PDF object/stream keywords appearing in quantity mean
  the raw container leaked through.
* **Non-text ratio** — control characters and replacement characters above a
  threshold.
* **Too short** — below ~500 characters there is nothing to summarise, and a
  model asked to summarise nothing will invent something.
* **Compression artefacts** — very low ratio of spaces to characters indicates
  encoded rather than prose content.
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
SOURCES = os.path.join(REPO, "living-lit-review", "sources", "human", "source_texts")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
RESULTS = os.path.join(REPO, "human-in-the-loop-study", "output", "results")
QUARANTINE = os.path.join(REPO, "living-lit-review", "sources", "human", "source_texts_rejected")

MIN_CHARS = 500
MAX_NONTEXT_RATIO = 0.08
MIN_SPACE_RATIO = 0.08
# Real prose is mostly word-like tokens even when oddly separated; encoded
# garbage is not. Used together with the separator ratio so that tab- or
# nbsp-delimited extractions are not mistaken for binary.
MIN_WORD_DENSITY = 0.45
PDF_OBJECT_MARKERS = re.compile(r"/(Type|Pages|Catalog|Font|XObject|Linearized)\b")
ZOTERO_KEY = re.compile(r"\(([A-Z0-9]{8})\)")


def check(text):
    """Return a list of reasons the text is unusable; empty means usable."""
    reasons = []
    head = text[:4096]

    if head.lstrip().startswith("%PDF"):
        reasons.append("raw PDF: extraction failed, text begins %PDF")

    markers = len(PDF_OBJECT_MARKERS.findall(head))
    if markers >= 3 and "obj" in head:
        reasons.append(f"PDF container leaked through ({markers} object markers)")

    stripped = text.strip()
    if len(stripped) < MIN_CHARS:
        reasons.append(f"too short to summarise ({len(stripped)} chars)")

    if stripped:
        sample = text[:20000]
        nontext = sum(
            1
            for c in sample
            if (not c.isprintable() and c not in "\n\r\t") or c == "\ufffd"
        )
        ratio = nontext / len(sample)
        if ratio > MAX_NONTEXT_RATIO:
            reasons.append(f"{ratio:.0%} non-text characters")

        # Normalise tabs and non-breaking spaces before measuring word
        # separation: some PDF extractors emit tab- or nbsp-separated text that
        # is perfectly readable prose. Counting only " " flagged three such
        # files as encoded when they were fine.
        normalised = sample.replace("\t", " ").replace("\xa0", " ")
        separators = normalised.count(" ") / len(normalised)
        words = [w for w in normalised.split() if w.isalpha() and len(w) > 2]
        word_density = len(words) / max(len(normalised.split()), 1)
        if (
            separators < MIN_SPACE_RATIO
            and len(sample) > 2000
            and word_density < MIN_WORD_DENSITY
        ):
            reasons.append(
                f"only {separators:.1%} separators and {word_density:.0%} "
                "word-like tokens -- encoded, not prose"
            )

    return reasons


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quarantine", action="store_true")
    args = parser.parse_args()

    # Check the EXTRACTED text and what the review site serves. The `.pdf`
    # files living in the same directory are the originals and are supposed to
    # be binary -- an earlier version of this script flagged all 227 of them as
    # failures, which was noise that buried the 3 real ones.
    targets = []
    for path in sorted(glob.glob(os.path.join(SOURCES, "*.txt"))):
        if os.path.isfile(path):
            key = ZOTERO_KEY.search(os.path.basename(path))
            targets.append(("source_text", key.group(1) if key else "", path, None))
    for path in sorted(glob.glob(os.path.join(ARTICLES, "*.json"))):
        targets.append(("published", os.path.basename(path)[:-5], path, "sourceText"))

    rows = []
    failures = []
    for kind, key, path, field in targets:
        try:
            if field:
                with open(path, encoding="utf-8") as fh:
                    text = json.load(fh).get(field) or ""
            else:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
        except (OSError, json.JSONDecodeError) as exc:
            text = ""
            reasons = [f"unreadable: {type(exc).__name__}"]
        else:
            reasons = check(text)

        rows.append(
            {
                "kind": kind,
                "article_id": key,
                "path": os.path.relpath(path, REPO),
                "chars": len(text),
                "usable": 0 if reasons else 1,
                "reasons": "; ".join(reasons),
            }
        )
        if reasons:
            failures.append((kind, key, path, len(text), reasons))

    by_kind = {}
    for row in rows:
        bucket = by_kind.setdefault(row["kind"], [0, 0])
        bucket[0] += 1
        bucket[1] += 1 - row["usable"]

    print("=" * 78)
    print("SOURCE TEXT GATE")
    print("=" * 78)
    for kind, (total, bad) in sorted(by_kind.items()):
        print(f"\n{kind:14s} {total:4d} checked, {bad} unusable ({bad / total:.1%})")

    if failures:
        print("\nFAILURES:\n")
        for kind, key, path, chars, reasons in failures:
            print(f"  [{kind}] {key or os.path.basename(path)}  {chars:,} chars")
            for reason in reasons:
                print(f"       - {reason}")

    print(
        """
Why this gate matters: a model handed an unreadable source does not fail
loudly, it invents a plausible summary. Two already-published summaries were
built on raw PDF bytes and asserted specific figures that exist nowhere in
their input. No audit of the SUMMARY can reliably catch that -- the output
looks well formed. The input is where it is detectable, and detection is free."""
    )

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "source_text_gate.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["kind", "article_id", "path", "chars", "usable", "reasons"]
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {out}")

    if args.quarantine:
        os.makedirs(QUARANTINE, exist_ok=True)
        moved = 0
        for kind, _, path, _, _ in failures:
            if kind != "source_text":
                continue
            shutil.move(path, os.path.join(QUARANTINE, os.path.basename(path)))
            moved += 1
        print(f"quarantined {moved} source texts to {os.path.relpath(QUARANTINE, REPO)}")
    elif failures:
        print("\nrun with --quarantine to move the failing source texts aside")


if __name__ == "__main__":
    main()
