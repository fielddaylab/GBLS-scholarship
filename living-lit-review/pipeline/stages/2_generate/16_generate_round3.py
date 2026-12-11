#!/usr/bin/env python3
"""Round 3 summarisation: genre-aware, via class:gbls-summary.

Implements `prompt_library/extract_one_article_round3.md`. Two stages per
article, both on the same local model:

  1. GENRE CLASSIFICATION -- decides which sections may legitimately exist.
     Separated from generation deliberately: round 2 asked one call to decide
     the genre and write the summary, and the structural pull of a template
     with a `## Method` heading won. The escape hatch was used in 18 of 337
     files (5%). Deciding first, then handing the model only the permitted
     headings, removes the field rather than asking it to be left empty.

  2. EXTRACTION against the genre contract.

Writes `1_coded_gbls_corpus_articles/{STEM}.md` preserving any
`# Subjective Metadata`, `# Potential Contributions to Review` and
`# Audit Provenance` sections byte-for-byte.

    python3 16_generate_round3.py --dry-run
    python3 16_generate_round3.py --only-generator qwen4   # overwrite the 35b work
    python3 16_generate_round3.py --all

SAFETY: refuses to touch the 113 articles that carry human ratings unless
--force-rated. Their text is tied to 154 human ratings; rewriting it orphans
every finding in results/.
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
import re
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
CODED = os.path.join(REPO, "living-lit-review", "sources", "coded")
SOURCES = os.path.join(REPO, "living-lit-review", "sources", "human", "source_texts")
GATE = os.path.join(REPO, "human-in-the-loop-study", "output", "human-in-the-loop-study", "output", "results", "source_text_gate.csv")

ZOTERO_KEY = re.compile(r"\(([A-Z0-9]{8})\)")
GATEWAY = "http://10.130.0.208:8000/v1"
GEN_CLASS = "class:gbls-summary"

SOURCE_HEAD = 60000  # the local lane has 131k context; leave room for output

GENRES = [
    "research_study",
    "literature_review",
    "theoretical_or_conceptual",
    "practitioner_report",
    "toolkit_or_guidance",
    "resource_list_or_link_guide",
    "news_or_promotional",
    "other",
]

# The genre contract from the round 3 prompt. OMIT means the heading is deleted
# rather than filled with "none" -- there is then no field left to inflate.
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

ATTRIBUTION = {
    "research_study": 'found, measured, reported',
    "literature_review": 'synthesises, reports that studies find',
    "theoretical_or_conceptual": 'argues, proposes, theorises',
    "practitioner_report": 'describes, reports having',
    "toolkit_or_guidance": 'lists, provides, recommends',
    "resource_list_or_link_guide": 'lists, provides, points to',
    "news_or_promotional": 'announces, claims',
    "other": 'states, describes',
}

CLASSIFY_PROMPT = """Classify this document's genre. Read enough to decide what KIND of
document it is; you do not need to read all of it.

Choose exactly one:
- research_study: original empirical work with a method, data and results
- literature_review: synthesises other people's studies
- theoretical_or_conceptual: argument or framework, no new data
- practitioner_report: first-person account of a programme or service
- toolkit_or_guidance: how-to material, lesson plans, templates
- resource_list_or_link_guide: mostly pointers to other things
- news_or_promotional: announcement, press item, marketing copy
- other: none of the above

Also answer: does the document itself discuss libraries, librarians or library
services? true/false. Do not infer this -- it must be stated in the document.

Respond with ONLY JSON:
{"genre": "...", "mentions_libraries": true/false, "why": "one short sentence"}

