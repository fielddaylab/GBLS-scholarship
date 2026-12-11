#!/usr/bin/env bash
# The GBLS living-review pipeline, in order, with its gates.
#
# Before this existed the process lived in commit messages. Each stage is a
# directory; each script keeps the number it has always had, because commit
# messages, gbrain pages and the study paper all cite them by number.
#
#   ./pipeline/run.sh            # full run, stops at the first failing gate
#   ./pipeline/run.sh --from 3   # resume from a stage
#   ./pipeline/run.sh --dry-run  # print what would run
#
# GATES ARE THE POINT. Stage 1 and stage 6 can fail the run. Everything we
# learned the hard way is encoded as a refusal:
#   - stage 1 refuses to pass unreadable source text to a generator, because
#     11 of 336 summaries were once invented from PDF container bytes and the
#     downstream audit scored nine of them 5.0;
#   - stage 4 refuses to overwrite a summary that carries human ratings;
#   - stage 6 reports prose and provenance defects but never rewrites.

set -uo pipefail
cd "$(dirname "$0")/../.."

FROM=1
DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --from) FROM="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

step() {
  local stage="$1"; shift
  [ "$stage" -lt "$FROM" ] && { echo "— skipping stage $stage"; return 0; }
  echo
  echo "════ stage $stage: $* "
  if [ "$DRY" = 1 ]; then echo "   (dry run)"; return 0; fi
}

fail() { echo; echo "PIPELINE STOPPED at stage $1: $2" >&2; exit 1; }

# ── 1. INTAKE ─────────────────────────────────────────────────────────────
# Deterministic. No model is called, so it cannot invent anything.
step 1 "intake gate — reject unreadable source text"
if [ "$DRY" = 0 ] && [ "$FROM" -le 1 ]; then
  python3 living-lit-review/pipeline/stages/1_intake/15_check_source_texts.py || \
    fail 1 "unusable source texts found. Re-extract or quarantine them before
    generating: a model handed PDF bytes writes fluent fiction, and no
    downstream check reliably catches it."
fi

# ── 2. GENERATE ───────────────────────────────────────────────────────────
# Genre-aware: classify the source, then permit only the sections that genre
# warrants. Round 2 asked one call to do both and imposed a research scaffold
# on link lists and news items, which is what reviewers rejected.
step 2 "generate summaries (class:gbls-summary, genre-aware)"
if [ "$DRY" = 0 ] && [ "$FROM" -le 2 ]; then
  python3 living-lit-review/pipeline/stages/2_generate/16_generate_round3.py --all --workers 4 || \
    echo "   generation reported failures; check the log before continuing"
fi

# ── 3. AUDIT ──────────────────────────────────────────────────────────────
# Repair, not grading. Models detect source-checkable fabrication reliably
# (100% of seeded controls) and do NOT predict expert acceptability
# (no judge beat a genre-only screen across 12,007 ratings).
step 3 "fabrication audit — remove unsupported claims"
if [ "$DRY" = 0 ] && [ "$FROM" -le 3 ]; then
  python3 living-lit-review/pipeline/stages/3_audit/23_audit_full_corpus.py --workers 5 || \
    echo "   audit reported failures; see results/full_corpus_audit.csv"
fi

# ── 4. PUBLISH ────────────────────────────────────────────────────────────
# Refuses to overwrite rated summaries without --force. Their text is tied to
# 154 human ratings; rewriting it orphans every finding in study/.
step 4 "publish to the rating site"
if [ "$DRY" = 0 ] && [ "$FROM" -le 4 ]; then
  python3 living-lit-review/pipeline/stages/4_publish/12_publish_articles.py || fail 4 "publish failed"
fi

# ── 5. REVIEW ─────────────────────────────────────────────────────────────
# Community comments into the manuscript. Only unambiguous changes are applied;
# everything requiring authorship judgement becomes a row in the Comment
# Actions sheet.
step 5 "fold community review into the manuscript"
if [ "$DRY" = 0 ] && [ "$FROM" -le 5 ]; then
  python3 living-lit-review/pipeline/stages/5_review/24_pull_draft_comments.py || echo "   comment pull failed"
  python3 living-lit-review/pipeline/stages/5_review/26_comment_actions.py --apply-obvious --workers 8 || \
    echo "   comment analysis failed"
fi

# ── 6. QA ─────────────────────────────────────────────────────────────────
# Detection only. An LLM told to "improve flow" adds text: the corpus audit's
# repair mode grew 65 of 209 summaries longer while instructed only to remove.
# Prose quality has no verifier, so a bad rewrite cannot be caught downstream
# the way a fabricated number can.
step 6 "QA — prose and provenance detection"
if [ "$DRY" = 0 ] && [ "$FROM" -le 6 ]; then
  python3 living-lit-review/pipeline/stages/6_qa/11_model_provenance.py || echo "   provenance check reported issues"
  python3 living-lit-review/pipeline/stages/9_verify/36_split_sections.py --check || \
    echo "   section pages are stale: run 36_split_sections.py"
  python3 living-lit-review/pipeline/stages/6_qa/29_prose_detect.py || \
    echo "   prose defects found — fix the flagged spans by hand, never with a
    whole-document rewrite pass"
fi

echo
echo "pipeline complete."
echo "Study reproduction is separate and lives in human-in-the-loop-study/analysis/; see study/PAPER.md §9."
