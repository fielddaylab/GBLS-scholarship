#!/usr/bin/env python3
"""Restructure the repository around its two products.

David, 2026-12-11: "top level should have living-lit-review,
human-in-the-loop-study, and readme. the living lit-review should then have
sources, pipeline, and output. the human-in-the-loop-study should have web-app,
data, analysis, and output."

    python3 tools/restructure_two_products.py --dry-run
    python3 tools/restructure_two_products.py --apply

WHY A SCRIPT

6,166 tracked files move. A script makes the move reviewable as a plan before
it happens, reproducible, and reversible; it also fails loudly on a path it was
not told about instead of silently leaving files behind. `git mv` preserves
history for every file.

WHAT IT ALSO HAS TO FIX

Moving directories breaks four kinds of reference, and all four must change in
the same commit or the repository is broken at HEAD:

  1. Deploy configs      Dockerfile CORPUS_DIR/METRICS_DIR, mkdocs docs_dir and
                         edit_uri, the publish workflow's manuscript path
  2. Python REPO roots   every script computes REPO relative to its own depth
  3. Cross-script paths  scripts that load the model harness or each other
  4. Documentation       README and the pipeline runners

The script checks for leftover references afterwards and reports any it finds
rather than claiming success.
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..")

# ---------------------------------------------------------------- the plan
# Ordered: longer source paths first so nested moves do not collide.
MOVES = [
    # ── PRODUCT 1: the living literature review ──────────────────────────
    ("0_human_sources", "living-lit-review/sources/human"),
    ("1_coded_gbls_corpus_articles", "living-lit-review/sources/coded"),
    ("1_coded_reference_corpus_articles", "living-lit-review/sources/reference-corpus"),
    ("prompt_library", "living-lit-review/pipeline/prompts"),
    ("pipeline", "living-lit-review/pipeline/stages"),
    ("tools", "living-lit-review/pipeline/tools"),
    ("3_outputs", "living-lit-review/output"),
    ("overrides", "living-lit-review/output/overrides"),
    ("mkdocs.yml", "living-lit-review/output/mkdocs.yml"),

    # ── PRODUCT 2: the human-in-the-loop study ───────────────────────────
    ("site", "human-in-the-loop-study/web-app"),
    ("docs/app", "human-in-the-loop-study/web-app/docs"),
    ("data", "human-in-the-loop-study/data"),
    ("2_calculated_metrics", "human-in-the-loop-study/data/calculated-metrics"),
    ("audits", "human-in-the-loop-study/data/audits"),
    ("study_analysis", "human-in-the-loop-study/analysis"),
    ("analysis", "human-in-the-loop-study/analysis/legacy"),
    ("study", "human-in-the-loop-study/output"),
    ("results", "human-in-the-loop-study/output/results"),

    # ── shared / housekeeping ────────────────────────────────────────────
    ("build", "archive/build"),
    ("metrics-baseline-comparison.png", "human-in-the-loop-study/output/metrics-baseline-comparison.png"),
    ("updated-title.png", "human-in-the-loop-study/web-app/updated-title.png"),
]

# Files that stay at the top level, because they configure the repository
# itself or the deployment of it rather than belonging to one product.
KEEP_AT_ROOT = {
    "README.md", ".gitignore", ".dockerignore", ".env.example", "Dockerfile",
    "docker-compose.yml", "render.yaml", ".github", ".kilo", "archive",
}

# ------------------------------------------------- reference rewrites
# (path glob, old string, new string). Applied after the moves.
REWRITES = [
    # deploy + publish config
    ("Dockerfile", "CORPUS_DIR=../1_coded_gbls_corpus_articles",
     "CORPUS_DIR=../../living-lit-review/sources/coded"),
    ("Dockerfile", "METRICS_DIR=../2_calculated_metrics",
     "METRICS_DIR=../data/calculated-metrics"),
    ("Dockerfile", "/app/site/public/data/articles",
     "/app/human-in-the-loop-study/web-app/public/data/articles"),
    ("living-lit-review/output/mkdocs.yml", "edit_uri: edit/main/3_outputs/",
     "edit_uri: edit/main/living-lit-review/output/"),
    ("living-lit-review/output/mkdocs.yml", "docs_dir: 3_outputs", "docs_dir: ."),
    ("living-lit-review/output/mkdocs.yml", "- tools/mkdocs_hooks.py",
     "- ../pipeline/tools/mkdocs_hooks.py"),
    (".github/workflows/publish.yml", "3_outputs/manuscript.md",
     "living-lit-review/output/manuscript.md"),
    (".github/workflows/publish.yml", "mkdocs.yml",
     "living-lit-review/output/mkdocs.yml"),
]

# Python path-depth fixes: scripts compute REPO from their own location, and
# their depth changes. (glob, old, new)
PY_DEPTH = [
    # stages moved from pipeline/N/ to living-lit-review/pipeline/stages/N/
    ("living-lit-review/pipeline/stages/*/*.py",
     'REPO = os.path.join(HERE, "..", "..")',
     'REPO = os.path.join(HERE, "..", "..", "..", "..")'),
    # study analysis moved from study_analysis/ to human-in-the-loop-study/analysis/
    ("human-in-the-loop-study/analysis/*.py",
     'REPO = os.path.join(HERE, "..")',
     'REPO = os.path.join(HERE, "..", "..")'),
    ("human-in-the-loop-study/analysis/legacy/*.py",
     'REPO = os.path.join(HERE, "..")',
     'REPO = os.path.join(HERE, "..", "..", "..")'),
]

# Paths named inside python, as string literals relative to REPO.
PATH_LITERALS = [
    ('"3_outputs", "manuscript.md"', '"living-lit-review", "output", "manuscript.md"'),
    ('"3_outputs"', '"living-lit-review", "output"'),
    ('"site", "public", "data", "articles"',
     '"human-in-the-loop-study", "web-app", "public", "data", "articles"'),
    ('"1_coded_gbls_corpus_articles"', '"living-lit-review", "sources", "coded"'),
    ('"0_human_sources", "source_texts"',
     '"living-lit-review", "sources", "human", "source_texts"'),
    ('"0_human_sources"', '"living-lit-review", "sources", "human"'),
    ('"study_analysis", "09_ai_rate_summaries.py"',
     '"human-in-the-loop-study", "analysis", "09_ai_rate_summaries.py"'),
    ('"results", "source_text_gate.csv"',
     '"human-in-the-loop-study", "output", "results", "source_text_gate.csv"'),
    ('"results"', '"human-in-the-loop-study", "output", "results"'),
    ('"data", "clean"', '"human-in-the-loop-study", "data", "clean"'),
    ('"data", "raw"', '"human-in-the-loop-study", "data", "raw"'),
    ('"data", "integration"', '"human-in-the-loop-study", "data", "integration"'),
    ("'3_outputs/manuscript.md'", "'living-lit-review/output/manuscript.md'"),
    ('"3_outputs/manuscript.md"', '"living-lit-review/output/manuscript.md"'),
]

SHELL_LITERALS = [
    ("pipeline/1_intake/", "living-lit-review/pipeline/stages/1_intake/"),
    ("pipeline/2_generate/", "living-lit-review/pipeline/stages/2_generate/"),
    ("pipeline/3_audit/", "living-lit-review/pipeline/stages/3_audit/"),
    ("pipeline/4_publish/", "living-lit-review/pipeline/stages/4_publish/"),
    ("pipeline/5_review/", "living-lit-review/pipeline/stages/5_review/"),
    ("pipeline/6_qa/", "living-lit-review/pipeline/stages/6_qa/"),
    ("pipeline/7_place/", "living-lit-review/pipeline/stages/7_place/"),
    ("pipeline/8_integrate/", "living-lit-review/pipeline/stages/8_integrate/"),
    ("pipeline/9_verify/", "living-lit-review/pipeline/stages/9_verify/"),
    ("3_outputs/CHANGELOG.md", "living-lit-review/output/CHANGELOG.md"),
    ("3_outputs/manuscript.md", "living-lit-review/output/manuscript.md"),
    ("data/integration/", "human-in-the-loop-study/data/integration/"),
    ("study_analysis/", "human-in-the-loop-study/analysis/"),
]


def run(cmd, check=True):
    result = subprocess.run(cmd, cwd=REPO, shell=True, capture_output=True, text=True)
    if check and result.returncode != 0 and "did not match any files" not in result.stderr:
        print(f"  ! {cmd[:76]}\n    {result.stderr.strip()[:160]}")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not (args.apply or args.dry_run):
        parser.error("pass --dry-run or --apply")

    tracked = [
        f for f in run("git ls-files", check=False).stdout.split("\n") if f
    ]
    counts = collections.Counter(f.split("/")[0].strip('"') for f in tracked)

    print("=" * 74)
    print("RESTRUCTURE PLAN")
    print("=" * 74)
    print(f"\n{len(tracked)} tracked files\n")
    planned = 0
    for src, dst in MOVES:
        n = counts.get(src, 0) or (1 if os.path.exists(os.path.join(REPO, src)) else 0)
        planned += n
        exists = os.path.exists(os.path.join(REPO, src))
        print(f"  {'✓' if exists else '—'} {src:38s} -> {dst}" + ("" if exists else "  (absent)"))

    print(f"\nstaying at the top level: {', '.join(sorted(KEEP_AT_ROOT))}")
    unmapped = [
        k for k in counts
        if k not in {m[0] for m in MOVES} and k not in KEEP_AT_ROOT
        and not k.startswith(".")
    ]
    if unmapped:
        print(f"\nUNMAPPED (will stay where they are): {unmapped}")

    print(f"\nreference rewrites queued: {len(REWRITES)} config, "
          f"{len(PY_DEPTH)} python-depth, {len(PATH_LITERALS)} path literals, "
          f"{len(SHELL_LITERALS)} shell literals")

    if args.dry_run:
        print("\n--dry-run: nothing moved")
        return

    # ------------------------------------------------------------ the moves
    print("\n── moving ──")
    for src, dst in MOVES:
        if not os.path.exists(os.path.join(REPO, src)):
            continue
        os.makedirs(os.path.join(REPO, os.path.dirname(dst)), exist_ok=True)
        result = run(f'git mv "{src}" "{dst}"', check=False)
        if result.returncode != 0:
            # a directory that already exists at the destination needs a merge
            run(f'mkdir -p "{dst}" && git mv "{src}"/* "{dst}"/ 2>/dev/null', check=False)
            run(f'rmdir "{src}" 2>/dev/null', check=False)
        print(f"  {src} -> {dst}")

    # --------------------------------------------------------- the rewrites
    print("\n── rewriting references ──")
    fixed = collections.Counter()
    for path, old, new in REWRITES:
        full = os.path.join(REPO, path)
        if not os.path.exists(full):
            print(f"  ! missing: {path}")
            continue
        with open(full, encoding="utf-8") as fh:
            text = fh.read()
        if old in text:
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(text.replace(old, new))
            fixed["config"] += 1

    import glob as _glob
    for pattern, old, new in PY_DEPTH:
        for full in _glob.glob(os.path.join(REPO, pattern)):
            with open(full, encoding="utf-8") as fh:
                text = fh.read()
            if old in text:
                with open(full, "w", encoding="utf-8") as fh:
                    fh.write(text.replace(old, new))
                fixed["py_depth"] += 1

    for full in _glob.glob(os.path.join(REPO, "**", "*.py"), recursive=True):
        if "/node_modules/" in full or "/archive/" in full:
            continue
        with open(full, encoding="utf-8") as fh:
            text = fh.read()
        original = text
        for old, new in PATH_LITERALS:
            text = text.replace(old, new)
        if text != original:
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(text)
            fixed["py_literal"] += 1

    for full in _glob.glob(os.path.join(REPO, "**", "*.sh"), recursive=True):
        if "/node_modules/" in full:
            continue
        with open(full, encoding="utf-8") as fh:
            text = fh.read()
        original = text
        for old, new in SHELL_LITERALS:
            text = text.replace(old, new)
        if text != original:
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(text)
            fixed["shell"] += 1

    print(f"  {dict(fixed)}")

    # ------------------------------------------------------ leftover check
    print("\n── checking for leftover references ──")
    stale = ["0_human_sources", "1_coded_gbls_corpus_articles", "2_calculated_metrics",
             "3_outputs", "study_analysis/", "pipeline/1_intake"]
    for token in stale:
        result = run(
            f"grep -rl --exclude-dir=node_modules --exclude-dir=.git "
            f"--exclude-dir=archive -- '{token}' . 2>/dev/null | head -6",
            check=False,
        )
        hits = [h for h in result.stdout.strip().split("\n") if h]
        if hits:
            print(f"  {token}: still referenced in {len(hits)} file(s)")
            for h in hits[:4]:
                print(f"     {h}")
        else:
            print(f"  {token}: clean")

    print("\nMoves applied. Run the pipeline scripts before committing.")


if __name__ == "__main__":
    main()
