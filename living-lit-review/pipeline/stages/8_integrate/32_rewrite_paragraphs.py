#!/usr/bin/env python3
"""Stage 8 — rewrite affected paragraphs once, against all their pending claims.

Consumes `data/integration/claim_placements.csv` from stage 7 and produces
PROPOSED paragraph rewrites. It does not touch the manuscript; stage 9 verifies
and only then is a replacement applied.

THREE DESIGN DECISIONS, each from measured evidence:

1. BATCHED BY PARAGRAPH, NOT BY ARTICLE. Scanning returns clusters -- five new
   escape-room studies in a month -- and rewriting the same paragraph five times
   sequentially means five rewrites of rewrites, with compounding drift. Each
   paragraph is rewritten once against every claim pending for it.

2. ONLY `corroborates` AND `extends` ARE AUTO-INTEGRABLE. `contradicts` and
   `supersedes` change what the review asserts, and the reliability study found
   that models detect defects but disagree with experts about severity. Judging
   whether new evidence overturns a synthesis claim is a severity judgement, so
   those are escalated and never applied here.

3. PRESERVATION IS AN INSTRUCTION, NOT A HOPE. The prompt names every source
   the paragraph currently rests on and requires each existing claim to survive
   with its attribution intact. Stage 9 then checks it independently, because
   an instruction that is not verified has failed every time it has been
   measured on this project.

    python3 pipeline/8_integrate/32_rewrite_paragraphs.py --dry-run
    python3 pipeline/8_integrate/32_rewrite_paragraphs.py --workers 6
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

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "integration")
GATEWAY = "http://10.130.0.208:8000/v1"
MODEL = "class:code.paid.advanced"

AUTO_ROLES = ("corroborates", "extends")

# David, 2026-12-11: "this review can be as long as it wants to be." So length
# is not the constraint; PADDING is. A paragraph that doubles because it
# absorbed four real claims is correct, while one that grows 30% by restating
# itself is not. The ceiling is therefore per-claim rather than absolute, and
# stage 9 checks density instead of size.
MAX_GROWTH = 4.0            # hard stop only: something has gone wrong above this
WORDS_PER_CLAIM = 70        # reasonable room to state and attribute one claim

PROMPT = """You are revising one paragraph of a living literature review so that newly
summarised articles are properly integrated into it.

THE PARAGRAPH AS IT STANDS
Section: {section}
Sources it currently rests on: {sources}

{original}

THE CLAIMS TO INTEGRATE
{claims}

RULES, IN ORDER OF PRIORITY

1. PRESERVE EVERYTHING. Every claim the original paragraph makes must still be
   present in your rewrite, still attributed to the same source. You may
   re-order and re-word for flow. You may NOT drop a claim, weaken it, or move
   it to a different source. If a new claim appears to contradict the original,
   STOP and return "escalate": the paragraph is not yours to change.

2. INTEGRATE, DO NOT APPEND. The new material must read as part of the
   paragraph's argument, not as a sentence stapled to the end. This is the whole
   point of the exercise: appended sentences are why reviewers said new articles
   feel like dangling additions.

3. RESPECT EVIDENCE STRENGTH. Each claim is labelled measured, descriptive,
   argued or anecdotal. A descriptive or anecdotal source may illustrate a
   practice; it may NOT be written as though it demonstrated an effect. Do not
   use "found", "shows" or "demonstrates" for a source that describes or
   argues. Getting this wrong produces exactly the inflated apparent rigour
   that reviewers of this draft rejected.

4. LENGTH. Aim for at most {max_words} words, which allows roughly 70 words per
   claim you are integrating. The review may be as long as the evidence
   requires, so do not compress a real finding to save space -- but do not pad
   either. Every added sentence must carry a claim, a qualification, or an
   attribution. Restating what the paragraph already says is the failure mode
   to avoid, not length itself.

5. DO NOT OPEN WITH A FORMULA. These openers are already overused in this
   document and are being removed, so do not add more: "Across the same body of
   evidence", "Within research on", "At the level of implementation", "In a
   more context-specific account", "Within this broader pattern".

Respond with ONLY this JSON:
{{"rewritten": "the full revised paragraph",
  "escalate": false,
  "escalate_reason": "",
  "integrated_claims": ["each claim you incorporated"],
  "preserved_claims": ["each claim from the original you kept"],
  "new_citations": ["Surname (Year) as you wrote it"],
  "note": "one sentence on what changed"}}
