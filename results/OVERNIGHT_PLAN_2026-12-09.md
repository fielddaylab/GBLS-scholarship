# Overnight experiment plan — 2026-12-09

**Objective: produce a defensible research project, not more model comparisons.**

The single thing standing between this project and a publishable claim is a
**validated judge**. Everything else is already defensible or already settled.
So the night is spent attacking that one problem from several angles, with a
pre-registered decision rule so the result is interpretable whichever way it
falls.

The honest framing: **a well-documented negative result is already publishable
and is currently the likely outcome.** These experiments are structured so that
failure produces a sharper paper rather than a wasted night.

---

## What is already established (do not re-test)

| finding | status |
| --- | --- |
| Qwen3-14B summaries are 89% acceptable to librarians | settled, AC1 0.757 |
| rejection concentrates in non-scholarly sources (22% vs 4%) | settled, p=0.0018 |
| DeepSeek as a 1-5 rater is uncorrelated with humans (r=−0.011) | settled, 5,880 calls |
| a stricter prompt makes it worse (v3 fell below chance) | settled |
| comment themes replicate and triple the negative signal | settled, AC1 0.951 |
| 13 summaries were invented from unreadable sources | settled, gate shipped |
| generator stays Qwen3-14B until a judge exists | settled |

## What is untested, and therefore worth the night

1. **Only one model family got a full judge run.** Fable, GLM, qwen4-max,
   qwen3.8-flash and local qwen were each tested on **four** controls.
2. **Only absolute rating was tried.** LLM judges are documented to be
   substantially more reliable at pairwise comparison than at 1–5 scoring.
   Never attempted here.
3. **Only global quality was asked.** Humans reject for a *specific* defect —
   genre inflation. "Does this summary treat a non-scholarly source as
   scholarly?" is a different and much more tractable question than "rate this
   summary".
4. **Zero-shot only.** No experiment has put real human-rejected examples in
   the prompt.
5. **The 106 round-3 summaries have no evaluation at all.**

---

## The labels available, and why that choice matters

| label | base rate | usable? |
| --- | --- | --- |
| global acceptability (score ≤3) | 17/154 = **11%** | no — too skewed; a constant answer scores AC1 0.877 |
| score-or-comment problem | 50/154 = **32%** | **yes — primary** |
| genre inflation specifically | 19/154 = **12%** | yes for E3, the targeted test |

**Pre-registered: the primary outcome is the 32% score-or-comment label**, and
every coefficient is reported beside the three degenerate baselines
(constant-yes, constant-no, base-rate coin) and the genre-only screen
(AC1 0.470). A judge that does not beat 0.470 adds nothing over a lookup table.

---

## Experiments, in priority order

### E1 — Multi-family judge sweep *(the obvious gap)*
**Cost: ~6 h paid API, zero human.**

Five judges × 154 rated summaries × 3 reps, same rubric, same items, scored
against the 32% label:

| judge | family | why |
| --- | --- | --- |
| `class:code.paid.advanced` (Fable) | Anthropic | strongest available; disjoint from the clean arm |
| `class:code.paid.glm` | Zhipu | open weights, disjoint |
| `class:chat.paid.qwen4max` | Qwen | **self-preference control** — same family as the generator |
| `class:code.paid.qwen38flash` | Qwen | cheap self-preference control |
| `class:gbls-summary` (local 14B) | Qwen | the generator judging itself; the floor |

**What it settles:** whether the DeepSeek failure is a DeepSeek property or a
property of the task. If all five land near the baselines, that is a much
stronger claim than one model failing — it becomes evidence about LLM judges on
genre-mismatch tasks generally.

### E2 — Pairwise comparison instead of absolute rating
**Cost: ~2 h paid, zero human.**

Build pairs from articles where humans disagreed: one human-accepted and one
human-rejected summary, presented together in randomised order, asked "which is
the better summary of its source?". ~17 rejected × matched accepted = ~34 pairs,
each run both orders to measure position bias.

**Why it might work where rating failed:** absolute scoring forces the model
onto a scale it has no calibration for, and it defaults to "this reads well".
Comparison only requires a relative judgement. This is the most likely of the
five to succeed, and the cheapest.

### E3 — Defect-specific detection *(the targeted shot)*
**Cost: ~3 h paid, zero human.**

