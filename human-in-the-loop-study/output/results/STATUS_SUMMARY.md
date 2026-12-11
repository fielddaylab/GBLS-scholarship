# Where the project stands: four answers

2026-12-09. Everything below is computed from committed data; reproduce with
`analysis/10_analyse_ai_ratings.py` and `analysis/11_model_provenance.py`.

**The one-line version.** Qwen3-14B summaries are good enough to include in a
literature review *with a human in the loop and the genre caveat stated*; no AI
model can currently stand in for that human; the rater comments are the most
valuable unused asset you have and should be promoted to data; and generation
can use anything, because the binding constraint is the judge, not the
generator.

---

## 1. Can Qwen3 summaries be trusted?

**By human review: yes, boundedly.** All 113 rated articles were summarised by
`Qwen3-14B-AWQ` — name the model in any claim, because nothing here transfers
to another generator.

| measure | value |
| --- | --- |
| reviews / raters / articles | 154 / 14 / 113 |
| mean rating | 4.44 / 5 |
| rated acceptable (≥4) | **89%** |
| rated Unusable | **0** |
| rater agreement on acceptable/not | AC1 = **0.757** |
| P(true acceptance rate > 80%) | **0.998** |

**For inclusion in a literature review: yes, with a human gate and two
conditions.** This is a stricter standard than "acceptable", and the data
supports it only conditionally:

1. **The genre caveat is not optional.** Rejection concentrates almost entirely
   in non-scholarly sources — scholarly 4.60 mean / 4% rejection, everything
   else 4.18 / **22%** (p = 0.0018). The pipeline imposes a
   Purpose/Methods/Findings frame on link lists, toolkits and news items, which
   *raises their apparent epistemic status*. In a literature review that is the
   dangerous failure: a blog post laundered into evidence.
2. **A summary is not a citable source.** The summaries are reliable enough to
   *triage and organise* the corpus. Using one as the basis for a claim without
   checking the source is a different risk, addressed in
   [`TRUST_AND_SYNTHESIS.md`](TRUST_AND_SYNTHESIS.md).

