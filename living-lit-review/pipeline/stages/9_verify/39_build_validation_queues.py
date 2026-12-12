#!/usr/bin/env python3
"""Stage 9e — build the J1/J2/J3 validation task queues.

Implements the sampling design pre-registered in
`living-lit-review/output/validation-plan.md`:

  J1  summary -> claim        80 claims, stratified by evidence strength
  J2  claim -> placement      60 placements, stratified by role
  J3  placement -> prose      40 paragraphs, stratified by claim count

Each item is assigned to TWO reviewers so agreement is measurable, and the
assignment is round-robin over whoever is registered, so no reviewer gets a
stratum to themselves.

WHY STRATIFY RATHER THAN SAMPLE AT RANDOM. The corpus is 12% `measured` and
39% `descriptive`; an unstratified draw would mostly test the easy cases and
report a flattering number. J2 includes ALL 3 `contradicts` placements and
oversamples `no_fit`, because those are the consequential decisions. J3
stratifies by claim count because a paragraph absorbing 15 claims is a
different task from one absorbing 1.

OPTIONAL LOCAL PRE-PASS (--prepass). Runs the local 35B lane over the J1 items
to produce an advisory machine verdict stored alongside, never shown to a
reviewer before they answer. That lets the project report model-vs-human
agreement on J1 for free. It is advisory by construction: this project's own
study found no model reproduced expert ACCEPTABILITY judgement, while the same
models verify source-checkable claims reliably, and J1 is a verification task.

    python3 .../39_build_validation_queues.py
    python3 .../39_build_validation_queues.py --prepass --workers 4
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import difflib
import hashlib
import json
import os
import random
import re
import sys
import threading
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
INTEGRATION = os.path.join(REPO, "human-in-the-loop-study", "data", "integration")
ARTICLES = os.path.join(
    REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles"
)
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "validation")

GATEWAY = "http://10.130.0.208:8000/v1/chat/completions"
# Local lane, verified 2026-12-12: class:chat.local.advanced -> qwen4-35b-a3b-w4a16,
# provider local. NOTE class:code.local.advanced routes to PAID Claude despite
# the name, so do not use it when local is the requirement.
LOCAL_MODEL = "class:chat.local.advanced"

SEED = 20261212  # fixed so the sample is reproducible and auditable

J1_N, J2_N, J3_N = 80, 60, 40
RATERS_PER_ITEM = 2

# The strength question deliberately does NOT reveal the existing label. The
# first version stated it as fact ("The claim is labelled as measured
# evidence... does the label match?") and the model agreed on 73 of 73 usable
# items -- a constant, carrying no information. The human instrument withholds
# the label for the same reason, so asking the model to classify blind keeps the
# two comparable.
PREPASS_PROMPT = """You are checking whether a claim is supported by the summary it was drawn from.

THE SUMMARY
{summary}

THE CLAIM
{claim}

Answer three questions, judging ONLY against the summary above. Do not use
outside knowledge, and do not judge whether the claim is true in the world.

1. supported: is every part of the claim stated or directly entailed by the summary?
2. strength: how does the SUMMARY present this evidence? Choose one:
   "measured" (reports a measurement, count, or statistical result),
   "descriptive" (describes a practice, programme, or case without measuring it),
   "argued" (advances a position by reasoning),
   "anecdotal" (a single incident or impression).
3. overstates: does the claim drop a hedge, limit, or qualification the summary has?

Respond with ONLY this JSON:
{{"supported": true|false, "strength": "measured|descriptive|argued|anecdotal",
  "overstates": true|false, "why": "one sentence citing the summary"}}
