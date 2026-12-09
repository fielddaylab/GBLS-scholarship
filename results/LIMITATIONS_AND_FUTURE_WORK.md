# Limitations and future work

Written 2026-12-09, after the judge-validation experiments concluded. These are
the honest boundaries of what the current data supports, and the work that
would extend it. Decision deferred by David: the construct-validity problem
below is recorded as a limitation and future work rather than treated as a
blocker on the present study.

---

## Limitations

### 1. The outcome measure is a single construct, and may be the wrong one

The rubric asks for accuracy, coverage, clarity and an overall score. In
practice these are **not separable dimensions**:

| | |
| --- | --- |
| r(accuracy, coverage) | 0.812 |
| r(accuracy, clarity) | 0.787 |
| r(coverage, clarity) | 0.780 |
| all three scored identically | **103 / 154 reviews (67%)** |

Per-dimension reliability is also flat — accuracy AC1 0.796, coverage 0.718,
clarity 0.796, overall 0.757 — so no dimension is measurably more reliable
than the composite. The instrument is already decomposed on paper and raters
collapse it in use.

**This is a construct-validity limitation, not a reliability one.** Raters
agree with each other substantially (AC1 0.757 on acceptability); they simply
are not using the three scales as distinct constructs.

More consequentially, the reviewers' free-text comments indicate they are not
scoring the summary as a text at all. They are making a **fitness-for-purpose**
judgement — *should this summary be allowed to represent this source in a
literature review?* That judgement depends on the source's epistemic status as
much as on the summary's quality, which is why a faithful summary of a resource
list can be rated poorly *because* it is faithful. The rubric does not name
this construct, so it is measured only implicitly.

### 2. Defect labels are right-censored

Free-text comments exist on **60 of 154 reviews (39%)**, and raters write them
mainly when critical (mean 4.00 with a comment vs 4.71 without, p < 0.0001).
Comment-derived defect labels are therefore a **biased, incomplete sample**:
the absence of a theme cannot be read as the absence of the defect.

This materially limits defect-specific validation. An apparent result of
AC1 0.682 for DeepSeek on genre inflation dissolved on inspection —
sensitivity was **20%** (3 of 15 human-flagged articles detected), with the
coefficient inflated by agreement on absence at a 13% base rate. Any future
defect-level claim requires raters to answer each defect question
**explicitly on every review**, which is an instrument change rather than an
analysis change.

### 3. Findings are generator-specific

All 154 human ratings describe **`Qwen3-14B-AWQ`** output. `qwen4-35b-a3b-w4a16`
has **zero** human ratings, and the round-3 summaries are a joint product of
qwen3-14b and `claude-opus-5`, which is a third generator again. No
human-derived finding transfers across generators without new ratings.

### 4. The acceptance rate is conditional on corpus composition

Acceptance is strongly genre-dependent: **95.7%** for scholarly sources
(n = 94) against **78.3%** for everything else (n = 60). The rated set is 64%
scholarly; the unrated published set is **40%** scholarly. Reweighting the
measured per-genre rates to the new mix projects **85.3%** rather than the
observed 89.4% — four points lower with no change in generator or quality.
**The pooled rate does not transfer across corpus mixes; the per-genre rates
do.**

### 5. Rater population is undescribed

No affiliation, role or disciplinary background was collected from the 14
raters. The acceptance rate cannot be attributed to a professional community,
and if the two communities in §Future work 1 disagree, the current pooled
figure is an average over an unmeasured mixture.

### 6. Single-coder qualitative analysis, partially mitigated

The 117 comment-theme assignments were made by one coder. An independent second
pass gives AC1 **0.951** on the binary any-negative-theme label and mean
**0.880** across the eight themes used often enough to score — but the second
coder was a **language model, not a person**, which establishes codebook
applicability rather than human inter-coder reliability.
`overstatement_of_claims` is the weak theme (AC1 0.782, 11 vs 19 assignments)
and marks where the codebook is underspecified.

### 7. Judge experiments are under-powered for near-threshold results

