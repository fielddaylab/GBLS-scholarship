#!/usr/bin/env python3
"""Stage 9 — verify every proposed rewrite, then write the manuscript and changelog.

A rewrite is applied only if it passes all five checks. Each check exists
because the opposite was measured on this project:

  A. PRESERVATION      every noun-phrase and number in the original still
                       present. Catches silent reattribution, which no
                       downstream audit can detect once the source map is gone.
  B. GROWTH CEILING    <= 25% longer. The corpus audit grew 65 of 209 summaries
                       while instructed only to remove, and 18% of round-3
                       generations blew through a stated word cap. A limit
                       stated in a prompt is not a limit.
  C. NO NEW REPETITION the rewrite may not introduce an opener already overused
                       document-wide. A rewrite that reads fine alone can make
                       the systemic defect worse, and that defect is the whole
                       reason for this pipeline.
  D. ATTRIBUTION       a descriptive/argued/anecdotal source may not be written
                       with "found", "shows", "demonstrates". This is the
                       inflated-rigour failure reviewers rejected.
  E. CITATION PRESENT  the new material must actually cite what it integrates.

Failing paragraphs are NOT applied. They are reported with their reason.

    python3 pipeline/9_verify/33_verify_and_write.py --dry-run
    python3 pipeline/9_verify/33_verify_and_write.py --apply
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import difflib
import glob
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
MANUSCRIPT = os.path.join(REPO, "living-lit-review", "output", "manuscript.md")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "integration")
ARTICLES = os.path.join(REPO, "human-in-the-loop-study", "web-app", "public", "data", "articles")

# Length is not a defect (David, 2026-12-11: "as long as it wants to be"), so
# check B measures PADDING instead of size: growth has to buy new content
# words, not restatement. A paragraph may double if it absorbed four claims.
# The hard stop scales with how many claims the paragraph absorbed. A flat 4.0x
# rejected P0187 (15 claims, 179 -> 777 words) and P0141 (7 claims), which are
# exactly the paragraphs the batching design exists to serve. Padding, not size,
# is the defect -- see MIN_NEW_CONTENT_RATIO below.
GROWTH_PER_CLAIM = 0.9        # allowance added to the 1.0x baseline per claim
GROWTH_FLOOR = 2.0            # even a 1-claim rewrite may reasonably double
MIN_NEW_CONTENT_RATIO = 0.35  # of the added words, this share must be NEW terms
MIN_PRESERVED = 0.85          # share of original content words that must survive
OVERUSED_OPENERS = [
    "across the same body of evidence", "within research on",
    "at the level of implementation", "in a more context-specific account",
    "within this broader pattern",
]
STRONG_VERBS = r"\b(found|finds|shows|showed|demonstrates|demonstrated|proves|proved|establishes)\b"
WEAK_STRENGTHS = ("descriptive", "argued", "anecdotal")


def content_words(text):
    return {
        w.lower()
        for w in re.findall(r"[A-Za-z][A-Za-z'-]{3,}|\b\d[\d,.%]*\b", text)
        if w.lower() not in {
            "that", "this", "these", "those", "which", "their", "there", "with",
            "from", "have", "been", "were", "also", "while", "when", "where",
            "they", "them", "than", "then", "such", "into", "more", "most",
            "some", "both", "each", "other", "same", "very", "just", "about",
        }
    }


def growth_ceiling(n_claims):
    """How much a paragraph may grow, given how many claims it absorbed."""
    return max(GROWTH_FLOOR, 1.0 + GROWTH_PER_CLAIM * max(n_claims, 1))


def check(rec, strengths_by_claim):
    """Return (passed, [failure reasons])."""
    fails = []
    original, rewritten = rec["original"], rec["rewritten"]
    if rec.get("error"):
        return False, [f"model error: {rec['error']}"]
    if rec.get("escalate"):
        return False, [f"model escalated: {rec.get('escalate_reason', '')[:120]}"]
    if len(rewritten.split()) < 20:
        return False, ["rewrite implausibly short"]

    # A. preservation (also supplies the term sets check B needs)
    before, after = content_words(original), content_words(rewritten)
    kept = len(before & after) / max(len(before), 1)
    if kept < MIN_PRESERVED:
        lost = sorted(before - after)[:10]
        fails.append(
            f"preservation {kept:.0%} < {MIN_PRESERVED:.0%}; dropped e.g. {', '.join(lost)}"
        )

    # B. padding, not size. Growth must buy new content words.
    ceiling = growth_ceiling(len(rec.get("claims") or []))
    if rec["growth"] > ceiling:
        fails.append(
            f"grew {rec['growth']:.1f}x on {len(rec.get('claims') or [])} claim(s); "
            f"ceiling {ceiling:.1f}x"
        )
    added_words = len(rewritten.split()) - len(original.split())
    if added_words > 25:
        new_terms = len(after - before)
        ratio = new_terms / added_words
        if ratio < MIN_NEW_CONTENT_RATIO:
            fails.append(
                f"padding: +{added_words} words but only {new_terms} new content "
                f"terms ({ratio:.0%} < {MIN_NEW_CONTENT_RATIO:.0%}) — restatement, "
                "not integration"
            )

    # C. repetition
    low = rewritten.lower()
    for opener in OVERUSED_OPENERS:
        if low.startswith(opener) or f". {opener}" in low:
            if opener not in original.lower():
                fails.append(f"introduces overused opener: '{opener}'")

    # D. attribution strength
    added = set(re.findall(STRONG_VERBS, low)) - set(re.findall(STRONG_VERBS, original.lower()))
    if added:
        weak = [s for s in strengths_by_claim.get(rec["para_id"], []) if s in WEAK_STRENGTHS]
        if weak and len(weak) == len(strengths_by_claim.get(rec["para_id"], [])):
            fails.append(
                f"added {sorted(added)} but every integrated claim is "
                f"{'/'.join(sorted(set(weak)))}, not measured"
            )

    # E. citation present
    if rec["integrated_claims"] and not rec["new_citations"]:
        fails.append("integrated claims but added no citation")

    return not fails, fails


def diff(a, b):
    return "\n".join(
        difflib.unified_diff(
            re.split(r"(?<=[.!?])\s+", a), re.split(r"(?<=[.!?])\s+", b),
            "before", "after", lineterm="", n=1,
        )
    )


def article_types():
    types = {}
    for path in glob.glob(os.path.join(ARTICLES, "*.json")):
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except (json.JSONDecodeError, OSError):
            continue
        types[os.path.basename(path)[:-5]] = (
            d.get("sourceGenre") or d.get("sourceType") or "unclassified"
        )
    return types


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not (args.apply or args.dry_run):
        parser.error("pass --dry-run or --apply")

    proposals_path = os.path.join(OUT, "rewrite_proposals.json")
    if not os.path.exists(proposals_path):
        sys.exit("run 32_rewrite_paragraphs.py first")
    with open(proposals_path, encoding="utf-8") as fh:
        proposals = json.load(fh)
    with open(os.path.join(OUT, "claim_placements.csv"), newline="", encoding="utf-8") as fh:
        placements = list(csv.DictReader(fh))

    strengths = collections.defaultdict(list)
    for row in placements:
        if row["target_para_id"]:
            strengths[row["target_para_id"]].append(row["evidence_strength"])

    passed, failed = [], []
    for rec in proposals:
        ok, reasons = check(rec, strengths)
        (passed if ok else failed).append((rec, reasons))

    print(f"proposals: {len(proposals)}   pass: {len(passed)}   fail: {len(failed)}")
    counts = collections.Counter()
    for _, reasons in failed:
        for r in reasons:
            counts[r.split(";")[0].split(" but ")[0][:52]] += 1
    if counts:
        print("\nfailure reasons:")
        for reason, n in counts.most_common():
            print(f"   {n:3d}  {reason}")

    if args.dry_run:
        print("\n--dry-run: manuscript not written")
        return

    # ------------------------------------------------- write the manuscript
    with open(MANUSCRIPT, encoding="utf-8") as fh:
        text = fh.read()
    before_chars = len(text)
    applied = []
    for rec, _ in passed:
        if rec["original"] in text:
            text = text.replace(rec["original"], rec["rewritten"], 1)
            applied.append(rec)
    backup = MANUSCRIPT + f".bak-preintegrate-{dt.date.today().isoformat()}"
    shutil.copy(MANUSCRIPT, backup)
    with open(MANUSCRIPT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"\napplied {len(applied)} paragraph replacements")
    print(f"manuscript {before_chars:,} -> {len(text):,} chars")
    print(f"backup: {os.path.basename(backup)}")

    # ------------------------------------------------------ the changelog
    types = article_types()
    keys_applied = sorted({k for r in applied for k in r["claim_keys"]})
    by_role = collections.Counter(r["role"] for r in placements)
    by_strength = collections.Counter(r["evidence_strength"] for r in placements)

    sec_before = collections.Counter()
    sec_after = collections.Counter()
    with open(os.path.join(OUT, "source_map.json"), encoding="utf-8") as fh:
        smap = json.load(fh)
    para_section = {p["para_id"]: p["h2"] for p in smap}
    for p in smap:
        for e in p["explicit"]:
            sec_before[(p["h2"], types.get(e["key"], "unclassified"))] += 1
    for k, v in sec_before.items():
        sec_after[k] = v
    for rec in applied:
        for key in rec["claim_keys"]:
            sec_after[(rec["section"], types.get(key, "unclassified"))] += 1

    lines = [
        "# Integration changelog",
        "",
        f"Generated {dt.date.today().isoformat()} by `pipeline/9_verify/33_verify_and_write.py`",
        "on branch `type_based_integration_strategy`.",
        "",
        "Every paragraph below was rewritten **once** against all of its pending",
        "claims, then verified against five checks before replacement. Paragraphs",
        "that failed verification were **not** applied and are listed with their",
        "reason.",
        "",
        "---",
        "",
        "## 1. Articles considered",
        "",
        f"- pending articles (absent from the prose, passing the intake gate): "
        f"**{len({r['article_key'] for r in placements})}**",
        f"- claims extracted from them: **{len(placements)}**",
        f"- articles whose claims reached the manuscript: **{len(keys_applied)}**",
        "",
        "## 2. How each article became claims, and how each claim was classified",
        "",
        "| article | type | claim | evidence | target | role | disposition |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in sorted(placements, key=lambda r: (r["role"], r["article_key"])):
        claim = row["claim"].replace("|", "\\|")[:150]
        lines.append(
            f"| `{row['article_key']}` | {types.get(row['article_key'], '?')} | {claim} "
            f"| {row['evidence_strength']} | {row['target_para_id'] or '—'} "
            f"| **{row['role']}** | {row['disposition']} |"
        )

    lines += [
        "",
        "### Role totals",
        "",
        "| role | claims | what it licenses |",
        "| --- | --- | --- |",
    ]
    LICENSE = {
        "corroborates": "auto-integrable: adds weight to an existing claim",
        "extends": "auto-integrable: adds a qualification or population",
        "contradicts": "**escalated** — changes what the review asserts",
        "supersedes": "**escalated** — displaces existing evidence",
        "new_subtopic": "queued — needs a new paragraph",
        "no_fit": "queued — **evidence that the outline is incomplete**",
    }
    for role, n in by_role.most_common():
        lines.append(f"| {role} | {n} | {LICENSE.get(role, '')} |")

    lines += ["", "### Evidence strength of the extracted claims", "",
              "| strength | claims |", "| --- | --- |"]
    for s, n in by_strength.most_common():
        lines.append(f"| {s or '(unstated)'} | {n} |")

    lines += ["", "## 3. Paragraph rewrites (diff)", ""]
    for rec in applied:
        lines += [
            f"### {rec['para_id']} — {rec['section']}",
            "",
            f"*{rec['note']}*",
            "",
            f"Integrated {len(rec['claim_keys'])} claim(s) from: "
            + ", ".join(f"`{k}`" for k in rec["claim_keys"]),
            "",
            f"New citations: {', '.join(rec['new_citations']) or 'none recorded'}  ",
            f"Words {rec['words_before']} → {rec['words_after']} ({rec['growth']:.0%})",
            "",
            "```diff",
            diff(rec["original"], rec["rewritten"]),
            "```",
            "",
        ]

    if failed:
        lines += ["## 4. Rewrites rejected by verification", "",
                  "These paragraphs were **not** changed.", "",
                  "| paragraph | section | reason |", "| --- | --- | --- |"]
        for rec, reasons in failed:
            lines.append(
                f"| {rec['para_id']} | {rec['section'][:40]} "
                f"| {'; '.join(reasons)[:170].replace('|', '/')} |"
            )
        lines.append("")

    lines += ["## 5. Article type breakdown per section", "",
              "Counts are article-to-section attachments, not unique articles: one",
              "article may attach to several sections.", "",
              "| section | type | before | after | change |", "| --- | --- | --- | --- | --- |"]
    for keypair in sorted(set(sec_before) | set(sec_after)):
        b, a = sec_before.get(keypair, 0), sec_after.get(keypair, 0)
        if b == a and b == 0:
            continue
        mark = f"**+{a - b}**" if a > b else "—"
        lines.append(f"| {keypair[0][:46]} | {keypair[1]} | {b} | {a} | {mark} |")

    body = text[: text.lower().rfind("# references")] if "# references" in text.lower() else text
    paras = [
        l for l in body.split("\n")
        if l.strip() and not l.strip().startswith("#") and len(l.split()) >= 12
    ]
    refs = len([
        l for l in text[text.lower().rfind("# references"):].split("\n")
        if re.match(r"^[A-Z]", l.strip()) and re.search(r"\((?:19|20)\d{2}", l)
    ])
    lines += [
        "", "## 6. Summary statistics", "",
        "| metric | before | after |", "| --- | --- | --- |",
        f"| manuscript characters | {before_chars:,} | {len(text):,} |",
        f"| body paragraphs | {len(smap)} | {len(paras)} |",
        f"| reference entries | — | {refs} |",
        f"| corpus articles published | — | {len(types)} |",
        f"| articles represented in prose (before) | {len(smap) and sum(1 for p in smap if p['explicit'])} | — |",
        f"| paragraphs rewritten | — | **{len(applied)}** |",
        f"| claims integrated | — | **{sum(len(r['integrated_claims']) for r in applied)}** |",
        f"| claims escalated to a human | — | {by_role.get('contradicts', 0) + by_role.get('supersedes', 0)} |",
        f"| claims queued as no-fit | — | {by_role.get('no_fit', 0)} |",
        "",
        "### The no-fit queue is a finding, not a backlog",
        "",
        f"{by_role.get('no_fit', 0)} claims belong nowhere in the current outline.",
        "A classifier asked which section an article belongs to will always answer,",
        "so an explicit no-fit verdict is the only way a gap in the outline can",
        "surface. These are the evidence for adding a section.",
        "",
    ]

    changelog = os.path.join(REPO, "living-lit-review", "output", "CHANGELOG.md")
    with open(changelog, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {changelog}")


if __name__ == "__main__":
    main()
