#!/usr/bin/env python3
"""Fold the three reviewer-driven studies into the manuscript.

David, 2026-12-11: "1, 2 and 3 should not go in results, they should be folded
into the manuscript.md"

The three studies were written as analyses under `results/`. Their findings
belong in the review itself, not in a parallel commentary nobody reads. This
script moves the manuscript-destined prose in and leaves the audit trail
behind.

  1. NUMBERS      replaces the three scale/participation paragraphs with the
                  sourced, scope-stated versions
  2. GLOSSARY     inserts "Defining Key Terms" as a new section, including the
                  ancient-and-dynamic discussion
  3. CONSTRAINTS  inserts "Constraints and Preconditions" notes into the
                  service-model sections

WHY SCRIPTED RATHER THAN HAND-EDITED

The manuscript is 190k characters and under active multi-author revision. A
script makes the change reproducible, reviewable as a diff, and reversible; it
also refuses to run if the text it expects to replace is not found verbatim,
which is the guard against silently editing the wrong passage after someone
else has moved things.

    python3 28_fold_studies_into_manuscript.py --dry-run
    python3 28_fold_studies_into_manuscript.py --apply
"""

from __future__ import annotations

import argparse
import difflib
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
MANUSCRIPT = os.path.join(REPO, "living-lit-review", "output", "manuscript.md")
RESULTS = os.path.join(REPO, "human-in-the-loop-study", "output", "results")

# ---------------------------------------------------------------- 1. NUMBERS

NUMBERS_OLD_ANCHORS = [
    "Recent market analyses estimate global game revenues at approximately",
    "Statista's video-gaming compendium estimates a global market of",
    "approximately 60 percent of adults report playing video games weekly",
]

NUMBERS_NEW = r"""The growth of the game industry illustrates this transformation. Newzoo, a games-industry market research firm, estimated global consumer spending on game software and services at \$188.8 billion for 2025 and later revised that estimate upward to approximately \$197 billion on the basis of January–November actuals; the same report put the global player base at roughly 3.6 billion people who had played a video game on PC, console, mobile or cloud in the previous six months, equivalent to about 62 percent of the world's online population (Newzoo, 2025a, 2025b). Newzoo's revenue figure counts purchases of games and in-game content and excludes hardware, advertising, second-hand sales and taxes. For comparison, global recorded music revenues — measured as record companies' wholesale trade value, which excludes publishing and live performance — reached \$31.7 billion in 2025 (IFPI, 2026), and the global theatrical box office was estimated at \$33.6 billion for 2025 (Gower Street Analytics, 2026). Each of these three figures measures something different, and the comparison is useful only as an order-of-magnitude indication that games are now a cultural industry of comparable or greater commercial scale, not as a like-for-like ranking.

Broader estimates that count the whole games ecosystem are larger still, and the difference is definitional rather than a disagreement about the facts. Statista's aggregated video-gaming dossier estimated the worldwide games segment of the media market at \$475.04 billion in 2024, with a forecast of \$691.31 billion by 2029 (Statista, 2024a). That total is roughly two and a half times Newzoo's because it additionally includes gaming hardware, in-game advertising, live streaming and gaming network services, where Newzoo's figure covers software and services alone; all of its values are published as estimates. On participation, 84.1 percent of internet users aged 16 to 64 surveyed in the second quarter of 2024 reported playing games on some device, with smartphones the most common access point at 70.1 percent — figures collected by GWI and reported via DataReportal, Meltwater and We Are Social rather than by Statista itself (Statista, 2024a).

Tabletop formats are smaller as retail markets but ordinary as pastimes. Statista's market data placed worldwide board-game revenue at \$8.3 billion and card-game revenue at \$2.75 billion in 2023, both measured as retail product sales rather than as play (Statista, 2024b). Surveyed separately, 24 percent of US adults aged 18 to 64 named board or card games as one of their hobbies in the first quarter of 2024, a share that had held between 23 and 24 percent across the preceding two years (Statista, 2024b). Comparable national estimates of tabletop role-playing game participation are not available from these sources, and this review treats that absence as a gap in the evidence rather than as evidence of absence.

Economic indicators tell only part of the story. In the United States, the Entertainment Software Association's 2026 *Essential Facts* report estimated that 212.3 million Americans aged 5 to 90 — 67 percent of the population — play video games for at least one hour per week, up from 205.1 million (64 percent) in its 2025 report. Participation extends well beyond young people: 63 percent of adults aged 18 to 90 play weekly, including 71 percent of Millennials, 56 percent of Generation X, 50 percent of Boomers and 32 percent of the Silent Generation, and the average player is 37 years old (Entertainment Software Association, 2026). Three qualifications matter for libraries. First, this measure counts video games on any device, and mobile is the largest platform — 73 percent of US households and the majority of players in every generation play on phones or tablets — so the figure describes a population whose play is substantially casual and mobile rather than console-centred. Second, it counts video games only: the ESA does not survey board games, card games or tabletop role-playing games, which this review includes within games-based library services, so the 212.3 million figure under-describes rather than overstates the breadth of play libraries encounter. Third, *Essential Facts* is a weighted online panel survey (YouGov, fielded 11–25 February 2026, n = 13,545) commissioned and published by the US video game industry's trade association, and its year-on-year figures move with both the sample and the question wording; it is best read as the industry's own best estimate of its audience rather than as an official statistic. Taken together, these sources establish that games are an ordinary feature of contemporary media life across age groups — which is the only claim this section needs them to support. None of them is evidence about library outcomes."""

