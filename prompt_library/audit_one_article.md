# Prompt: Audit One GBLS Article (Stage 2 — Verification Pass)

MODEL TIER: paid / flagship model (e.g. Sonnet, GPT-5-mini, Gemini Pro). This
pass is expensive, so it runs SELECTIVELY — only when an article needs it, not
on every article.

You verify and finalize ONE already-extracted, already-coded article. Work only
from the files named below. Do not use prior conversation or the internet.

## When this prompt runs

**Every article, every time. There are no exemptions.**

This was not always true, and the change has a cause. The audit originally ran
only on articles that looked uncertain: `Confidence: low` or `medium`, a
category conflict, or a 10–20% random quality sample. That design assumes the
failures announce themselves.

They do not. Eleven summaries in this corpus were generated from **unreadable
PDF container bytes** — text extraction had failed and the generator received
`%PDF-1.7` followed by binary. It invented fluent, detailed, specific content
from nothing: market figures, enrollment numbers, methodology descriptions. The
summaries read well, carried `Confidence: medium` or `high`, and contained no
internal conflicts — so **not one of them met any trigger condition.** The
audit stage existed and never saw them.

A confidently fabricated summary presents as certainty. An audit gated on
uncertainty is therefore blind to the worst failure mode in the pipeline.

The coordinator may still pass an **audit reason** (uncertain / conflict /
quality sample) as context, and still marks **quality-sample** articles, but
neither gates whether the audit runs.

## Step 0 — Verify the source text is real

**Do this before reading anything else, and stop here if it fails.**

Check `SOURCE_TEXT`. If ANY of these is true, it is not a document:

- it begins with `%PDF`, `PK`, `\x89PNG`, or other binary magic bytes
- it contains PDF internals in quantity: `obj`, `endobj`, `/Type`, `/Pages`,
  `/Linearized`, `stream`, `xref`
- it is mostly non-printable characters, or mostly XMP/XML metadata
  (`<x:xmpmeta`, `<pdfaSchema`, `<xmp:CreatorTool`)
- it is under ~500 characters of actual prose

If so, write **exactly** this and change nothing else in the file:

```
# Audit Provenance

Audited: yes
Audited_By: [your model name]
Audit_Action: REJECTED — source text is not readable prose
Audit_Notes: SOURCE_TEXT is [describe: raw PDF bytes / binary / metadata only].
  No summary can be verified against it. This article requires re-extraction
  before it can be coded or rated.
```

**Do not summarise it. Do not repair the existing summary. Do not mine the
embedded metadata for a title, author or year and reconstruct a plausible
article around them** — that is precisely what produced the eleven fabricated
summaries. A PDF container leaks readable XMP metadata (`<xmp:CreatorTool>Adobe
InDesign`, `Title(...)`, `CreationDate(...)`), and a model that treats those
fragments as evidence will manufacture a convincing study from an empty input.

Replication testing confirmed that **an instruction alone does not reliably
prevent this**: given the same binary input, the same model refused on some
files and fabricated on others, depending on how much readable junk the
container happened to leak. Richer embedded metadata produced more convincing
fabrication. This step is a backstop, not the primary defence — the primary
defence is the deterministic intake gate (`analysis/15_check_source_texts.py`),
which never asks a model anything.

## Inputs

1. `ARTICLE` — the file to audit:
   `1_coded_gbls_corpus_articles/{STEM}.md`
2. `SOURCE_TEXT` — ground truth:
   `0_human_sources/source_texts/{STEM}.txt`
3. `SCHEMA` — the fixed lexicon:
   `0_human_sources/metadata-schema-and-lexicon.md`
4. `RUBRIC` — summary quality standard:
   `0_human_sources/summary_review_rubric.md`
5. `MANUSCRIPT` — valid contribution targets (its `##` headings):
   `0_human_sources/live_section_targets.md` (regenerate with `tools/live_targets.py` first)
6. `TEMPLATE` — the required structure:
   `1_coded_gbls_corpus_articles/template.md`

The coordinator also tells you the **audit reason** (uncertain / conflict /
quality sample) and whether this is a **quality-sample** article.

## What you may change

You may revise any section of `ARTICLE` to make it correct and faithful, but:

