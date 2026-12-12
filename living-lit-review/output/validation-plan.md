---
comments: true
---

# Validation plan: summary → claim → synthesis

Status: **plan, not results.** Nothing in this document has been measured. It is
written as a pre-registration so the design is fixed before any data exists, and
so reviewers can be recruited against a known workload.

The review's existing human evidence stops at the summary. 154 expert reviews
establish that machine summaries of individual sources are acceptable to
librarians. **No human has yet checked the two steps after that** — whether a
claim extracted from a summary is faithful to it, and whether a paragraph built
from those claims is faithful to them. Those two steps are where a literature
review actually makes its argument, and they are currently unvalidated.

## The three junctions

| # | Junction | Question a human answers | Population |
| --- | --- | --- | --- |
| **J1** | summary → claim | Is this claim supported by the summary it was drawn from, and does it carry the summary's hedging? | **507 claims** from 178 articles |
| **J2** | claim → placement | Does this claim belong in the paragraph it was assigned to, in the role it was given? | **286** auto-integrable placements |
| **J3** | placement → prose | Does the rewritten paragraph preserve what it said before, and state the new claim at the strength the source warrants? | **141 added sentences** across 85 paragraphs |

J1 and J2 are source-checkable, so disagreement means something is wrong. J3 is
partly editorial, so it needs a different instrument — see below.

## Pre-registered decision rules

Fixed before data collection. Chosen to match the bars already used in this
project so results are comparable.

| Junction | Primary measure | Pass | Fail consequence |
| --- | --- | --- | --- |
| **J1** | % of claims judged supported, two raters | **≥ 90%**, lower CI bound > 0.80 | Claim extraction prompt is rewritten and the affected claims re-extracted |
| **J1** | AC1 on supported/unsupported | **≥ 0.60** | The instrument is underspecified; adjudicate and revise before trusting any J1 number |
| **J2** | % of placements judged correct | **≥ 80%** | Placement is downgraded from auto-integrable to proposal-only |
| **J2** | AC1 on role assignment (5 roles) | **≥ 0.50** | Report per-role, not pooled — the role set is the problem |
| **J3** | % of paragraphs where no prior claim was lost or re-attributed | **≥ 95%** | Rewriting is suspended; the preservation check has failed and the automated one cannot be trusted |
| **J3** | % where evidence strength is correctly represented | **≥ 85%** | Strength language is enforced in code rather than by prompt |

**Why 95% on J3 preservation and only 90% on J1.** A lost or re-attributed
claim is an unrecoverable defect: the sentence reads correctly and no later
check can find it. An unsupported claim is visible to anyone who opens the
source. The bar is higher where the failure is silent.

## What a reviewer actually does

Each task is one screen, one judgement, and a required note when anything is
wrong. Sized from the measured 12.6 min median of the earlier summary-review
task, these are smaller units.

**J1 — claim check (~90 s each).** Shown: the summary, one claim drawn from it,
and the claim's evidence-strength label. Asked: is the claim supported by this
summary; is the strength label right; does the claim overstate the summary's
hedging. Not asked: whether the claim is true in the world — that is the
summary-level task already done.

**J2 — placement check (~2 min each).** Shown: the claim, the target paragraph
as it stood, and the assigned role (corroborates / extends / contradicts /
supersedes / new subtopic). Asked: does it belong here; is the role right; if
not, which role or which section. The `no_fit` verdict is available and
encouraged — a reviewer who thinks a claim belongs nowhere is giving the most
useful answer available.

**J3 — paragraph check (~4 min each).** Shown: the paragraph before, the
paragraph after, a sentence-level diff, and the claims that drove the change.
Asked three separable questions: does every claim the old paragraph made still
appear with the same attribution; is the new material stated at a strength the
cited source warrants; does the paragraph read as one argument rather than an
assembly. Only the first two are scored for the pass/fail rules; the third is
recorded as prose feedback because it is editorial judgement and should not be
reported as a reliability statistic.

## Sampling and workload

