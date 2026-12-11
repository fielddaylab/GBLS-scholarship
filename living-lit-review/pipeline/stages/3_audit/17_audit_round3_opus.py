#!/usr/bin/env python3
"""Stage 2 audit of round-3 summaries with claude-opus-5.

Opus reads the source and the generated summary and repairs the summary: it
removes unsupported claims, downgrades over-strong attribution, and flags
sections that should not exist for the document's genre. It then records what
it changed in `# Audit Provenance`.

    python3 17_audit_round3_opus.py --dry-run
    python3 17_audit_round3_opus.py --limit 20

WHY OPUS, AND WHAT THIS AUDIT CAN AND CANNOT DO

Opus is used here as a *repair* pass, not as a quality judge. That distinction
is load-bearing. The audit run established that a frontier LLM auditor scoring
summaries against a rubric does **not** reproduce human quality judgement
(r = -0.011; it rated human-rejected summaries slightly higher than accepted
ones). So this script never asks "is this good". It asks three narrow,
checkable questions:

  1. Does every claim appear in the source?           (verifiable)
  2. Is the attribution stronger than the genre warrants?  (verifiable)
  3. Do any sections exist that the genre contract forbids? (mechanical)

Those are tasks the auditor demonstrably can do -- it caught 100% of seeded
corruptions, including fabricated findings and entity swaps -- as opposed to
the global quality judgement it demonstrably cannot.

PROVENANCE WARNING: an Opus-audited round-3 summary is a joint product of
qwen3-14b and claude-opus-5, which is a DIFFERENT generator from plain
qwen3-14b. The 89% human acceptance result covers unaudited Qwen3-14B-AWQ
output only. Audited summaries need their own human ratings before any trust
claim attaches to them. `Coded_By` and `Audited_By` record this.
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
AUDIT_MODEL = "class:code.paid.advanced"  # claude-fable-5-1 / opus family

SOURCE_CLIP = 50000

CONTRACT = {
    "research_study": ["Purpose", "Method", "Population and Data", "Findings", "Implications"],
    "literature_review": ["Purpose", "Method", "Population and Data", "Findings", "Implications"],
    "theoretical_or_conceptual": ["Purpose", "Argument", "Implications"],
    "practitioner_report": ["Purpose", "Method", "Population and Data", "Findings", "Implications"],
    "toolkit_or_guidance": ["Purpose", "Contents", "Implications"],
    "resource_list_or_link_guide": ["Purpose", "Contents"],
    "news_or_promotional": ["Purpose", "What is announced"],
    "other": ["Purpose", "Contents"],
}

PROMPT = """You are auditing a machine-generated summary against its source document.

Your job is REPAIR, not grading. Do not score the summary. Make these three
checks and fix what you find:

1. UNSUPPORTED CLAIMS. Every statement in the summary must be traceable to the
   source. Delete or correct anything that is not: invented findings, invented
   methods, invented numbers, invented names, invented dates, invented library
   relevance. When in doubt, remove rather than soften.

2. OVER-STRONG ATTRIBUTION. The document's genre is **{genre}**. Appropriate
   verbs for this genre: {verbs}. Downgrade anything stronger -- never leave
   "found", "demonstrates" or "shows" standing for a source that merely
   asserts or recommends. Do not raise the document's apparent epistemic
   status.

3. FORBIDDEN SECTIONS. For genre {genre}, only these sections are permitted:
   {permitted}
   If the summary contains any other analytic section, say so.

Preserve the author's own language and voice where it is accurate. Do not
expand, elaborate or improve the prose; only remove and correct. A shorter,
sparser summary is the correct outcome when the source does not support more.

Respond with ONLY this JSON:
{{"revised_summary": "the corrected prose summary",
  "removed_claims": ["each unsupported claim you deleted"],
  "downgraded_attributions": ["each verb change, as 'found -> recommends'"],
  "forbidden_sections": ["any section that should not exist for this genre"],
  "verdict": "clean" | "repaired",
  "note": "one sentence on the most significant problem, or what was fine"}}