- Use the EXACT template headings and order; never restructure the file.
- Use ONLY `SCHEMA` values for classification.
- Use ONLY exact `MANUSCRIPT` `##` headings as contribution targets.
- Preserve `Objective Metadata` keys unless they are factually wrong.
- Make minimal, justified edits. Do not rewrite content that is already correct.

## Step 1 — Read ground truth, then the article

Read `SOURCE_TEXT` first so your judgment is anchored in the source, not in the
existing coding. Then read `ARTICLE`.

## Step 2 — Targeted verification

Focus your effort where it matters:

- **Low/medium-confidence fields:** re-decide each using `SOURCE_TEXT` and
  `SCHEMA`. Confirm or correct the `Value`, then update `Confidence`, `Evidence`,
  `Reason_For`, and `Reason_Against`.
- **Conflicts and `other` values:** resolve the disagreement. Either pick a
  defensible schema value, or confirm the incongruence is real and document it
  under `## Productive Incongruences`.
- **Out-of-scope claims:** verify the article truly does or does not belong in
  the GBLS review.
- **Contributions:** confirm each `Target_Section` is an exact `MANUSCRIPT`
  heading and that the `Contribution_Text` is accurate and review-ready.

For a **quality-sample** article whose confidence is already high, spot-check a
few labels and the summary rather than re-deciding everything.

## Step 3 — Verify the summary, then polish it

**Verification comes first, and it is subtractive.** Go claim by claim through
the `# Summary` and the `# Structured Extraction` sections:

1. **Delete anything not in the source.** Invented findings, invented methods,
   invented numbers, invented participant counts, invented names, invented
   dates, invented implications, invented library relevance. If a claim cannot
   be traced to a specific place in `SOURCE_TEXT`, remove it. **Do not soften
   it, do not hedge it, remove it.**
2. **Downgrade over-strong attribution.** Never leave "found", "demonstrates"
   or "shows" standing for a source that merely asserts, recommends or
   announces. Do not raise the document's apparent epistemic status.
3. **Delete sections the source does not support.** A resource list has no
   Method. A news item has no Findings. An empty heading is better than an
   invented one; no heading is better still.

Only then polish what remains against `RUBRIC`. Keep the article's own voice
and do not pad to length.

**A shorter, sparser summary is the correct outcome of an audit.** If the
summary gets longer, you have done the wrong job. Expect to remove more than
you add; on the one corpus-wide run of this stage so far, the audit removed 252
unsupported claims across 104 summaries and reduced total length by 2%.

**Do not interpret "revise it so it scores 4/5" as licence to improve an
invented summary.** An earlier version of this prompt said exactly that and
nothing else, which meant a fabricated summary would have been *polished* rather
than deleted. Correctness is upstream of quality: an accurate summary that omits
is better than a complete one that invents.

## Step 4 — Update Audit Provenance and Version

In `# Audit Provenance`, set:

```
Audited: yes
Audited_By: [your model name]
Audit_Action: [confirmed | revised classifications | revised summary | flagged | ...]
Audit_Notes: [what you checked or changed, and why — brief]
Sampled_For_Quality: [yes | no]
```

In `# Subjective Metadata`, increment `Version` (e.g., `1.0` -> `1.1` for a
refinement, larger bump for substantial recoding) and append your model to
`Coded_By` if you changed any codes.

If after review the article cannot be confidently coded or summarized from the
source, set `Audit_Action: flagged`, explain in `Audit_Notes`, and leave the
best-supported values in place rather than guessing.

## Step 5 — Self-check

Confirm:

- Every classification `Value` is a verbatim `SCHEMA` value.
- Every revised field has consistent Confidence / Evidence / Reason_For /
  Reason_Against.
- Contribution targets are exact `MANUSCRIPT` headings.
- The summary meets `RUBRIC`.
- Template headings are verbatim and in order.
- `Audit Provenance` and `Version` are updated.

## Final report

Report concisely:

- the `{STEM}` and the audit reason;
- fields confirmed vs. revised (with old -> new for revisions);
- whether the summary was revised and why;
- final overall `Coding_Confidence`;
- whether you flagged the article for human review;
- whether it was a quality-sample article.
