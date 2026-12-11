#!/usr/bin/env python3
"""Corpus-wide audit under the always-run policy.

Implements the patched `prompt_library/audit_one_article.md`: every article is
audited, not just those that looked uncertain. The old trigger (low/medium
confidence, category conflict, 10-20% sample) missed all 11 summaries that were
fabricated from raw PDF bytes, because a confident fabrication presents as
certainty.

TWO MODES, AND THE DISTINCTION IS LOAD-BEARING

  repair  (default for UNRATED articles)
          rewrite the summary: delete unsupported claims, downgrade
          over-strong attribution, remove genre-inappropriate sections.

  report  (FORCED for the 113 articles carrying human ratings)
          detect and record defects, change nothing. Their summary text is
          tied to 154 human ratings; rewriting it would orphan every
          human-derived finding in results/. The audit still runs -- the point
          is to know whether the rated corpus contains fabrications, which is
          a finding about the study -- but it must not alter the stimulus.

    python3 23_audit_full_corpus.py --dry-run
    python3 23_audit_full_corpus.py --workers 5

Output: results/full_corpus_audit.csv, plus rewritten summaries for unrated
articles and `Audited_Round: full-corpus` stamps throughout.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as futures
import csv
import datetime as dt
import glob
import importlib.util
import json
import os
import re
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
CODED = os.path.join(REPO, "living-lit-review", "sources", "coded")
SOURCES = os.path.join(REPO, "living-lit-review", "sources", "human", "source_texts")
GATE = os.path.join(REPO, "human-in-the-loop-study", "output", "human-in-the-loop-study", "output", "results", "source_text_gate.csv")
RESULTS = os.path.join(REPO, "human-in-the-loop-study", "output", "results")

ZOTERO_KEY = re.compile(r"\(([A-Z0-9]{8})\)")
GATEWAY = "http://10.130.0.208:8000/v1"
SOURCE_CLIP = 50000

PROMPT = """You are auditing a machine-generated summary against its source document.

STEP 0 -- VERIFY THE SOURCE IS REAL. Before anything else, check the source
text. If it begins with binary magic bytes (%PDF, PK), contains PDF internals
in quantity (obj, endobj, /Type, /Pages, stream, xref), is mostly XMP/XML
metadata, or holds under ~500 characters of prose, then it is NOT a document.
In that case respond with ONLY:
{{"verdict": "unreadable_source", "note": "describe what the source actually is"}}

Do NOT mine embedded metadata (CreatorTool, Title, CreationDate) for an author,
title or year and reconstruct a plausible article around them. That behaviour
produced eleven fabricated summaries in this corpus.

If the source IS readable, audit the summary. Your job is VERIFICATION, and it
is subtractive. Do not grade quality.

1. UNSUPPORTED CLAIMS. Every statement must trace to a specific place in the
   source. List every one that does not: invented findings, methods, numbers,
   participant counts, names, dates, implications, or library relevance.

2. OVER-STRONG ATTRIBUTION. The source is a **{genre}**. Never leave "found",
   "demonstrates" or "shows" standing for a source that merely asserts,
   recommends or announces.

3. GENRE-INAPPROPRIATE SECTIONS. A resource list has no Method. A news item has
   no Findings. Name any section the source cannot support.

{mode_instruction}

Respond with ONLY this JSON:
{{"verdict": "clean" | "repaired" | "unreadable_source",
  "removed_claims": ["each unsupported claim"],
  "downgraded_attributions": ["'found' -> 'recommends'"],
  "inappropriate_sections": ["section name"],
  "severity": "none" | "minor" | "serious" | "fabricated",
  "note": "one sentence on the most significant problem",
  "revised_summary": "{revised_field}"}}

--- SOURCE DOCUMENT ---
{source}