What is **not** reliable, at any sample size: per-article scores
(Krippendorff's α = 0.19) and the Good-versus-Excellent distinction
(AC1 = 0.184). Raters agree on *acceptable or not* and nothing finer.

---

## 2. Is there a functional AI stand-in for human review?

**No. Tested directly, and it failed on every variant.**

`deepseek-v4.1-flash-1017`, 5,880 ratings, 392 items × 5 reps × 3 prompt
phrasings, 0 failures:

| rater | AC1 vs humans | r | AI score on human-rejected | on human-accepted |
| --- | --- | --- | --- | --- |
| v1_direct | 0.632 | **−0.011** | 4.15 | 4.04 |
| v2_reviewer_persona | 0.531 | +0.011 | 4.00 | 3.85 |
| v3_check_first | **−0.034** | −0.065 | 3.65 | 3.42 |
| **constant "acceptable"** | **0.877** | — | — | — |
| **base-rate weighted coin** | **0.677** | — | — | — |
| *human-human ceiling* | *0.757* | — | — | — |

Three things to take from this:

- **Correlation is zero**, and the AI scores summaries humans *rejected*
  slightly *higher* than ones they accepted — in all three variants, none
  significant.
- **Every variant is beaten by answering "acceptable" to everything** and
  matched by a weighted coin. Reported alone, 0.632 against a 0.757 ceiling
  would have read as near-equivalence. The pre-registered baselines are the
  only reason this was caught.
- **Asking it to check harder made it worse.** `v3_check_first` instructs it to
  verify every claim against the source; it fell *below chance*. It became
  uniformly harsher without becoming more discriminating. **Severity is not
  accuracy.**

### What the model *can* do — and this is genuinely useful

| capability | result |
| --- | --- |
| self-consistency across reps | AC1 **0.978** (96% identical verdicts) |
| seeded corruptions detected | **100%**, 0 false negatives in 450 ratings |
| separates weak draft from frontier revision | p = **0.00005**, all 3 variants |

So it is a **stable, strict instrument measuring something real** — just not
what librarians measure. Use it as an **integrity screen** (truncation, entity
errors, fabricated numbers, wrong-article substitutions) at ~$2 per corpus
pass. Do not use it as a quality gate.

### Why it fails, diagnosed

The auditor **rewards the exact defect humans penalise.** It reads the imposed
scholarly scaffold as good structure. Evidence: a **genre-only screen that
never reads the summary** scores AC1 0.470 — the same order as the frontier
model's own rating. Quality on this corpus is mostly a property of the
*source*, not of the summary text.

Two further approaches tested and rejected:

- **Counting unsupported claims** — human-rejected summaries averaged 7.5
  flagged claims, human-rated-5 averaged **8.5**. It measures density, not
  error.
- **A stricter persona** — no improvement (r = +0.011).

---

## 3. Can the rater comments be used as data?

**Yes — and they are the most valuable unused asset in the project.** They
should be promoted from illustration to measurement. Three findings:

**They carry real, score-independent signal.** 60 of 154 reviews (39%) have a
free-text note. Reviews whose note was coded with a negative theme average
**3.76**; those with only praise average **5.00** (difference +1.24,
p = 0.0008). The hand-coded themes track quality.

**They nearly triple the usable negative signal.** This is the important part:

| source of signal | problem cases |
| --- | --- |
| numeric score ≤ 3 | 17 |
| **scored ≥ 4 but carrying a negative theme** | **31** |
| **combined** | **48 of 154 (31%)** |

**31 reviews rated the summary acceptable while the comment described a real
defect** — genre mismatch, omission, inflation. Examples: `DHPKUSIA` scored
**5** with `resource_list_genre_mismatch`; `KUH3ZRH3` scored **4** with
`inflation_false_scholarliness`. The numeric score hides these; the comments
expose them.

That matters for validation specifically, because it moves the label base rate
from 11% to **31%** — far less skewed, so agreement coefficients become
interpretable instead of being swamped by a constant-answer baseline.

**Caveats, both manageable:**

- **Notes are a biased sample, not a random one.** Reviews with notes average
  4.00 against 4.71 without (p < 0.0001) — raters write when they are
  critical. So comments are valid as a *problem detector*, invalid as an
  estimate of overall quality. Never compute an acceptance rate from the
  commented subset.
- **Theme coding is currently single-coder.** 117 theme assignments over 73
  notes, assigned by hand, with no second coder. **This is the only unmeasured
  error term in the analysis.** Fixing it costs about 2 hours and is the
  cheapest remaining credibility win.

**And a hard result:** the combined score-or-comment label does *not* rescue
the AI judge. Against that richer 31% label, DeepSeek scores flagged reviews
**4.11** and unflagged **4.02** (p = 0.41, point-biserial r = +0.069). **The
judge's failure is not an artefact of a skewed label — it genuinely does not
see what the raters see.**

---

## 4. What models for new articles?

### For generation: whatever you like, with one honest caveat

| option | status |
| --- | --- |
| `qwen4-35b-a3b-w4a16` local, `class:text.summarize` | **recommended** — free, 3 lanes, 131k context |
| `Qwen3-14B-AWQ` | the only generator with human validation |
| a frontier model | ~+0.40 better by the auditor's reckoning, which is not a trustworthy reckoning |

**The caveat:** the 89% result is evidence about **Qwen3-14B only**. Zero of
qwen4-35b's 109 summaries have ever been rated by a human. Switching generators
is reasonable and probably an improvement, but it is **not covered by the
validated claim** — and until a judge exists, every new generator costs a full
human round (~70 ratings, ~2 h × 7 raters) before you can say anything
defensible about its output.

**That is the real reason generation is not the bottleneck.** Flexibility on
generation only becomes *real* once the judge exists.

### For summary analysis: integrity screen now, quality judgement later

| job | model | status |
| --- | --- | --- |
| integrity screen | `class:code.paid.deepseek` | **ready** — 100% corruption detection, ~$2/pass |
| quality judgement | none validated | **blocked** |
| genre classification | `class:code.paid.deepseek` | ready — and AC1 0.470 on its own |
| human review | 7 active raters | needed, stratified toward non-scholarly |

**Do not deploy a standing AI quality evaluator.** Nothing has passed
validation, and automating the current rubric would lock in an instrument that
cannot see the genre problem.

---

## What to do next, in order

1. **Fix the scaffold.** Make Purpose/Methods/Findings conditional on source
   type. One prompt change; it removes the dominant defect instead of detecting
   it, and it is the highest-value action available.
2. **Publish the 138 unpublished summaries** and run the integrity screen over
   them. Ready today.
3. **Double-code the comment themes** (~2 h). Closes the last unmeasured error
   term and makes the comment data citable.
4. **Rebuild the rubric with two community lenses** — LIS/practitioner (genre
   and professional fit) and information science (methodological fidelity) —
   scored separately. The single "quality" score conflates them, and that is
   plausibly why no judge tracks either.
5. **Collect rater affiliations.** 0 of 14 recorded. One email. Without it you
   cannot tell whether 89% is an LIS judgement, a technical one, or an average
   of two that disagree.
6. **Re-run the human round** against the new rubric, stratified to oversample
   non-scholarly sources where rejection runs 22%.
7. **Re-test AI judges** against that, using the comment-derived 31% label and
   always beside the degenerate baselines.

### The validation bar, for whoever tries next

A judge is validated only if it clears **all five**:

1. self-consistent across repetitions (DeepSeek: 0.978 ✓)
2. detects seeded corruptions (100% ✓)
3. correlates with human judgement (**−0.011 ✗**)
4. beats constant-answer and base-rate-coin baselines (**0.632 vs 0.877 ✗**)
5. **beats a genre-only screen that never reads the summary** (0.470) — the bar
   everyone forgets. A judge that cannot beat a lookup table on source type
   adds nothing.

It remains possible that no LLM judge clears this. The failure is structural
rather than incidental, so it may generalise across models. If it does, the
fallback — genre screen plus stratified human sampling — is still a defensible
method, and *why* LLM judges fail here is a more interesting finding than
success would have been.
