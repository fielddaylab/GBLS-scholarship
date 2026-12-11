#!/usr/bin/env python3
"""Stage 9b — park unresolved claims in a needs-resolution document.

David, 2026-12-11: "Park all the contradicts and no-fit claims in the changelog
and a new needs-resolution.md document."

Two classes of claim come out of stage 7 that the pipeline must NOT act on:

  contradicts   new evidence weakens or opposes what a paragraph asserts.
                Applying it would change the review's claim, and the
                reliability study found that models detect defects but disagree
                with experts about severity. Judging whether new evidence
                overturns a synthesis claim is a severity judgement.

  no_fit        the claim belongs nowhere in the current outline. A classifier
                asked which section an article belongs to will always answer,
                so an explicit no-fit verdict is the only way a gap in the
                outline can surface. These are evidence that a section is
                missing, not a backlog of failures.

This generates the document from `claim_placements.csv`, so it stays current on
every run rather than being hand-maintained and going stale.

    python3 .../34_needs_resolution.py
"""

from __future__ import annotations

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
INTEGRATION = os.path.join(REPO, "human-in-the-loop-study", "data", "integration")
OUTPUT = os.path.join(REPO, "living-lit-review", "output")
ARTICLES = os.path.join(
    REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles"
)

GENERIC_SECTIONS = {"", "none", "none in current outline", "n/a", "unknown"}


def article_types():
    types = {}
    for path in glob.glob(os.path.join(ARTICLES, "*.json")):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (json.JSONDecodeError, OSError):
            continue
        types[os.path.basename(path)[:-5]] = (
            data.get("sourceGenre") or data.get("sourceType") or "unclassified"
        )
    return types


def main():
    path = os.path.join(INTEGRATION, "claim_placements.csv")
    if not os.path.exists(path):
        sys.exit(f"missing {path}: run stage 7 first")
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    contradicts = [r for r in rows if r["role"] == "contradicts"]
    supersedes = [r for r in rows if r["role"] == "supersedes"]
    no_fit = [r for r in rows if r["role"] == "no_fit"]
    new_subtopic = [r for r in rows if r["role"] == "new_subtopic"]
    types = article_types()

    def section_of(row):
        s = (row["target_section"] or "").strip()
        return "(no section proposed)" if s.lower() in GENERIC_SECTIONS else s

    lines = [
        "# Needs resolution",
        "",
        f"Generated {dt.date.today().isoformat()} from "
        "`human-in-the-loop-study/data/integration/claim_placements.csv`.",
        "Regenerated on every pipeline run, so it does not go stale.",
        "",
        "These claims were extracted from newly summarised articles and then",
        "**deliberately not applied** to the review. Each needs a decision that",
        "only an author can make.",
        "",
        "| class | claims | why the pipeline stopped |",
        "| --- | --- | --- |",
        f"| contradicts | **{len(contradicts)}** | applying it would change what the review asserts |",
        f"| supersedes | **{len(supersedes)}** | newer evidence would displace an existing example |",
        f"| no fit | **{len(no_fit)}** | belongs nowhere in the current outline |",
        f"| new subtopic | {len(new_subtopic)} | fits a section but needs a new paragraph |",
        "",
        "---",
        "",
        "## 1. Contradicting evidence",
        "",
        "The highest-priority items. Each one is new evidence that weakens or",
        "opposes something the review currently states. Leaving them unresolved",
        "means the review asserts something its own corpus disputes.",
        "",
        "The pipeline escalates rather than applies these because the reliability",
        "study established that models detect defects reliably but disagree with",
        "experts about *severity* — and whether new evidence overturns a synthesis",
        "claim is a severity judgement.",
        "",
    ]

    for i, row in enumerate(contradicts + supersedes, 1):
        lines += [
            f"### {i}. {row['target_para_id']} — {section_of(row)}",
            "",
            f"**Source:** {row['citation']}  ",
            f"**Type:** {types.get(row['article_key'], 'unclassified')} · "
            f"**Evidence:** {row['evidence_strength']} · "
            f"**Classifier confidence:** {row['confidence']}  ",
            f"**Role:** `{row['role']}`",
            "",
            f"**The new claim:** {row['claim']}",
            "",
            f"**What the review currently says:** {row['target_sentence'] or '(sentence not recorded)'}",
            "",
            f"**Why this is a contradiction:** {row['why']}",
            "",
            "**Decision needed:** weaken the existing sentence, add the",
            "qualification, reject the new claim as weaker evidence, or record",
            "the disagreement explicitly in the text.",
            "",
        ]

    lines += [
        "---",
        "",
        "## 2. Claims that fit nowhere in the current outline",
        "",
        f"{len(no_fit)} claims from {len({r['article_key'] for r in no_fit})} articles.",
        "",
        "**Read this as a finding, not a backlog.** The outline was built around",
        "the articles already in the prose, so a cluster here is evidence that a",
        "section is missing. Grouped by the section the classifier said would be",
        "needed:",
        "",
        "| claims | section that would be needed |",
        "| --- | --- |",
    ]
    grouped = collections.defaultdict(list)
    for row in no_fit:
        grouped[section_of(row)].append(row)
    for section, group in sorted(grouped.items(), key=lambda x: -len(x[1])):
        lines.append(f"| **{len(group)}** | {section} |")

    lines += ["", "### The claims themselves", ""]
    for section, group in sorted(grouped.items(), key=lambda x: -len(x[1])):
        lines += [f"#### {section} — {len(group)} claim(s)", ""]
        for row in group:
            lines += [
                f"- **{row['claim']}**  ",
                f"  `{row['article_key']}` · {types.get(row['article_key'], '?')} · "
                f"{row['evidence_strength']} · {row['citation'][:150]}  ",
                f"  *Classifier:* {row['why']}",
                "",
            ]

    lines += [
        "---",
        "",
        "## 3. Claims needing a new paragraph in an existing section",
        "",
        f"{len(new_subtopic)} claims fit a section but no paragraph in it. These are",
        "lower priority than the two classes above: the section exists, so the",
        "work is drafting rather than deciding. Counts by section:",
        "",
        "| claims | section |",
        "| --- | --- |",
    ]
    sub = collections.Counter(section_of(r) for r in new_subtopic)
    for section, n in sub.most_common():
        lines.append(f"| {n} | {section} |")

    lines += [
        "",
        "The full list, with each claim's source and evidence strength, is in",
        "`human-in-the-loop-study/data/integration/claim_placements.csv`",
        "(filter `role == new_subtopic`).",
        "",
        "---",
        "",
        "## How these were produced",
        "",
        "Stage 7 of the integration pipeline reads each newly summarised article",
        "and extracts the claims it contributes, then places each claim against a",
        "specific paragraph with a role. Only `corroborates` and `extends`",
        "integrate automatically. The roles on this page are the ones the",
        "pipeline is not permitted to act on.",
        "",
        "Reproduce with `./living-lit-review/pipeline/integrate.sh --classify-only`.",
        "",
    ]

    os.makedirs(OUTPUT, exist_ok=True)
    out = os.path.join(OUTPUT, "needs-resolution.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"contradicts   {len(contradicts)}")
    print(f"supersedes    {len(supersedes)}")
    print(f"no_fit        {len(no_fit)} across {len(grouped)} proposed sections")
    print(f"new_subtopic  {len(new_subtopic)}")
    print(f"\nwrote {out} ({os.path.getsize(out):,} bytes)")


if __name__ == "__main__":
    main()
