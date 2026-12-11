#!/usr/bin/env python3
"""Stage 7a — build the claim-to-source map for the existing manuscript.

PREREQUISITE for any paragraph rewrite. Only 87 of 153 references carry a
formal in-text citation, so most paragraphs assert something without naming
the source it rests on. A rewriter that cannot see what a sentence rests on
will paraphrase it and silently reattribute it, and no downstream audit can
catch that: the audit checks the NEW article against ITS source and has no way
to know that sentence three no longer means what its original source said.

So before anything is rewritten, every paragraph gets a source map:

  - explicit: works named in the paragraph's own in-text citations
  - inferred: corpus articles whose summary overlaps the paragraph's claims,
              proposed with a score and never treated as established

A paragraph with no explicit source and only weak inferred matches is marked
`rewritable: false`. It can be appended to; it must not be rewritten, because
there is nothing to preserve a rewrite against.

    python3 pipeline/7_place/30_build_source_map.py
    python3 pipeline/7_place/30_build_source_map.py --min-score 0.12

Writes data/integration/source_map.json and a human-readable summary.
"""

from __future__ import annotations

import argparse
import collections
import csv
import glob
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
MANUSCRIPT = os.path.join(REPO, "living-lit-review", "output", "manuscript.md")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "integration")

# A paragraph is rewritable only if we can say what it rests on.
MIN_INFERRED_SCORE = 0.10
MIN_SOURCES_TO_REWRITE = 1

STOP = set(
    """the a an and or of to in for on with by as at from that this these those is are was
were be been being it its their there here which who whom whose what when where how why not
no but if then than so such can could should would may might must will shall do does did
have has had we you they them us our your more most some any all both each few other own
same too very just also about into over under between during without within through across
against above below after before again further once only than now also however therefore
thus while because although often typically generally largely rather both either neither""".split()
)


def tokens(text):
    return [w for w in re.findall(r"[a-z][a-z'-]{2,}", (text or "").lower()) if w not in STOP]


