#!/usr/bin/env python3
"""Generate a dated APA citation for every published version.

David, 2026-12-11: "give each version a date and an APA formatted citation."

CITATIONS ARE READ FROM THE TAGS, NOT HAND-WRITTEN. Each version's author list
is taken from the manuscript as it existed at that tag, because the list
changed: v0.1 and v0.2 carry nine authors, v0.3 carries sixteen after the
project applied its stated authorship criteria. A citation that listed today's
authors on v0.1 would misattribute it.

DATES. Two dates exist per version and they are not the same thing:
  - the tag date, which is when it was published to the site
  - the content date, which is when the text it contains was written
v0.1 and v0.2 were tagged retroactively on 2026-12-10 from material written in
June, so the content date is recorded where it is known and the publication
date is always the tag date. APA uses the publication date; the note records
the other.

    python3 .../35_version_citations.py
"""

from __future__ import annotations

import datetime as dt
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
OUTPUT = os.path.join(REPO, "living-lit-review", "output")

TITLE = "Games-based library services: A living literature review"
PUBLISHER = "Field Day Lab, University of Wisconsin\u2013Madison"
BASE_URL = "https://fielddaylab.github.io/GBLS-scholarship"

# Where the manuscript lived at each tag. The repository was restructured, so
# the path is not constant.
MANUSCRIPT_PATHS = [
    "living-lit-review/output/manuscript.md",
    "3_outputs/manuscript.md",
]

# Content dates recorded in the changelog, where they differ from the tag date.
CONTENT_DATES = {
    "v0.1": "text last edited 2026-06-18",
    "v0.2": "snapshot of the public draft as saved 2026-06-19",
}


def run(cmd):
    return subprocess.run(
        cmd, cwd=REPO, shell=True, capture_output=True, text=True
    ).stdout.strip()


def tags():
    out = run("git tag -l 'v*' --sort=version:refname")
    return [t for t in out.split("\n") if re.fullmatch(r"v\d+\.\d+", t or "")]


def tag_date(tag):
    return run(f"git for-each-ref refs/tags/{tag} --format='%(taggerdate:short)'") or run(
        f'git log -1 --format=%ad --date=format:%Y-%m-%d {tag}^{{commit}}'
    )


def authors_at(tag):
    """The author list as it stood at that tag."""
    for path in MANUSCRIPT_PATHS:
        text = run(f"git show {tag}:{path} 2>/dev/null")
        if not text:
            continue
        for line in text.split("\n")[:8]:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            line = re.sub(r"^\*\*Authors:\*\*\s*", "", line)
            if line.count(",") >= 2 and not line.startswith(">"):
                return [n.strip() for n in line.split(",") if n.strip()]
    return []


# Compound surnames cannot be detected from capitalisation: "Kim Cochran
# Kiesewetter" is first + two-word surname, while "Travis Willingham
# Windleharth" is first + middle + surname. Only the people know which, so
# compound surnames are listed explicitly.
COMPOUND_SURNAMES = {
    "Cochran Kiesewetter",
}


def apa_name(name):
    parts = [p for p in name.split() if p]
    if len(parts) < 2:
        return name
    for compound in COMPOUND_SURNAMES:
        if name.endswith(compound):
            given = name[: -len(compound)].split()
            initials = " ".join(f"{p[0]}." for p in given if p and p[0].isupper())
            return f"{compound}, {initials}"
    surname = parts[-1]
    initials = " ".join(f"{p[0]}." for p in parts[:-1] if p[0].isupper())
    return f"{surname}, {initials}"


def apa_author_string(names):
    """APA 7: list up to 20 authors, ampersand before the last."""
    formatted = [apa_name(n) for n in names]
    if not formatted:
        return "Field Day Lab"
    if len(formatted) == 1:
        return formatted[0]
    if len(formatted) <= 20:
        return ", ".join(formatted[:-1]) + f", & {formatted[-1]}"
    return ", ".join(formatted[:19]) + ", . . . " + formatted[-1]


def main():
    found = tags()
    if not found:
        sys.exit("no version tags found")

    lines = [
        "# How to cite",
        "",
        "Each version of this review is a permanent, separately citable release.",
        "Cite the version you read: the text changes between versions, and a",
        "citation without a version number does not identify what you quoted.",
        "",
        f"Generated {dt.date.today().isoformat()} from the git tags, so the author",
        "list on each citation is the one that version actually carried.",
        "",
        "---",
        "",
    ]

    rows = []
    for tag in reversed(found):  # newest first
        date = tag_date(tag)
        names = authors_at(tag)
        year = date[:4] if date else ""
        author_str = apa_author_string(names)
        url = f"{BASE_URL}/{tag}/manuscript/"
        citation = (
            f"{author_str} ({year}). *{TITLE}* ({tag}). {PUBLISHER}. {url}"
        )
        rows.append((tag, date, len(names), citation))

        lines += [
            f"## {tag} \u2014 published {date}",
            "",
            f"**{len(names)} author{'s' if len(names) != 1 else ''}**"
            + (f" \u00b7 {CONTENT_DATES[tag]}" if tag in CONTENT_DATES else ""),
            "",
            "> " + citation,
            "",
            "```",
            citation.replace("*", ""),
            "```",
            "",
            f"In-text: ({apa_name(names[0]).split(',')[0] if names else 'Field Day Lab'} "
            f"et al., {year})" if len(names) > 2 else "",
            "",
        ]

    lines += [
        "---",
        "",
        "## Citing the current version",
        "",
        "If you want whichever version is current rather than a fixed one, use",
        f"the `latest` alias \u2014 {BASE_URL}/latest/manuscript/ \u2014 and give your",
        "access date, because the target changes:",
        "",
        "> "
        + apa_author_string(authors_at(found[-1]))
        + f" ({tag_date(found[-1])[:4]}). *{TITLE}* (latest version). "
        + f"{PUBLISHER}. Retrieved {dt.date.today().strftime('%B %-d, %Y')}, from "
        + f"{BASE_URL}/latest/manuscript/",
        "",
        "A fixed version number is preferable for anything that will be read",
        "later.",
        "",
        "## Why the author list differs between versions",
        "",
        "The project lists as an author everyone who attended at least one",
        "meeting and made a substantive contribution \u2014 adding sources, coding",
        "articles against the shared taxonomy, reviewing machine-generated",
        "summaries, or commenting substantively on the draft \u2014 and as a",
        "contributor everyone who participated in a smaller way. That criterion",
        "was applied to the full participation record for v0.3, which is why it",
        "carries sixteen authors where v0.1 and v0.2 carry nine.",
        "",
        "## Dates",
        "",
        "| version | published | text written |",
        "| --- | --- | --- |",
    ]
    for tag, date, _, _ in rows:
        lines.append(f"| {tag} | {date} | {CONTENT_DATES.get(tag, 'same release cycle')} |")
    lines += [
        "",
        "v0.1 and v0.2 were tagged on the same day, retroactively, from material",
        "written in June 2026. The publication date is the tag date; the date the",
        "text was written is recorded above where the two differ.",
        "",
    ]

    out = os.path.join(OUTPUT, "citation.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(l for l in lines if l is not None) + "\n")

    for tag, date, n, citation in rows:
        print(f"{tag}  {date}  {n:2d} authors")
        print(f"   {citation[:120]}...")
    print(f"\nwrote {out} ({os.path.getsize(out):,} bytes)")


if __name__ == "__main__":
    main()
