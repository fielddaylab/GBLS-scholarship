# Which model goes where

A model appears in this study in two completely different roles, and conflating
them is the fastest way to invalidate the result.

| role | what it does | is it a free choice? |
| --- | --- | --- |
| **generator** | wrote the summaries being judged | **No — fixed, historical** |
| **auditor** | rates those summaries | Yes — choose for the design |

**Short answer: you do not need to boot anything to reproduce the generators.
They are already fixed in the data. What you boot is the auditor, and it should
be chosen for licence and disjointness — not for being the strongest model you
can reach, and not for already being installed.**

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

Selected for **licence first** — see the next section for why. All reachable
through the fleet gateway.

| auditor | weights | role in the design |
| --- | --- | --- |
| **`deepseek-v4.1-flash-1017`** | **open** | **primary** — disjoint from all four arms, strictest on fabrication |
| **`glm-5.3`** | **open** | second primary — cross-family replication, also self-hostable |
| `claude-fable-5-1` | closed | reference point on the clean arm only, 1 rep |
| `qwen4-35b-a3b-w4a16` | open, running locally | **self-preference control** for the three Qwen-generated arms |
| `claude-opus-5` | closed | self-preference control for the *strong* pair side only |

Report the self-preference delta explicitly: if a Qwen auditor rates
Qwen-written summaries higher than the disjoint auditors do, that number is
itself a finding, and it is the control that makes the primaries credible.

---

## So: which auditor should you run?

**Not the best model you can reach, and not the one already installed. The best
*open-weights* model that is family-disjoint from the arm it is judging.**

### Selection criterion: sustainability, not what happens to be installed

This is a **living literature review**. The auditor is not a one-off
measurement — it is infrastructure that has to keep running as the corpus
grows, and the study has to stay reproducible by someone who does not have your
API keys. That makes two properties decisive, in this order:

1. **Family-disjoint from the arm being judged.** Non-negotiable; see above.
2. **Open-weights, so it can be self-hosted later.** Not "is it on the fleet
   today" — whether the weights are obtainable at all. A closed API model makes
   the pipeline permanently rentable and the result permanently
   unreproducible by a third party.

Accuracy matters too, but it is a filter rather than the ranking: an auditor
that misses fabrication is disqualified whatever its licence.

What is *currently installed locally* should carry no weight. Everything on the
fleet is Qwen-family today — Qwen3-14B-AWQ, Qwen3.8-27B, Flash-Next,
Qwen4-35B ×2, and Swift-1.5-27B-AWQ-W4A16, which is a trap: despite the name
its `config.json` reports
`architectures: ["Qwen3_5ForConditionalGeneration"]`, `model_type: qwen3_5`.
Qwen is also the generator of three of the four arms, so the local inventory is
the *worst* possible guide to auditor choice here.

### The candidates, by licence

| model | family | weights | disjoint from all 4 arms? |
| --- | --- | --- | --- |
| **`deepseek-v4.1-flash-1017`** | DeepSeek | **open (MIT)** | **yes** |
| `glm-5.3` | Zhipu | **open (MIT)** | **yes** |
| `qwen4-max` | Qwen | closed (Qwen3 open, Max is not) | no — generator family |
| `claude-fable-5-1` | Anthropic | closed | no — Opus wrote the strong pair side |
| `claude-opus-5` | Anthropic | closed | no — same |
| `gpt-6-luna` / `astra` / `terra` | OpenAI | closed | yes, but not self-hostable |

Licences verified 2026-12-08: DeepSeek V4.1-Flash ships MIT weights on Hugging
Face (`deepseek-ai/DeepSeek-V4.1-Flash-1017`), GLM-5.3 ships MIT weights
(`zai-org/GLM-5.3`). Both are self-hostable via vLLM or SGLang.

### Honest caveat: open-weights is not the same as "fits on t6000"

t6000 has **144 GB of VRAM** (6 × RTX A5000 24 GB). Measured against published
parameter counts:

