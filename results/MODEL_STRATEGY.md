# Model selection for the whole project

Four jobs, four different constraints. Written 2026-12-09, after the DeepSeek
audit run produced the first hard evidence about what these models can
actually do on this corpus.

| job | recommendation | why in one line |
| --- | --- | --- |
| **1. Writing summaries** | `qwen4-35b-a3b-w4a16` local, via `class:text.summarize` | already routed, 3 lanes, free, and the measured gap to a frontier revision is only +0.39 |
| **2. AI review of summaries** | `deepseek-v4.1-flash-1017` via `class:code.paid.deepseek` | only auditor that caught 4/4 seeded corruptions; MIT weights |
| **3. Exhaustive lit review** | local qwen4-35b for the pass, DeepSeek for the audit gate | 2,305 articles is ~30M tokens: 11 h local and free, or $9 paid |
| **4. RAG interface** | `nomic-embed-text-v1.5` retrieval + local qwen4-35b generation | embeddings already routed with 4 fallbacks; answers must cite, not impress |

The through-line: **use the cheap local model to produce, and the strict
disjoint model to judge.** Production volume is where cost lives; judgement is
where accuracy matters, and judgement is a tiny fraction of the tokens.

---

## 1. The next round of summaries

**Use `qwen4-35b-a3b-w4a16` locally, through `class:text.summarize`** — but
read the caveat below, because the evidence for this is weaker than it looks.

It is already the sole route for `text.summarize`, `text.extract`,
`cap.text.write.academic` and `batch.bulk`, across three t6000 lanes at
131,072-token context — which comfortably holds the median 13,198-token source.

### Caveat: no human has ever rated a qwen4-35b summary

**All 113 rated articles were summarised by `Qwen3-14B-AWQ`.** qwen4-35b was
first used on 2026-12-08, after data collection closed, and **zero of its 109
summaries carry a human rating.**

So the 89%-acceptable result is evidence about **Qwen3-14B**, not about the
model recommended here. The case for qwen4-35b rests on two weaker legs:

1. it is a larger, newer model in the same family, and
2. the paired arm shows an Opus revision of a **qwen4-35b** draft scoring only
   ~+0.40 above the draft itself — but that comparison was judged by the AI
   auditor, which has since been shown not to track human judgement
   (r = −0.011), so it bounds the gap only in the auditor's terms.

**What this means practically:** generating with qwen4-35b is reasonable and
probably an improvement, but it is **not** covered by the validated 89% claim.
If you publish a trust claim about the next round's summaries, it needs its own
human ratings on qwen4-35b output — which is one more reason the validated
judge is the critical path. With a working judge this question becomes cheap to
answer; without one it needs another human round per generator.

The case for not paying for this is now empirical rather than a guess. The
paired arm of the audit run compares a weak local draft against a
`claude-opus-5` revision of the *same* article, 82 articles, 5 reps each.
Interim figures from the partial run:

| condition | mean rating |
| --- | --- |
| weak (local draft) | ~4.52 |
| strong (Opus-revised) | ~4.92 |
| **difference** | **~+0.40** |

A frontier revision is measurably better — strong scored higher on 51 of 82
articles and never lower (30 ties), paired permutation **p = 0.00005**. But
+0.4 on a 5-point scale, starting from 4.5, is **the difference between "good"
and "good"**. Both sides land above the acceptability threshold your librarians
agreed on (AC1 = 0.757 at the 4+ cut).

(These means will shift slightly as the run completes; the effect direction and
significance are already stable. Final figures go in `AI_RUN_LOG.md`.)

So paying frontier prices per summary buys a real but small gain on a scale
where your own human raters cannot reliably distinguish 4 from 5 (AC1 = 0.184).
Spend the money on *auditing* instead, and reserve frontier revision for the
articles the audit flags.

**One hard constraint:** do not regenerate the 113 summaries humans already
rated. Those ratings are tied to that exact text. New summaries go in a new
arm.

## 2. AI review of those summaries

**Use `deepseek-v4.1-flash-1017` through `class:code.paid.deepseek`.**

This is the one place where model choice is load-bearing, and the evidence is
direct. On the seeded negative controls — summaries corrupted in known ways —
only DeepSeek caught everything:

| auditor | controls detected | mean rating on controls | latency |
| --- | --- | --- | --- |
| **DeepSeek V4.1-Flash** | **4 / 4** | **1.75** | 2.8 s |
| GLM-5.3 | 4 / 4 | 2.00 | 40.1 s |
| Fable (closed frontier) | 4 / 4 | 2.00 | 10.0 s |
| qwen4-35b (local) | **3 / 4** | 2.50 | 1.3 s |

The local model **rated a planted fake author and fake institution as 4 =
acceptable**. That is a false negative on fabrication — precisely the failure
mode your human raters punished hardest (fabrication 3.41 vs omission 4.22,
p = 0.017). A model that misses fabrication cannot audit for fabrication.

On the partial run (~2,650 of 5,880 calls at time of writing), DeepSeek
rejected **100% of corrupted summaries** while accepting **80% of real ones** —
close to the 86% acceptance rate your humans gave. It is discriminating, not
merely strict.

Three further reasons it is the right long-term choice:

- **MIT weights** (`deepseek-ai/DeepSeek-V4.1-Flash-1017`), so the instrument
  can migrate to self-hosting and a third party can reproduce it without your
  API keys. For a living review that matters more than raw capability.
