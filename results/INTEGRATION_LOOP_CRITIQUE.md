# Critique: paragraph-level integration for new articles

David's proposal, 2026-12-11:

> From here on the goal is to regularly scan for new articles, then run the
> process to summarise and integrate. If done one by one without considering
> each section's entire text, the introduction of the new articles will feel
> like dangling sentences and will likely produce repetitive language that
> reviewers didn't like. I propose that the process is modified to classify
> each article in terms of the main section it should land (h1 and h2 level),
> then propose the exact paragraph(s) it should land within. This whole
> paragraph should be rewritten, then audited before it is fully replaced in
> the living lit review.

**The diagnosis is right and the architecture is right.** Paragraph is the
correct unit, rewrite-then-audit is the correct order, and classifying to
h1/h2 before choosing a paragraph is the correct narrowing. Four things need
to change before it will work on this manuscript, and one of them is a
blocker.

---

## Why the diagnosis is right

Measured on the current manuscript (411 body paragraphs, 24,187 words of prose):

- **Median paragraph is 64 words; median section holds 3 paragraphs.** These
  are small units. A sentence appended to a 64-word paragraph is 1 sentence in
  4 — it cannot be made to read as though it belonged there. Dangling is the
  expected outcome, not a risk.
- **The repetition reviewers objected to is already measurable**: 45 sentences
  across 4 template openers, "Across the same body of evidence" 19 times in 14
  sections. That pattern came from generating section text independently with
  no cross-section view. **Appending article-by-article is the same mistake at
  a finer grain**, so the concern is not hypothetical — it is the known failure
  mode of the process that produced the current draft.

---

## Two regimes, not one process

David's clarification: the first pass is the existing backlog plus roughly 130
new articles; after that, small passes of a few articles run regularly. **These
are different problems and should not share a code path.**

Measured backlog, which is larger than either of us said:

| | count |
| --- | --- |
| coded corpus articles | 348 |
| surname appears somewhere in the prose | 168 |
| **absent from the prose entirely** | **180** |
| of those, non-scholarly | 132 |
| of those, scholarly | 48 |
| of those, already human-rated | 40 |
| of those, failed the intake gate (must NOT be integrated) | 2 |

The 83 figure was my own bad measurement and the real number is 180 coded
articles that have never reached the manuscript. Reference-list debt is a
separate and smaller problem: 39 of 153 entries carry no formal in-text
citation, 21 of them appearing nowhere in the prose at all.

**Why the regimes differ.** A 180-article first pass is a *restructuring*
problem: 132 of the 180 are non-scholarly, which is precisely the class whose
summaries reviewers rejected at 22%, and dropping them one at a time into
paragraphs written around peer-reviewed evidence is how a review acquires
inflated apparent rigour. Some sections will need to be re-planned rather than
amended, and the no-fit queue will be long because the current outline was
built from the 168 already present.

A few-articles-a-month pass is an *amendment* problem, which is what the plan
as written describes, and it is the right design for that case.

**Recommendation: run the first pass section by section, not article by
article.** For each h2 section, assemble every pending article assigned to it,
then re-plan that section as a unit against its existing text. That is the only
way the genre mix gets considered — a section receiving nine practitioner
reports and one study needs different prose from one receiving the reverse.
Then switch to the per-article amendment loop once the backlog is cleared.

## The blocker: there is no claim-to-source map

This stops both regimes as written.

| | count |
| --- | --- |
| reference entries | 153 |
| formally cited in prose | 87 |
| **no formal in-text citation** | **39 (25%)** |
| parenthetical citations in prose | 205 |

Many paragraphs make claims without attaching them to a specific source, and
21 works appear nowhere in the prose at all.

**Why that breaks the plan:** "rewrite the paragraph to include the new
article" requires knowing what the paragraph's existing sentences rest on. If
the rewriter cannot see which source supports which clause, it will
paraphrase the surrounding prose and silently reattribute it. The audit cannot
catch that, because the audit checks the new article's claims against the new
article's source — it has no way to verify that sentence three still means what
its original (unnamed) source said.

That is exactly the fabrication mode the study already documented: content that
reads correctly and is no longer traceable.

**Fix, and it is a prerequisite rather than an improvement:** build a
claim-to-source index before any paragraph is rewritten. For each body
paragraph, record which corpus articles support it. Partly recoverable
mechanically — match paragraph text against the 337 coded summaries — but the
94% of paragraphs with no inline citation will need a pass that proposes
attributions for human confirmation. Until a paragraph has a source map, it
should be **appendable but not rewritable**.

---

## Three improvements to the mechanism

### 1. Classify the *claim*, not the article

Classifying an article to h1/h2 assumes one article belongs in one place. In
this corpus that is usually false: a study of an academic-library escape room
bears on *Escape Rooms*, *Instruction and Information Literacy*, and
*Programming Formats* — and it may be the strongest evidence in one of them
and a passing mention in the others.

Classify at the level of **(claim, target paragraph, role)**, where role is one
of:

| role | what the rewrite does | risk |
| --- | --- | --- |
| **corroborates** | add to an existing citation cluster | low — often one clause |
| **extends** | add a qualifying sentence | low |
| **contradicts** | the paragraph's claim must weaken | **high — escalate** |
| **supersedes** | newer/better evidence displaces an example | high — escalate |
| **new subtopic** | no paragraph fits; propose a new one | medium |

The roles matter more than the location. **A corroborating article is a
one-clause edit; a contradicting article changes what the review asserts and
should never be applied automatically.** Your plan treats both as "rewrite the
paragraph."

### 2. Add a "fits nowhere" outcome, and treat it as signal

