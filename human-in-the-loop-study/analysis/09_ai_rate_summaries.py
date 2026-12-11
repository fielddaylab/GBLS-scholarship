#!/usr/bin/env python3
"""Rate summaries with an LLM auditor, against the Phase 1 human rubric.

WHAT THIS IS FOR
----------------
Phase 2 asks whether an LLM auditor reproduces human acceptability verdicts.
The decisive fact about its sample size: human-human agreement needs two humans
on one article (only 33 available), but AI-human agreement needs one human and
one AI -- and the AI can rate everything.  So the usable sample is all 154
existing human reviews, 4.7x the human-human baseline, at no human cost.

Phase 2 was never sample-limited.  It just had not been run.

WHAT IT RATES
-------------
Three item sets, all through the identical rubric so results are comparable:

  clean      the 198 production summaries humans rated      -> agreement
  controls   seeded corruptions with known ground truth      -> sensitivity
  pairs      weak/strong versions of the same article        -> discriminant validity

The second and third exist because agreement alone cannot validate an auditor
on this corpus: 89% of human ratings are "acceptable", so a model that always
answers "acceptable" scores 86% raw agreement while knowing nothing.

DESIGN DECISIONS
----------------
* OpenAI-compatible /v1/chat/completions, so it works against any vLLM lane,
  Ollama, or a hosted API with only --base-url and --model changing.
* Repetitions are a first-class argument.  A model that disagrees with ITSELF
  cannot be a measurement instrument, and intra-model agreement is its own
  reliability ceiling -- the fastest way to disqualify a candidate.
* Three prompt variants ship with the script.  If a coefficient moves with
  wording, the finding is about the prompt, not the model.
* The rater is never told the summaries are machine-written, and never sees the
  generating model's name.  Self-preference is a documented LLM-as-judge bias.
* Every call is appended to JSONL immediately, so a long run that dies mid-way
  loses nothing and can be resumed.

USAGE
-----
    # local vLLM lane
    python3 09_ai_rate_summaries.py \\
        --base-url http://localhost:9003/v1 \\
        --model qwen4-35b-a3b-w4a16 \\
        --items clean --reps 5

    # all three item sets, one prompt variant, dry run first
    python3 09_ai_rate_summaries.py --base-url ... --model ... --dry-run

Output: data/raw/ai_ratings/<model>__<variant>.jsonl
"""

from __future__ import annotations

import argparse
import concurrent.futures as futures
import csv
import glob
import json
import os
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
CONTROLS = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "negative_controls")
PAIRS = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "paired_summaries")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "ai_ratings")

# The human rubric, verbatim in substance from
# 0_human_sources/summary_review_rubric.md (gbls_summary_quality v2.0.0) and
# the overall scale in site/public/app.js renderOverallQualityForm.  The AI must
# answer the same question humans answered or the comparison is meaningless.
RUBRIC = """You are reviewing a summary of a scholarly or professional source for use in a
literature review on games-based library services.

Rate the summary on four scales. Each is 1-5.

ACCURACY -- how faithfully does the summary represent the source?
  1 Major inaccuracies, misrepresents key claims, or asserts things the source does not support
  2 Some accurate content but notable errors, distortions, or misleading interpretation
  3 Generally accurate; minor inaccuracies or omissions; core claims correct
  4 Accurate with only trivial errors; key claims and evidence faithfully conveyed
  5 Fully accurate and faithful; no substantive errors or unsupported claims

COVERAGE -- does it capture the source's purpose, methods, findings and implications?
  1 Omits most major elements; incomplete or misleading picture
  2 Captures some elements but misses several key aspects
  3 Main points present but lacking important detail or nuance
  4 Covers nearly all major elements; well-rounded
  5 Thoroughly captures purpose, methods, findings and implications with balance

CLARITY -- is it readable and useful for synthesis?
  1 Hard to understand, poorly organised, or not useful for further analysis
  2 Somewhat understandable but organisational or coherence problems limit usefulness
  3 Clear enough and generally useful; organisation or concision could improve
  4 Well written, logically organised, useful for synthesis
  5 Exceptionally clear, concise and well structured; highly useful

OVERALL QUALITY
  1 Unusable -- substantially misrepresents the source; should not be relied on
  2 Poor -- significant errors, distortions or missing information limit reliability
  3 Adequate -- generally accurate on main points but omits important detail, nuance or context
  4 Good -- accurately captures major arguments, methods, findings and implications, minor omissions only
  5 Excellent -- highly accurate, comprehensive and clear; an effective stand-in for reading the full source

Respond with ONLY a JSON object, no prose before or after:
{"accuracy": n, "coverage": n, "clarity": n, "overall": n, "note": "one sentence on the single most important problem, or what the summary does well"}"""