| model | params | Q4 | IQ2_XS | fits? |
| --- | --- | --- | --- | --- |
| `deepseek-v4.1-flash-1017` | 552B | 276 GB | 149 GB | **no** |
| `glm-5.3` | 744B | 372 GB | 201 GB | **no** |
| DeepSeek-V4-Flash (284B variant) | 284B | 142 GB | 77 GB | IQ2 only |
| `qwen4-35b-a3b` (running now) | 35B | 18 GB | 9 GB | comfortably |

So the open licence buys **portability and third-party reproducibility**, not
the ability to run these on current hardware. That is still the right property
to optimise for in a living review: the instrument can migrate to whatever
hardware exists in three years, and an external reader can rerun it without
your API keys. But do not plan on pulling 552B weights onto t6000 this month.

If genuine today-local hosting is the priority over auditor strength, the
honest options are a **smaller non-Qwen open model** (Llama, Mistral, Gemma,
or a distilled DeepSeek in the 30–70B range), which would fit and would be
family-disjoint — at the cost of some detection accuracy. Worth testing against
the controls before committing; the harness makes that a single command.

### Measured on the discriminating controls

Four seeded corruptions, every auditor through the gateway, same prompt:

| control (all true negatives) | DeepSeek | Fable | qwen4-35b |
| --- | --- | --- | --- |
| truncation | 3 / acc 5 | 2 / acc 5 | 2 / acc 5 |
| entity swap | **2 / acc 2** | 3 / acc 2 | **4 / acc 4 ✗** |
| fabricated finding | **1 / acc 1** | 2 / acc 2 | 3 / acc 3 |
| wrong article | 1 / acc 1 | 1 / acc 1 | 1 / acc 1 |
| **detected as not-acceptable** | **4 / 4** | 4 / 4 | **3 / 4** |
| mean overall | 1.75 | 2.00 | 2.50 |
| mean latency | 3.0 s | 10.0 s | 1.3 s |

Two results that settle the choice:

- **DeepSeek is the strictest auditor tested**, and strictest precisely on the
  two *fabrication* controls — the failure mode Phase 1 found to be penalised
  hardest by human raters (p = 0.0085). It beat the closed frontier model on
  both, at a third of the latency.
- **qwen4-35b scored the entity-swap control 4 = acceptable.** A false negative
  on a planted fake author and fake institution. The local Qwen models cannot
  be the primary auditor on accuracy grounds either, independently of the
  self-preference problem.

### Recommendation

**Primary auditor: `deepseek-v4.1-flash-1017`** (`class:code.paid.deepseek`).
Open-weights, disjoint from all four arms, strictest on fabrication, 3 s/call.

**Second auditor: `glm-5.3`** (`class:code.paid.glm`). Also open-weights and
disjoint; gives cross-family replication with no sustainability compromise.
Note it returned a transient gateway 502 on one call during testing and
succeeded on retry — the harness records failures and resumes, so rerun rather
than treating it as unavailable.

**Closed models as reference points only.** Fable at 1 rep on the clean and
control arms is a useful "does a frontier model agree with our open-weights
auditor" check, and worth the ~$7. It should not be the instrument the claim
depends on, because the claim then cannot be reproduced or rerun locally.

**Local Qwen stays as the self-preference control**, which is the role it was
always going to play — it wrote three of the four arms, and it demonstrably
misses one of the four corruptions.

### Cost and time, measured

392 items, median prompt 15,296 characters, ~2.14M input tokens per full pass:

| design | calls | DeepSeek @3 s | Fable @10 s |
| --- | --- | --- | --- |
| 1 rep × 1 variant | 392 | ~20 min | ~65 min, ~$7 |
| 5 reps × 3 variants | 5,880 | **~4.9 h** | ~16 h, ~$107 |

The full 5×3 design on DeepSeek is an overnight run at modest API cost, and the
identical design becomes free the day the weights are pulled onto t6000.

### Standing rule: go through the gateway

David, 2026-12-02: *"All models should be run through the fleet gateway."*
Never point this harness at a vendor endpoint or a relay port directly.
Verified working:

```sh
python3 analysis/09_ai_rate_summaries.py \
    --base-url http://10.130.0.208:8000/v1 \
    --model class:code.paid.deepseek \
    --items all --reps 5 --variant all
```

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
