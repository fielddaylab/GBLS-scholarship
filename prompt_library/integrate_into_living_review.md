# Integrate new summaries into the LIVE Living Lit Review (Google Doc)

Replaces assemble_review phase 06 for routine runs. The Google Doc is hand-edited and is the source of
truth, so edit it IN PLACE (Docs API batchUpdate with requiredRevisionId); never regenerate and re-upload.

## Authority
- Valid section targets = `0_human_sources/live_section_targets.md`, generated from the live doc by
  `tools/live_targets.py`. `3_outputs/manuscript.md` is a versioned snapshot (see 3_outputs/changelog.md) and is NOT the target list.
- Run `tools/live_targets.py`, then `tools/normalize_targets.py` (use `--fix`; resolve anything it prints as
  unmapped by hand) before any coding or integration.

## Steps
1. `tools/coverage.py` -> lists summaries with no citation in the doc (excluding Out of Scope, no contribution
   section, <300-word sources). That list is the work list. Post it for David to prune before editing.
2. Batches of <=12 summaries. Per summary decide `integrate` or `skip` (with reason); write the minimum prose:
   one sentence or clause appended to an existing topic paragraph under the summary's live target, with the
   author-year citation. Fold several articles into one sentence when they make the same point.
   Evidence must stay attributed at its real strength (practitioner account vs study); no outcome claims
   the summary does not support. Use only the audited summary's own words/claims.
3. Add each cited source to References, alphabetical, in the doc's existing format.
4. Apply with batchUpdate in descending index order against the current revision; verify by re-export.
5. Re-run `tools/coverage.py`; report counts before/after and the skip list with reasons.

## Rules
- Do not rename, add or reorder headings. Do not touch David's hand edits; only insert.
- Skipped items stay listed in `results/doc_coverage.csv` so they are not silently lost.

## Model provenance (record every run)
- Stage 1 summaries: qwen4-35b-a3b-w4a16. Stage 2 audit: claude-opus-5.
- Integration drafting (integrate/skip, paragraph choice, sentence): claude-opus-5 via the fleet endpoint, batches of <=8 articles per section.
- Mechanical steps (citation-name check, Docs API inserts, Zotero-metadata reference rebuild): code, no model.
- Each run must add a row to `results/integration_provenance.csv` (date, doc revision, drafting model, auditing/editing model, n integrated, n skipped).