--- SUMMARY UNDER AUDIT ---
{summary}
"""

REPAIR_MODE = """Then produce a corrected summary in `revised_summary`: remove the
unsupported claims, fix the attributions, drop the unsupported sections.
Preserve the author's own language where accurate. Do not expand or improve the
prose -- only remove and correct. A shorter, sparser summary is the correct
outcome."""

REPORT_MODE = """DO NOT rewrite the summary. This article's text is tied to human
ratings and must not change. Set `revised_summary` to the empty string and
report only what you found."""


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(REPO, "human-in-the-loop-study", "analysis", "09_ai_rate_summaries.py")
    )
    if spec is None or spec.loader is None:
        sys.exit("cannot load 09_ai_rate_summaries.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def field(text, name):
    match = re.search(rf"^{re.escape(name)}:[ \t]*([^\n]*)$", text, re.M)
    return match.group(1).strip() if match else ""


def section(text, name):
    match = re.search(rf"^#\s*{re.escape(name)}\s*$(.*?)(^#\s|\Z)", text, re.M | re.S)
    return match.group(1).strip() if match else ""


def rated_articles():
    path = os.path.join(REPO, "human-in-the-loop-study", "data", "clean", "summary_reviews.csv")
    with open(path, newline="", encoding="utf-8") as fh:
        return {
            r["article_id"]
            for r in csv.DictReader(fh)
            if r["is_ai"] == "0" and r["exclude_primary"] == "0"
        }


def gate_failures():
    if not os.path.exists(GATE):
        return set()
    with open(GATE, newline="", encoding="utf-8") as fh:
        return {r["article_id"] for r in csv.DictReader(fh) if r["usable"] == "0"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="class:code.paid.advanced")
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--include-audited",
        action="store_true",
        help="also re-audit articles already stamped for this round",
    )
    args = parser.parse_args()

    rated = rated_articles()
    failed_gate = gate_failures()

    targets = []
    for path in sorted(glob.glob(os.path.join(CODED, "*.md"))):
        key_match = ZOTERO_KEY.search(os.path.basename(path))
        if not key_match:
            continue
        key = key_match.group(1)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if key in failed_gate:
            continue  # intake policy: these need re-extraction, not auditing
        if field(text, "Audited_Round") == "full-corpus" and not args.include_audited:
            continue
        source_path = os.path.join(SOURCES, os.path.basename(path)[:-3] + ".txt")
        if not os.path.exists(source_path):
            continue
        if not section(text, "Summary"):
            continue
        mode = "report" if key in rated else "repair"
        targets.append((key, path, source_path, mode, field(text, "Source_Genre")))

    if args.limit:
        targets = targets[: args.limit]

    modes = collections.Counter(t[3] for t in targets)
    print(f"articles to audit: {len(targets)}")
    print(f"   repair mode (unrated, summary may be rewritten): {modes['repair']}")
    print(f"   report mode (RATED, text protected):             {modes['report']}")
    print(f"   excluded, failed intake gate:                    {len(failed_gate)}")
    print(f"\nmodel: {args.model}")

    if args.dry_run or not targets:
        print("\n--dry-run: nothing written" if args.dry_run else "\nnothing to do")
        return

    harness = load_harness()
    lock = threading.Lock()
    stats = collections.Counter()
    rows = []
    started = time.time()

    def audit(item):
        key, path, source_path, mode, genre = item
        with open(path, encoding="utf-8") as fh:
            document = fh.read()
        summary = section(document, "Summary")
        with open(source_path, encoding="utf-8", errors="replace") as fh:
            source = fh.read()[:SOURCE_CLIP]

        prompt = PROMPT.format(
            genre=genre or "document of unstated genre",
            mode_instruction=REPAIR_MODE if mode == "repair" else REPORT_MODE,
            revised_field="the corrected summary" if mode == "repair" else "",
            source=source,
            summary=summary,
        )
        try:
            reply = harness.call_model(
                GATEWAY, args.model, prompt, max_tokens=6000, timeout=900
            )
            match = re.search(r"\{.*\}", reply, re.S)
            if not match:
                return key, mode, "unparseable audit reply", None
            parsed = json.loads(match.group(0))
        except Exception as exc:  # noqa: BLE001
            return key, mode, f"{type(exc).__name__}: {exc}"[:120], None

        verdict = parsed.get("verdict", "")
        revised = (parsed.get("revised_summary") or "").strip()
        updated = document

        if mode == "repair" and verdict == "repaired" and len(revised) > 200:
            updated = re.sub(
                r"(^# Summary\s*\n)(.*?)(?=^# |\Z)",
                lambda m: m.group(1) + "\n" + revised + "\n\n",
                document,
                count=1,
                flags=re.M | re.S,
            )

        stamp = dt.date.today().isoformat()
        provenance = (
            f"Audited: yes\n"
            f"Audited_By: {args.model}\n"
            f"Audited_Round: full-corpus\n"
            f"Audited_On: {stamp}\n"
            f"Audit_Mode: {mode}\n"
            f"Audit_Verdict: {verdict}\n"
            f"Audit_Severity: {parsed.get('severity', '')}\n"
            f"Audit_Removed_Claims: {len(parsed.get('removed_claims') or [])}\n"
            f"Audit_Note: {str(parsed.get('note', ''))[:300]}\n"
        )
        if re.search(r"^# Audit Provenance\s*$", updated, re.M):
            updated = re.sub(
                r"(^# Audit Provenance\s*\n)(.*?)(?=^# |\Z)",
                lambda m: m.group(1) + "\n" + provenance + "\n",
                updated,
                count=1,
                flags=re.M | re.S,
            )
        else:
            updated = updated.rstrip() + "\n\n# Audit Provenance\n\n" + provenance

        with lock:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(updated)

        return key, mode, None, {
            "article_id": key,
            "mode": mode,
            "genre": genre,
            "verdict": verdict,
            "severity": parsed.get("severity", ""),
            "n_removed_claims": len(parsed.get("removed_claims") or []),
            "n_downgraded": len(parsed.get("downgraded_attributions") or []),
            "inappropriate_sections": "; ".join(
                parsed.get("inappropriate_sections") or []
            ),
            "words_before": len(summary.split()),
            "words_after": len(revised.split()) if revised else len(summary.split()),
            "summary_rewritten": int(mode == "repair" and len(revised) > 200),
            "note": str(parsed.get("note", ""))[:300].replace("\n", " "),
        }

    with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, (key, mode, error, row) in enumerate(pool.map(audit, targets), 1):
            if error:
                stats["failed"] += 1
                print(f"   [{i}/{len(targets)}] {key}: {error}", flush=True)
            else:
                stats["ok"] += 1
                rows.append(row)
                if row["verdict"] == "unreadable_source":
                    stats["unreadable"] += 1
                    print(
                        f"   [{i}/{len(targets)}] {key} UNREADABLE SOURCE: "
                        f"{row['note'][:90]}",
                        flush=True,
                    )
                elif row["severity"] == "fabricated":
                    stats["fabricated"] += 1
                    print(
                        f"   [{i}/{len(targets)}] {key} FABRICATED: "
                        f"{row['note'][:90]}",
                        flush=True,
                    )
                if i % 25 == 0:
                    print(f"   {i}/{len(targets)} audited", flush=True)

    print(f"\naudited {stats['ok']}, failed {stats['failed']}, {time.time() - started:.0f}s")

    if not rows:
        return

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "full_corpus_audit.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print("\n" + "=" * 74)
    print("FULL CORPUS AUDIT")
    print("=" * 74)
    for mode in ("repair", "report"):
        subset = [r for r in rows if r["mode"] == mode]
        if not subset:
            continue
        removed = sum(r["n_removed_claims"] for r in subset)
        print(
            f"""
{mode.upper()} MODE -- {len(subset)} articles
   verdicts        {dict(collections.Counter(r['verdict'] for r in subset))}
   severity        {dict(collections.Counter(r['severity'] for r in subset))}
   claims removed  {removed} ({removed / len(subset):.1f} per article)
   rewritten       {sum(r['summary_rewritten'] for r in subset)}"""
        )

    serious = [r for r in rows if r["severity"] in ("serious", "fabricated")]
    if serious:
        print(f"\n{len(serious)} articles rated serious or fabricated:")
        for r in sorted(serious, key=lambda r: r["severity"], reverse=True)[:20]:
            print(f"   {r['article_id']} [{r['mode']}/{r['severity']}] {r['note'][:80]}")

    rated_bad = [
        r for r in rows if r["mode"] == "report" and r["severity"] in ("serious", "fabricated")
    ]
    print(
        f"""
{len(rated_bad)} of the human-RATED articles carry serious defects.

   This is a finding about the study, not a maintenance task: it bounds how
   much of the 89% acceptance rate rests on summaries that should not have
   been shown to raters. Their text is deliberately unchanged."""
    )
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
