# Which model goes where

A model appears in this study in two completely different roles, and conflating
them is the fastest way to invalidate the result.

| role | what it does | is it a free choice? |
| --- | --- | --- |
| **generator** | wrote the summaries being judged | **No — fixed, historical** |
| **auditor** | rates those summaries | Yes — choose for the design |

**Short answer: you do not need to boot anything to reproduce the generators.
They are already fixed in the data. What you boot is the auditor, and for the
headline claim it must NOT be a Qwen model.**

---

## The generators are history, not a setting

Every summary in this study has already been written. Provenance recovered from
the `Coded_By` field of `1_coded_gbls_corpus_articles/*.md` and from git:

| arm | n | generator |
| --- | --- | --- |
| clean (the set humans rated) | 113 | **Qwen3-14B-AWQ** |
| negative controls | 30 | Qwen3-14B-AWQ, then corrupted programmatically |
| paired, weak side | 82 | **qwen4-35b-a3b-w4a16** |
| paired, strong side | 82 | qwen4-35b-a3b-w4a16, then revised by **claude-opus-5** |

Three different generators, and **zero overlap between the rated set and the
pair set** — no article appears in both arms.

Two consequences worth stating plainly:

1. **Nothing needs regenerating.** Re-running Qwen3-14B over the corpus would
   produce *different* summaries from the ones humans rated, which would break
   the only human-rated dataset you have. The generators are frozen.
2. **The study is not single-generator.** Earlier drafts of this plan assumed
   one model wrote everything. It did not. That is mildly good news — a finding
   that holds across summaries from a 14B model, a 35B model and an Opus
   revision is broader than one tied to a single generator — but it has to be
   reported per arm, never pooled.

---

## The auditor is the decision, and the constraint is disjointness

The auditor rates summaries it did not write. The requirement is that **the
auditor is from a different model family than the generator of the arm it is
judging**, because LLM judges are documented to prefer their own family's
output. An auditor scoring its own lineage inflates agreement for a reason that
has nothing to do with quality.

Mapped onto the arms:

| arm | generator | a Qwen auditor is… | Opus auditor is… |
| --- | --- | --- | --- |
| clean / controls | Qwen3-14B | **same family — self-preference risk** | disjoint ✓ |
| pair weak | qwen4-35b | **same family — self-preference risk** | disjoint ✓ |
| pair strong | Opus-revised | disjoint ✓ | **same family — self-preference risk** |

There is no single auditor that is disjoint from all three arms. That is fine,
and it is exactly why the design calls for **4–6 auditors across different
families, reported separately**.

### Recommended auditor set

| auditor | role in the design |
| --- | --- |
| a non-Qwen open model (Llama, Mistral, Gemma) | **primary** — disjoint from the clean arm, which carries the human ratings |
| Claude (not Opus-5) | primary — disjoint from clean and weak arms |
| GPT or Gemini | primary — cross-family replication |
| **Qwen3-14B-AWQ** | **self-preference condition** — measures the bias rather than the quality |
| claude-opus-5 | self-preference condition for the *strong* pair side only |

Report the self-preference delta explicitly: if Qwen3-14B rates
Qwen3-14B-written summaries higher than the non-Qwen auditors do, that number
is itself a finding, and it is the control that makes the primary auditors
credible.

---

## So: what should you actually boot?

**Booting Qwen3-14B-AWQ is worth doing — but it is the control arm, not the
headline.** It is the same family that wrote the clean summaries, so it cannot
carry the central claim that "an LLM auditor reproduces human acceptability
verdicts".

### Every local model on the fleet is Qwen-family

Checked 2026-12-08. `~/models` on t6000 holds Qwen3-14B-AWQ,
Qwen3.8-27B-AWQ-INT4, Qwen3.8-Flash-Next-W4A16, Qwen4-35B-A3B-Dflash2,
Qwen4-35B-A3B-W4A16 and **Swift-1.5-27B-AWQ-W4A16** — and that last one is a
trap: despite the name its `config.json` reports
`architectures: ["Qwen3_5ForConditionalGeneration"]`, `model_type: qwen3_5`.
It is Qwen-derived. fddatateam holds only Qwen3.8-27B.

**So no locally available model is disjoint from the clean arm.** The primary
auditor has to come from a paid lane.

### "Just use the best model I have" — why that is not quite right

The instinct is sound: a better auditor is a better instrument. But the best
available model is **Fable (`claude-fable-5-1`, class `code.paid.advanced`)**,
and Fable is Anthropic-family — the same family as `claude-opus-5`, which wrote
the **strong side of all 82 pairs**.

So Fable is a *good* primary auditor and a *compromised* one, depending on the
arm:

| arm | generator | Fable is… |
| --- | --- | --- |
| clean (carries every human rating) | Qwen3-14B | **disjoint ✓ — use it here** |
| negative controls | Qwen3-14B | **disjoint ✓** |
| paired, weak side | qwen4-35b | disjoint ✓ |
| paired, strong side | **claude-opus-5** | **same family — self-preference risk** |

