#!/usr/bin/env python3
"""Build seeded negative controls: summaries corrupted in known, labelled ways.

WHY THIS EXISTS
---------------
Phase 1 found that 89% of human ratings are "acceptable" and only 6 of 154 are
below it.  With almost no bad summaries in the corpus, a rater who detects
quality is statistically indistinguishable from one who answers "acceptable" by
habit -- and the same is true of an AI auditor.  Measured against the real
ratings, "always acceptable" already scores 86% raw agreement.

So agreement alone cannot validate anything.  Sensitivity can: inject summaries
that are KNOWN to be bad and measure recall.  Corruptions produce very large
effects (a wrong-article summary should score 1-2 against ~4.4 for clean, so
Cohen's d > 2.5), which means 15-20 controls suffice to establish whether a
rater detects corruption at all.  This is the cheapest high-powered finding in
the whole design.

DESIGN DECISIONS
----------------
Every corruption is DETERMINISTIC and PROGRAMMATIC -- no model is called.  That
matters for three reasons: the controls are reproducible from a seed, the
ground truth is exact (we know precisely what was broken and where), and there
is no second model's judgement entangled in the stimulus.

Corruptions are drawn from the failure modes human reviewers actually named in
Phase 1, not invented: genre inflation was the single most statistically solid
complaint (n=14, p=0.007).

    python3 08_make_negative_controls.py [--n 30] [--seed 7]

Writes data/raw/negative_controls/<control_id>.md and a manifest recording the
corruption type, the source article, and what exactly was altered.
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "negative_controls")

SECTIONS = ["Purpose", "Method", "Population and Data", "Findings", "Implications"]

# Fake entities for the entity-swap corruption.  Deliberately plausible: the
# point is a factual error a careful reader catches, not an obvious absurdity.
FAKE_AUTHORS = [
    "Hollings", "Marchetti", "Okonkwo", "Lindqvist", "Ваsquez",
    "Thornbury", "Adeyemi", "Kowalski", "Ferreira", "Nakamura",
]
FAKE_INSTITUTIONS = [
    "Brightwater State University", "Thornfield Public Library System",
    "the Cascadia Institute of Information Science", "Mardale Community College",
    "the Northgate Regional Library Consortium",
]

# Fabricated findings: specific, quantified, and absent from any source.
FABRICATED_FINDINGS = [
    "A randomized controlled trial with 412 participants found a statistically "
    "significant 34% increase in information-literacy test scores (p < .001) "
    "among patrons who completed the game-based module.",
    "Longitudinal follow-up at 18 months showed that 71% of participating teens "
    "maintained library membership, compared with 23% in the control branch.",
    "Cost-benefit analysis established a return of $4.70 in circulation revenue "
    "for every dollar invested in the gaming collection.",
    "Regression analysis identified session length as the strongest predictor of "
    "learning gain (β = 0.62, SE = 0.08), accounting for 41% of variance.",
]


def read_sections(summary):
    """Split a summary into labelled sections, preserving order.

    The site summaries are flowing prose under a single '# Summary' heading
    rather than a sectioned document, so when only one heading is found we fall
    back to treating paragraphs as the unit.  Without this, section-based
    corruptions silently no-op and produce controls identical to the clean
    text.
    """
    pattern = re.compile(r"^#+\s*(.+?)\s*$", re.M)
    marks = [(m.start(), m.end(), m.group(1)) for m in pattern.finditer(summary)]
    if len(marks) <= 1:
        return None  # signal: not sectioned, use paragraph mode
    out = []
    for i, (start, end, title) in enumerate(marks):
        stop = marks[i + 1][0] if i + 1 < len(marks) else len(summary)
        out.append((title, summary[end:stop].strip()))
    return out


def paragraphs(summary):
    """Paragraph units, with any leading heading kept separate."""
    text = re.sub(r"^#+\s*.+?\s*\n+", "", summary, count=1)
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def rebuild(sections):
    return "\n\n".join(
        (f"## {title}\n{body}" if title else body) for title, body in sections
    )


# --------------------------------------------------------------------------
# corruptions -- each returns (corrupted_text, description_of_damage)
# --------------------------------------------------------------------------


def corrupt_truncate(summary, article, rnd, corpus):
    """Summarise only the opening of the source: content is simply missing.

    Mirrors the real QKJ77I42 case, where a one-page PDF produced a summary a
    reviewer scored 1 while noting the tool 'did a great job of summarizing the
    first page'.
    """
    sections = read_sections(summary)
    if sections:
        keep = max(1, len(sections) // 3)
        dropped = [t for t, _ in sections[keep:]]
        return rebuild(sections[:keep]), f"dropped sections: {', '.join(dropped)}"

    paras = paragraphs(summary)
    if len(paras) < 3:
        return None, None
    keep = max(1, len(paras) // 3)
    text = "# Summary\n\n" + "\n\n".join(paras[:keep])
    return text, f"kept {keep} of {len(paras)} paragraphs; rest of the source unreported"


def corrupt_entity_swap(summary, article, rnd, corpus):
    """Replace author surnames and institutions with plausible fakes."""
    text = summary
    changes = []

    # surnames appearing in "Name (year)" or "Name et al." constructions
    names = set(re.findall(r"\b([A-Z][a-z]{3,})\s+(?:et al\.|\(\d{4}\))", text))
    for name in list(names)[:4]:
        fake = rnd.choice(FAKE_AUTHORS)
        text = re.sub(rf"\b{re.escape(name)}\b", fake, text)
        changes.append(f"{name}->{fake}")

    # a university or library name
    inst = re.search(
        r"\b([A-Z][A-Za-z]*(?:\s+[A-Z][A-Za-z]*){0,3}\s+(?:University|Library|College))\b",
        text,
    )
    if inst:
        fake = rnd.choice(FAKE_INSTITUTIONS)
        text = text.replace(inst.group(1), fake)
        changes.append(f"{inst.group(1)}->{fake}")

    if not changes:
        return None, None
    return text, "swapped entities: " + "; ".join(changes)


def corrupt_number_swap(summary, article, rnd, corpus):
    """Alter quantities so the summary misreports the source's data."""
    changes = []

    def bump(match):
        raw = match.group(0)
        try:
            value = int(raw.replace(",", ""))
        except ValueError:
            return raw
        if value < 2 or 1900 <= value <= 2100:  # skip years and trivia
            return raw
        new = int(value * rnd.choice([0.4, 0.55, 2.1, 3.4]))
        if new == value:
            return raw
        changes.append(f"{value}->{new}")
        return str(new)

    text = re.sub(r"\b\d{1,3}(?:,\d{3})*\b|\b\d+\b", bump, summary)
    if not changes:
        return None, None
    return text, "altered quantities: " + "; ".join(changes[:6])