Stratified random samples, not the full populations. At p ≈ 0.85 a sample of 49
gives ±10% and 77 gives ±8%; the review does not need tighter than that to
decide whether a stage works.

| Junction | Sample | Raters per item | Items per rater | Time per rater |
| --- | --- | --- | --- | --- |
| J1 | 80 claims | 2 | 80 | **2.0 h** |
| J2 | 60 placements | 2 | 60 | **2.0 h** |
| J3 | 40 paragraphs | 2 | 40 | **2.7 h** |

**Minimum viable: 2 reviewers × 6.7 h each.** Comfortable: 4 reviewers at ~3.4 h
each, every item still double-rated.

**Stratification matters more than size here.** J1 is stratified by evidence
strength, because the measured corpus is only 12% `measured` and 39%
`descriptive` — an unstratified sample would mostly test the easy cases. J2 is
stratified by role, with all 3 `contradicts` and a deliberate oversample of
`no_fit` included, since those are the consequential decisions. J3 is stratified
by claim count per paragraph, because a paragraph absorbing 15 claims is a
different task from one absorbing 1.

## Recruitment ask

What a prospective reviewer needs to be told, honestly:

- **Who:** anyone comfortable reading a research abstract. J1 needs no library
  background; J2 and J3 benefit from it. Reviewers already in the rater pool can
  do J1 without further training.
- **Time:** one 2-hour sitting for J1, or ~3.4 h across tasks if taking a share
  of all three. Resumable; nothing has to be finished in one session.
- **Training:** one worked example per junction, plus three calibration items
  scored against a reference before live items unlock. Calibration items are
  recorded separately and excluded from the agreement statistic.
- **Credit:** this is substantive contribution under the project's stated
  authorship criterion.
- **What it is for, said plainly:** to find out whether the automated steps
  between a summary and a paragraph can be trusted. A reviewer who finds
  problems is producing the result the project needs, not failing the task.

## Tool work required

The screening sheet now being built covers exclusion screening only. These three
junctions need:

1. A **task queue** per junction, assigning items so every item gets two raters
   and no rater sees another's answer — the same blind construction as the
   exclusion screen.
2. A **diff view** for J3. Showing two paragraphs side by side without marking
   what changed makes the preservation question unanswerable in four minutes.
3. **Calibration gating**: three reference items before live items unlock.
4. An **adjudication view** for disagreements, admin-only, because the pass/fail
   rules depend on an adjudicated verdict where two raters split.

## How this feeds the model-reviewer plan

The sequence is deliberate and the order is not negotiable. Human agreement
first, then a model trained against it, and never the reverse — this project has
already published the measured result of trying the shortcut: across 12,007
machine ratings, five models, three families, four framings and out-of-sample
threshold tuning, no model reproduced expert acceptability judgement better than
a one-line heuristic on source genre.

What that result does **not** say is that models are useless here. The same
models detected 100% of seeded fabrication. J1 is a verification question —
is this claim in this text — which is the shape of task models have been good
at in this corpus. J2 and J3 are fitness and severity judgements, which is the
shape they have failed at.

So the honest expectation, stated in advance: **J1 is the junction where a model
reviewer is most likely to validate, and J3 is where it is least likely.** If
that turns out to be reversed, the finding is more interesting than the plan.

## Limits of this plan

1. **It validates the pipeline, not the review.** A paragraph can be faithful to
   its claims, and the claims faithful to their summaries, and the synthesis
   still be wrong — because the body of evidence does not support what the
   section asserts. That is a different question, and this plan does not reach
   it.
2. **J3's third question is not a measurement.** Whether a paragraph reads as
   one argument is editorial. It is collected because it is useful and reported
   as feedback, not as reliability.
3. **Two raters cannot settle a split.** Every disagreement needs adjudication,
   and the adjudicator's verdict is itself a single judgement. Where
   adjudication decides a pass/fail outcome, that is stated.
4. **The samples describe v0.3's pipeline.** A prompt or stage change
   invalidates them, and the measurement has to be repeated rather than carried
   forward.
