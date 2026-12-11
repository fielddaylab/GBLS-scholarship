#!/usr/bin/env python3
"""Turn draft comments into reviewable document actions.

David: "use the old version with the comments to make updates to the new
version. Put the comment and a proposed change in the Comment Actions sheet.
For obvious contributions, just make the edits directly."

THE CONSTRAINT THAT SHAPES THIS SCRIPT

Only 2 of 179 comments on the archived .docx carry `quotedFileContent` -- the
passage they were attached to -- and both of those are the agent's own. For the
177 human comments the Drive API returns no anchor at all, so there is no
mechanical way to know which sentence a comment was about.

Each comment therefore has to be LOCATED by reading it against the document,
which is inference, not lookup. That is why almost everything lands in the
sheet for review rather than being applied: a misplaced edit in a shared
manuscript is worse than a row David has to read.

WHAT COUNTS AS "OBVIOUS" (auto-applied)

Only changes where the comment names both the old and new string explicitly and
the old string occurs exactly once in the document. In practice that is date
corrections and literal find/replace instructions. Anything requiring judgement
about wording, structure, or what a source says is proposed, never applied.

    python3 26_comment_actions.py --dry-run
    python3 26_comment_actions.py --apply-obvious
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as futures
import csv
import difflib
import importlib.util
import json
import os
import re
import sys
import threading
import time

from google.oauth2 import service_account
from googleapiclient.discovery import build

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
WORK = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "draft_comments")
SA = "/opt/data/google_service_account.json"

DOC_NEW = "1r948It6D2X8LhVmJU-C-Z9ab2WJyssEocWTk1HqVByc"
SHEET = "1-kFUIZlkjMI23AMFFWqjNGjgKraBmhaqYTpVZtx1d54"
GATEWAY = "http://10.130.0.208:8000/v1"
MODEL = "class:code.paid.advanced"

SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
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
    "find_text",
    "replace_text",
    "confidence",
    "auto_applied",
    "rationale",
]

PROMPT = """You are helping revise a literature review from reviewer comments.

A reviewer left this comment on the draft. The passage it was attached to was
lost when the file was converted, so you must locate it from the comment's own
wording and the document outline below.

COMMENT (by {commenter}):
{comment}
{replies}

DOCUMENT OUTLINE (section headings, in order):
{outline}

CANDIDATE PASSAGES (the five document paragraphs most similar to the comment):
{candidates}

Decide what the comment asks for, and classify it:

  copyedit      wording, grammar, typo -- mechanical
  factual_fix   a stated fact is wrong and the correction is named
  citation      a source should be added or corrected
  definition    a term needs defining or redefining
  structure     move, split, merge or reorder content
  content_add   new substance is requested
  content_cut   something should be removed
  question      a question to the authors, no change implied
  praise        approval, no change needed
  unclear       cannot tell what is being asked

Then judge whether the change is UNAMBIGUOUS -- meaning the comment names both
the exact existing text and the exact replacement, so it could be applied by
find-and-replace with no interpretation. Date corrections and explicit "change
X to Y" instructions are unambiguous. Anything needing a judgement call about
phrasing, or any claim about what a source says, is NOT.

Respond with ONLY this JSON:
{{"action_type": "...",
  "located_section": "the heading this belongs under, or 'unknown'",
  "quoted_passage": "the exact sentence from the candidates this concerns, or ''",
  "proposed_change": "one or two sentences: what to change and to what",
  "unambiguous": true/false,
  "find_text": "exact existing text to replace, only if unambiguous",
  "replace_text": "exact replacement text, only if unambiguous",
  "confidence": "high" | "medium" | "low",
  "rationale": "one sentence on why this is or is not safe to apply directly"}}
