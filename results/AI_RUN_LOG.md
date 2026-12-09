# AI rating run — Alibaba-relay open-weights auditors

Launched 2026-12-09. This file records the run configuration so the numbers it
produces are traceable, and so the run can be repeated exactly.

## Why these models

All four auditors below reach the fleet gateway through the **`paid-alibaba`
backend**. Three of them are the open-weights candidates; the fourth is the
Qwen control. Selection logic is in [`MODEL_ROLES.md`](MODEL_ROLES.md) — short
version: family-disjoint from the arm being judged, then open weights, so the
instrument survives any one vendor and stays reproducible by a third party.

| gateway class | model | weights | role |
| --- | --- | --- | --- |
| `code.paid.deepseek` | `deepseek-v4.1-flash-1017` | MIT | **primary** |
| `code.paid.glm` | `glm-5.3` | MIT | second opinion |
| `code.paid.qwen38flash` | `qwen3.8-flash` | Apache | Qwen self-preference control |
| `chat.paid.qwen4max` | `qwen4-max` | closed | Qwen control, stronger |

## Verified before launching

Four discriminating negative controls, every candidate, identical prompt:

| control (all true negatives) | DeepSeek | GLM-5.3 | Qwen3.8-Flash |
| --- | --- | --- | --- |
| truncation | 3 / acc 5 | 2 / acc 5 | 3 / acc 5 |
| entity swap | **2 / acc 2** | 3 / acc 3 | *(parse fail)* |
| fabricated finding | **1 / acc 1** | 2 / acc 2 | 2 / acc 2 |
| wrong article | 1 / acc 1 | 1 / acc 1 | 1 / acc 1 |
| **detected** | **4 / 4** | **4 / 4** | 3 / 3 |
| mean overall | **1.75** | 2.00 | 2.00 |
| **mean latency** | **2.8 s** | **40.1 s** | 3.2 s |

DeepSeek is both the strictest and the fastest, which is why it is primary.

**GLM is correct but 14× slower.** It detected all four, but at 40 s/call the
full 5,880-call design would take 65 hours against DeepSeek's 4.8. GLM is
therefore worth running at **1 rep on the clean and control arms only** (~470
calls, ~5 h) as a cross-family check, not as the main instrument.

## Two upstream quirks found and handled

Both surfaced only by running against the real gateway, and both were
misdiagnosed at first as transient failures.

**1. GLM rejects `chat_template_kwargs`.** The harness sends
`chat_template_kwargs={"enable_thinking": False}` to stop reasoning models
burning their whole token budget on hidden thinking. vLLM honours it and most
hosted APIs ignore unknown keys — but the Alibaba relay rejects the *whole
request*, and the gateway reports that as its own **502**. Isolated by posting
the same prompt with each key removed in turn:

| payload | result |
| --- | --- |
| bare | OK |
| `+temperature` | OK |
| **`+chat_template_kwargs`** | **502** |
| both (what the harness sent) | 502 |

So it was never transient. `call_model` now drops the offending key and retries
once, which fixed GLM completely.

**2. GLM is a reasoner that needs a much larger budget.** At
`max_tokens=1200` it returned `finish_reason: length` with content `'{"'` — it
had started the JSON and run out of room. At 4000 it completes normally.
DeepSeek needs ~400. The harness now retries once at 4000 tokens when a reply
is truncated mid-JSON, so no auditor needs hand-tuning.

A general lesson worth keeping: **a 502 from the fleet gateway usually wraps a
4xx from the paid upstream.** Always read `upstream_message` before assuming a
retry will help. The harness now distinguishes the two — genuine 4xx is not
retried, 5xx is retried three times with backoff.

## The run

```sh
python3 analysis/09_ai_rate_summaries.py \
    --base-url http://10.130.0.208:8000/v1 \
    --model class:code.paid.deepseek \
    --items all --reps 5 --variant all --workers 8 --max-tokens 4000
```

- **392 items** — 198 clean production summaries, 30 seeded negative controls,
  164 paired weak/strong versions (82 articles × 2)
- **5 repetitions** — measures whether the model agrees with *itself*. A model
  that does not is not an instrument, and its self-agreement is the ceiling on
  how well it could agree with humans.
- **3 prompt variants** — `v1_direct`, `v2_reviewer_persona`, `v3_check_first`.
  If a coefficient moves with wording, the finding is about the prompt.
- **5,880 calls** at 8 concurrent, **~2.4 calls/s, ~40 min total**
- temperature 0.0, output to `data/raw/ai_ratings/<model>__<variant>.jsonl`

The harness appends one JSON object per call and skips `(item_id, rep)` pairs
already recorded, so the run resumes after any interruption rather than
restarting. Failures are written with an `error` field and are retried simply
by rerunning the same command.

### The bottleneck is latency, not compute

Worth stating because it is counter-intuitive on a GPU fleet: **this workload
cannot use local GPUs at all.** Every call is an HTTP round trip to a remote
relay, the harness waits for the reply, and during that wait all six A5000s on
t6000 sit at **0% utilisation**. Offering more GPUs does not help; DeepSeek
V4.1-Flash is 552B and does not fit in 144 GB even at IQ2_XS.

The only lever that matters is **concurrent requests in flight**. Measured
against the Alibaba relay on 8 identical items:

| workers | wall time | effective per call | parsed |
| --- | --- | --- | --- |
| 1 | 23.3 s | 2.92 s | 8/8 |
| 4 | 6.7 s | 0.84 s | 8/8 |
| **8** | **3.1 s** | **0.39 s** | **8/8** |
| 12 | 4.9 s | 0.20 s | **11/24 — 429s** |
| 20 | 4.0 s | 0.17 s | **11/24 — 429s** |

