# Next steps

2026-12-09. Ordered by who is blocked on whom, not by importance.

**The shape of it:** two items can start now with no decisions from you. One is
an email. Four are the real project, and all four are gated on one design
decision — the two-lens rubric — which only you can make.

---

## Ready now — no decisions needed

### A. Publish the 138 unpublished summaries + integrity screen
**Blocked on: nothing. Hermes can do this.**

138 articles are already summarised but not on the review site, so nobody can
rate them. Publishing makes them reviewable; the integrity screen is one
DeepSeek pass that flags structurally broken summaries — truncated inputs,
fabricated numbers, wrong-article substitutions, entity errors. That is the
class of defect it catches at 100% with zero false negatives in 450 control
ratings.

It is **not** a quality judgement. It answers "is this summary broken", not "is
this summary good".

- cost: ~2 h compute, ~$2
- caveat: 109 of the 138 are qwen4-35b/Opus and 29 are Qwen3-14B — different
  generators, so keep them separable in any later analysis

### B. Double-code the comment themes
**Blocked on: one person for ~2 hours.**

117 theme assignments across 73 free-text notes were made by a single coder.
Single-coder categories are not evidence — there is currently no answer to "how
do you know `inflation_false_scholarliness` meant the same thing each time".

A second coder independently labels the same 73 notes, blind to the first
pass; then compute agreement. This is **the last unmeasured error term in the
analysis**, and it matters more than it did yesterday because those themes now
carry the 31 problem cases the numeric scores hide.

- cost: ~2 h of one person who is not the original coder
- unblocks: using the comment-derived 31% label for judge validation (step F)

---

## One email

### C. Collect rater affiliations
**Blocked on: sending an email to 14 people.**

0 of 14 raters have a recorded role or institution. Two consequences: you
cannot tell whether the 89% acceptance rate is an LIS judgement, an
information-science judgement, or an average of two communities that disagree —
and a reviewer asking "who were your raters?" currently has no answer beyond
"14 librarians".

If the two communities *do* disagree, that is a finding rather than noise. But
only if you know who is in which group.

---

## The real project — all gated on one decision

### D. Rebuild the rubric with two community lenses
**Blocked on: your design decision. Nothing downstream can start first.**

The current rubric asks about accuracy, coverage and clarity in the abstract.
It has no notion of *whose* standards apply. Your two communities reject
summaries for different reasons:

- **LIS / practitioner** (*Library Quarterly*) — does this respect the source's
  genre and professional context? Is a toolkit treated as a toolkit?
- **Information science / technical** — are methods, sampling, measures and
  limitations represented faithfully enough to judge the evidence?

These give different verdicts on the same summary. A single "quality" score
averages them into something that means neither — plausibly why no AI judge
tracks either.

This is the gate. Steps E, F and G all depend on it.

### E. Fix the generation scaffold
**Blocked on: D (the rubric defines what "correct" means), then ~1 day of
engineering.**

Revised after checking the actual prompt: **this is control flow, not wording.**
The escape hatch already exists — `prompt_library/extract_one_article.md` says
"write `none` for opinion/essay pieces" — and the model ignores it. Measured
across 337 coded files:

| | files | escape used |
| --- | --- | --- |
| all | 337 | 18 (5%) |
| scholarly | 161 | 1 (1%) |
| **non-scholarly** | 175 | **17 (10%)** |

On exactly the population with a 22% human rejection rate, the model declines
the escape **90% of the time**. A permissive instruction loses to a template
with a `## Method` heading that wants filling.

The fix: classify genre first, then select a template keyed to that genre, so a
link list is never handed methodology fields to invent. Two-stage generation.
Testable against the 17 existing human rejections before any new human round.

### F. Re-run the human round
**Blocked on: D, and ideally E and B.**

~70 ratings against the new rubric, stratified to oversample non-scholarly
sources — rejection runs 22% there against 4% for scholarly, so each review is
roughly 5× more informative. About 2 h each across the 7 raters with 10+
existing reviews.

This is the standard a judge gets validated against, so the rubric has to exist
first.

### G. Re-test AI judges
**Blocked on: F.**

Same harness, new rubric, scored against the comment-derived 31% label rather
than the 11% score-only one, always beside the degenerate baselines. The
infrastructure exists and a full run takes 40 minutes.

A judge is validated only if it clears **all five** bars:

1. self-consistent across repetitions — DeepSeek passes (0.978)
2. detects seeded corruptions — passes (100%)
3. correlates with human judgement — **fails (r = −0.011)**
4. beats constant-answer and base-rate-coin baselines — **fails (0.632 vs 0.877)**
5. **beats a genre-only screen that never reads the summary (0.470)** — the bar
   everyone forgets; a judge that cannot beat a lookup table on source type adds
   nothing

---

## Dependency order

```
A. publish 138 + integrity screen ....... ready now, no decisions
B. double-code comment themes ........... ready now, ~2 h of one person
C. email raters for affiliations ......... ready now, one email
          |
D. TWO-LENS RUBRIC ...................... YOUR DECISION -- the gate
          |
          +--> E. fix the scaffold (control flow, ~1 day)
          |
          +--> F. re-run human round (~2 h x 7 raters)
                        |
                        +--> G. re-test AI judges (40 min)
```

## If you want motion today

A and B are independent of the rubric question and of each other. Starting them
costs nothing and forecloses nothing. C is an email.

Everything else waits on D, and D is a judgement about what two scholarly
communities require — which is not a question anyone else here can answer.

## What is already settled, so it stops consuming time

- **Generation model**: local `qwen4-35b` via `class:text.summarize`. Free,
  three lanes. Caveat recorded: the 89% result covers Qwen3-14B only, and
  qwen4-35b has zero human ratings.
- **Integrity screen**: `class:code.paid.deepseek`, ~$2 per corpus pass.
- **Quality judge**: none validated. Do not deploy a standing evaluator.
- **Phase 3 as originally designed**: dead. No human-written summaries exist;
  replaced by the paired model-tier contrast.
- **Trust claim, publishable today**: 89% of Qwen3-14B-AWQ summaries are
  acceptable to librarians, failures concentrated in non-scholarly sources.
