# Few-shot scaling: calibration helps, but not enough

2026-12-09, overnight. E6 from
[`OVERNIGHT_PLAN_2026-12-09.md`](OVERNIGHT_PLAN_2026-12-09.md), following the
one positive signal in [`JUDGE_SWEEP.md`](JUDGE_SWEEP.md). 904 calls on
`class:code.paid.advanced` (Fable), 0 failures. Reproduce with
`analysis/22_fewshot_scaling.py`; numbers in
`results/fewshot_scaling_results.csv`.

**Verdict: still fails the pre-registered bar.** Best out-of-sample agreement
AC1 **0.517** at 16 shots, against a bar of 0.55 and a genre-screen floor of
0.470.

---

## The scaling result

| shots | mean score | r | AC1 at the model's own cut | **AC1 at a tuned cut (LOO)** |
| --- | --- | --- | --- | --- |
| 0 | 3.91 | +0.141 | 0.482 | 0.433 |
| 4 | 3.61 | +0.219 | 0.355 | 0.469 |
| 8 | 3.59 | +0.201 | 0.355 | 0.479 |
| **16** | 3.54 | +0.221 | 0.270 | **0.517** |

Thresholds are selected **leave-one-out**: for each held-out article the cut is
chosen on the other 112, then applied to the held-out one. Reporting the best
in-sample threshold is the standard way to manufacture a positive result here
and would have put this at 0.55+.

### Two things are happening at once, in opposite directions

**Tuned agreement rises monotonically** — 0.433 → 0.469 → 0.479 → 0.517 — which
is what the calibration hypothesis predicted. More examples, better ranking.

**Agreement at the model's own cut-point collapses** — 0.482 → 0.270. Each
example pushes the mean score down (3.91 → 3.54), so the model gets steadily
harsher while its *internal* notion of "unacceptable" drifts further from the
librarians'. Few-shot examples teach it what bad looks like without teaching it
where the line sits.

That split is the whole finding. **Calibration examples improve discrimination
and degrade calibration**, which is the opposite of what the name suggests.

---

## Why 0.517 is not a near-miss

The bootstrap interval on the 16-shot tuned result is **95% CI [0.343, 0.665]**.
It contains the 0.55 bar *and* the 0.470 genre screen. With n = 113 the
experiment cannot distinguish "better than a lookup table" from "no better than
a lookup table", so the honest reading is **not** "0.517, nearly there" but
**"indistinguishable from the screen at this sample size."**

Raw agreement is 69.0%.

---

## The practical test, and it fails too

If the judge contributed anything beyond genre, combining them should beat
either alone. On the same 113 articles:

| rule | AC1 | 95% CI | raw |
| --- | --- | --- | --- |
| **genre screen alone** | **0.402** | [0.23, 0.57] | 68% |
| Fable 16-shot, cut at ≤3 | 0.270 | [0.08, 0.46] | 60% |
| genre **OR** judge (sensitive) | 0.219 | [0.04, 0.40] | 60% |
| genre **AND** judge (specific) | 0.457 | [0.28, 0.62] | 68% |

**No combination beats the genre screen.** The `AND` rule edges it (0.457 vs
0.402) with overlapping intervals, and it does so by being more conservative
rather than more informed.

Restricting the judge to non-scholarly sources — where 59% of articles carry a
human-flagged problem, so there is real signal to find — gives AC1 0.326 on
n = 41. Worse than the screen, on the subpopulation where it had the best
chance.

---

## What the overnight work establishes

Across **5,989 judge calls**, five models, three families, four framings and
four shot counts, with thresholds tuned out-of-sample:

> No LLM judge reproduced librarian acceptability judgements better than a
> screen that reads only the source's genre and never looks at the summary.

That is a substantive methodological claim, not a null from one weak attempt.
The design rules out the usual escapes: it is not one model (five), not one
prompt (four framings), not zero-shot naivety (up to 16 real examples with
rater comments), not a mis-set threshold (tuned leave-one-out), and not a
degenerate-label artefact (the 38% score-or-comment label, with every
comparator reported).

### What remains true and useful

- **The judges do perceive the defects.** Correlation is positive and
  significant in the right conditions (r = +0.308, p = 0.0002 at 4 shots in the
  sweep; +0.221 here). They disagree with humans about *severity*, not facts.
- **The auditor is still valuable as a repair pass.** It removed 252
  unsupported claims from the round-3 summaries. Detecting and fixing invention
  is not the same task as predicting a librarian's verdict, and it works.
- **The genre screen is the cheapest usable instrument in the project** and
  should be used: it is free, deterministic, and no model beat it.

### What this licenses for the paper

The claim is now strong enough to lead with, and it inverts the expected
framing: not "we built an AI judge" but **"we tried hard to build one, with a
pre-registered bar, and the honest result is that a one-line heuristic on
source genre matched every frontier model we could reach."** That is a more
useful contribution to the LIS methods literature than a working judge would
have been, because it tells other groups what not to spend money on.

### What would still change the answer

A human round against the two-lens rubric. Every failure here is a
severity-threshold disagreement, and the current rubric does not distinguish
the LIS-practitioner lens from the information-science lens — so "unacceptable"
may not be one thing. If the two lenses give different verdicts, a judge that
tracks one of them could clear a bar the pooled label makes unreachable.

That is a reason to run the human round, not a reason to keep tuning judges.
