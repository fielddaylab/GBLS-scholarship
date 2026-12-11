#!/usr/bin/env python3
"""Match citation requests to the coded corpus, and apply the safe edits.

Two jobs the first pass left undone:

  1. The `auto_applied` column was blank on all 186 rows. It now records WHY a
     change was or was not applied, which is the information David actually
     needs when reading the sheet.

  2. 46 comments ask for a citation ("this should cite something on X"). The
     project has 336 coded articles with titles, abstracts and taxonomy
     labels, so for most of those a specific article can be proposed by
     searching the corpus. The first pass never attempted it.

WHAT GETS APPLIED TO THE DOCUMENT

Only citation insertions, and only when all of these hold:

  - the comment asks for a citation
  - a corpus article matches with a strong lexical score
  - the target sentence is located and occurs EXACTLY ONCE in the document
  - the insertion is additive: a parenthetical citation appended to an
    existing sentence, never a rewrite of it

Additive citation insertion is the one edit class that is safe to automate
here: if the match is wrong the sentence still reads correctly and the citation
is visibly wrong rather than silently wrong. Rewriting prose is not reversible
by inspection, so content_add, structure and definition requests stay as
proposals no matter how confident the model is.

    python3 27_citation_matches.py --dry-run
    python3 27_citation_matches.py --apply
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

from google.oauth2 import service_account
from googleapiclient.discovery import build

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
WORK = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "draft_comments")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
SA = "/opt/data/google_service_account.json"

DOC = "1r948It6D2X8LhVmJU-C-Z9ab2WJyssEocWTk1HqVByc"
SHEET = "1-kFUIZlkjMI23AMFFWqjNGjgKraBmhaqYTpVZtx1d54"

SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/spreadsheets",
]

HEADERS = [
    "row",
    "commenter",
    "comment",
    "replies",
    "located_section",
    "quoted_passage",
    "action_type",
    "proposed_change",
    "suggested_citation",
    "citation_key",
    "match_score",
    "confidence",
    "auto_applied",
    "rationale",
]

STOP = set(
    """the a an and or of to in for on with by as at from that this these those is are was
were be been being it its their there here which who whom whose what when where how why not
no but if then than so such can could should would may might must will shall do does did
have has had i we you they he she them us our your his her my me more most some any all
both each few other own same too very just also about into over under between during
without within through across against above below after before again further once only
own than s t don now d ll m o re ve y ain aren couldn didn doesn hadn hasn haven isn ma
mightn mustn needn shan shouldn wasn weren won wouldn""".split()
)


def tokens(text):
    return [
        w
        for w in re.findall(r"[a-z][a-z'-]{2,}", (text or "").lower())
        if w not in STOP
    ]


def load_corpus():
    """article_id -> {citation, title-ish text, searchable blob}."""
    corpus = []
    for path in sorted(glob.glob(os.path.join(ARTICLES, "*.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (json.JSONDecodeError, OSError):
            continue
        key = os.path.basename(path)[:-5]
        citation = (data.get("citation") or "").strip()
        summary = (data.get("summary") or "")[:3000]
        if not citation:
            continue
        corpus.append(
            {
                "key": key,
                "citation": citation,
                "blob": f"{citation} {summary}",
                "tokens": collections.Counter(tokens(f"{citation} {summary}")),
            }
        )
    return corpus


def build_idf(corpus):
    df = collections.Counter()
    for article in corpus:
        for term in article["tokens"]:
            df[term] += 1
        article["len"] = math.sqrt(sum(v * v for v in article["tokens"].values())) or 1.0
    n = len(corpus)
    return {t: math.log(1 + n / (1 + c)) for t, c in df.items()}


def match(query, corpus, idf, k=3):
    """TF-IDF cosine against each article's citation + summary."""
    q = collections.Counter(tokens(query))
    if not q:
        return []
    qlen = math.sqrt(sum(v * v for v in q.values())) or 1.0
    scored = []
    for article in corpus:
        shared = set(q) & set(article["tokens"])
        if not shared:
            continue
        dot = sum(
            q[t] * article["tokens"][t] * (idf.get(t, 1.0) ** 2) for t in shared
        )
        scored.append((dot / (qlen * article["len"]), article))
    scored.sort(key=lambda x: -x[0])
    return scored[:k]


def services():
    creds = service_account.Credentials.from_service_account_file(SA, scopes=SCOPES)
    return (
        build("docs", "v1", credentials=creds),
        build("sheets", "v4", credentials=creds),
    )


def doc_paragraphs(docs):
    doc = docs.documents().get(documentId=DOC).execute()
    out = []
    for element in doc["body"]["content"]:
        para = element.get("paragraph")
        if not para:
            continue
        text = "".join(
            r.get("textRun", {}).get("content", "") for r in para.get("elements", [])
        )
        if text.strip():
            out.append(
                {
                    "start": element["startIndex"],
                    "end": element["endIndex"],
                    "text": text,
                    "style": para.get("paragraphStyle", {}).get(
                        "namedStyleType", "NORMAL_TEXT"
                    ),
                }
            )
    return out


