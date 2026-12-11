#!/usr/bin/env python3
"""Stage 7b — turn each pending article into claims, and place each claim.

Implements the design in `results/INTEGRATION_LOOP_CRITIQUE.md`. The unit is
not the article but the **(claim, target paragraph, role)** triple, because one
article usually bears on several sections and is strong evidence in one of them
and a passing mention in the others.

Roles, and what each licenses downstream:

  corroborates   add to an existing citation cluster     auto-integrable
  extends        add a qualifying sentence               auto-integrable
  contradicts    the paragraph's claim must weaken       ESCALATE to a human
  supersedes     newer/better evidence displaces an example  ESCALATE
  new_subtopic   no paragraph fits; propose a new one    queued, not applied
  no_fit         belongs nowhere in the current outline  QUEUED AS SIGNAL

`no_fit` is required, not optional. A classifier asked which section an article
belongs to will always answer, and that is precisely how an outline silently
biases a review: articles that do not fit get forced into the nearest heading
and the gap in the outline never surfaces. The accumulating no-fit queue is the
most valuable output of this stage.

This stage WRITES NOTHING to the manuscript. It emits a reviewable table, the
same pattern as the Comment Actions sheet: 186 dispositions in front of a human
beat 186 silent edits.

    python3 pipeline/7_place/31_classify_claims.py --dry-run
    python3 pipeline/7_place/31_classify_claims.py --limit 20 --workers 6
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as futures
import csv
import glob
import importlib.util
import json
import math
import os
import re
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
MANUSCRIPT = os.path.join(REPO, "living-lit-review", "output", "manuscript.md")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "integration")
GATE = os.path.join(REPO, "human-in-the-loop-study", "output", "human-in-the-loop-study", "output", "results", "source_text_gate.csv")

GATEWAY = "http://10.130.0.208:8000/v1"
MODEL = "class:code.paid.advanced"

ROLES = ("corroborates", "extends", "contradicts", "supersedes", "new_subtopic", "no_fit")
AUTO_ROLES = ("corroborates", "extends")
ESCALATE_ROLES = ("contradicts", "supersedes")

STOP = set(
    """the a an and or of to in for on with by as at from that this these those is are was
were be been being it its their there here which who what when where how why not no but if
then than so such can could should would may might must will shall do does did have has had
we you they them us our your more most some any all both each few other own same too very
just also about into over under between during without within through across against above
below after before again further once only now however therefore thus while because although
often typically generally largely rather either neither study research library libraries""".split()
)

PROMPT = """You are integrating a newly summarised article into a living literature review.

THE ARTICLE
Citation: {citation}
Genre: {genre}
Source type: {source_type}

Summary:
{summary}

THE REVIEW'S SECTION OUTLINE
{outline}

CANDIDATE PARAGRAPHS (the review paragraphs most topically similar to this
article; each shows its section and its current sources)
{candidates}

TASK

Break this article into the 1-3 CLAIMS it contributes to this review. A claim
is a single assertion the article supports, stated in one sentence, that a
reader of the review would want to know. Do not restate the whole summary.

For each claim, decide where it belongs and what it does there:

  corroborates   an existing paragraph already asserts this; the article adds
                 weight. The edit is adding a citation, perhaps a clause.
  extends        an existing paragraph is adjacent; the claim adds a
                 qualification, condition, or population the paragraph lacks.
  contradicts    an existing paragraph asserts something this claim weakens or
                 opposes. Say which sentence.
  supersedes     this is better or newer evidence for something a paragraph
                 currently supports with a weaker example.
  new_subtopic   the claim fits the SECTION but no paragraph in it; a new
                 paragraph is needed. Name the section.
  no_fit         the claim belongs nowhere in the current outline. Use this
                 honestly. Say what section would be needed.

IMPORTANT CONSTRAINTS

- Judge by EVIDENCE STRENGTH, not topic alone. A practitioner report that
  describes one programme does not corroborate a claim about measured outcomes;
  at most it extends it with a practice example. Say so.
- A non-scholarly source (blog, toolkit, news, resource list) can never
  corroborate a claim about measured effects. If the only fit would require
  that, use `extends` or `no_fit`.
- Prefer `no_fit` over a forced placement. A long no-fit queue is a useful
  finding about the outline; a wrong placement is a defect in the review.

