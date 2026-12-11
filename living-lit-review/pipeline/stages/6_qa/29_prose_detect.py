#!/usr/bin/env python3
"""Prose detection stage: flag repetition and buried claims, change nothing.

David, 2026-12-11: "Agreed. Attempt to make the paragraphs flow more smoothly.
This may even need to be a new stage in the pipeline. Please advise." Advice
given and accepted: make it a DETECTION stage, not a rewriting stage.

WHY DETECTION AND NOT REWRITING

Reviewers found 62 instances of five template sentence openers. The cause is
structural: the manuscript was assembled section by section with no
cross-section view, so each section independently chose a reasonable opener and
the repetition is invisible locally but obvious when read end to end.

A rewriting pass is the wrong fix for two measured reasons. The corpus-wide
audit's repair mode grew 65 of 209 summaries longer while being told only to
remove, so an LLM asked to "improve flow" reliably adds text. And prose
rewriting has no verifier -- unlike a fabricated number, a smoothed paragraph
cannot be checked against a source, so a bad rewrite is undetectable
downstream. This stage therefore finds and reports; a human or one targeted
pass fixes the flagged spans.

Everything it reports is deterministic string and position analysis. No model
is called, so it cannot invent anything.

    python3 29_prose_detect.py
    python3 29_prose_detect.py --file 3_outputs/manuscript.md --json

Exit status is 1 when any check exceeds its threshold, so this can gate a
pipeline step.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")

# Thresholds. Deliberately loose: the point is to catch systemic repetition,
# not to police individual sentences.
MAX_OPENER_REPEATS = 3        # same 4-word opener across the document
MAX_HEDGE_DENSITY = 0.012     # hedge words per word
MIN_FRONTLOADED = 0.60        # share of sections whose claim is in sentence 1-2
MAX_SENTENCE_WORDS = 55       # flag sentences longer than this
MAX_ENUMERATION_ITEMS = 4     # prose lists this long should be tables

HEDGES = [
    "may", "might", "could", "appears to", "seems to", "suggests that",
    "tends to", "relatively", "somewhat", "arguably", "potentially",
    "largely", "generally", "often", "typically", "frequently",
]

# Words that signal a section's own synthesis claim rather than scene-setting.
CLAIM_MARKERS = [
    "therefore", "thus", "the evidence", "findings indicate", "this suggests",
    "the literature", "overall", "taken together", "in short", "the strongest",
    "most studies", "the review", "what emerges",
]


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


# Headings whose contents are not prose and must not be scored. The first
# version flagged "Cataloging & Classification Quarterly" as a repeated
# sentence opener and author lists as prose enumerations, which is noise that
# buries the real findings.
SKIP_SECTIONS = ("references", "bibliography", "appendix", "works cited")


def paragraphs(text):
    """Body paragraphs only, with their heading context."""
    out, heading, skipping = [], "", False
    for block in text.split("\n"):
        stripped = block.strip()
        if not stripped:
            continue
        if re.match(r"^#+\s", stripped):
            heading = re.sub(r"^#+\s*", "", stripped)
            skipping = any(s in heading.lower() for s in SKIP_SECTIONS)
            continue
        if skipping:
            continue
        if stripped.startswith("|") or stripped.startswith(">"):
            continue
        if len(stripped.split()) < 12:
            continue
        out.append((heading, stripped))
    return out


def check_openers(paras):
    """Repeated sentence-opening formulas, the defect reviewers actually hit."""
    counts = collections.Counter()
    where = collections.defaultdict(list)
    for heading, para in paras:
        for sentence in sentences(para):
            words = sentence.split()
            if len(words) < 6:
                continue
            opener = " ".join(words[:4]).rstrip(",").lower()
            opener = re.sub(r"[^a-z\s]", "", opener).strip()
            if len(opener.split()) < 3:
                continue
            counts[opener] += 1
            where[opener].append(heading)
    flagged = {o: n for o, n in counts.items() if n > MAX_OPENER_REPEATS}
    return flagged, where


def check_buried_claims(paras):
    """Sections whose synthesis claim sits at the end rather than the front.

    Reviewer: "a theme of putting the biggest take aways and meat of the
    paragraphs at the end of the headings and subheadings."
    """
    by_heading = collections.defaultdict(list)
    for heading, para in paras:
        by_heading[heading].append(para)
    buried, frontloaded = [], 0
    for heading, body in by_heading.items():
        joined = " ".join(body)
        sents = sentences(joined)
        if len(sents) < 4:
            continue
        positions = [
            i
            for i, s in enumerate(sents)
            if any(m in s.lower() for m in CLAIM_MARKERS)
        ]
        if not positions:
            continue
        first_claim = min(positions)
        if first_claim <= 1:
            frontloaded += 1
        elif first_claim >= len(sents) - 2:
            buried.append((heading, first_claim + 1, len(sents)))
    total = frontloaded + len(buried)
    share = frontloaded / total if total else 1.0
    return buried, share


def check_enumerations(paras):
    """Long comma-series in prose that would read better as a table."""
    flagged = []
    for heading, para in paras:
        for sentence in sentences(para):
            # a series of three or more commas followed by "and" is a list
            commas = sentence.count(",")
            if commas >= MAX_ENUMERATION_ITEMS and re.search(r",\s+and\s+", sentence):
                flagged.append((heading, commas + 1, sentence[:130]))
    return flagged


def check_long_sentences(paras):
    flagged = []
    for heading, para in paras:
        for sentence in sentences(para):
            n = len(sentence.split())
            if n > MAX_SENTENCE_WORDS:
                flagged.append((heading, n, sentence[:130]))
    return sorted(flagged, key=lambda x: -x[1])


def check_hedges(text, paras):
    total_words = sum(len(p.split()) for _, p in paras) or 1
    counts = collections.Counter()
    for hedge in HEDGES:
        counts[hedge] = len(re.findall(rf"\b{re.escape(hedge)}\b", text, re.I))
    density = sum(counts.values()) / total_words
    return counts, density, total_words


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default="living-lit-review/output/manuscript.md")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    path = args.file if os.path.isabs(args.file) else os.path.join(REPO, args.file)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    paras = paragraphs(text)

    openers, opener_where = check_openers(paras)
    buried, frontload_share = check_buried_claims(paras)
    enums = check_enumerations(paras)
    longs = check_long_sentences(paras)
    hedge_counts, hedge_density, total_words = check_hedges(text, paras)

    failures = []
    if openers:
        failures.append(f"{len(openers)} repeated openers")
    if frontload_share < MIN_FRONTLOADED:
        failures.append(f"front-loaded share {frontload_share:.0%}")
    if hedge_density > MAX_HEDGE_DENSITY:
        failures.append(f"hedge density {hedge_density:.3f}")

    if args.json:
        print(
            json.dumps(
                {
                    "file": args.file,
                    "words": total_words,
                    "repeated_openers": {
                        o: {"count": n, "sections": sorted(set(opener_where[o]))}
                        for o, n in sorted(openers.items(), key=lambda x: -x[1])
                    },
                    "buried_claims": [
                        {"section": h, "claim_sentence": i, "of": n}
                        for h, i, n in buried
                    ],
                    "frontloaded_share": round(frontload_share, 3),
                    "long_enumerations": [
                        {"section": h, "items": n, "text": s} for h, n, s in enums
                    ],
                    "long_sentences": [
                        {"section": h, "words": n, "text": s} for h, n, s in longs
                    ],
                    "hedge_density": round(hedge_density, 4),
                    "failures": failures,
                },
                indent=1,
            )
        )
        sys.exit(1 if failures else 0)

    print("=" * 78)
    print(f"PROSE DETECTION — {args.file}")
    print("=" * 78)
    print(f"\n{len(paras)} body paragraphs, {total_words:,} words\n")

    print(f"REPEATED SENTENCE OPENERS (threshold: more than {MAX_OPENER_REPEATS})")
    if openers:
        for opener, n in sorted(openers.items(), key=lambda x: -x[1]):
            print(f"   {n:3d}x  \"{opener}...\"")
            uniq = sorted(set(opener_where[opener]))
            print(f"         across {len(uniq)} sections: {', '.join(uniq[:3])[:92]}")
        print(
            f"\n   {sum(openers.values())} sentences open with one of "
            f"{len(openers)} formulas. This is the defect reviewers reported;\n"
            "   it is invisible section by section and obvious end to end."
        )
    else:
        print("   none over threshold")

    print(f"\nBURIED SYNTHESIS CLAIMS (front-loaded share: {frontload_share:.0%}, "
          f"target {MIN_FRONTLOADED:.0%})")
    for heading, i, n in buried[:12]:
        print(f"   {heading[:58]:58s} claim at sentence {i}/{n}")
    if len(buried) > 12:
        print(f"   ... and {len(buried) - 12} more")
    if not buried:
        print("   none")

    print(f"\nPROSE ENUMERATIONS worth tabulating ({len(enums)} found)")
    for heading, n, s in enums[:8]:
        print(f"   {n} items — {heading[:40]}")
        print(f"      {s}...")

    print(f"\nSENTENCES OVER {MAX_SENTENCE_WORDS} WORDS ({len(longs)} found)")
    for heading, n, s in longs[:8]:
        print(f"   {n} words — {heading[:40]}")
        print(f"      {s}...")

    print(f"\nHEDGE DENSITY {hedge_density:.4f} per word "
          f"(threshold {MAX_HEDGE_DENSITY})")
    for hedge, n in hedge_counts.most_common(8):
        if n:
            print(f"   {n:4d}  {hedge}")

    print("\n" + "=" * 78)
    if failures:
        print("RESULT: " + "; ".join(failures))
        print(
            """
This stage does not rewrite. Fix the flagged spans by hand, or run one
targeted pass over the specific sentences listed above -- never a whole-document
"improve the flow" pass. Measured reason: the corpus-wide audit's repair mode
grew 65 of 209 summaries longer while instructed only to remove, and prose
quality has no verifier, so a bad rewrite cannot be caught downstream the way a
fabricated number can."""
        )
        sys.exit(1)
    print("RESULT: all checks within threshold")
    sys.exit(0)


if __name__ == "__main__":
    main()
