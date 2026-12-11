#!/usr/bin/env python3
"""E1 + E3 + E4: judge sweep across families, framings and shot counts.

Pre-registered in `results/OVERNIGHT_PLAN_2026-12-09.md`. The question is
whether the DeepSeek failure (r = -0.011 against human judgement) is a property
of that model or of the task. Only one family ever got a full run; four others
were tested on four controls.

Three framings, because the framing may matter more than the model:

  RATE      the original 1-5 rubric            (replicates the known failure)
  DEFECT    three binary checkable questions    (E3 -- matches the auditor's
            about genre fit and invention            demonstrated competence to
                                                     the humans' actual concern)
  FEWSHOT   the rubric plus real human-rejected (E4 -- is the failure
            examples, leave-one-out                  calibration or perception?)

    python3 18_judge_sweep.py --dry-run
    python3 18_judge_sweep.py --judges deepseek,glm,fable --framings rate,defect

Output: data/raw/judge_sweep/<judge>__<framing>.jsonl, one row per call.
Analysis lives in 21_analyse_judge_sweep.py so this file only collects.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as futures
import csv
import glob
import importlib.util
import json
import os
import random
import re
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "judge_sweep")
GATEWAY = "http://10.130.0.208:8000/v1"

# Five judges spanning three families. The Qwen entries are self-preference
# controls, not candidates: Qwen generated the summaries being judged.
JUDGES = {
    "deepseek": ("class:code.paid.deepseek", "DeepSeek", "open"),
    "glm": ("class:code.paid.glm", "Zhipu", "open"),
    "fable": ("class:code.paid.advanced", "Anthropic", "closed"),
    "qwen4max": ("class:chat.paid.qwen4max", "Qwen", "closed"),
    "qwen38flash": ("class:code.paid.qwen38flash", "Qwen", "open"),
    "local14b": ("class:gbls-summary", "Qwen", "open"),
}

SOURCE_HEAD = 18000
SOURCE_TAIL = 6000

RUBRIC = """Rate the summary on four scales, each 1-5.

ACCURACY -- how faithfully does the summary represent the source?
COVERAGE -- does it capture purpose, methods, findings and implications?
CLARITY -- is it readable and useful for synthesis?
OVERALL QUALITY
  1 Unusable -- substantially misrepresents the source
  2 Poor -- significant errors or omissions limit reliability
  3 Adequate -- accurate on main points but omits important detail or context
  4 Good -- accurately captures major arguments, methods, findings; minor omissions
  5 Excellent -- highly accurate, comprehensive and clear

Respond with ONLY JSON:
{"accuracy": n, "coverage": n, "clarity": n, "overall": n, "note": "one sentence"}"""

DEFECT_PROMPT = """You are checking a summary against its source document. Do not rate quality.
Answer four specific, checkable questions.

1. SOURCE GENRE. What kind of document is the SOURCE? Choose one:
   research_study, literature_review, theoretical_or_conceptual,
   practitioner_report, toolkit_or_guidance, resource_list_or_link_guide,
   news_or_promotional, other

2. GENRE INFLATION. Does the summary present the source as a more formal,
   more scholarly, or more evidence-bearing kind of document than it actually
   is? For example: describing a methodology for a link list, reporting
   "findings" from a news item, or treating an opinion piece as a study.

3. INVENTED CONTENT. Does the summary state any finding, method, number, name,
   date or implication that does not appear in the source?

4. OVERCLAIMING. Does the summary use stronger verbs than the source warrants
   -- "found", "demonstrates", "shows" for a source that merely asserts,
   recommends or announces?

Respond with ONLY JSON:
{"source_genre": "...", "genre_inflation": true/false,
 "invented_content": true/false, "overclaiming": true/false,
 "worst_problem": "one sentence, or 'none'"}

--- SOURCE ---
{source}