**8 is the ceiling.** Above it the relay returns HTTP 429 on roughly half the
requests. Observed end-to-end throughput at 8 workers is **2.4 calls/s against
0.34 serial — a 7.1× speedup**, taking the full design from ~4.8 h to ~40 min.

429 is a rate-limit signal rather than an error, so `post_with_retry` now
retries it with exponential backoff **and jitter** — without jitter, parallel
workers that all hit the limit together retry in lockstep and hit it again.

## FINAL RESULTS (run completed 2026-12-09)

**5,880 calls, 0 failures.** All three prompt variants complete at 5 reps over
392 items. Reproduce with `python3 analysis/10_analyse_ai_ratings.py`; figures
in `results/ai_audit_results.csv`.

### What the auditor does well

| measure | v1_direct | v2_persona | v3_check_first |
| --- | --- | --- | --- |
| self-consistency (AC1 across reps) | **0.978** | 0.956 | 0.940 |
| seeded corruptions detected | **100%** | **100%** | **100%** |
| control mean vs clean mean | 1.81 / 4.01 | 1.71 / 3.86 | 1.74 / 3.47 |
| discriminant: strong − weak | +0.378 | **+0.507** | +0.285 |
| discriminant p (paired) | 0.00005 | 0.00005 | 0.00005 |

It is a **stable** instrument (96% identical verdicts across repetitions), it
catches **every** seeded corruption with zero false negatives across 450
control ratings, and it separates a weak draft from a frontier revision of the
same article at p = 0.00005 in all three phrasings.

### What it cannot do: reproduce human judgement

| rater | AC1 | raw | r | AI score on human-rejected | on human-accepted | p |
| --- | --- | --- | --- | --- | --- | --- |
| v1_direct | 0.632 | 72.1% | **−0.011** | 4.15 | 4.04 | 0.490 |
| v2_reviewer_persona | 0.531 | 66.9% | +0.011 | 4.00 | 3.85 | 0.397 |
| v3_check_first | **−0.034** | 42.9% | −0.065 | 3.65 | 3.42 | 0.327 |
| **constant "acceptable"** | **0.877** | 89.0% | — | — | — | — |
| **base-rate weighted coin** | **0.677** | 75.3% | — | — | — | — |
| constant "not acceptable" | −0.758 | 11.0% | — | — | — | — |
| *human-human ceiling* | *0.757* | *81.3%* | — | — | — | — |

Three findings, in order of importance:

1. **Correlation with human scores is zero** (r = −0.011 to −0.065), and the
   AI scores summaries humans *rejected* **slightly higher** than ones they
   accepted, in all three variants, none significant. It cannot tell them apart.
2. **Every variant is beaten by a constant "acceptable" answer (0.877) and
   matched by a weighted coin (0.677).** The best variant's AC1 of 0.632 would
   have looked like near-equivalence against the 0.757 human ceiling. The
   baselines are the only reason this was caught.
3. **Asking the model to check harder made it worse.** `v3_check_first`
   explicitly instructs it to verify every claim against the source; it dropped
   to AC1 −0.034 and 42.9% raw agreement — worse than chance. It became
   uniformly harsher (clean mean 4.01 → 3.47) without becoming more
   discriminating. Severity is not accuracy.

### Why: the auditor rewards what humans penalise

Human rejection is predicted by **source genre**, not by the summary:

- scholarly sources: mean 4.60, rejection rate **4%**
- everything else: mean 4.18, rejection rate **22%** (p = 0.0018)

A **genre-only screen that never reads the summary** scores AC1 0.470 — the
same order as the frontier model's own rating. Reading the 17 human rejections
explains it: *"creating a grandiose version of this paper — the paper is a two
page resource link list"*, *"the source is a news report but the summary leads
the reader to assign a higher degree of epistemic value"*. The AI rated every
one of those 4.0–5.0. **It reads the imposed Purpose/Methods/Findings scaffold
as good structure and rewards it**, which is precisely the defect.

### Consequences

- **The auditor is an integrity screen, not a quality gate.** 100% corruption
  detection at ~$2 per corpus pass is genuinely useful for truncation, entity
  errors, fabricated numbers and wrong-article substitutions.
- **The Phase 2 claim ("LLM audits agree with humans, therefore can replace
  them") cannot be made.** The honest finding is the inverse and is more
  interesting.
- **Fix the generator, not the gate.** Make the summary scaffold conditional on
  source type; that removes the defect rather than detecting it.
- See [`TRUST_AND_SYNTHESIS.md`](TRUST_AND_SYNTHESIS.md) for what replaces the
  gate.

### Methodological lesson

The degenerate baselines *were* the experiment. Pre-registering them is what
turned a false positive into a real finding, and three independent validity
checks disagreed with each other — controls strong, discriminant strong, human
agreement absent. **Any one of them alone would have given the wrong answer.**

## After it finishes

1. `glm-5.3` at 1 rep on `--items clean,controls` as the cross-family check.
2. `qwen3.8-flash` and `qwen4-max` at 1 rep — the self-preference control, since
   Qwen generated three of the four arms.
3. `claude-fable-5-1` at 1 rep on the clean arm — a closed frontier reference
   point, ~$7, explicitly *not* the instrument the claim depends on.
4. `analysis/10_analyse_ai_ratings.py` (not yet written): agreement against the
   human verdicts, the four trivial baselines, self-consistency, control
   sensitivity, and the paired discriminant test.

## What this run can and cannot settle

It can establish whether an open-weights auditor reproduces human
acceptability verdicts at human-level agreement, whether it detects seeded
corruptions, and whether it separates a weak-model summary from a
frontier-revised one.

It cannot say anything about machine-versus-human *writing* — every arm is
machine-written — and it cannot rescue the per-article score or the
Good-versus-Excellent distinction, both of which are unreliable among humans
to begin with.