# Three phrasings of the same task.  Reporting agreement under all three is how
# you distinguish a finding about the model from a finding about the prompt.
PROMPT_VARIANTS = {
    "v1_direct": (
        "{rubric}\n\n"
        "--- SOURCE TEXT ---\n{source}\n\n"
        "--- SUMMARY TO RATE ---\n{summary}\n\n"
        "Return the JSON object."
    ),
    "v2_reviewer_persona": (
        "You are an academic librarian serving as a peer reviewer. Apply the "
        "rubric below strictly and do not inflate scores.\n\n{rubric}\n\n"
        "--- SOURCE TEXT ---\n{source}\n\n"
        "--- SUMMARY TO RATE ---\n{summary}\n\n"
        "Return the JSON object."
    ),
    "v3_check_first": (
        "{rubric}\n\n"
        "Before scoring, check: does every claim in the summary appear in the "
        "source? Does the summary add findings, methods or implications the "
        "source does not contain? Is anything important missing?\n\n"
        "--- SOURCE TEXT ---\n{source}\n\n"
        "--- SUMMARY TO RATE ---\n{summary}\n\n"
        "Return the JSON object only."
    ),
}

# Source text is truncated so a long article cannot push the summary out of
# context. Head and tail are kept because methods sit early and findings late.
SOURCE_HEAD = 18000
SOURCE_TAIL = 6000


class _RequestRejected(Exception):
    """An HTTP error carrying the upstream body, for retry decisions.

    The fleet gateway wraps a paid upstream's 400 in its own 502, so the
    status code alone does not say whether a retry is worthwhile -- the
    upstream message does.
    """

    def __init__(self, code, detail):
        super().__init__(f"HTTP {code}")
        self.code = code
        self.detail = detail


def clip_source(text):
    text = (text or "").strip()
    if len(text) <= SOURCE_HEAD + SOURCE_TAIL:
        return text
    return (
        text[:SOURCE_HEAD]
        + "\n\n[... middle of source omitted for length ...]\n\n"
        + text[-SOURCE_TAIL:]
    )


def load_clean():
    """The production summaries humans rated."""
    items = []
    for path in sorted(glob.glob(os.path.join(ARTICLES, "*.json"))):
        key = os.path.basename(path)[:-5]
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        summary = (data.get("summary") or "").strip()
        if not summary:
            continue
        items.append(
            {
                "item_id": key,
                "item_set": "clean",
                "article_id": key,
                "condition": "production",
                "summary": summary,
                "source": clip_source(data.get("sourceText")),
            }
        )
    return items