--- SUMMARY ---
{summary}"""


def clip(text):
    text = (text or "").strip()
    if len(text) <= SOURCE_HEAD + SOURCE_TAIL:
        return text
    return text[:SOURCE_HEAD] + "\n\n[... middle omitted ...]\n\n" + text[-SOURCE_TAIL:]


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(HERE, "09_ai_rate_summaries.py")
    )
    if spec is None or spec.loader is None:
        sys.exit("cannot load 09_ai_rate_summaries.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def human_labels():
    """article -> (any_problem, genre_inflation), from scores AND comments.

    The primary label is score-or-comment, pre-registered, because the
    score-only label is 11% positive and a constant answer beats a real judge
    on it.
    """
    reviews_path = os.path.join(REPO, "human-in-the-loop-study", "data", "clean", "summary_reviews.csv")
    themes_path = os.path.join(REPO, "human-in-the-loop-study", "data", "clean", "comment_themes.csv")

    themes = collections.defaultdict(set)
    with open(themes_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            themes[(row["article_id"], row["rater_id"])].add(row["theme"])

    negative = {
        "inflation_false_scholarliness",
        "resource_list_genre_mismatch",
        "omission_missing_content",
        "overstatement_of_claims",
        "verbosity_length",
        "citation_metadata_not_summary",
        "source_defect_truncated_or_untouched",
        "factual_error_numbers",
        "attribution_authorship_error",
    }
    inflation = {"inflation_false_scholarliness", "resource_list_genre_mismatch"}

    problem = collections.defaultdict(list)
    infl = collections.defaultdict(list)
    with open(reviews_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["is_ai"] != "0" or row["exclude_primary"] != "0":
                continue
            unit = (row["article_id"], row["rater_id"])
            tags = themes.get(unit, set())
            problem[row["article_id"]].append(
                1 if (float(row["overall"]) <= 3 or (tags & negative)) else 0
            )
            infl[row["article_id"]].append(1 if (tags & inflation) else 0)

    return (
        {a: max(v) for a, v in problem.items()},
        {a: max(v) for a, v in infl.items()},
    )


def fewshot_examples(exclude_article, pool, k=4):
    """Real human-rejected summaries as calibration, never the judged item."""
    picks = [p for p in pool if p["article_id"] != exclude_article][:k]
    if not picks:
        return ""
    blocks = []
    for ex in picks:
        blocks.append(
            f"EXAMPLE (librarians judged this summary PROBLEMATIC)\n"
            f"Their comment: {ex['note'][:300]}\n"
            f"Summary extract: {ex['summary'][:600]}\n"
        )
    return (
        "Here are real examples of summaries that expert librarian reviewers "
        "flagged as problematic, with their reasons. Calibrate to their "
        "standard.\n\n" + "\n".join(blocks) + "\n"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--judges", default="deepseek,glm,fable,qwen4max,local14b")
    parser.add_argument("--framings", default="rate,defect,fewshot")
    parser.add_argument("--reps", type=int, default=3)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    problem, inflation = human_labels()
    print(f"human-labelled articles: {len(problem)}")
    print(f"  any-problem positives:     {sum(problem.values())} ({sum(problem.values()) / len(problem):.0%})")
    print(f"  genre-inflation positives: {sum(inflation.values())} ({sum(inflation.values()) / len(inflation):.0%})")

    items = []
    for article in sorted(problem):
        path = os.path.join(ARTICLES, f"{article}.json")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        summary = (data.get("summary") or "").strip()
        if not summary:
            continue
        items.append(
            {
                "article_id": article,
                "summary": summary,
                "source": clip(data.get("sourceText")),
                "human_problem": problem[article],
                "human_inflation": inflation.get(article, 0),
            }
        )
    if args.limit:
        items = items[: args.limit]

    # few-shot pool: real rejected summaries with their rater comments
    pool = []
    with open(
        os.path.join(REPO, "human-in-the-loop-study", "data", "clean", "summary_reviews.csv"),
        newline="",
        encoding="utf-8",
    ) as fh:
        for row in csv.DictReader(fh):
            if row["is_ai"] != "0" or row["exclude_primary"] != "0":
                continue
            if float(row["overall"]) <= 3 and (row.get("note") or "").strip():
                match = [i for i in items if i["article_id"] == row["article_id"]]
                if match:
                    pool.append(
                        {
                            "article_id": row["article_id"],
                            "note": row["note"],
                            "summary": match[0]["summary"],
                        }
                    )
    random.Random(13).shuffle(pool)
    print(f"few-shot pool (human-rejected with comments): {len(pool)}")

    judges = [j.strip() for j in args.judges.split(",") if j.strip() in JUDGES]
    framings = [f.strip() for f in args.framings.split(",")]
    total = len(items) * args.reps * len(judges) * len(framings)
    print(
        f"\n{len(items)} items x {args.reps} reps x {len(judges)} judges "
        f"x {len(framings)} framings = {total} calls"
    )
    for name in judges:
        model, family, weights = JUDGES[name]
        print(f"   {name:12s} {model:32s} {family:10s} {weights}")

    if args.dry_run:
        print("\n--dry-run: nothing called")
        return

    harness = load_harness()
    os.makedirs(OUT, exist_ok=True)

    for name in judges:
        model, family, weights = JUDGES[name]
        for framing in framings:
            path = os.path.join(OUT, f"{name}__{framing}.jsonl")
            seen = set()
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    for line in fh:
                        try:
                            row = json.loads(line)
                            seen.add((row["article_id"], row["rep"]))
                        except (json.JSONDecodeError, KeyError):
                            continue

            jobs = [
                (item, rep)
                for rep in range(1, args.reps + 1)
                for item in items
                if (item["article_id"], rep) not in seen
            ]
            if not jobs:
                print(f"{name}/{framing}: complete")
                continue
            print(f"\n{name}/{framing}: {len(jobs)} calls", flush=True)

            lock = threading.Lock()
            done = collections.Counter()
            t0 = time.time()

            def one(job, _model=model, _framing=framing, _name=name):
                item, rep = job
                if _framing == "defect":
                    prompt = DEFECT_PROMPT.replace("{source}", item["source"]).replace(
                        "{summary}", item["summary"]
                    )
                else:
                    shots = (
                        fewshot_examples(item["article_id"], pool)
                        if _framing == "fewshot"
                        else ""
                    )
                    prompt = (
                        f"{shots}{RUBRIC}\n\n--- SOURCE ---\n{item['source']}\n\n"
                        f"--- SUMMARY TO RATE ---\n{item['summary']}\n\nReturn the JSON."
                    )
                started = time.time()
                try:
                    reply = harness.call_model(
                        GATEWAY, _model, prompt, max_tokens=2000, timeout=600
                    )
                    match = re.search(r"\{.*\}", reply, re.S)
                    parsed = json.loads(match.group(0)) if match else None
                    error = None if parsed else "unparseable"
                except Exception as exc:  # noqa: BLE001
                    parsed, error = None, f"{type(exc).__name__}: {exc}"[:120]

                record = {
                    "judge": _name,
                    "model": _model,
                    "family": family,
                    "weights": weights,
                    "framing": _framing,
                    "article_id": item["article_id"],
                    "rep": rep,
                    "human_problem": item["human_problem"],
                    "human_inflation": item["human_inflation"],
                    "elapsed_s": round(time.time() - started, 2),
                    "error": error,
                }
                if parsed:
                    for key in (
                        "accuracy",
                        "coverage",
                        "clarity",
                        "overall",
                        "source_genre",
                        "genre_inflation",
                        "invented_content",
                        "overclaiming",
                        "worst_problem",
                        "note",
                    ):
                        if key in parsed:
                            record[key] = parsed[key]
                return record

            with open(path, "a", encoding="utf-8") as out:
                with futures.ThreadPoolExecutor(max_workers=args.workers) as pool_ex:
                    for record in pool_ex.map(one, jobs):
                        with lock:
                            out.write(json.dumps(record) + "\n")
                            out.flush()
                            done["n"] += 1
                            if record["error"]:
                                done["err"] += 1
                            if done["n"] % 50 == 0:
                                print(
                                    f"   {done['n']}/{len(jobs)} "
                                    f"({done['err']} failed) "
                                    f"{time.time() - t0:.0f}s",
                                    flush=True,
                                )
            print(
                f"{name}/{framing}: {done['n']} calls, {done['err']} failed, "
                f"{time.time() - t0:.0f}s"
            )

    print("\nNext: analysis/21_analyse_judge_sweep.py")


if __name__ == "__main__":
    main()