That matters because the paired arm is the discriminant-validity test. If Fable
rates the Opus-revised side higher, you cannot separate "Fable detects better
summaries" from "Fable prefers Anthropic prose". **Use Fable for the headline
agreement claim on the clean arm, and add a non-Anthropic auditor for the
paired arm.**

### What is actually on the fleet (verified 2026-12-08)

The gateway at `10.130.0.208:8000` exposes 68 classes. Relevant auditors, and
note there is **no model named "sol"** — the OpenAI-family models are Luna,
Terra and Astra:

| class | model | family | use |
| --- | --- | --- | --- |
| `code.paid.advanced` | `claude-fable-5-1` | Anthropic | **primary on clean/controls** |
| `chat.paid.sonnet` | `claude-sonnet-5-5` | Anthropic | cheaper Anthropic alternative |
| `chat.paid.haiku` | `claude-haiku-5-5` | Anthropic | cheapest Anthropic |
| `code.advanced` | `claude-opus-5` | Anthropic | **self-preference control for the strong pair side** |
| — | `gpt-6-luna`, `gpt-6-astra`, `gpt-5.6-terra` | OpenAI | **disjoint from ALL four arms** |
| `chat.paid.qwen4max` | `qwen4-max` | Qwen | self-preference control |
| `code.paid.deepseek` | `deepseek-v4.1-flash-1017` | DeepSeek | disjoint from all arms |
| `code.paid.glm` | `glm-5.3` | Zhipu | disjoint from all arms |

**An OpenAI-family model (Luna/Astra/Terra) or DeepSeek/GLM is the only thing
disjoint from every arm**, which makes one of those the cleanest single auditor
for the paired test. They are reachable on the paid relay (`:8083`/`:8084`) but
are not currently bound to a gateway class — ask for one to be added rather
than calling the relay directly.

### Standing rule: go through the gateway

David, 2026-12-02: *"All models should be run through the fleet gateway."*
Never point this harness at `api.anthropic.com`, ChatGPT or a relay port
directly. Verified working:

```sh
python3 analysis/09_ai_rate_summaries.py \
    --base-url http://10.130.0.208:8000/v1 \
    --model class:code.paid.advanced \
    --items clean --reps 5
```

### Cost and time, measured

392 items, median prompt 15,296 characters, ~2.14M input tokens per full pass:

| design | calls | frontier cost | serial time |
| --- | --- | --- | --- |
| 1 rep × 1 variant | 392 | ~$7 | ~1 h at 9 s/call |
| 5 reps × 3 variants | 5,880 | ~$107 | ~15 h at 9 s/call |
| same, local Qwen | 5,880 | $0 | ~2.5 h at 1.5 s/call |

Measured latency: local Qwen ~1.5 s/call, Fable ~6–12 s/call.

**Recommended split.** Run the full 5×3 design on local Qwen (free, fast, and
it is the self-preference control you want anyway), and run Fable at 1–2 reps
on the clean and control arms only — that is the headline claim, for about
$7–15. Add an OpenAI-family or DeepSeek auditor at 1 rep for the paired arm.

### What the two auditors already show

The same four controls, rated by both during smoke tests:

| control | qwen4-35b | fable-5-1 |
| --- | --- | --- |
| truncation | 2 (acc 4) | 2 (**acc 5**) |
| entity swap | 3 (acc 3) | 3 (**acc 2**) |
| number swap | 1 (acc 1) | 1 (acc 1) |
| fabricated finding | 3 (acc 3) | **2** (**acc 1**) |

Both flag all four as not-acceptable, so the cheap local auditor is not
useless. But Fable is harsher on the two *fabrication* controls and more
precise on truncation — it gave accuracy 5 while noting "what is present is
accurate, but the summary stops after stating the purpose", which is exactly
the right distinction between *faithful but incomplete* and *wrong*. That is
the quality difference you are paying for, and it is concentrated on precisely
the failure mode Phase 1 identified as most important.

---

## Where consistency *does* matter

Three things must be held identical across every auditor, or the comparison
between them means nothing:

1. **The rubric.** One wording, used verbatim — the human rubric from
   `0_human_sources/summary_review_rubric.md` plus the overall scale from
   `renderOverallQualityForm` in `site/public/app.js`. `09_ai_rate_summaries.py`
   hard-codes it for this reason.
2. **The item set.** Same 392 items, same source-text clipping.
3. **Temperature and repetition count.** `--reps 5` on every auditor, so
   self-consistency is measured on equal terms.

What must *vary*, deliberately: the auditor family (the whole point), and the
prompt phrasing (`--variant all`, three wordings — if a coefficient moves with
wording, the finding is about the prompt).

---

## The one thing that would break the study

**Do not regenerate the summaries.** The 113 human-rated summaries are the only
human-rated data in the project, and they are tied to the exact text
Qwen3-14B-AWQ produced. Re-running any generator over the corpus and
overwriting `site/public/data/articles/*.json` would silently orphan all 154
human ratings — they would then refer to text that no longer exists.

If you want to test a newer generator, write its output to a *new* arm and
rate it fresh. Never overwrite the rated text.