"""


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(REPO, "human-in-the-loop-study", "analysis", "09_ai_rate_summaries.py")
    )
    if spec is None or spec.loader is None:
        sys.exit("cannot load the model harness")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--model", default=MODEL)
    args = parser.parse_args()

    with open(os.path.join(OUT, "source_map.json"), encoding="utf-8") as fh:
        source_map = {p["para_id"]: p for p in json.load(fh)}
    placements_path = os.path.join(OUT, "claim_placements.csv")
    if not os.path.exists(placements_path):
        sys.exit("run 31_classify_claims.py first")
    with open(placements_path, newline="", encoding="utf-8") as fh:
        placements = list(csv.DictReader(fh))

    # batch by paragraph; only auto-integrable roles
    by_para = collections.defaultdict(list)
    escalated, queued = [], []
    for row in placements:
        if row["role"] in AUTO_ROLES and row["target_para_id"] in source_map:
            by_para[row["target_para_id"]].append(row)
        elif row["disposition"] == "ESCALATE":
            escalated.append(row)
        else:
            queued.append(row)

    targets = sorted(by_para.items())
    if args.limit:
        targets = targets[: args.limit]

    print(f"claims total:            {len(placements)}")
    print(f"auto-integrable:         {sum(len(v) for v in by_para.values())}")
    print(f"paragraphs to rewrite:   {len(by_para)}")
    print(f"escalated to a human:    {len(escalated)}")
    print(f"queued (new_subtopic / no_fit): {len(queued)}")
    hist = collections.Counter(len(v) for v in by_para.values())
    print(f"claims per paragraph:    {dict(sorted(hist.items()))}")

    if args.dry_run:
        print("\n--dry-run: no model calls, nothing written")
        return

    harness = load_harness()
    cache = os.path.join(OUT, "rewrites_cache.jsonl")
    done = {}
    if os.path.exists(cache):
        with open(cache, encoding="utf-8") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                    done[r["para_id"]] = r
                except (json.JSONDecodeError, KeyError):
                    continue
    todo = [(pid, rows) for pid, rows in targets if pid not in done]
    print(f"\nresuming: {len(done)} cached, {len(todo)} to rewrite")

    lock = threading.Lock()
    progress = collections.Counter()
    started = time.time()

    def rewrite(item):
        para_id, rows = item
        para = source_map[para_id]
        original = para["text"]
        # room to integrate every pending claim properly, not a size limit
        max_words = len(original.split()) + WORDS_PER_CLAIM * len(rows)
        sources = ", ".join(
            e["surname"] for e in para["explicit"]
        ) or ", ".join(f"{i['key']} (inferred)" for i in para["inferred"][:3]) or "none identified"
        claims = "\n".join(
            f"- [{r['evidence_strength']}] {r['claim']}\n"
            f"  from: {r['citation'][:150]}\n"
            f"  role: {r['role']} — {r['why'][:160]}"
            for r in rows
        )
        prompt = PROMPT.format(
            section=para["h2"], sources=sources, original=original,
            claims=claims, max_words=max_words,
        )
        # Token budget is driven by CLAIM COUNT, not paragraph length. First
        # attempt used a flat 3,000 and truncated 75 of 109; a words*12 formula
        # never cleared its own 6,000 floor and still truncated 30, whose median
        # was 3 claims against 1 for the successes. The model reasons about every
        # claim before writing, so the budget has to scale with them.
        budget = 8000 + 2500 * len(rows) + len(original.split()) * 8
        try:
            reply = harness.call_model(
                GATEWAY, args.model, prompt, max_tokens=budget, timeout=900
            )
            m = re.search(r"\{.*\}", reply, re.S)
            parsed = json.loads(m.group(0)) if m else {}
            error = None if parsed else "unparseable"
        except Exception as exc:  # noqa: BLE001
            parsed, error = {}, f"{type(exc).__name__}: {exc}"[:140]

        rewritten = (parsed.get("rewritten") or "").strip()
        grew = len(rewritten.split()) / max(len(original.split()), 1)
        rec = {
            "para_id": para_id,
            "section": para["h2"],
            "h1": para["h1"],
            "line": para["line"],
            "original": original,
            "rewritten": rewritten,
            "escalate": bool(parsed.get("escalate")),
            "escalate_reason": parsed.get("escalate_reason", ""),
            "claim_keys": [r["article_key"] for r in rows],
            "claims": [r["claim"] for r in rows],
            "roles": [r["role"] for r in rows],
            "integrated_claims": parsed.get("integrated_claims") or [],
            "preserved_claims": parsed.get("preserved_claims") or [],
            "new_citations": parsed.get("new_citations") or [],
            "note": parsed.get("note", ""),
            "words_before": len(original.split()),
            "words_after": len(rewritten.split()),
            "growth": round(grew, 3),
            "error": error,
        }
        with lock:
            with open(cache, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            progress["n"] += 1
            if progress["n"] % 10 == 0:
                print(f"   {progress['n']}/{len(todo)}  {time.time() - started:.0f}s", flush=True)
        return rec

    if todo:
        with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            for rec in pool.map(rewrite, todo):
                done[rec["para_id"]] = rec

    proposals = os.path.join(OUT, "rewrite_proposals.json")
    with open(proposals, "w", encoding="utf-8") as fh:
        json.dump(sorted(done.values(), key=lambda r: r["para_id"]), fh, indent=1, ensure_ascii=False)

    ok = [r for r in done.values() if not r["error"] and not r["escalate"] and r["rewritten"]]
    esc = [r for r in done.values() if r["escalate"]]
    grew = [r for r in ok if r["growth"] > MAX_GROWTH]
    print(f"\nproposed rewrites: {len(ok)}")
    print(f"model escalated:   {len(esc)}")
    print(f"errors:            {sum(1 for r in done.values() if r['error'])}")
    print(f"over the {int((MAX_GROWTH - 1) * 100)}% growth ceiling: {len(grew)}  (stage 9 rejects these)")
    if ok:
        tb = sum(r["words_before"] for r in ok)
        ta = sum(r["words_after"] for r in ok)
        print(f"words {tb:,} -> {ta:,} ({(ta - tb) / tb:+.1%})")
    print(f"\nwrote {proposals}")
    print("Nothing applied. Stage 9 verifies, then writes the new manuscript.")


if __name__ == "__main__":
    main()