--- DOCUMENT ---
{source}
"""


def build_extract_prompt(genre, mentions_libraries, source, citation_hint):
    sections = CONTRACT[genre]
    omitted = [
        s
        for s in ["Method", "Population and Data", "Findings", "Implications"]
        if s not in sections
    ]
    library_rule = (
        "The source DOES discuss libraries, so you may note relevance to "
        "games-based library services where the source supports it."
        if mentions_libraries
        else "The source does NOT discuss libraries. Do not mention libraries, "
        "librarians, or library services anywhere in your output. Do not "
        "speculate about library relevance."
    )
    # One third of the source, hard-capped at 900. Round 2 reviewers objected
    # six times to length ("the review is longer than the actual document").
    # The prompt states this, AND it is enforced after the fact in
    # enforce_length() -- the model ignored the stated cap on the first test,
    # producing a summary 80% of the source's length.
    max_words = max(120, min(900, len(source.split()) // 3))

    return f"""You are a careful research extractor for a literature review. Work ONLY from
the source text below. Do not use outside knowledge.

This document has been classified as: **{genre}**

Write EXACTLY these sections, in this order, and no others:
{chr(10).join('  ## ' + s for s in sections)}

{"DO NOT write these sections -- they do not apply to this genre and inventing them is the single largest cause of rejected summaries: " + ", ".join(omitted) if omitted else ""}

Each section gets:
  the content
  Evidence: a short quote or section reference from the source
  Confidence: high (stated explicitly) | medium (strongly implied) | low (inferred)

THEN write:
  ## SUMMARY_PROSE
  A faithful prose summary in the document's own language and voice.
  Maximum {max_words} words. Shorter is correct for a short source.

HARD RULES

1. OMIT, DO NOT INVENT. If the source does not state something, leave it out.
   Do not infer it, do not reconstruct it, do not supply what a document of
   this type would normally say. Omission scores better than fabrication.

2. ATTRIBUTION. Use verbs no stronger than this genre warrants:
   {ATTRIBUTION[genre]}
   Never write "found", "demonstrates" or "shows" for a source that merely
   asserts. Do not raise the document's apparent epistemic status.

3. LIBRARIES. {library_rule}

4. NO INVENTED NUMBERS, NAMES OR DATES. Every figure, participant count,
   author name and date must appear in the source.

5. If the source text is unreadable (binary, PDF internals, empty), respond
   with exactly: UNREADABLE_SOURCE

{citation_hint}