def short_cite(citation):
    """'Author (Year)' from a full reference string."""
    year = re.search(r"\((\d{4})\)|\b(19|20)\d{2}\b", citation)
    year_text = ""
    if year:
        year_text = re.sub(r"[()]", "", year.group(0))
    first = citation.split(",")[0].strip()
    first = re.sub(r"^(The|A|An)\s+", "", first)
    surname = first.split()[-1] if first.split() else first
    if len(surname) < 2:
        surname = first
    return f"{surname} {year_text}".strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--min-score", type=float, default=0.18)
    args = parser.parse_args()

    actions_path = os.path.join(WORK, "comment_actions.csv")
    with open(actions_path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    cache_path = os.path.join(WORK, "comment_actions_cache.jsonl")
    unambiguous = {}
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    record = json.loads(line)
                    unambiguous[record["comment"][:120]] = record.get("_unambiguous")
                except (json.JSONDecodeError, KeyError):
                    continue

    corpus = load_corpus()
    idf = build_idf(corpus)
    print(f"corpus: {len(corpus)} articles with citations")
    print(f"comment actions: {len(rows)}")

    docs, sheets = services()
    paragraphs = doc_paragraphs(docs)
    full_text = "".join(p["text"] for p in paragraphs)

    citation_rows = [r for r in rows if r["action_type"] == "citation"]
    print(f"citation requests to match: {len(citation_rows)}")

    applied = 0
    stats = collections.Counter()

    for row in rows:
        kind = row["action_type"]
        row.setdefault("suggested_citation", "")
        row.setdefault("citation_key", "")
        row.setdefault("match_score", "")

        # ---------------------------------------- explain every non-application
        if kind in ("praise", "question"):
            row["auto_applied"] = f"no — {kind}, no document change requested"
            stats["no_change_requested"] += 1
        elif kind == "unclear":
            row["auto_applied"] = "no — request could not be interpreted"
            stats["unclear"] += 1
        elif kind in ("content_add", "content_cut", "structure", "definition"):
            row["auto_applied"] = (
                f"no — {kind} requires authorship judgement, not a mechanical edit"
            )
            stats["needs_author"] += 1
        elif kind == "copyedit":
            row["auto_applied"] = (
                "no — comment does not name exact replacement text"
            )
            stats["copyedit_no_strings"] += 1
        elif kind == "factual_fix":
            row["auto_applied"] = "no — correction not stated as exact find/replace"
            stats["factual_no_strings"] += 1

        # --------------------------------------------- match citation requests
        if kind != "citation":
            continue

        query = f"{row['comment']} {row['proposed_change']} {row['quoted_passage']}"
        hits = match(query, corpus, idf, k=3)
        if not hits:
            row["auto_applied"] = "no — no corpus article matched the request"
            stats["citation_no_match"] += 1
            continue

        score, best = hits[0]
        row["suggested_citation"] = best["citation"][:300]
        row["citation_key"] = best["key"]
        row["match_score"] = f"{score:.3f}"
        alternates = "; ".join(
            f"{a['key']} ({s:.2f})" for s, a in hits[1:]
        )
        if alternates:
            row["rationale"] = (row["rationale"] + f" | alternates: {alternates}")[:400]

        if score < args.min_score:
            row["auto_applied"] = (
                f"no — best corpus match too weak ({score:.3f} < {args.min_score})"
            )
            stats["citation_weak"] += 1
            continue

        passage = (row["quoted_passage"] or "").strip()
        if not passage or len(passage) < 40:
            row["auto_applied"] = "no — target sentence not located precisely enough"
            stats["citation_no_anchor"] += 1
            continue
        if full_text.count(passage) != 1:
            row["auto_applied"] = (
                f"no — target text occurs {full_text.count(passage)}x, needs exactly 1"
            )
            stats["citation_ambiguous_anchor"] += 1
            continue

        if not args.apply:
            row["auto_applied"] = f"ELIGIBLE — would insert ({short_cite(best['citation'])})"
            stats["citation_eligible"] += 1
            continue

        insert = f" ({short_cite(best['citation'])})"
        try:
            docs.documents().batchUpdate(
                documentId=DOC,
                body={
                    "requests": [
                        {
                            "replaceAllText": {
                                "containsText": {"text": passage, "matchCase": True},
                                "replaceText": passage.rstrip().rstrip(".")
                                + insert
                                + ".",
                            }
                        }
                    ]
                },
            ).execute()
            row["auto_applied"] = f"YES — inserted {insert.strip()}"
            applied += 1
            stats["citation_applied"] += 1
            full_text = full_text.replace(passage, passage + insert)
        except Exception as exc:  # noqa: BLE001
            row["auto_applied"] = f"failed: {type(exc).__name__}"
            stats["citation_failed"] += 1

    # ----------------------------------------------------------- write outputs
    values = [HEADERS] + [[str(row.get(h, "")) for h in HEADERS] for row in rows]
    sheets.spreadsheets().values().update(
        spreadsheetId=SHEET,
        range="Sheet1!A1",
        valueInputOption="RAW",
        body={"values": values},
    ).execute()

    with open(actions_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=HEADERS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"\ncitations inserted into the document: {applied}")
    print("\ndisposition of all 186 rows:")
    for reason, n in stats.most_common():
        print(f"   {reason:28s} {n}")
    print(f"\nwrote {len(values) - 1} rows to the sheet and to {actions_path}")
    if not args.apply:
        print("\n(--apply not set: eligible edits are marked, not written)")


if __name__ == "__main__":
    main()