def read_manuscript():
    """Paragraphs with heading context and stable ids."""
    with open(MANUSCRIPT, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    out, h1, h2, in_refs = [], "", "", False
    for n, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^#\s", line):
            h1 = re.sub(r"^#+\s*", "", line)
            h2 = ""
            in_refs = "reference" in h1.lower() or "bibliograph" in h1.lower()
            continue
        if re.match(r"^#+\s", line):
            h2 = re.sub(r"^#+\s*", "", line)
            continue
        if in_refs or line.startswith("|") or line.startswith(">"):
            continue
        if len(line.split()) < 12:
            continue
        out.append(
            {
                "para_id": f"P{len(out) + 1:04d}",
                "line": n,
                "h1": h1,
                "h2": h2 or h1,
                "words": len(line.split()),
                "text": line,
            }
        )
    return out


def load_corpus():
    corpus = []
    for path in sorted(glob.glob(os.path.join(ARTICLES, "*.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (json.JSONDecodeError, OSError):
            continue
        citation = (data.get("citation") or "").strip()
        if not citation:
            continue
        key = os.path.basename(path)[:-5]
        surname = ""
        m = re.match(r"^([A-Z][A-Za-z\u2019'-]+)", citation)
        if m:
            surname = m.group(1)
        year = ""
        y = re.search(r"\((\d{4})\)|\b(19|20)\d{2}\b", citation)
        if y:
            year = re.sub(r"[()]", "", y.group(0))
        blob = f"{citation} {(data.get('summary') or '')[:4000]}"
        corpus.append(
            {
                "key": key,
                "citation": citation,
                "surname": surname,
                "year": year,
                "tokens": collections.Counter(tokens(blob)),
            }
        )
    n = len(corpus)
    df = collections.Counter()
    for article in corpus:
        for term in article["tokens"]:
            df[term] += 1
        article["norm"] = math.sqrt(sum(v * v for v in article["tokens"].values())) or 1.0
    idf = {t: math.log(1 + n / (1 + c)) for t, c in df.items()}
    return corpus, idf


def explicit_citations(text):
    """Surnames named in the paragraph's own in-text citations."""
    found = set()
    for block in re.findall(r"\(([^)]{0,200}?(?:19|20)\d{2}[a-z]?[^)]{0,80})\)", text):
        for part in re.split(r";", block):
            m = re.match(r"\s*([A-Z][A-Za-z\u2019'-]+)", part)
            if m:
                found.add(m.group(1))
    for m in re.finditer(
        r"\b([A-Z][A-Za-z\u2019'-]+)(?:,?\s+(?:et al\.|and|&)\s+[A-Z][A-Za-z\u2019'-]+)*"
        r"\s*\((?:19|20)\d{2}[a-z]?\)",
        text,
    ):
        found.add(m.group(1))
    return found


def score(paragraph_tokens, pnorm, article, idf):
    shared = set(paragraph_tokens) & set(article["tokens"])
    if not shared:
        return 0.0
    dot = sum(
        paragraph_tokens[t] * article["tokens"][t] * (idf.get(t, 1.0) ** 2) for t in shared
    )
    return dot / (pnorm * article["norm"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-score", type=float, default=MIN_INFERRED_SCORE)
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()

    paragraphs = read_manuscript()
    corpus, idf = load_corpus()
    by_surname = collections.defaultdict(list)
    for article in corpus:
        if article["surname"]:
            by_surname[article["surname"]].append(article)

    print(f"manuscript: {len(paragraphs)} body paragraphs")
    print(f"corpus: {len(corpus)} articles with citations")

    rows = []
    for para in paragraphs:
        counts = collections.Counter(tokens(para["text"]))
        pnorm = math.sqrt(sum(v * v for v in counts.values())) or 1.0

        named = explicit_citations(para["text"])
        explicit = []
        for surname in sorted(named):
            for article in by_surname.get(surname, []):
                explicit.append({"key": article["key"], "surname": surname,
                                 "citation": article["citation"][:160]})

        scored = sorted(
            ((score(counts, pnorm, a, idf), a) for a in corpus), key=lambda x: -x[0]
        )[: args.top]
        inferred = [
            {
                "key": a["key"],
                "score": round(s, 4),
                "citation": a["citation"][:160],
            }
            for s, a in scored
            if s >= args.min_score
        ]

        # A rewrite needs something to preserve against.
        n_sources = len(explicit) + len(inferred)
        rows.append(
            {
                **{k: para[k] for k in ("para_id", "line", "h1", "h2", "words")},
                "text": para["text"],
                "explicit_surnames": sorted(named),
                "explicit": explicit,
                "inferred": inferred,
                "rewritable": bool(explicit) or n_sources >= MIN_SOURCES_TO_REWRITE,
                "rewritable_reason": (
                    "explicit citation present"
                    if explicit
                    else (
                        f"{len(inferred)} inferred source(s) above {args.min_score}"
                        if inferred
                        else "NO identifiable source: appendable, not rewritable"
                    )
                ),
            }
        )

    os.makedirs(OUT, exist_ok=True)
    out_path = os.path.join(OUT, "source_map.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1, ensure_ascii=False)

    csv_path = os.path.join(OUT, "source_map.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            ["para_id", "line", "h1", "h2", "words", "n_explicit", "n_inferred",
             "rewritable", "reason", "top_inferred_key", "top_inferred_score"]
        )
        for r in rows:
            writer.writerow(
                [r["para_id"], r["line"], r["h1"], r["h2"], r["words"],
                 len(r["explicit"]), len(r["inferred"]), int(r["rewritable"]),
                 r["rewritable_reason"],
                 r["inferred"][0]["key"] if r["inferred"] else "",
                 r["inferred"][0]["score"] if r["inferred"] else ""]
            )

    with_explicit = sum(1 for r in rows if r["explicit"])
    rewritable = sum(1 for r in rows if r["rewritable"])
    print(
        f"""
paragraphs with an explicit in-text citation   {with_explicit:4d} ({with_explicit / len(rows):.0%})
paragraphs with only inferred sources          {sum(1 for r in rows if not r['explicit'] and r['inferred']):4d}
paragraphs with NO identifiable source         {len(rows) - rewritable:4d}  <- appendable, NOT rewritable
rewritable                                     {rewritable:4d} ({rewritable / len(rows):.0%})"""
    )
    print(f"\nwrote {out_path}")
    print(f"wrote {csv_path}")
    print(
        """
The non-rewritable paragraphs are not a failure of this script; they are the
measured state of the manuscript. Stage 8 refuses to rewrite them, which is the
point: a paragraph whose sources are unknown cannot be verified after a
rewrite."""
    )


if __name__ == "__main__":
    main()
