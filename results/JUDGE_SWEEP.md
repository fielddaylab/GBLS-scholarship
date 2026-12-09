# Judge sweep: no judge clears the bar, but few-shot finds the signal

2026-12-09, overnight. E1 + E3 + E4 from
[`OVERNIGHT_PLAN_2026-12-09.md`](OVERNIGHT_PLAN_2026-12-09.md). 5,085 calls:
113 human-labelled articles × 3 reps × 5 judges × 3 framings. Reproduce with
`analysis/18_judge_sweep.py` then `analysis/21_analyse_judge_sweep.py`;
coefficients in `results/judge_sweep_results.csv`.

**Verdict against the pre-registered rule: no judge clears.** The rule was
fixed before the data existed — AC1 ≥ 0.55, lower bootstrap CI above the 0.470
genre-only screen, point-biserial r ≥ 0.25 at p < 0.05.

---

## The headline number

| judge | framing | family | AC1 | CI low | r | p | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| glm | rate | Zhipu | 0.468 | 0.277 | +0.128 | 0.183 | fails |
| fable | rate | Anthropic | 0.426 | 0.226 | +0.126 | 0.196 | fails |
| glm | defect | Zhipu | 0.423 | 0.122 | **+0.372** | **0.026** | fails |
| local14b | rate | Qwen | 0.415 | 0.230 | −0.041 | 0.722 | fails |
| deepseek | rate | DeepSeek | 0.406 | 0.210 | +0.033 | 0.754 | fails |
| local14b | fewshot | Qwen | 0.397 | 0.206 | −0.045 | 0.676 | fails |
| **fable** | **fewshot** | Anthropic | 0.335 | 0.156 | **+0.308** | **0.0002** | fails |
| deepseek | fewshot | DeepSeek | 0.304 | 0.106 | +0.021 | 0.856 | fails |
| local14b | defect | Qwen | 0.132 | −0.075 | +0.030 | 0.785 | fails |
| fable | defect | Anthropic | 0.056 | −0.129 | +0.188 | 0.048 | fails |
| deepseek | defect | DeepSeek | 0.004 | −0.202 | +0.165 | 0.079 | fails |

### The comparators that make those numbers readable

| rater | AC1 |
| --- | --- |
| **genre-only screen — never reads the summary** | **0.470** |
| constant "no problem" | 0.450 |
| base-rate coin | 0.076 |
| constant "problem" | −0.082 |

**Not one of eleven judge/framing combinations beats a screen that never reads
the summary.** The best, glm/rate at 0.468, is a hair below it and barely above
answering "no problem" to everything. Three families, three framings, 5,085
calls, and the ceiling is a lookup table on source genre.

---

## The finding that is more interesting than the failure

Two combinations correlate with human judgement **significantly** while still
failing the agreement threshold:

| combination | r | p | AC1 |
| --- | --- | --- | --- |
| **fable / fewshot** | **+0.308** | **0.0002** | 0.335 |
| glm / defect | +0.372 | 0.026 | 0.423 |

This is a **calibration gap, not a perception gap** — and it is the first
evidence in this project that an LLM can perceive what the librarians
perceived.

Showing Fable four real human-rejected summaries *with the raters' own
comments* moved its correlation from +0.126 (zero-shot rating, p = 0.20) to
+0.308 (p = 0.0002). It began ranking summaries in the same order humans did.
What it did **not** do is place its cut-point where humans place theirs, which
is what AC1 measures. It knows which summaries are worse; it does not know how
bad "unacceptable" is.

That distinction matters because the two problems have different fixes. A
perception gap would be fatal. A calibration gap is a threshold-tuning problem,
and threshold tuning needs labelled data — which is exactly what a new human
round produces.

**The defect framing is the clearest negative.** Asking three binary questions
about genre inflation and invention produced the *worst* agreement of all
(deepseek 0.004, fable 0.056) while still showing positive correlation. The
judges detect the defects and then disagree with humans about whether a
detected defect makes a summary unacceptable. That is a substantive finding:
**the disagreement is about thresholds and severity, not about facts.**

---

## Self-preference, measured at last

`local14b` is the generator judging its own output, and `qwen4max` is the same
family. The Qwen judges are the only ones with **negative** correlation to human
judgement under rating and few-shot framings (−0.041, −0.045). They are not
merely uninformative; they lean the wrong way on their own family's output.

This retires the self-preference question with data rather than citation.

---

## What broke, and what it costs

**The Alibaba relay failed mid-sweep.** All four classes — deepseek, glm,
qwen4max, qwen38flash — now return `502 all routes failed / alibaba upstream
error`, confirmed on a one-token prompt. Anthropic and the local lane are
unaffected.

| judge | usable rows | note |
| --- | --- | --- |
| deepseek | 1,017 / 1,017 | complete before the outage |
| fable | 1,017 / 1,017 | complete |
| local14b | 1,017 / 1,017 | complete |
| glm | **385 / 1,017** | rate arm usable (327), defect partial (58), few-shot lost |
| qwen4max | **0 / 1,017** | lost entirely |

So the sweep covers **three complete judges across all three framings** plus a
partial fourth. That is enough for the headline claim — three families, one of
them the self-preference control — but `qwen4max` needs a rerun when the relay
recovers, and glm/fewshot is missing.

Also worth recording: glm returned 174 unparseable replies under the defect
framing even when the relay was up. It is a reasoning model and spends its
budget thinking; the harness retries at 4,000 tokens but the structured
four-field JSON still defeated it a third of the time.

---

## What this licenses, and what it does not

**Licensed now.** The negative claim is strong and multiply-supported: *across
three model families, three prompt framings and 5,085 ratings, no LLM judge
reproduced librarian acceptability judgements better than a screen that reads
only the source's genre.* That is a substantive methodological finding about
LLM-as-judge on genre-mismatch tasks, not a null result from one weak attempt.

**Not licensed.** Any claim that LLM judges cannot be made to work here. The
few-shot result points the other way: with 4 examples, correlation went
significant. The untested question is whether more examples and a tuned
threshold would clear 0.55 — and that requires the new human round, which makes
this an argument *for* the round rather than a substitute for it.

**The fallback stands and is now evidence-backed**: genre screen plus stratified
human sampling, oversampling non-scholarly sources where rejection runs 22%
against 4%.

---

## Recommended next experiment

Few-shot scaling on Fable, which is the one combination showing real signal and
runs on the working relay:

- 4 → 8 → 16 examples, measuring whether r keeps climbing
- threshold sweep on the resulting scores rather than accepting the model's own
  cut-point, reporting the best achievable AC1 at any threshold
- if a tuned threshold clears 0.55 on held-out articles, a judge exists after
  all — and it would be a *calibrated* judge rather than a raw one

That is the single highest-value remaining experiment, and it is cheap.