--- SOURCE DOCUMENT ---
{source}

--- SUMMARY TO AUDIT ---
{summary}
"""


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(REPO, "human-in-the-loop-study", "analysis", "09_ai_rate_summaries.py")
    )
    module = importlib.util.module_from_spec(spec)
    if spec is None or spec.loader is None:
        sys.exit("cannot load 09_ai_rate_summaries.py")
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
    if not os.path.exists(path):
        return set()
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
    parser.add_argument("--model", default=AUDIT_MODEL)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    rated = rated_articles()
    failed = gate_failures()

    targets = []
    for path in sorted(glob.glob(os.path.join(CODED, "*.md"))):
        key_match = ZOTERO_KEY.search(os.path.basename(path))
        if not key_match:
            continue
        key = key_match.group(1)
        if key in rated or key in failed:
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if "round3" not in field(text, "Coded_By"):
            continue  # only audit round-3 output
        # Do NOT skip on Audited_By alone: the preserved tail still carries the
        # audit stamp from the round-2 pass over the old qwen4 text, so every
        # regenerated file looks "already audited". The current summary is new
        # and unaudited. Skip only when the stamp post-dates this round.
        if field(text, "Audited_Round") == "round3":
            continue
        source = os.path.join(SOURCES, os.path.basename(path)[:-3] + ".txt")
        if not os.path.exists(source):
            continue
        targets.append((key, path, source, field(text, "Source_Genre") or "other"))

    if args.limit:
        targets = targets[: args.limit]

    print(f"round-3 summaries to audit with {args.model}: {len(targets)}")
    print(f"  excluded, human-rated: {len(rated)}   failed intake gate: {len(failed)}")
    if args.dry_run or not targets:
        print("\n--dry-run: nothing written" if args.dry_run else "\nnothing to do")
        return

    harness = load_harness()
    lock = threading.Lock()
    stats = collections.Counter()
    rows = []
    t0 = time.time()

    def audit(item):
        key, path, source_path, genre = item
        with open(path, encoding="utf-8") as fh:
            document = fh.read()
        summary = section(document, "Summary")
        if not summary:
            return key, "no summary section", None
        with open(source_path, encoding="utf-8", errors="replace") as fh:
            source = fh.read()[:SOURCE_CLIP]

        permitted = CONTRACT.get(genre, CONTRACT["other"])
        prompt = PROMPT.format(
            genre=genre,
            verbs={
                "research_study": "found, measured, reported",
                "literature_review": "synthesises, reports that studies find",
                "theoretical_or_conceptual": "argues, proposes, theorises",
                "practitioner_report": "describes, reports having",
                "toolkit_or_guidance": "lists, provides, recommends",
                "resource_list_or_link_guide": "lists, provides, points to",
                "news_or_promotional": "announces, claims",
            }.get(genre, "states, describes"),
            permitted=", ".join(permitted),
            source=source,
            summary=summary,
        )

        try:
            reply = harness.call_model(
                GATEWAY, args.model, prompt, max_tokens=6000, timeout=900
            )
            match = re.search(r"\{.*\}", reply, re.S)
            if not match:
                return key, "unparseable audit reply", None
            parsed = json.loads(match.group(0))
        except Exception as exc:  # noqa: BLE001
            return key, f"{type(exc).__name__}: {exc}"[:120], None

        revised = (parsed.get("revised_summary") or "").strip()
        if len(revised) < 200:
            return key, "revised summary implausibly short; left unchanged", None

        updated = re.sub(
            r"(^# Summary\s*\n)(.*?)(?=^# |\Z)",
            lambda m: m.group(1) + "\n" + revised + "\n\n",
            document,
            count=1,
            flags=re.M | re.S,
        )
        stamp = dt.date.today().isoformat()
        if re.search(r"^Audited_By:", updated, re.M):
            updated = re.sub(
                r"^Audited_By:.*$", f"Audited_By: {args.model}", updated, count=1, flags=re.M
            )
        else:
            updated = updated.rstrip() + (
                f"\n\n# Audit Provenance\n\nAudited_By: {args.model}\n"
            )
        # Audited_Round is what makes a rerun idempotent: Audited_By alone is
        # inherited from the previous round's stamp in the preserved tail.
        if re.search(r"^Audited_Round:", updated, re.M):
            updated = re.sub(
                r"^Audited_Round:.*$", "Audited_Round: round3", updated, count=1, flags=re.M
            )
        else:
            updated = updated.rstrip() + f"\nAudited_Round: round3\nAudited_On: {stamp}\n"
        provenance = (
            f"Audit_Verdict: {parsed.get('verdict', '')}\n"
            f"Removed_Claims: {len(parsed.get('removed_claims') or [])}\n"
            f"Downgraded_Attributions: {len(parsed.get('downgraded_attributions') or [])}\n"
            f"Forbidden_Sections: {'; '.join(parsed.get('forbidden_sections') or []) or 'none'}\n"
            f"Audit_Note: {str(parsed.get('note', ''))[:300]}\n"
        )
        if "Audit_Verdict:" not in updated:
            updated = updated.rstrip() + "\n" + provenance

        with lock:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(updated)

        return key, None, {
            "article_id": key,
            "genre": genre,
            "verdict": parsed.get("verdict", ""),
            "n_removed_claims": len(parsed.get("removed_claims") or []),
            "n_downgraded": len(parsed.get("downgraded_attributions") or []),
            "forbidden_sections": "; ".join(parsed.get("forbidden_sections") or []),
            "words_before": len(summary.split()),
            "words_after": len(revised.split()),
            "note": str(parsed.get("note", ""))[:300].replace("\n", " "),
        }

    with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, (key, error, row) in enumerate(pool.map(audit, targets), 1):
            if error:
                stats["failed"] += 1
                print(f"   [{i}/{len(targets)}] {key}: {error}", flush=True)
            else:
                stats["ok"] += 1
                rows.append(row)
                if i % 10 == 0:
                    print(f"   {i}/{len(targets)} audited", flush=True)

    print(f"\naudited {stats['ok']}, failed {stats['failed']}, {time.time() - t0:.0f}s")

    if rows:
        os.makedirs(RESULTS, exist_ok=True)
        out = os.path.join(RESULTS, "round3_opus_audit.csv")
        with open(out, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

        repaired = sum(1 for r in rows if r["verdict"] != "clean")
        removed = sum(r["n_removed_claims"] for r in rows)
        downgraded = sum(r["n_downgraded"] for r in rows)
        forbidden = sum(1 for r in rows if r["forbidden_sections"])
        before = sum(r["words_before"] for r in rows)
        after = sum(r["words_after"] for r in rows)
        print(
            f"""
   repaired rather than clean      {repaired}/{len(rows)} ({repaired / len(rows):.0%})
   unsupported claims removed      {removed} ({removed / len(rows):.1f} per summary)
   attributions downgraded         {downgraded}
   summaries with a forbidden section {forbidden}
   total words {before:,} -> {after:,} ({(after - before) / max(before, 1):+.0%})

   A net REDUCTION in words is the expected and desired outcome: the audit
   only removes and corrects, it does not elaborate."""
        )
        print(f"\nwrote {out}")

    print(
        """
PROVENANCE: these summaries are now a joint product of qwen3-14b and the audit
model, which is a DIFFERENT generator from plain qwen3-14b. The 89% human
acceptance result covers UNAUDITED Qwen3-14B-AWQ output only. Audited summaries
need their own human ratings before any trust claim attaches to them."""
    )


if __name__ == "__main__":
    main()