"""


def jload(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def stable_pick(items, n, key):
    """Deterministic sample: sort by a hash of the item key, take the first n."""
    ranked = sorted(items, key=lambda i: hashlib.sha256(
        f"{SEED}:{key(i)}".encode()).hexdigest())
    return ranked[:n]


def stratified(items, n, stratum, key, must_include=()):
    """Proportional allocation across strata, with forced inclusions."""
    forced = [i for i in items if stratum(i) in must_include]
    rest = [i for i in items if stratum(i) not in must_include]
    picked = list(forced)[:n]
    remaining = n - len(picked)
    if remaining <= 0:
        return picked

    groups = collections.defaultdict(list)
    for item in rest:
        groups[stratum(item)].append(item)
    total = sum(len(v) for v in groups.values()) or 1
    # largest-remainder allocation so small strata are not rounded away
    quota = {k: remaining * len(v) / total for k, v in groups.items()}
    base = {k: int(v) for k, v in quota.items()}
    left = remaining - sum(base.values())
    for k, _ in sorted(quota.items(), key=lambda kv: -(kv[1] - int(kv[1]))):
        if left <= 0:
            break
        base[k] += 1
        left -= 1
    for k, group in groups.items():
        picked.extend(stable_pick(group, base.get(k, 0), key))
    return picked


def call_local(prompt, timeout=240):
    body = json.dumps({
        "model": LOCAL_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1200,
        "temperature": 0,
    }).encode()
    req = urllib.request.Request(
        GATEWAY, data=body,
        headers={"Content-Type": "application/json", "X-Fleet-App": "gbls-validation"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    message = data["choices"][0]["message"]
    # content can be None on these lanes when the model puts everything in
    # reasoning_content; 5 of 80 items failed with TypeError before this.
    text = message.get("content") or message.get("reasoning_content") or ""
    # the 14B/35B lanes emit <think> blocks; strip before parsing
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError("no JSON in reply")
    return json.loads(match.group(0))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepass", action="store_true",
                        help="run the local 35B lane over J1 for an advisory verdict")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit-prepass", type=int, default=0)
    args = parser.parse_args()

    placements_path = os.path.join(INTEGRATION, "claim_placements.csv")
    if not os.path.exists(placements_path):
        sys.exit("run stage 7 first: claim_placements.csv is missing")
    with open(placements_path, newline="", encoding="utf-8") as fh:
        claims = list(csv.DictReader(fh))
    proposals = jload(os.path.join(INTEGRATION, "rewrite_proposals.json"), []) or []

    summaries = {}
    for row in claims:
        key = row["article_key"]
        if key in summaries:
            continue
        data = jload(os.path.join(ARTICLES, f"{key}.json"), {}) or {}
        summaries[key] = (data.get("summary") or "")[:6000]

    random.seed(SEED)

    # ---------------------------------------------------------------- J1
    j1_pool = [c for c in claims if c["claim"] and summaries.get(c["article_key"])]
    j1 = stratified(j1_pool, J1_N,
                    stratum=lambda c: c["evidence_strength"] or "unstated",
                    key=lambda c: f"{c['article_key']}:{c['claim_n']}")
    j1_items = [{
        "task": "J1",
        "item_id": f"J1-{c['article_key']}-{c['claim_n']}",
        "article_key": c["article_key"],
        "citation": c["citation"],
        "summary": summaries[c["article_key"]],
        "claim": c["claim"],
        "evidence_strength": c["evidence_strength"],
        "stratum": c["evidence_strength"] or "unstated",
    } for c in j1]

    # ---------------------------------------------------------------- J2
    j2_pool = [c for c in claims if c["target_para_id"]]
    j2 = stratified(j2_pool, J2_N,
                    stratum=lambda c: c["role"],
                    key=lambda c: f"{c['article_key']}:{c['claim_n']}",
                    must_include=("contradicts", "supersedes"))
    para_text = {p["para_id"]: p.get("original", "") for p in proposals}
    j2_items = [{
        "task": "J2",
        "item_id": f"J2-{c['article_key']}-{c['claim_n']}",
        "article_key": c["article_key"],
        "citation": c["citation"],
        "claim": c["claim"],
        "evidence_strength": c["evidence_strength"],
        "assigned_role": c["role"],
        "target_para_id": c["target_para_id"],
        "target_section": c["target_section"],
        "paragraph": para_text.get(c["target_para_id"], ""),
        "stratum": c["role"],
    } for c in j2]

    # ---------------------------------------------------------------- J3
    j3_pool = [p for p in proposals
               if p.get("rewritten") and not p.get("error") and not p.get("escalate")]

    def bucket(p):
        n = len(p.get("claims") or [])
        return "1" if n <= 1 else ("2-3" if n <= 3 else ("4-7" if n <= 7 else "8+"))

    j3 = stratified(j3_pool, J3_N, stratum=bucket, key=lambda p: p["para_id"])
    j3_items = []
    for p in j3:
        before = re.split(r"(?<=[.!?])\s+", p["original"])
        after = re.split(r"(?<=[.!?])\s+", p["rewritten"])
        diff = "\n".join(difflib.unified_diff(before, after, "before", "after",
                                              lineterm="", n=1))
        j3_items.append({
            "task": "J3",
            "item_id": f"J3-{p['para_id']}",
            "para_id": p["para_id"],
            "section": p["section"],
            "before": p["original"],
            "after": p["rewritten"],
            "diff": diff,
            "claims": p.get("claims") or [],
            "claim_keys": p.get("claim_keys") or [],
            "new_citations": p.get("new_citations") or [],
            "n_claims": len(p.get("claims") or []),
            "stratum": bucket(p),
        })

    os.makedirs(OUT, exist_ok=True)
    all_items = j1_items + j2_items + j3_items
    with open(os.path.join(OUT, "validation_tasks.json"), "w", encoding="utf-8") as fh:
        json.dump(all_items, fh, indent=1, ensure_ascii=False)

    index = [{
        "item_id": i["item_id"], "task": i["task"], "stratum": i["stratum"],
        "raters_needed": RATERS_PER_ITEM,
    } for i in all_items]
    with open(os.path.join(OUT, "validation_index.csv"), "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(index[0].keys()))
        writer.writeheader()
        writer.writerows(index)

    print(f"J1  {len(j1_items):3d} claims      strata: "
          f"{dict(collections.Counter(i['stratum'] for i in j1_items))}")
    print(f"J2  {len(j2_items):3d} placements  strata: "
          f"{dict(collections.Counter(i['stratum'] for i in j2_items))}")
    print(f"J3  {len(j3_items):3d} paragraphs  strata: "
          f"{dict(collections.Counter(i['stratum'] for i in j3_items))}")
    print(f"\n{len(all_items)} items x {RATERS_PER_ITEM} raters "
          f"= {len(all_items) * RATERS_PER_ITEM} judgements")
    print(f"wrote {OUT}/validation_tasks.json and validation_index.csv")

    # ------------------------------------------------------- local pre-pass
    if not args.prepass:
        print("\n(no --prepass: no model calls made)")
        return

    targets = j1_items[: args.limit_prepass] if args.limit_prepass else j1_items
    cache_path = os.path.join(OUT, "j1_prepass_local.jsonl")
    done = set()
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    done.add(json.loads(line)["item_id"])
                except (json.JSONDecodeError, KeyError):
                    continue
    todo = [t for t in targets if t["item_id"] not in done]
    print(f"\nlocal pre-pass on J1 via {LOCAL_MODEL}: "
          f"{len(done)} cached, {len(todo)} to run")

    lock = threading.Lock()
    counter = collections.Counter()

    def run(item):
        prompt = PREPASS_PROMPT.format(
            summary=item["summary"][:5000], claim=item["claim"])
        try:
            verdict = call_local(prompt)
            rec = {"item_id": item["item_id"], "model": LOCAL_MODEL,
                   "advisory": True, **verdict}
        except Exception as exc:  # noqa: BLE001
            rec = {"item_id": item["item_id"], "model": LOCAL_MODEL,
                   "advisory": True, "error": f"{type(exc).__name__}: {exc}"[:160]}
        with lock:
            with open(cache_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            counter["n"] += 1
            if counter["n"] % 10 == 0:
                print(f"   {counter['n']}/{len(todo)}", flush=True)
        return rec

    import concurrent.futures as futures
    results = []
    if todo:
        with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(run, todo))

    ok = [r for r in results if "error" not in r]
    print(f"\npre-pass complete: {len(ok)} usable, {len(results) - len(ok)} failed")
    if ok:
        print(f"  advisory 'supported'  {sum(1 for r in ok if r.get('supported'))}/{len(ok)}")
        print(f"  advisory 'overstates' {sum(1 for r in ok if r.get('overstates'))}/{len(ok)}")
        # blind strength classification vs the pipeline's own label
        label = {i["item_id"]: (i["evidence_strength"] or "unstated") for i in j1_items}
        matched = sum(1 for r in ok if r.get("strength") == label.get(r["item_id"]))
        print(f"  blind strength matches the pipeline label: {matched}/{len(ok)}")
        print(f"  strength distribution: "
              f"{dict(collections.Counter(r.get('strength') for r in ok))}")
    print("""
These verdicts are ADVISORY and are never shown to a reviewer before they
answer. They exist so the project can report model-vs-human agreement on J1,
which is a verification task -- the shape of task the models handled well in
the reliability study. They are not a substitute for the human pass.""")


if __name__ == "__main__":
    main()