Stop asking for quality. Ask three binary, checkable questions per summary:

1. What genre is the source? *(already shown accurate in spot checks)*
2. Does the summary present it as more scholarly than it is?
3. Does the summary assert findings the source does not contain?

Scored against the **genre-inflation label** (19/154), not global quality.

**Why this is the most defensible design:** it matches the auditor's
demonstrated competence (100% of seeded corruptions) to the humans'
demonstrated concern (genre inflation, p=0.007), instead of asking for a
holistic judgement neither party defines the same way.

### E4 — Few-shot with real rejected examples
**Cost: ~2 h paid, zero human.**

Put 6 real human-rejected summaries with their rater comments into the prompt
as calibration examples, held out from scoring. Leave-one-out so no judged item
appears in its own prompt.

**What it settles:** whether the failure is a calibration problem (fixable) or
a perception problem (not). If few-shot lifts correlation materially, the
earlier zero-shot failures were under-specified rather than fundamental.

### E5 — Round-3 evaluation *(the deliverable)*
**Cost: ~2 h paid + local, zero human.**

The 106 new summaries have no evaluation. Run:

- the integrity screen (catches fabrication, truncation, wrong-article)
- genre-contract compliance (mechanical, already clean)
- **a paired round-2 vs round-3 comparison on the same articles**, using
  whichever method wins E1–E4

**Why it matters:** this is the only experiment that produces a *product*
rather than a finding. If round 3 is measurably better than round 2 on the same
sources, that is a defensible claim about the intervention — and the paired
design controls for article difficulty, which the cross-sectional 89% cannot.

---

## Pre-registered decision rule

Written before the data exists, so the conclusion is not chosen after it.

| outcome | interpretation | action |
| --- | --- | --- |
| any judge beats **0.470** (genre screen) and the baselines on the 32% label, replicated across ≥2 reps | a validated judge exists | adopt it; generator flexibility unlocks |
| only E3 (defect-specific) clears the bar | there is no quality judge, but there is a **defect detector** | ship it as a screen, keep humans for quality |
| only E2 (pairwise) clears | judges work comparatively, not absolutely | redesign the human round as pairwise too |
| nothing clears | **LLM judges fail on this task across families and framings** | publish that; fall back to genre screen + stratified human sampling |

**"Clears the bar" is defined now:** AC1 ≥ 0.55 against the 32% label, with the
lower bootstrap CI bound above 0.470, and point-biserial r ≥ 0.25 with
p < 0.05. Anything less is reported as a failure regardless of how it looks.

---

## Resource allocation

| resource | use | why |
| --- | --- | --- |
| Alibaba relay (deepseek, glm, qwen4max, qwen38flash) | E1, E3, E4 | open-weights candidates belong in the primary arm |
| Anthropic (Fable) | E1, E2 | strongest judge; E2 needs the best reasoner |
| local fleet (`class:gbls-summary`, 6× A5000) | E1 floor, E5 bulk | free, and the self-preference floor is a required control |
| 8 concurrent workers max per paid class | all | measured: the relay 429s above ~8 |

**Not used: bertha.** It is out of our control and monitor-only. Nothing here
needs it.

**Estimated total: ~15 h of wall time at 8 workers, well inside the window, and
roughly $40–60 of paid API.** E1 and E5 run first because E1 answers the
headline question and E5 produces the deliverable.

---

## What I will not do overnight

- **Not publish anything to the review site** without a look in the morning.
  The 106 round-3 summaries are committed but unpublished; republishing changes
  what human raters see and that is a decision, not a task.
- **Not touch the 113 rated summaries.** Their text is tied to 154 ratings.
- **Not re-run settled findings.** Re-measuring the 89% or the DeepSeek failure
  would burn hours confirming what is already in the repository.
- **Not pick the winning method after seeing the results.** The decision rule
  above is fixed.

## Deliverables by morning

1. `results/JUDGE_SWEEP.md` — all five judges, four framings, beside every
   baseline, with the pre-registered rule applied.
2. `results/ROUND3_EVALUATION.md` — paired round-2 vs round-3 on the same
   articles.
3. `analysis/18_judge_sweep.py`, `19_pairwise_judge.py`,
   `20_defect_detection.py` — reproducible, committed.
4. A one-paragraph verdict: whether a judge exists, and if not, the exact
   claim the negative result supports.