Respond with ONLY this JSON:
{{"claims": [
  {{"claim": "one sentence",
    "evidence_strength": "measured" | "descriptive" | "argued" | "anecdotal",
    "target_para_id": "P0123 or null",
    "target_section": "the h2 heading",
    "role": "corroborates|extends|contradicts|supersedes|new_subtopic|no_fit",
    "target_sentence": "the specific sentence this bears on, or ''",
    "why": "one sentence justifying the role, referring to evidence strength",
    "confidence": "high" | "medium" | "low"}}
]}}
"""


def tokens(text):
    return [w for w in re.findall(r"[a-z][a-z'-]{2,}", (text or "").lower()) if w not in STOP]


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(REPO, "human-in-the-loop-study", "analysis", "09_ai_rate_summaries.py")
    )
    if spec is None or spec.loader is None:
        sys.exit("cannot load the model harness")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_source_map():
    path = os.path.join(OUT, "source_map.json")
    if not os.path.exists(path):
        sys.exit("run 30_build_source_map.py first — rewriting needs a source map")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def pending_articles(source_map):
    """Corpus articles whose author surname never appears in the prose."""
    prose = " ".join(p["text"] for p in source_map)
    with open(MANUSCRIPT, encoding="utf-8") as fh:
        full = fh.read()
    prose_all = full[: full.lower().rfind("# references")] if "# references" in full.lower() else full

    failed = set()
    if os.path.exists(GATE):
        with open(GATE, newline="", encoding="utf-8") as fh:
            failed = {r["article_id"] for r in csv.DictReader(fh) if r["usable"] == "0"}

    out = []
    for path in sorted(glob.glob(os.path.join(ARTICLES, "*.json"))):
        key = os.path.basename(path)[:-5]
        if key in failed:
            continue  # intake gate: never integrate an unreadable source
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (json.JSONDecodeError, OSError):
            continue
        citation = (data.get("citation") or "").strip()
        summary = (data.get("summary") or "").strip()
        if not citation or len(summary) < 200:
            continue
        m = re.match(r"^([A-Z][A-Za-z\u2019'-]+)", citation)
        surname = m.group(1) if m else ""
        if surname and re.search(rf"\b{re.escape(surname)}\b", prose_all):
            continue  # already represented
        out.append(
            {
                "key": key,
                "citation": citation,
                "summary": summary,
                "genre": data.get("sourceGenre") or "",
                "source_type": data.get("sourceType") or "",
            }
        )
    return out


def build_index(source_map):
    df = collections.Counter()
    for para in source_map:
        para["_tok"] = collections.Counter(tokens(para["text"]))
        for t in para["_tok"]:
            df[t] += 1
        para["_norm"] = math.sqrt(sum(v * v for v in para["_tok"].values())) or 1.0
    n = len(source_map)
    return {t: math.log(1 + n / (1 + c)) for t, c in df.items()}


def candidates_for(article, source_map, idf, k=6):
    counts = collections.Counter(tokens(f"{article['citation']} {article['summary'][:3000]}"))
    norm = math.sqrt(sum(v * v for v in counts.values())) or 1.0
    scored = []
    for para in source_map:
        shared = set(counts) & set(para["_tok"])
        if not shared:
            continue
        dot = sum(counts[t] * para["_tok"][t] * (idf.get(t, 1.0) ** 2) for t in shared)
        scored.append((dot / (norm * para["_norm"]), para))
    scored.sort(key=lambda x: -x[0])
    return [p for _, p in scored[:k]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--model", default=MODEL)
    args = parser.parse_args()

    source_map = load_source_map()
    idf = build_index(source_map)
    pending = pending_articles(source_map)
    if args.limit:
        pending = pending[: args.limit]

    outline = []
    seen = set()
    for para in source_map:
        label = f"{para['h1']} > {para['h2']}" if para["h2"] != para["h1"] else para["h1"]
        if label not in seen:
            seen.add(label)
            outline.append(label)

    print(f"manuscript paragraphs: {len(source_map)}")
    print(f"sections in the outline: {len(outline)}")
    print(f"pending articles (absent from prose, gate-passing): {len(pending)}")

    if args.dry_run:
        print("\nfirst 5 pending:")
        for a in pending[:5]:
            print(f"   {a['key']}  {a['citation'][:84]}")
        print("\n--dry-run: no model calls")
        return

    harness = load_harness()
    cache_path = os.path.join(OUT, "claims_cache.jsonl")
    done = {}
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                    done[rec["key"]] = rec
                except (json.JSONDecodeError, KeyError):
                    continue
    todo = [a for a in pending if a["key"] not in done]
    print(f"resuming: {len(done)} cached, {len(todo)} to classify")

    lock = threading.Lock()
    progress = collections.Counter()
    started = time.time()

    def classify(article):
        cands = candidates_for(article, source_map, idf)
        cand_text = "\n\n".join(
            f"[{p['para_id']}] section: {p['h2']}\n"
            f"sources: {', '.join(e['surname'] for e in p['explicit']) or 'none named'}\n"
            f"{p['text'][:600]}"
            for p in cands
        )
        prompt = PROMPT.format(
            citation=article["citation"],
            genre=article["genre"] or "unstated",
            source_type=article["source_type"] or "unstated",
            summary=article["summary"][:5000],
            outline="\n".join(f"- {o}" for o in outline[:70]),
            candidates=cand_text,
        )
        try:
            reply = harness.call_model(GATEWAY, args.model, prompt, max_tokens=2500, timeout=600)
            m = re.search(r"\{.*\}", reply, re.S)
            parsed = json.loads(m.group(0)) if m else {"claims": []}
        except Exception as exc:  # noqa: BLE001
            parsed = {"claims": [], "error": f"{type(exc).__name__}: {exc}"[:140]}
        rec = {"key": article["key"], "citation": article["citation"],
               "genre": article["genre"], "source_type": article["source_type"],
               "candidates": [p["para_id"] for p in cands], **parsed}
        with lock:
            with open(cache_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            progress["n"] += 1
            if progress["n"] % 10 == 0:
                print(f"   {progress['n']}/{len(todo)}  {time.time() - started:.0f}s", flush=True)
        return rec

    if todo:
        with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            for rec in pool.map(classify, todo):
                done[rec["key"]] = rec

    # ------------------------------------------------------------- the table
    rows = []
    valid_paras = {p["para_id"] for p in source_map}
    for key, rec in done.items():
        for i, claim in enumerate(rec.get("claims") or [], 1):
            role = claim.get("role", "")
            target = claim.get("target_para_id") or ""
            if role not in ROLES:
                role = "no_fit"
            # a target that does not exist is not a placement
            if target and target not in valid_paras:
                target, role = "", "no_fit"
            rows.append(
                {
                    "article_key": key,
                    "citation": rec["citation"][:200],
                    "genre": rec.get("genre", ""),
                    "source_type": rec.get("source_type", ""),
                    "claim_n": i,
                    "claim": (claim.get("claim") or "")[:400],
                    "evidence_strength": claim.get("evidence_strength", ""),
                    "target_para_id": target,
                    "target_section": (claim.get("target_section") or "")[:120],
                    "role": role,
                    "target_sentence": (claim.get("target_sentence") or "")[:300],
                    "why": (claim.get("why") or "")[:300],
                    "confidence": claim.get("confidence", ""),
                    "disposition": (
                        "auto-integrable" if role in AUTO_ROLES
                        else "ESCALATE" if role in ESCALATE_ROLES
                        else "queued"
                    ),
                }
            )

    os.makedirs(OUT, exist_ok=True)
    table = os.path.join(OUT, "claim_placements.csv")
    if rows:
        with open(table, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    print(f"\narticles classified: {len(done)}   claims extracted: {len(rows)}")
    print("\nby role:")
    for role, n in collections.Counter(r["role"] for r in rows).most_common():
        mark = {"corroborates": "auto", "extends": "auto"}.get(role)
        mark = mark or ("ESCALATE" if role in ESCALATE_ROLES else "queued")
        print(f"   {role:14s} {n:4d}   {mark}")
    print("\nby evidence strength:")
    for s, n in collections.Counter(r["evidence_strength"] for r in rows).most_common():
        print(f"   {s or '(unstated)':14s} {n:4d}")

    no_fit = [r for r in rows if r["role"] == "no_fit"]
    print(f"\nNO-FIT QUEUE: {len(no_fit)} claims belong nowhere in the current outline.")
    print("   This is the most informative output here: it is the evidence for")
    print("   adding a section, rather than a failure to place an article.")
    for r in no_fit[:8]:
        print(f"   {r['article_key']}  {r['claim'][:92]}")

    print(f"\nwrote {table}")
    print("\nNothing was written to the manuscript. Stage 8 consumes this table.")


if __name__ == "__main__":
    main()