With 113 labelled articles, the bootstrap interval on the best tuned judge
result spans **[0.343, 0.665]** — containing both the 0.55 pre-registered bar
and the 0.470 genre-screen floor. The experiments can establish that no judge
*clearly* beats a genre heuristic; they cannot resolve differences of ~0.05
between candidates.

### 8. Incomplete experimental cells

An upstream outage cost 1,637 of 5,085 planned sweep calls. `qwen4max` was lost
entirely (its condition, Qwen self-preference, is covered by `local14b`), and
the GLM few-shot and defect arms required a rerun. GLM also returns unparseable
output on roughly a third of structured-JSON requests independent of the
outage.

### 9. Nothing here addresses the synthesis layer

Every result concerns whether a summary faithfully represents **one** source. A
literature review asserts that a **body** of work supports a claim, and
summary-level accuracy does not transfer: unsupported generalisation,
citation-claim drift, outline-driven selection bias, genre laundering and lost
hedging are all invisible to summary-level measurement. The project currently
has **no** validity evidence about synthesis, in either direction.

---

## Future work

### 1. A two-lens rubric *(the primary recommendation)*

Replace the single quality score with two separately-scored lenses, derived
from the two scholarly communities this literature serves:

- **LIS / practitioner** — is the source's treatment appropriate to what it
  is? Is a toolkit presented as a toolkit, a news item as a news item? This is
  where reviewer rejections cluster and where every tested model failed.
- **Information science / technical** — are methods, sampling, measures and
  limitations represented faithfully enough to appraise the evidence? This is
  closer to what the audit models demonstrably do well.

These plausibly yield **different verdicts on the same summary**. A single
score averages them into a construct neither community owns, which is a
candidate explanation for why no judge tracked either: the target may not be
one thing.

Paired with a structural change — **every defect question asked explicitly on
every review** — this addresses limitations 1, 2 and 5 together.

### 2. A further round of human review

~70 ratings against the new rubric, stratified to oversample non-scholarly
sources where rejection runs 22% against 4%, making each review roughly five
times more informative. About 2 hours each across the 7 raters with 10+
existing reviews, plus rater affiliations collected at intake.

This is the only experiment that could reverse the negative judge finding: if
a judge tracks the technical lens cleanly, it could clear a bar that the
pooled label makes unreachable by construction.

### 3. Human second-coding of the comment themes

Replace the model second-coder with a person, beginning with
`overstatement_of_claims`, where the codebook boundary against genre inflation
is not sharply drawn. Roughly 2 hours.

### 4. Generator-specific validation

Human ratings for `qwen4-35b` output and for the Opus-audited round-3
summaries, so trust claims attach to the generators actually in use rather than
only to Qwen3-14B.

### 5. Synthesis-level verification

Claim-level traceability (claim → citation → summary → source span), per-claim
support checks rather than global counts, hedge-strength comparison along that
chain, evidence-tier labelling by source genre, and **seeded unsupported claims
as negative controls** — the technique that exposed the summary-level auditor's
limits, applied one level up. This is a separate project, not an extension.

### 6. Completing the judge design

Pairwise comparison (never attempted; LLM judges are reported to be more
reliable at relative than absolute judgement), and a paired round-2 vs round-3
evaluation on the same articles, which would control for article difficulty in
a way the cross-sectional acceptance rate cannot.

---

## What the present study supports without any of the above

- **89% of Qwen3-14B-AWQ summaries are acceptable to librarians** (154 reviews,
  14 raters, AC1 0.757, P(true rate > 80%) = 0.998), with failures
  concentrated in non-scholarly sources (22% vs 4%, p = 0.0018).
- **Across 5,989 judge calls, five models, three families, four framings and
  out-of-sample threshold tuning, no LLM judge reproduced librarian
  acceptability judgements better than a screen reading only the source's
  genre** (AC1 0.470).
- **LLM auditors reliably detect source-checkable defects** — 100% of seeded
  corruptions, 252 unsupported claims removed from the round-3 summaries — and
  are therefore usable as an integrity screen, not a quality gate.
- **An input gate is necessary and cheap**: 11 of 336 published summaries were
  generated from unreadable source text (10 raw PDF binaries), and the
  summary-level audit missed most of them because invention from no input
  produces clean prose.