--- SOURCE TEXT ---
{source}
"""


def enforce_length(prose, source_words, hard_cap=900):
    """Truncate a summary that ignored the stated word ceiling.

    Belt and braces: the prompt states the limit and this enforces it. On the
    first smoke test the model returned a summary 80% as long as its source
    despite an explicit cap, so a stated limit is not a limit.

    Truncation keeps whole paragraphs where possible, then falls back to whole
    sentences, and never returns less than a readable minimum -- an earlier
    version kept a 9-word title line and discarded the entire body, because the
    loop stopped as soon as the next paragraph would exceed the limit and
    `kept` was already non-empty.
    """
    limit = max(120, min(hard_cap, source_words // 3))
    words = prose.split()
    if len(words) <= limit:
        return prose, False

    def by_units(units, joiner):
        kept, total = [], 0
        for unit in units:
            n = len(unit.split())
            # keep going while we are under the limit; accept the unit that
            # crosses it so a long first paragraph is not dropped wholesale
            kept.append(unit)
            total += n
            if total >= limit:
                break
        return joiner.join(kept), total

    paragraphs = [p for p in prose.split("\n\n") if p.strip()]
    if len(paragraphs) > 1:
        candidate, total = by_units(paragraphs, "\n\n")
        # a result this short means the paragraph split was misleading (e.g. a
        # bare title line); fall through to sentences instead
        if len(candidate.split()) >= min(limit, 60):
            return candidate, True

    sentences = re.split(r"(?<=[.!?])\s+", prose)
    candidate, _ = by_units(sentences, " ")
    return candidate, True


def load_harness():
    spec = importlib.util.spec_from_file_location(
        "rate", os.path.join(REPO, "human-in-the-loop-study", "analysis", "09_ai_rate_summaries.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
    """Article ids whose source text failed the intake gate."""
    if not os.path.exists(GATE):
        print("WARNING: no source_text_gate.csv -- run 15_check_source_texts.py first")
        return set()
    with open(GATE, newline="", encoding="utf-8") as fh:
        return {r["article_id"] for r in csv.DictReader(fh) if r["usable"] == "0"}


def preserved_tail(path):
    """Sections owned by other stages, kept byte-for-byte."""
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    match = re.search(r"^# Subjective Metadata\s*$", text, re.M)
    return text[match.start():] if match else ""


def field(text, name):
    # `[^\n]*` not `\s*(.+)`: with \s* the regex eats the newline after an empty
    # field and captures the NEXT line, which silently produced
    # "Better_BibTeX_Citation_Key: Attachment_Key: B2VFBBDT".
    match = re.search(rf"^{re.escape(name)}:[ \t]*([^\n]*)$", text, re.M)
    if not match:
        return ""
    value = match.group(1).strip()
    return "" if value.startswith("[") else value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--only-generator",
        default=None,
        help="substring match on Coded_By, e.g. 'qwen4' to redo the 35b work",
    )
    parser.add_argument("--all", action="store_true", help="every unrated article")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--model", default=GEN_CLASS)
    parser.add_argument(
        "--force-rated",
        action="store_true",
        help="DANGEROUS: also rewrite the 113 human-rated summaries",
    )
    args = parser.parse_args()

    rated = rated_articles()
    failed_gate = gate_failures()

    candidates = []
    for path in sorted(glob.glob(os.path.join(CODED, "*.md"))):
        key_match = ZOTERO_KEY.search(os.path.basename(path))
        if not key_match:
            continue
        key = key_match.group(1)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        coded_by = field(text, "Coded_By")

        if key in rated and not args.force_rated:
            continue
        if key in failed_gate:
            continue  # intake policy: never summarise a failed source
        if args.only_generator and args.only_generator.lower() not in coded_by.lower():
            continue
        if not args.only_generator and not args.all:
            continue

        source = os.path.join(SOURCES, os.path.basename(path)[:-3] + ".txt")
        if not os.path.exists(source):
            continue
        candidates.append((key, path, source, coded_by))

    if args.limit:
        candidates = candidates[: args.limit]

    print(f"articles to regenerate: {len(candidates)}")
    print(f"  excluded, human-rated:        {len(rated)}")
    print(f"  excluded, failed intake gate: {len(failed_gate)}")
    by_gen = collections.Counter(c[3] for c in candidates)
    for gen, n in by_gen.most_common():
        print(f"  {str(gen)[:58]:58s} {n}")

    if args.dry_run or not candidates:
        print("\n--dry-run: nothing written" if args.dry_run else "\nnothing to do")
        return

    harness = load_harness()
    lock = threading.Lock()
    stats = collections.Counter()
    genres = collections.Counter()
    t0 = time.time()

    def process(item):
        key, out_path, source_path, _ = item
        with open(source_path, encoding="utf-8", errors="replace") as fh:
            source = fh.read()
        clipped = source[:SOURCE_HEAD]

        # stage 1: genre
        try:
            reply = harness.call_model(
                GATEWAY,
                args.model,
                CLASSIFY_PROMPT.replace("{source}", clipped[:30000]),
                max_tokens=600,
            )
            match = re.search(r"\{.*\}", reply, re.S)
            parsed = json.loads(match.group(0)) if match else {}
            genre = parsed.get("genre") if parsed.get("genre") in GENRES else "other"
            mentions = bool(parsed.get("mentions_libraries"))
        except Exception as exc:  # noqa: BLE001
            return key, None, f"classify failed: {type(exc).__name__}: {exc}"[:120]

        # stage 2: extraction under the genre contract
        with open(out_path, encoding="utf-8") as fh:
            old = fh.read()
        citation = old.splitlines()[0].lstrip("# ").strip() if old else ""
        hint = f"The citation for this document is: {citation}" if citation else ""

        try:
            body = harness.call_model(
                GATEWAY,
                args.model,
                build_extract_prompt(genre, mentions, clipped, hint),
                max_tokens=4000,
                timeout=600,
            )
        except Exception as exc:  # noqa: BLE001
            return key, None, f"extract failed: {type(exc).__name__}: {exc}"[:120]

        if "UNREADABLE_SOURCE" in body[:200]:
            return key, None, "model reported unreadable source"

        prose = ""
        match = re.search(r"##\s*SUMMARY_PROSE\s*\n(.*)", body, re.S)
        if match:
            prose = match.group(1).strip()
            body = body[: match.start()].strip()
        else:
            # No marker: the model sometimes writes the summary under a plain
            # "# Summary" heading or appends it after the last Confidence line.
            # Falling through with prose="" silently wrote a one-line summary,
            # so recover it rather than shipping an empty section.
            tail = re.split(r"^#+\s*Summary\s*$", body, maxsplit=1, flags=re.M)
            if len(tail) == 2 and len(tail[1].strip()) > 200:
                prose = tail[1].strip()
                body = tail[0].strip()

        # A summary shorter than this is a generation failure, not a short
        # source: one article came back as nothing but its own title.
        if len(prose.split()) < 40:
            return key, (
                f"degenerate summary ({len(prose.split())} words) -- "
                "left previous version in place"
            ), None

        prose, truncated = enforce_length(prose, len(source.split()))

        document = f"""# {citation}

