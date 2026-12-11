#!/usr/bin/env python3
"""Second-coder pass over the reviewer comments, for inter-coder reliability.

The 117 theme assignments in `data/clean/comment_themes.csv` were made by a
single coder.  Single-coder categories are not evidence: there is no way to
show that `inflation_false_scholarliness` meant the same thing each time.  That
is the last unmeasured error term in the analysis, and it matters because those
themes carry 31 problem cases the numeric scores miss.

This script produces an INDEPENDENT second coding so agreement can be
computed.  It uses a model from a different family than anything involved in
the first pass, reads only the comment text, and never sees the first coder's
labels or the numeric rating.

    python3 13_double_code_comments.py --dry-run
    python3 13_double_code_comments.py --model class:code.paid.advanced

IMPORTANT: a model second-coder is a *proxy*, not a substitute for a human one.
It establishes whether the codebook is applicable at all and where it is
ambiguous.  A human second coder is still the standard for publication; this
narrows what they need to adjudicate.
"""

from __future__ import annotations

import argparse
import concurrent.futures as futures
import csv
import importlib.util
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
WORK = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "comment_double_coding")

CODEBOOK = [
    "attribution_authorship_error",
    "citation_metadata_not_summary",
    "factual_error_numbers",
    "formatting_latex_artifacts",
    "inflation_false_scholarliness",
    "language_barrier",
    "omission_missing_content",
    "overstatement_of_claims",
    "praise_accurate_captures_source",
    "praise_saves_reading_time",
    "rater_effort_limits",
    "rater_self_expertise",
    "resource_list_genre_mismatch",
    "source_defect_truncated_or_untouched",
    "verbosity_length",
    "wording_style_nit",
]

# Definitions matter more than the labels: these are the ones a second coder
# cannot infer from the name alone, and they are where disagreement will land.
PROMPT = (
    """You are coding free-text comments written by librarians who reviewed
machine-generated summaries of scholarly and professional literature.

Assign every applicable theme from this fixed codebook. Use ONLY these labels:
"""
    + "\n".join("- " + c for c in CODEBOOK)
    + """

Definitions of the less obvious labels:
- inflation_false_scholarliness: the summary treats a non-scholarly source as
  though it were research, raising its apparent epistemic status
- resource_list_genre_mismatch: the source is a link list or resource guide and
  the summary mishandles it as though it were continuous prose
- citation_metadata_not_summary: the summary restates bibliographic data rather
  than the content
- source_defect_truncated_or_untouched: the problem lies with the SOURCE
  (truncated PDF, unwatched video, wrong language) rather than the summary
- rater_effort_limits: the rater says they could not fully check the summary
- rater_self_expertise: the rater comments on their own expertise or its limits
- overstatement_of_claims: the summary asserts more certainty than the source
- omission_missing_content: the summary leaves out substantive content

Assign multiple themes when several apply. Assign none only if no label fits.
Also give an overall valence: positive, negative, or mixed.

Respond with ONLY a JSON object, no prose:
{"themes": ["..."], "valence": "..."}

--- COMMENT ---
"""
)


def load_harness():
    """Reuse the rating harness's gateway client, retries and quirk handling."""
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(HERE, "09_ai_rate_summaries.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://10.130.0.208:8000/v1")
    parser.add_argument(
        "--model",
        default="class:code.paid.advanced",
        help="a family NOT involved in the first coding pass",
    )
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--max-tokens", type=int, default=800)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    sheet_path = os.path.join(WORK, "coding_sheet_blind.csv")
    if not os.path.exists(sheet_path):
        sys.exit(f"missing {sheet_path} -- build the blind sheet first")
    with open(sheet_path, newline="", encoding="utf-8") as fh:
        sheet = [r for r in csv.DictReader(fh) if r["note"].strip()]

    print(f"{len(sheet)} comments to code with {args.model}")
    if args.dry_run:
        print("\n--dry-run. Sample prompt:\n")
        print((PROMPT + sheet[0]["note"])[:1800])
        return

    harness = load_harness()
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", args.model)
    out_path = os.path.join(WORK, f"coder2_{safe}.csv")

    # resume: skip anything already coded
    done = {}
    if os.path.exists(out_path):
        with open(out_path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                done[row["coding_id"]] = row
        print(f"resuming: {len(done)} already coded")

    todo = [r for r in sheet if r["coding_id"] not in done]

    def code_one(row):
        try:
            reply = harness.call_model(
                args.base_url,
                args.model,
                PROMPT + row["note"],
                max_tokens=args.max_tokens,
            )
            match = re.search(r"\{.*\}", reply, re.S)
            parsed = json.loads(match.group(0)) if match else {}
            themes = [t for t in parsed.get("themes", []) if t in CODEBOOK]
            return {
                "coding_id": row["coding_id"],
                "themes": "|".join(themes),
                "valence": str(parsed.get("valence", ""))[:20],
                "error": "" if match else "unparseable",
            }
        except Exception as exc:  # noqa: BLE001 - record and continue
            return {
                "coding_id": row["coding_id"],
                "themes": "",
                "valence": "",
                "error": f"{type(exc).__name__}: {exc}"[:120],
            }

    started = time.time()
    results = list(done.values())
    with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, record in enumerate(pool.map(code_one, todo), 1):
            results.append(record)
            if i % 10 == 0:
                print(f"   {i}/{len(todo)}", flush=True)

    os.makedirs(WORK, exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["coding_id", "themes", "valence", "error"]
        )
        writer.writeheader()
        writer.writerows(sorted(results, key=lambda r: r["coding_id"]))

    failed = sum(1 for r in results if r.get("error"))
    print(
        f"\ncoded {len(results)} comments in {time.time() - started:.0f}s, "
        f"{failed} failed"
    )
    print(f"wrote {out_path}")
    print("\nNext: analysis/14_comment_coding_agreement.py")


if __name__ == "__main__":
    main()