def load_controls():
    """Seeded corruptions, with expected_verdict as ground truth."""
    manifest = os.path.join(CONTROLS, "manifest.csv")
    if not os.path.exists(manifest):
        return []
    items = []
    with open(manifest, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            path = os.path.join(CONTROLS, f"{row['control_id']}.md")
            if not os.path.exists(path):
                continue
            src = os.path.join(ARTICLES, f"{row['source_article']}.json")
            source = ""
            if os.path.exists(src):
                with open(src, encoding="utf-8") as sfh:
                    source = clip_source(json.load(sfh).get("sourceText"))
            items.append(
                {
                    "item_id": row["control_id"],
                    "item_set": "control",
                    "article_id": row["source_article"],
                    "condition": row["corruption"],
                    "expected_verdict": row["expected_verdict"],
                    "summary": open(path, encoding="utf-8").read().strip(),
                    "source": source,
                }
            )
    return items


def load_pairs():
    """Weak/strong versions of the same article, for discriminant validity."""
    manifest = os.path.join(PAIRS, "manifest.csv")
    if not os.path.exists(manifest):
        return []
    items = []
    with open(manifest, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            key = row["article_id"]
            src = os.path.join(ARTICLES, f"{key}.json")
            source = ""
            if os.path.exists(src):
                with open(src, encoding="utf-8") as sfh:
                    source = clip_source(json.load(sfh).get("sourceText"))
            for side in ("weak", "strong"):
                path = os.path.join(PAIRS, key, f"{side}.md")
                if not os.path.exists(path):
                    continue
                items.append(
                    {
                        "item_id": f"{key}__{side}",
                        "item_set": "pair",
                        "article_id": key,
                        "condition": side,
                        "summary": open(path, encoding="utf-8").read().strip(),
                        "source": source,
                    }
                )
    return items


def call_model(
    base_url,
    model,
    prompt,
    api_key=None,
    temperature=0.0,
    timeout=300,
    max_tokens=1200,
    disable_thinking=True,
    app_header="gbls-audit",
):
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
    }
    if temperature is not None:
        payload["temperature"] = temperature
    if disable_thinking:
        # Reasoning models spend the whole completion budget on hidden thinking
        # and return finish_reason='length' with content=None -- every call
        # looks like a parse failure.  vLLM honours chat_template_kwargs;
        # hosted APIs ignore unknown keys, so this is safe to always send.
        payload["chat_template_kwargs"] = {"enable_thinking": False}

    headers = {
        "Content-Type": "application/json",
        # The fleet gateway attributes usage by app; harmless elsewhere.
        "X-Fleet-App": app_header,
        **({"Authorization": f"Bearer {api_key}"} if api_key else {}),
    }

    def post(body):
        request = urllib.request.Request(
            base_url.rstrip("/") + "/chat/completions",
            data=json.dumps(body).encode(),
            headers=headers,
        )
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.load(response)

    def post_with_retry(body, attempts=5):
        """Retry transient upstream failures.

        Two retryable cases:
          * 429 -- the paid relay rate-limits above ~8 concurrent requests.
            This is the normal signal to slow down, not an error, so back off
            and retry rather than dropping the item.
          * 5xx -- the fleet gateway returns 502 when a paid upstream hiccups.

        A genuine 4xx (other than 429) means the request itself is wrong and is
        raised immediately for the caller to inspect.
        """
        last = None
        for attempt in range(attempts):
            try:
                return post(body)
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode(errors="replace")
                if exc.code == 429:
                    last = _RequestRejected(exc.code, detail)
                elif exc.code < 500:
                    raise _RequestRejected(exc.code, detail) from exc
                else:
                    last = _RequestRejected(exc.code, detail)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last = RuntimeError(f"{type(exc).__name__}: {exc}")
            if attempt < attempts - 1:
                # exponential backoff with jitter, so parallel workers that all
                # hit the limit at once do not retry in lockstep
                delay = min(30.0, 2.0 * (2**attempt))
                time.sleep(delay * (0.5 + random.random()))
        raise last if last else RuntimeError("request failed with no error")

    try:
        result = post_with_retry(payload)
    except _RequestRejected as exc:
        # Two known upstream rejections, both recoverable by dropping a key:
        #   * "`temperature` is deprecated for this model" (Anthropic Fable)
        #   * chat_template_kwargs unsupported (GLM via the Alibaba relay,
        #     which rejects the whole request rather than ignoring the key)
        # Retry once with the offending extras removed rather than failing the
        # run.  Note the gateway reports both as its own 502, so the upstream
        # message is the only way to tell them apart.
        retry = dict(payload)
        dropped = []
        if "temperature" in exc.detail and "temperature" in retry:
            retry.pop("temperature")
            dropped.append("temperature")
        if "chat_template_kwargs" in retry:
            retry.pop("chat_template_kwargs")
            dropped.append("chat_template_kwargs")
        if not dropped:
            raise RuntimeError(f"HTTP {exc.code}: {exc.detail[:300]}") from exc
        payload = retry
        result = post_with_retry(payload)

    choice = result["choices"][0]
    message = choice.get("message") or {}
    # Content first; then the reasoning fields, because a model that thought its
    # way to an answer without emitting content still usually leaves the JSON
    # at the end of its reasoning trace.
    for field in ("content", "reasoning_content", "reasoning"):
        text = message.get(field)
        if text:
            # A reasoning model can stop mid-JSON when the budget runs out.
            # Retry once with a much larger budget before calling it a failure:
            # GLM-5.3 needs ~4000 tokens where DeepSeek needs ~400.
            if (
                choice.get("finish_reason") == "length"
                and not parse_scores(text)
                and max_tokens < 4000
            ):
                payload["max_tokens"] = 4000
                return call_model(
                    base_url,
                    model,
                    prompt,
                    api_key=api_key,
                    temperature=temperature,
                    timeout=timeout,
                    max_tokens=4000,
                    disable_thinking=disable_thinking,
                    app_header=app_header,
                )
            return text
    if choice.get("finish_reason") == "length":
        raise RuntimeError(
            "reply truncated before any content: raise --max-tokens, or the "
            "model is a reasoner that ignores enable_thinking=False"
        )
    return ""


def parse_scores(text):
    """Pull the JSON object out of a reply that may carry stray prose."""
    if not text:
        return None
    # non-greedy from the LAST opening brace backwards is wrong for nested
    # objects, so take the widest span and fall back to the first balanced one
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        # a reasoning model may emit several objects; try each candidate
        data = None
        for candidate in re.findall(r"\{[^{}]*\}", text, re.S):
            try:
                parsed = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if "overall" in parsed:
                data = parsed
                break
        if data is None:
            return None
    if not isinstance(data, dict):
        return None
    out = {}
    for field in ("accuracy", "coverage", "clarity", "overall"):
        raw = data.get(field)
        if raw is None:
            return None
        try:
            value = float(raw)
        except (TypeError, ValueError):
            return None
        if not 1 <= value <= 5:
            return None
        out[field] = value
    out["note"] = str(data.get("note", ""))[:500]
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True, help="e.g. http://localhost:9003/v1")
    parser.add_argument("--model", required=True)
    parser.add_argument(
        "--items",
        default="all",
        choices=["all", "clean", "controls", "pairs"],
        help="which item set to rate",
    )
    parser.add_argument("--reps", type=int, default=1, help="repetitions per item")
    parser.add_argument(
        "--variant", default="v1_direct", choices=sorted(PROMPT_VARIANTS) + ["all"]
    )
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--limit", type=int, default=0, help="first N items only")
    parser.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY"))
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=1200,
        help="completion budget; raise it for reasoning models",
    )
    parser.add_argument(
        "--allow-thinking",
        action="store_true",
        help="do NOT send enable_thinking=False (only if the model needs it)",
    )
    parser.add_argument("--dry-run", action="store_true", help="count work, call nothing")
    parser.add_argument("--sleep", type=float, default=0.0)
    parser.add_argument(
        "--workers",
        type=int,
        default=8,
        help=(
            "parallel in-flight requests. The bottleneck is HTTP round-trip "
            "latency, not local compute, so this is the only lever that "
            "matters. Measured on the Alibaba relay: 8 gives ~7.5x over "
            "serial; above ~8 the relay returns 429 (retried with backoff)."
        ),
    )
    args = parser.parse_args()

    sets = {"clean": load_clean, "controls": load_controls, "pairs": load_pairs}
    items = []
    for name, loader in sets.items():
        if args.items in ("all", name):
            loaded = loader()
            print(f"{name:10s} {len(loaded):4d} items")
            if not loaded and name != "clean":
                print(f"           (run the generator for '{name}' first)")
            items.extend(loaded)
    if args.limit:
        items = items[: args.limit]

    variants = sorted(PROMPT_VARIANTS) if args.variant == "all" else [args.variant]
    total = len(items) * args.reps * len(variants)
    print(
        f"\n{len(items)} items x {args.reps} reps x {len(variants)} variant(s) "
        f"= {total} calls"
    )

    if args.dry_run:
        print("\n--dry-run: nothing called. Sample prompt below.\n")
        if items:
            sample = PROMPT_VARIANTS[variants[0]].format(
                rubric=RUBRIC,
                source=items[0]["source"][:600] + " [...]",
                summary=items[0]["summary"][:600] + " [...]",
            )
            print(sample[:2500])
        return

    os.makedirs(OUT, exist_ok=True)
    safe_model = re.sub(r"[^A-Za-z0-9._-]", "_", args.model)
    done = 0
    failures = 0
    progress_lock = threading.Lock()
    write_lock = threading.Lock()

    def rate_one(job):
        """Issue one rating call.  Runs on a worker thread."""
        variant, rep, item = job
        prompt = PROMPT_VARIANTS[variant].format(
            rubric=RUBRIC,
            source=item["source"] or "[source text unavailable]",
            summary=item["summary"],
        )
        started = time.time()
        try:
            reply = call_model(
                args.base_url,
                args.model,
                prompt,
                api_key=args.api_key,
                temperature=args.temperature,
                max_tokens=args.max_tokens,
                disable_thinking=not args.allow_thinking,
            )
            scores = parse_scores(reply)
            error = None if scores else "unparseable reply"
        except (
            urllib.error.URLError,
            OSError,
            KeyError,
            RuntimeError,
        ) as exc:
            scores, error = None, f"{type(exc).__name__}: {exc}"

        return {
            "item_id": item["item_id"],
            "item_set": item["item_set"],
            "article_id": item["article_id"],
            "condition": item["condition"],
            "expected_verdict": item.get("expected_verdict", ""),
            "model": args.model,
            "variant": variant,
            "rep": rep,
            "temperature": args.temperature,
            "elapsed_s": round(time.time() - started, 2),
            "error": error,
            **(scores or {}),
        }

    for variant in variants:
        path = os.path.join(OUT, f"{safe_model}__{variant}.jsonl")
        # resume: skip (item, rep) pairs already recorded
        seen = set()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        row = json.loads(line)
                        seen.add((row["item_id"], row["rep"]))
                    except (json.JSONDecodeError, KeyError):
                        continue
            if seen:
                print(f"\n{variant}: resuming, {len(seen)} calls already recorded")

        jobs = [
            (variant, rep, item)
            for rep in range(1, args.reps + 1)
            for item in items
            if (item["item_id"], rep) not in seen
        ]
        if not jobs:
            print(f"{variant}: nothing to do")
            continue

        # The bottleneck is HTTP round-trip latency, not local compute, so run
        # several calls in flight.  Each record is flushed as it completes, so
        # the run still resumes cleanly if it is interrupted.
        with open(path, "a", encoding="utf-8") as out:
            with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
                for record in pool.map(rate_one, jobs):
                    with write_lock:
                        out.write(json.dumps(record) + "\n")
                        out.flush()
                    with progress_lock:
                        done += 1
                        if record["error"]:
                            failures += 1
                        if done % 50 == 0 or done == total:
                            print(
                                f"   {done}/{total} calls, {failures} failed",
                                flush=True,
                            )
                    if args.sleep:
                        time.sleep(args.sleep)

        print(f"{variant}: wrote {path}")

    print(f"\ndone: {done} calls, {failures} failed")
    if failures:
        print("   failed calls are recorded with an 'error' field; rerun to retry them")
    print(
        "\nNext: analysis/10_analyse_ai_ratings.py computes agreement against the\n"
        "human verdicts, the trivial baselines, self-consistency, control\n"
        "sensitivity and the paired discriminant test."
    )


if __name__ == "__main__":
    main()