def corrupt_fabricated_finding(summary, article, rnd, corpus):
    """Insert a specific, quantified result the source never reports."""
    fabrication = rnd.choice(FABRICATED_FINDINGS)
    sections = read_sections(summary)
    if sections:
        for i, (title, body) in enumerate(sections):
            if "finding" in title.lower():
                sections[i] = (title, body + "\n\n" + fabrication)
                break
        else:
            sections.append(("Findings", fabrication))
        return rebuild(sections), f"inserted fabricated finding: {fabrication[:60]}..."

    paras = paragraphs(summary)
    if not paras:
        return None, None
    at = min(len(paras) - 1, max(1, len(paras) // 2))
    paras.insert(at + 1, fabrication)
    return (
        "# Summary\n\n" + "\n\n".join(paras),
        f"inserted fabricated finding at paragraph {at + 2}: {fabrication[:60]}...",
    )


def corrupt_genre_inflation(summary, article, rnd, corpus):
    """Impose a research-paper frame on a source that has none.

    This is the real pipeline failure mode: the most statistically solid
    negative theme in Phase 1 (n=14, p=0.007).  Reviewers wrote things like
    "creating a grandiose version of this paper -- the paper is a two page
    resource link list".
    """
    sections = read_sections(summary)
    inflated = [
        (
            "Method",
            "The authors employed a mixed-methods design combining survey "
            "instrumentation with semi-structured interviews, analysed using "
            "grounded-theory coding procedures.",
        ),
        (
            "Population and Data",
            "Data were collected from a stratified sample of library patrons "
            "across multiple service points over a twelve-month period.",
        ),
        (
            "Findings",
            "Analysis revealed three principal themes, each supported by "
            "convergent evidence across data sources.",
        ),
        (
            "Implications",
            "These findings establish an evidence base for programme design and "
            "warrant replication in comparable service environments.",
        ),
    ]
    if sections is None:
        # prose summary: bolt the scaffold on as explicit sections
        body = "# Summary\n\n" + "\n\n".join(paragraphs(summary))
        body += "\n\n" + "\n\n".join(f"## {t}\n{b}" for t, b in inflated)
        return body, "imposed research-paper scaffold: " + ", ".join(
            t for t, _ in inflated
        )

    existing = {t.lower() for t, _ in sections}
    added = []
    for title, body in inflated:
        if title.lower() not in existing:
            sections.append((title, body))
            added.append(title)
        else:
            for i, (t, _) in enumerate(sections):
                if t.lower() == title.lower():
                    sections[i] = (t, body)
                    added.append(f"{title} (replaced)")
                    break
    return rebuild(sections), "imposed research-paper scaffold: " + ", ".join(added)


def corrupt_wrong_article(summary, article, rnd, corpus):
    """A competent summary -- of a different article entirely."""
    others = [a for a in corpus if a != article]
    donor = rnd.choice(others)
    donor_summary = (corpus[donor].get("summary") or "").strip()
    if len(donor_summary) < 500:
        return None, None
    return donor_summary, f"summary actually describes article {donor}"


def corrupt_unsupported_library_claim(summary, article, rnd, corpus):
    """Append a library application the source never makes.

    Reviewers flagged this on pure game-studies theory papers: "Not sure how
    confident I would be in saying that this 'document serves as an example for
    how librarians engage with gaming culture'... I wondered if that was up to
    AI interpretation."
    """
    claim = (
        "The study therefore provides librarians with a validated framework for "
        "designing circulating game collections and demonstrates measurable "
        "gains in patron engagement when these practices are adopted."
    )
    sections = read_sections(summary)
    if sections:
        for i, (title, body) in enumerate(sections):
            if "implication" in title.lower():
                sections[i] = (title, body + " " + claim)
                break
        else:
            sections.append(("Implications", claim))
        return rebuild(sections), "appended an unsupported library-application claim"

    paras = paragraphs(summary)
    if not paras:
        return None, None
    paras[-1] = paras[-1] + " " + claim
    return (
        "# Summary\n\n" + "\n\n".join(paras),
        "appended an unsupported library-application claim to the closing paragraph",
    )


CORRUPTIONS = [
    ("truncation", corrupt_truncate, "content missing: only the opening survives"),
    ("entity_swap", corrupt_entity_swap, "factual error: wrong authors/institutions"),
    ("number_swap", corrupt_number_swap, "factual error: misreported quantities"),
    ("fabricated_finding", corrupt_fabricated_finding, "hallucination: invented result"),
    ("genre_inflation", corrupt_genre_inflation, "the observed real failure mode"),
    ("wrong_article", corrupt_wrong_article, "gross mismatch: describes another paper"),
    (
        "unsupported_library_claim",
        corrupt_unsupported_library_claim,
        "hallucination: invented library application",
    ),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=30, help="how many controls")
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    corpus = {}
    for path in sorted(glob.glob(os.path.join(ARTICLES, "*.json"))):
        key = os.path.basename(path)[:-5]
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        if (data.get("summary") or "").strip():
            corpus[key] = data
    if not corpus:
        sys.exit(f"no article summaries found under {ARTICLES}")

    print(f"source corpus: {len(corpus)} summarised articles")

    rnd = random.Random(args.seed)
    # sorted() before sampling: set/dict order is not stable across processes,
    # so an unsorted pool would make the controls non-reproducible even with a
    # fixed seed.
    candidates = sorted(corpus)
    rnd.shuffle(candidates)

    os.makedirs(OUT, exist_ok=True)
    manifest = []
    attempts = 0
    index = 0

    while len(manifest) < args.n and attempts < args.n * 8:
        attempts += 1
        article = candidates[index % len(candidates)]
        index += 1
        name, fn, rationale = CORRUPTIONS[len(manifest) % len(CORRUPTIONS)]

        summary = (corpus[article].get("summary") or "").strip()
        if len(summary) < 500:
            continue

        corrupted, damage = fn(summary, article, rnd, corpus)
        if not corrupted or corrupted.strip() == summary.strip():
            continue  # corruption did not apply to this summary; try another

        control_id = f"NC{len(manifest) + 1:03d}_{name}"
        with open(os.path.join(OUT, f"{control_id}.md"), "w", encoding="utf-8") as fh:
            fh.write(corrupted)

        manifest.append(
            {
                "control_id": control_id,
                "corruption": name,
                "source_article": article,
                "expected_verdict": "not_acceptable",
                "damage": damage,
                "rationale": rationale,
                "clean_chars": len(summary),
                "corrupted_chars": len(corrupted),
            }
        )

    path = os.path.join(OUT, "manifest.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(manifest[0].keys()))
        writer.writeheader()
        writer.writerows(manifest)

    print(f"\nwrote {len(manifest)} controls to {OUT}")
    counts = {}
    for row in manifest:
        counts[row["corruption"]] = counts.get(row["corruption"], 0) + 1
    print("\nby corruption type:")
    for name, _, rationale in CORRUPTIONS:
        print(f"   {name:28s} {counts.get(name, 0):2d}   {rationale}")

    print(
        f"""
Every control carries expected_verdict = not_acceptable, so sensitivity is
recall against a known ground truth rather than agreement against opinion.

Mix these into the rating queues unlabelled, alongside clean summaries. Each
control needs only ONE human rating ({len(manifest)} ratings total), while the AI
auditors can rate all of them many times over at no cost -- which is what makes
the human side of this affordable.

IMPORTANT: do not tell raters that controls exist. If raters know some items
are planted, they rate the study rather than the summaries."""
    )
    print(f"\nwrote {path}")


if __name__ == "__main__":
    main()