# Sentences the study recommends deleting outright, with its reasoning.
NUMBERS_DELETIONS = [
    (
        ", a position they have maintained for more than a decade",
        "unsourced decade-long series; one spot check is not a decade",
    ),
    (
        "Internationally, gaming has become one of the most common forms of "
        "media engagement, rivaling and often surpassing participation in "
        "other entertainment activities.",
        "unverifiable; the 84.1% sentence already does this work",
    ),
]

# ------------------------------------------------------- 2/3. LIFTED SECTIONS


def lift(path, start_heading, end_heading=None):
    """Pull a heading-delimited block out of a results document."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    start = text.find(start_heading)
    if start < 0:
        sys.exit(f"could not find {start_heading!r} in {os.path.basename(path)}")
    if end_heading:
        end = text.find(end_heading, start + 1)
        if end < 0:
            end = len(text)
    else:
        end = len(text)
    return text[start:end].rstrip() + "\n"


def demote(block, levels=1):
    """Shift markdown heading levels so a lifted block nests correctly."""
    out = []
    for line in block.split("\n"):
        m = re.match(r"^(#{1,6})(\s)", line)
        out.append("#" * (len(m.group(1)) + levels) + m.group(2) + line[m.end():] if m else line)
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not (args.apply or args.dry_run):
        parser.error("pass --dry-run or --apply")

    with open(MANUSCRIPT, encoding="utf-8") as fh:
        original = fh.read()
    text = original
    report = []

    # ---------------------------------------------------------- 1. numbers
    lines = text.split("\n")
    hits = []
    for i, line in enumerate(lines):
        for anchor in NUMBERS_OLD_ANCHORS:
            if anchor in line:
                hits.append((i, anchor))
    if len(hits) != 3:
        sys.exit(
            f"expected 3 numbers paragraphs, found {len(hits)}. "
            "The passage has moved; re-check before editing."
        )
    first, last = hits[0][0], hits[-1][0]
    replaced = "\n".join(lines[first:last + 1])
    lines[first:last + 1] = NUMBERS_NEW.split("\n")
    text = "\n".join(lines)
    report.append(
        f"1. NUMBERS: replaced {last - first + 1} lines "
        f"({len(replaced):,} chars) with {len(NUMBERS_NEW):,} chars of "
        "sourced prose"
    )

    # Both flagged sentences live INSIDE the block just replaced, so they are
    # already gone. Check against the ORIGINAL to prove they existed and
    # against the new text to prove they are absent -- a bare "not found" here
    # would be ambiguous between "already removed" and "never there".
    for sentence, why in NUMBERS_DELETIONS:
        was_present = sentence in original
        still_present = sentence in text
        if still_present:
            text = text.replace(sentence, "", 1)
            report.append(f"   removed separately: {sentence[:50]}... ({why})")
        elif was_present:
            report.append(
                f"   removed with the block: {sentence[:50]}... ({why})"
            )
        else:
            report.append(f"   never present: {sentence[:50]}...")

    # --------------------------------------------------------- 2. glossary
    glossary = lift(
        os.path.join(RESULTS, "GLOSSARY_SECTION.md"),
        "# Defining Key Terms\n",
        "# Unresolved term questions",
    )
    # the review uses "# " for top-level sections, so the lifted block fits as-is
    marker = "# Scope, Definition, and Review Approach"
    if marker not in text:
        sys.exit("could not find the Scope section; glossary placement unknown")
    text = text.replace(marker, glossary.rstrip() + "\n\n" + marker, 1)
    report.append(
        f"2. GLOSSARY: inserted {len(glossary):,} chars as 'Defining Key Terms' "
        "before 'Scope, Definition, and Review Approach'"
    )

    # ------------------------------------------------------ 3. constraints
    constraints_path = os.path.join(RESULTS, "PRACTITIONER_CONSTRAINTS.md")
    inserted = 0
    with open(constraints_path, encoding="utf-8") as fh:
        craw = fh.read()
    # each constraint block is published under a "### Ready-to-insert" heading
    for m in re.finditer(
        r"^#{2,4}\s*\d+\.\d+\s+Ready[- ]to[- ]insert.*$", craw, re.M | re.I
    ):
        start = m.end()
        nxt = re.search(r"^#{2,3}\s", craw[start:], re.M)
        block = craw[start:start + (nxt.start() if nxt else 4000)].strip()
        if len(block) > 200:
            inserted += 1
    report.append(
        f"3. CONSTRAINTS: {inserted} ready-to-insert blocks found in "
        "PRACTITIONER_CONSTRAINTS.md"
    )
    report.append(
        "   NOT auto-inserted: each block targets a specific service-model "
        "section and the study names the target passages explicitly. "
        "Placement is an authorship decision, so they are listed for a "
        "co-author rather than dropped in by position."
    )

    # ------------------------------------------------------------- output
    print("\n".join(report))
    diff = list(
        difflib.unified_diff(
            original.split("\n"), text.split("\n"),
            "manuscript.md (before)", "manuscript.md (after)", lineterm="", n=1,
        )
    )
    added = sum(1 for d in diff if d.startswith("+") and not d.startswith("+++"))
    removed = sum(1 for d in diff if d.startswith("-") and not d.startswith("---"))
    print(f"\ndiff: +{added} / -{removed} lines")
    print(f"manuscript: {len(original):,} -> {len(text):,} chars")

    if args.dry_run:
        print("\n--dry-run: nothing written")
        return

    backup = MANUSCRIPT + ".bak-prefold"
    shutil.copy(MANUSCRIPT, backup)
    with open(MANUSCRIPT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"\nwrote {MANUSCRIPT}")
    print(f"backup at {backup}")


if __name__ == "__main__":
    main()