"""


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(REPO, "human-in-the-loop-study", "analysis", "09_ai_rate_summaries.py")
    )
    if spec is None or spec.loader is None:
        sys.exit("cannot load 09_ai_rate_summaries.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def services():
    creds = service_account.Credentials.from_service_account_file(SA, scopes=SCOPES)
    return (
        build("docs", "v1", credentials=creds),
        build("sheets", "v4", credentials=creds),
    )


def read_doc(docs):
    """Return (paragraphs, outline) where paragraphs are (text, style)."""
    doc = docs.documents().get(documentId=DOC_NEW).execute()
    paragraphs, outline = [], []
    for element in doc["body"]["content"]:
        para = element.get("paragraph")
        if not para:
            continue
        text = "".join(
            r.get("textRun", {}).get("content", "")
            for r in para.get("elements", [])
        ).strip()
        if not text:
            continue
        style = para.get("paragraphStyle", {}).get("namedStyleType", "NORMAL_TEXT")
        paragraphs.append((text, style))
        if style.startswith("HEADING") or style == "TITLE":
            outline.append(text)
    return paragraphs, outline


def candidates_for(comment, paragraphs, k=5):
    """Document paragraphs most lexically similar to the comment."""
    words = set(re.findall(r"[a-z]{4,}", comment.lower()))
    scored = []
    for text, style in paragraphs:
        if style.startswith("HEADING") or style == "TITLE":
            continue
        other = set(re.findall(r"[a-z]{4,}", text.lower()))
        if not other:
            continue
        overlap = len(words & other) / max(len(words), 1)
        ratio = difflib.SequenceMatcher(None, comment[:300].lower(), text[:300].lower()).ratio()
        scored.append((overlap * 2 + ratio, text))
    scored.sort(reverse=True)
    return [t for _, t in scored[:k]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply-obvious", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    backup = os.path.join(WORK, "comments_full_backup_predelete.json")
    with open(backup, encoding="utf-8") as fh:
        comments = json.load(fh)

    # drop the agent's own comments: they are already-applied date fixes
    def is_agent(comment):
        author = comment.get("author") or {}
        blob = (
            str(author.get("displayName", ""))
            + " "
            + str(author.get("emailAddress", ""))
        ).lower()
        return "hermes-agent" in blob or "iam.gserviceaccount" in blob

    skipped_agent = sum(1 for c in comments if is_agent(c))
    comments = [c for c in comments if not is_agent(c)]
    print(f"excluded {skipped_agent} agent-authored comments (already-applied date fixes)")
    if args.limit:
        comments = comments[: args.limit]

    docs, sheets = services()
    paragraphs, outline = read_doc(docs)
    print(f"document: {len(paragraphs)} paragraphs, {len(outline)} headings")
    print(f"comments to process: {len(comments)}")

    if args.dry_run:
        print("\n--dry-run: no model calls, no writes")
        return

    harness = load_harness()
    cache_path = os.path.join(WORK, "comment_actions_cache.jsonl")

    # Resume: each analysed comment is appended as its own JSONL line, so a
    # restart (or a crash) never re-pays for work already done. The first run
    # of this script was serial and would have taken 2.4 h; parallelising it
    # only makes sense if the completed calls survive the restart.
    done = {}
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    record = json.loads(line)
                    done[record["comment_id"]] = record
                except (json.JSONDecodeError, KeyError):
                    continue
    print(f"resuming: {len(done)} comments already analysed")

    todo = [c for c in comments if c.get("id") not in done]
    print(f"to analyse now: {len(todo)}")

    lock = threading.Lock()
    stats = collections.Counter()
    started = time.time()
    progress = collections.Counter()

    def analyse(comment):
        author = (comment.get("author") or {}).get("displayName", "unknown")
        text = (comment.get("content") or "").strip()
        replies = " | ".join(
            (r.get("content") or "").strip() for r in (comment.get("replies") or [])
        )
        prompt = PROMPT.format(
            commenter=author,
            comment=text,
            replies=f"\nREPLIES: {replies}" if replies else "",
            outline="\n".join(f"- {h}" for h in outline[:60]),
            candidates="\n\n".join(
                f"[{j + 1}] {c[:700]}"
                for j, c in enumerate(candidates_for(text, paragraphs))
            ),
        )
        try:
            reply = harness.call_model(
                GATEWAY, args.model, prompt, max_tokens=1600, timeout=600
            )
            match = re.search(r"\{.*\}", reply, re.S)
            parsed = json.loads(match.group(0)) if match else {}
        except Exception as exc:  # noqa: BLE001
            parsed = {
                "action_type": "unclear",
                "rationale": f"model error: {type(exc).__name__}",
                "confidence": "low",
            }
        record = {
            "comment_id": comment.get("id"),
            "commenter": author,
            "comment": text[:800],
            "replies": replies[:500],
            "located_section": parsed.get("located_section", "unknown"),
            "quoted_passage": (parsed.get("quoted_passage") or "")[:400],
            "action_type": parsed.get("action_type", "unclear"),
            "proposed_change": (parsed.get("proposed_change") or "")[:800],
            "find_text": (parsed.get("find_text") or "")[:400],
            "replace_text": (parsed.get("replace_text") or "")[:400],
            "confidence": parsed.get("confidence", ""),
            "rationale": (parsed.get("rationale") or "")[:400],
            "_unambiguous": bool(parsed.get("unambiguous")),
        }
        with lock:
            with open(cache_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(record) + "\n")
            progress["n"] += 1
            if progress["n"] % 20 == 0:
                print(
                    f"   {progress['n']}/{len(todo)} analysed "
                    f"{time.time() - started:.0f}s",
                    flush=True,
                )
        return record

    if todo:
        with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            for record in pool.map(analyse, todo):
                done[record["comment_id"]] = record

    # keep the original comment order
    rows = []
    for i, comment in enumerate(comments, 1):
        record = done.get(comment.get("id"))
        if not record:
            continue
        record = dict(record)
        record["row"] = i
        record["auto_applied"] = ""
        rows.append(record)
        stats[record["action_type"]] += 1

    # ------------------------------------------------ apply the obvious ones
    doc_text = "\n".join(t for t, _ in paragraphs)
    applied = 0
    if args.apply_obvious:
        for row in rows:
            find = row["find_text"].strip()
            repl = row["replace_text"].strip()
            if not row["_unambiguous"] or not find or find == repl:
                continue
            if row["confidence"] != "high":
                row["auto_applied"] = "no (confidence not high)"
                continue
            occurrences = doc_text.count(find)
            if occurrences != 1:
                row["auto_applied"] = f"no ({occurrences} matches, needs unique)"
                continue
            try:
                docs.documents().batchUpdate(
                    documentId=DOC_NEW,
                    body={
                        "requests": [
                            {
                                "replaceAllText": {
                                    "containsText": {"text": find, "matchCase": True},
                                    "replaceText": repl,
                                }
                            }
                        ]
                    },
                ).execute()
                row["auto_applied"] = "YES"
                applied += 1
                doc_text = doc_text.replace(find, repl)
            except Exception as exc:  # noqa: BLE001
                row["auto_applied"] = f"failed: {type(exc).__name__}"
    else:
        for row in rows:
            row["auto_applied"] = "not attempted (--apply-obvious off)"

    # ------------------------------------------------------- write the sheet
    values = [HEADERS] + [
        [str(row[h]) for h in HEADERS] for row in rows
    ]
    sheets.spreadsheets().values().update(
        spreadsheetId=SHEET,
        range="Sheet1!A1",
        valueInputOption="RAW",
        body={"values": values},
    ).execute()

    out_csv = os.path.join(WORK, "comment_actions.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=HEADERS)
        writer.writeheader()
        for row in rows:
            writer.writerow({h: row[h] for h in HEADERS})

    print(f"\nanalysed {len(rows)} comments in {time.time() - started:.0f}s")
    print(f"auto-applied to the document: {applied}")
    print("\naction types:")
    for kind, n in stats.most_common():
        print(f"   {kind:16s} {n}")
    print(f"\nwrote {len(values) - 1} rows to the Comment Actions sheet")
    print(f"wrote {out_csv}")
    print(
        """
WHY SO FEW AUTO-APPLIED: only 2 of 179 comments retained the passage they were
attached to, so every other comment had to be located by inference. A change is
applied only when the comment names the exact old and new text AND that text
occurs exactly once in the document. Everything else is a proposal in the
sheet, because a misplaced edit in a shared manuscript costs more than a row to
read."""
    )


if __name__ == "__main__":
    main()