# Objective Metadata

Citation_Key: {field(old, 'Citation_Key')}
Year: {field(old, 'Year')}
Zotero_Item_Key: {key}
Better_BibTeX_Citation_Key: {field(old, 'Better_BibTeX_Citation_Key')}
Attachment_Key: {field(old, 'Attachment_Key')}
Source_Genre: {genre}

# Structured Extraction

{body}

# Summary

{prose}

"""
        tail = preserved_tail(out_path)
        if tail:
            # stamp the new generator into the preserved block
            tail = re.sub(
                r"^Coded_By:.*$",
                f"Coded_By: {args.model} (round3 genre-aware)",
                tail,
                count=1,
                flags=re.M,
            )
            document += tail

        with lock:
            with open(out_path, "w", encoding="utf-8") as fh:
                fh.write(document)
        return key, genre, "TRUNCATED" if truncated else None

    with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, (key, genre, error) in enumerate(pool.map(process, candidates), 1):
            if error == "TRUNCATED":
                stats["ok"] += 1
                stats["truncated"] += 1
                genres[genre] += 1
            elif error:
                stats["failed"] += 1
                print(f"   [{i}/{len(candidates)}] {key} FAILED: {error}", flush=True)
            else:
                stats["ok"] += 1
                genres[genre] += 1
                if i % 10 == 0:
                    print(f"   {i}/{len(candidates)} done", flush=True)

    print(
        f"\nregenerated {stats['ok']}, failed {stats['failed']}, "
        f"{time.time() - t0:.0f}s"
    )
    if stats["truncated"]:
        print(
            f"   {stats['truncated']} summaries exceeded the stated word ceiling "
            f"and were truncated in code.\n"
            f"   A limit in the prompt is not a limit."
        )
    print("\ngenre distribution:")
    for genre, n in genres.most_common():
        permitted = ", ".join(CONTRACT.get(genre, []))
        print(f"   {genre:30s} {n:4d}   sections: {permitted}")
    omitting = sum(
        n for g, n in genres.items() if "Method" not in CONTRACT.get(g, [])
    )
    print(
        f"\n{omitting} of {stats['ok']} articles ({omitting / max(stats['ok'], 1):.0%}) "
        f"legitimately OMIT the Method section."
    )
    print(
        "   Round 2 wrote a substantive Method for 95% of articles and used the\n"
        "   'none' escape in 5%. Deleting the heading rather than permitting an\n"
        "   empty one is the structural fix."
    )
    print("\nNext: audit with Opus, then republish to the review site.")


if __name__ == "__main__":
    main()
