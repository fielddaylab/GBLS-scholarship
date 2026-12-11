#!/usr/bin/env bash
# Type-based integration — the repeatable loop.
#
# Two regimes share these stages but not these settings. The first pass over a
# large backlog is a RESTRUCTURING problem; the standing pass over a few new
# articles a month is an AMENDMENT problem.
#
#   ./pipeline/integrate.sh --first-pass      # the whole backlog, section by section
#   ./pipeline/integrate.sh                   # standing pass, a few articles
#   ./pipeline/integrate.sh --classify-only   # emit the table, write nothing
#   ./pipeline/integrate.sh --dry-run
#
# WHY SECTION BY SECTION ON THE FIRST PASS
# 132 of the 180 backlog articles are non-scholarly, which is exactly the class
# whose summaries expert reviewers rejected at 22% against 4%. Dropping them one
# at a time into prose written around peer-reviewed evidence is how a review
# acquires inflated apparent rigour. A section receiving nine practitioner
# reports and one study needs different prose from one receiving the reverse, and
# that is only visible if the section's whole pending set is considered at once.
#
# ORDER IS LOAD-BEARING
#   7a source map   before any rewrite: a paragraph whose sources are unknown
#                   cannot be verified after being rewritten
#   7b classify     writes nothing; emits a reviewable table and the no-fit queue
#   8  rewrite      batched by paragraph, never by article, to avoid rewrites of
#                   rewrites
#   9  verify       five checks; a failing paragraph is NOT applied

set -uo pipefail
cd "$(dirname "$0")/../.."

MODE=standing
DRY=""
CLASSIFY_ONLY=0
WORKERS=6

while [ $# -gt 0 ]; do
  case "$1" in
    --first-pass) MODE=first; WORKERS=8; shift ;;
    --classify-only) CLASSIFY_ONLY=1; shift ;;
    --dry-run) DRY="--dry-run"; shift ;;
    --workers) WORKERS="$2"; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

echo "════ type-based integration — ${MODE} pass"
echo

# ── 7a. SOURCE MAP ────────────────────────────────────────────────────────
# Deterministic, no model. Rebuilt every run because the manuscript moves.
echo "── stage 7a: claim-to-source map"
python3 living-lit-review/pipeline/stages/7_place/30_build_source_map.py || {
  echo "source map failed; refusing to continue — a rewrite without it cannot be verified" >&2
  exit 1
}

# ── 7b. CLASSIFY ──────────────────────────────────────────────────────────
echo
echo "── stage 7b: extract claims and place them"
python3 living-lit-review/pipeline/stages/7_place/31_classify_claims.py --workers "$WORKERS" $DRY || {
  echo "classification failed" >&2; exit 1
}

if [ "$CLASSIFY_ONLY" = 1 ]; then
  echo
  echo "--classify-only: review human-in-the-loop-study/data/integration/claim_placements.csv before integrating."
  echo "Pay attention to the no-fit queue: it is the evidence for adding a section."
  exit 0
fi

# ── 8. REWRITE ────────────────────────────────────────────────────────────
echo
echo "── stage 8: rewrite affected paragraphs (corroborates + extends only)"
python3 living-lit-review/pipeline/stages/8_integrate/32_rewrite_paragraphs.py --workers "$WORKERS" $DRY || {
  echo "rewriting failed" >&2; exit 1
}

# ── 9. VERIFY AND WRITE ───────────────────────────────────────────────────
echo
echo "── stage 9: verify, then write the manuscript and changelog"
if [ -n "$DRY" ]; then
  python3 living-lit-review/pipeline/stages/9_verify/33_verify_and_write.py --dry-run
else
  python3 living-lit-review/pipeline/stages/9_verify/33_verify_and_write.py --apply || {
    echo "verification/write failed" >&2; exit 1
  }
fi

# ── 9b/9c. DERIVED DOCUMENTS ──────────────────────────────────────────────
# Both are generated from the manuscript, never edited, so they cannot drift.
echo
echo "── stage 9b: park unresolved claims"
python3 living-lit-review/pipeline/stages/9_verify/34_needs_resolution.py || \
  echo "   needs-resolution generation failed"

echo
echo "── stage 9c: split into per-section pages for commenting"
python3 living-lit-review/pipeline/stages/9_verify/36_split_sections.py || \
  echo "   section split failed"

echo
echo "── stage 9d: per-sentence provenance record"
python3 living-lit-review/pipeline/stages/9_verify/37_build_provenance.py || \
  echo "   provenance record failed"

echo
echo "── citations"
python3 living-lit-review/pipeline/stages/9_verify/35_version_citations.py || \
  echo "   citation generation failed"

echo
echo "────────────────────────────────────────────────────────────────────"
echo "Review before merging:"
echo "  living-lit-review/output/CHANGELOG.md                     what changed and why"
echo "  human-in-the-loop-study/data/integration/claim_placements.csv      every claim and its role"
echo "  human-in-the-loop-study/data/integration/rewrite_proposals.json    including rejected rewrites"
echo
echo "Escalated claims (contradicts / supersedes) were NOT applied. They change"
echo "what the review asserts, and that is a human judgement."
