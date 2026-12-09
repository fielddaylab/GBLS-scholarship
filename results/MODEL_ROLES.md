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
auditor has to come from outside the fleet.

### What that means in practice

| auditor | source | role |
| --- | --- | --- |
| Claude (not Opus-5) | hosted API | **primary** — disjoint from clean, controls and weak arms |
| GPT or Gemini | hosted API | **primary** — disjoint from all four arms |
| Qwen3-14B-AWQ | local, already there | **self-preference control** |
| qwen4-35b-a3b-w4a16 | local lane 9002–9004, already up | self-preference control for the weak pair arm |
| a non-Qwen local model | would need downloading | optional extra primary |

The harness is OpenAI-compatible, so a hosted auditor needs only `--base-url`,
`--model` and `--api-key`. 392 items × 1 rep is a small spend and is the
cleanest primary auditor available today. If you would rather stay local,
downloading one non-Qwen instruct model (Llama, Mistral, Gemma) is the
alternative — size matters less than family disjointness, since the task is
applying an explicit rubric to a short text rather than open-ended reasoning.

Run both the primaries and the controls. The marginal cost of an extra auditor
is compute, and the design wants several anyway.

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