- **Family-disjoint** from Qwen, which wrote the summaries — no self-preference
  inflation.
- **Fast and cheap**: 2.4 calls/s at 8 concurrent workers, 8 being the relay's
  ceiling before it returns 429.

Keep GLM-5.3 as a 1-rep cross-family check (also MIT, equally accurate, just 14×
slower) and Fable as a closed-frontier reference point. Keep local qwen as the
self-preference control, never as the primary.

> **CORRECTION (2026-12-09).** This section originally proposed the DeepSeek
> auditor as a *quality gate*. The audit run showed it is uncorrelated with
> human judgement (r = −0.011), so it cannot gate on quality. It remains valid
> as an **integrity screen** (100% detection of seeded corruptions). See
> [`TRUST_AND_SYNTHESIS.md`](TRUST_AND_SYNTHESIS.md) for what to use instead:
> a source-genre screen plus stratified human review.

## 3. Integration into the exhaustive review

The corpus has three tiers, and the model choice follows the tier:

| tier | n | status |
| --- | --- | --- |
| summarised and rated | 198 | done |
| source texts on disk | 563 | ready to summarise |
| harvested reference abstracts | **2,305** | the exhaustive frontier |

Cost of one full summarisation pass over all 2,305 (median source 13,198
tokens, ~30.4M input tokens):

| route | time | cost |
| --- | --- | --- |
| local qwen4-35b, 3 lanes at ~250 tok/s | ~11.3 h | **$0** |
| DeepSeek paid | faster | **~$9** |

**At these numbers cost is not a constraint — so stop optimising for it.**
Nine dollars to summarise the entire exhaustive corpus means the real
constraints are quality control and provenance, not spend.

Recommended pipeline for scaling up:

1. **Generate locally** with qwen4-35b via `class:text.summarize`. Free, three
   lanes, run it overnight.
2. **Screen every summary** with DeepSeek for *integrity*, not quality. 2,305
   audits at ~2.9 s and 8 workers is about 2.5 hours and a couple of dollars.
   It reliably catches truncation, entity errors, fabricated numbers and
   wrong-article substitutions (100% of seeded controls). It does **not**
   predict human acceptability, so it is a screen rather than a gate.
3. **Escalate only the failures.** Summaries the auditor scores ≤3 get
   regenerated by a frontier model or flagged for human review. Based on the
   current 80% acceptance rate, that is roughly 460 articles rather than 2,305
   — a 5× reduction in anything expensive.
4. **Gate the intake.** Nine of the human reviews scored a *broken input*
   rather than a summary (truncated PDFs, a Spanish source nobody could read,
   a document whose substance was in an unwatched video). Reject those before
   they reach a model.
5. **Record provenance per summary.** `Coded_By` and `Audited_By` already exist
   in the coded corpus; keep them populated. The reason this project could
   reconstruct a paired weak/strong arm from git history at all is that
   provenance was recorded.

**Make the summary scaffold conditional on source type.** The largest quality
driver found in Phase 1 was genre, not model: scholarly sources averaged 4.60
against 4.18 for everything else (p = 0.0018), because a
Purpose/Methods/Findings template invents those sections when a source is a
link list or a news item. Fixing that will improve the exhaustive corpus more
than any model upgrade, since the non-scholarly share grows as you scale out.

## 4. RAG interface

**Retrieval: `nomic-embed-text-v1.5` via `class:embed`.** Already routed with
four fallbacks (t6000 GPU, bertha CPU, bertha GPU, nomic API), so retrieval
survives a host outage. 8,192-token context is ample for summary-level chunks.

**Generation: local qwen4-35b via `class:chat.local.advanced`.** A RAG answer
is grounded synthesis over retrieved text, not open-ended reasoning, and
131,072 tokens of context holds plenty of retrieved summaries. Free and fast
matters here because a RAG interface is *interactive* — users will issue many
short queries, which is the opposite of the batch profile above.

Three design points that matter more than the model:

- **Index the summaries, not the full texts.** The summaries are ~450 words and
  already structured. Full sources are 13k tokens each and would blow the
  retrieval budget. The summaries exist precisely to be the retrieval layer.
- **Index only audited summaries.** An unaudited corpus means the RAG will
  confidently cite a fabricated finding. The audit gate in §3 is what makes the
  RAG trustworthy, and it is the same gate.
- **Every answer cites article IDs, and the UI links to the source.** Phase 1's
  clearest finding is that raters punish invention far more than omission.
  That applies to the RAG answer too: an answer that says "three studies
  address this, here they are" beats a fluent synthesis nobody can check.

Escalate to a paid model only for a "deep synthesis" mode the user explicitly
asks for — and label it, so a cited answer and a synthesised one are never
confused.

---

## What would change these recommendations

- **If the audit run's agreement with humans comes back low** (below ~0.6 AC1
  on the clean arm), DeepSeek is not yet a substitute for human review and §3
  step 2 becomes a triage aid rather than a gate. That number is pending.
- **If self-consistency across the 5 reps is poor**, the auditor is not an
  instrument at all and this all needs revisiting. Also pending.
- **If hardware grows past ~300 GB VRAM**, DeepSeek V4.1-Flash becomes
  self-hostable (552B needs ~149 GB at IQ2_XS for weights alone, against
  t6000's 144 GB today) and the paid dependency disappears entirely. That is
  the reason to prefer MIT weights now even while calling the API.