A classifier asked which section an article belongs to will always answer. That
is how an outline silently biases a review: articles that don't fit get forced
into the nearest heading, and the gap in the outline never surfaces.

Require an explicit **no-fit** verdict with a reason, and queue those
separately. The accumulating no-fit list is the most valuable output of the
whole loop — it is the evidence for adding a section. `Equity, Accessibility,
and Participation Gaps` is currently an empty heading; a no-fit queue is how
you would have known to write it.

### 3. Batch by paragraph, not by article

Your plan runs per article. Scanning will return clusters — five new escape-room
studies in a month. Rewriting the same paragraph five times sequentially means
five rewrites of rewrites, and compounding drift.

Accumulate classifications, then **rewrite each affected paragraph once against
all of its pending articles.** Fewer rewrites, no drift, and the rewriter sees
the whole increment at once.

---

## The audit needs two checks the current one does not have

The existing audit verifies claims against sources. For paragraph replacement
that is necessary and not sufficient.

**Check A — preservation.** Every claim in the *old* paragraph must still be
present and still attributed to its original source, unless the change was
explicitly authorised as `contradicts` or `supersedes`. This is the check that
catches silent reattribution, and it is the one that makes the blocker above
tractable: a diff over a source-mapped paragraph is verifiable.

**Check B — no new repetition.** Run `29_prose_detect.py` on the proposed
paragraph *in the context of the whole document*, not alone. A rewrite that
opens with "Across the same body of evidence" is locally fine and makes the
systemic problem worse. This is the check that directly answers the reviewer
complaint your plan is motivated by.

Plus a length ceiling with teeth. Measured twice now: the corpus audit's repair
mode grew 65 of 209 summaries longer while instructed only to remove, and 18%
of round-3 generations blew through a stated word cap. **A paragraph rewrite
must be rejected, not accepted, if it exceeds the original by more than ~25%.**
State the limit in the prompt and enforce it in code; the prompt alone has
failed every time it has been measured.

---

## What should never be automatic

Three gates, from the evidence already collected:

**Human sign-off on `contradicts` and `supersedes`.** These change what the
review claims. The study's finding is that models detect defects but disagree
with experts about severity — judging whether new evidence overturns a synthesis
claim is a severity judgement.

**No rewriting a paragraph that cites a human-rated summary** without flagging
it. 31 of 112 rated summaries carry serious fabrication defects the raters
accepted. A paragraph resting on one of those is already standing on sand;
rewriting it around a new article buries that rather than surfacing it.

**No automatic deletion.** If the rewriter wants to drop an existing claim,
that is a `contradicts` escalation, not a rewrite.

---

## Proposed loop

```
pipeline/
  0_scan/      watch Zotero, Crossref, and the suggest-an-article queue
  1_intake/    GATE: readable text                        (existing, unchanged)
  2_generate/  genre-aware summary                        (existing, unchanged)
  3_audit/     fabrication repair                         (existing, unchanged)
  7_place/     NEW  classify -> (claim, paragraph, role)
                    emits no-fit queue; escalates contradicts/supersedes
  8_integrate/ NEW  batch by paragraph; rewrite once against all pending
  9_verify/    NEW  Check A preservation + Check B document-wide prose
                    + length ceiling; on failure the paragraph is NOT replaced
  4_publish/   to the rating site                         (existing, unchanged)
```

Stage 7 output is a reviewable table before anything is written — same pattern
as the Comment Actions sheet, which worked: it put 186 dispositions in front of
you instead of applying 186 edits.

**Every new article still gets a summary with its own provenance.** The
manuscript paragraph is a synthesis *over* summaries; the summary stays the
citable unit, and the paragraph references it. Do not let integration dissolve
the summary, or the traceability chain that makes the review auditable breaks.

---

## Recommended order

**Phase A — prerequisites, before anything is written**

1. **Claim-to-source map** for the existing 411 paragraphs. Nothing else is
   safe without it; a rewriter that cannot see what a sentence rests on will
   reattribute it silently.
2. **Stage 7 classification, emitting a table only.** Run it over all 180
   pending articles and over the 2,305-article reference corpus to test the
   classifier at volume before it touches the manuscript. Two outputs matter
   more than the assignments: the **no-fit queue**, and the **per-section genre
   mix** of what is pending.
3. **Stage 9 verification**, built and tested against paragraphs that already
   exist, including deliberately bad rewrites as negative controls — the
   technique that exposed the summary auditor's limits.

**Phase B — the 180-article backlog, section by section**

4. Work the sections in ascending order of pending count, so the mechanism is
   proven on sections receiving two or three articles before one receiving
   twenty.
5. For each section: re-plan against all its pending articles at once, with the
   genre mix visible. Expect some sections to need a new subsection rather than
   an amended paragraph — 132 of the 180 are non-scholarly, and the current
   prose was written around the 168 that are already in.
6. **Human sign-off per section**, not per article. One review of a coherent
   section beats twenty reviews of sentence insertions.

**Phase C — the standing loop**

7. Switch to the per-article amendment design, restricted at first to
   `corroborates` and `extends`, with `contradicts` and `supersedes` escalating
   to you.
8. Schedule the scan. Weekly is plenty at a few articles a month, and the
   no-fit queue should be reviewed on the same cadence.

The order matters: 1 before any rewrite, 9 trusted before 8 is trusted, and
Phase B finished before Phase C begins. Building the rewriter first is how you
get a manuscript that reads smoothly and no longer says what its sources say.

---

*One correction to my own earlier figure: I initially measured 83 of 153
references as uncited. That was wrong — it counted only formal citation
patterns. Checking whether each reference surname appears anywhere in the prose
gives **21 of 153 (14%)**. The blocker stands, but on the smaller number.*
