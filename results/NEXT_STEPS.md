> **SUPERSEDED 2026-12-09** by
> [`NEXT_STEPS_2026-12-09.md`](NEXT_STEPS_2026-12-09.md). This document predates
> the AI audit run. Two of its central assumptions turned out to be wrong: it
> treats the AI auditor as a usable quality gate (it is not — r = −0.011 with
> human judgement) and it describes the scaffold fix as a prompt change (it is
> control flow; the escape hatch already exists and is ignored 90% of the time
> on non-scholarly sources). Kept for the asset inventory and the cost
> measurements, which still hold.

# What is required from here

Taken from the top: what exists, what has to be collected, and what can be
built from data already in hand. Written 2026-12-08, after Phase 1 closed and
with no further human recruitment available.

**The two direct answers:**

- **New human-written summaries?** **None exist.** The "20 by David" referenced
  in earlier drafts of this plan were never written — confirmed 2026-12-08.
  There are zero human-written summaries anywhere in the project. Phase 3 as
  originally conceived (machine vs researcher writing) **cannot be run**, and
  authoring 40 summaries from scratch is not realistic. §4 gives the
  replacement, which needs no authoring at all.
- **New human ratings of summaries?** **Yes, but only ~50–70**, and not to
  improve the existing acceptability estimate — that is already strong. They
  are needed because three things cannot be measured at all with current data:
  whether raters detect *bad* summaries, whether they detect *better* ones, and
  whether the acceptability rate means anything in comparison to an
  alternative.

Everything in Phase 2 still needs no human effort whatsoever.

---

## 1. Asset inventory: what exists right now

| asset | state |
| --- | --- |
| machine summaries | **198** — all queueable articles, complete |
| human summary ratings | **154** primary, from 14 raters | 
| double-rated articles | **33** |
| AI taxonomy codings | **227** (Qwen3.7b, all 8 shared facets) |
| **AI summary ratings** | **2** — effectively zero; Phase 2 is unbuilt |
| **human-written summaries** | **0 — none were ever written** |
| author abstracts | 20 usable, but a different genre — not a substitute |
| **paired weak/strong machine summaries** | **82 recoverable from git — the Phase 3 replacement (§4)** |
| seeded negative controls | **0** |
| rater demographics | **0 of 28 accounts** |
| raters with ≥10 reviews | **7** |

The gaps that block claims are the bolded rows. AI ratings and negative
controls cost no human time at all. The human-written-summary gap is
unfixable, so §4 replaces it with the paired machine tiers already in the
repository. Demographics are one email.

---

## 2. What must be collected — the whole list

Ordered by what blocks what. Human cost is quoted in ratings, and in minutes at
the measured median of 12.6 min per review.

### Step 1 — extract the paired weak/strong summaries *(no human work)*

The Phase 3 comparison arm has to be built from git history rather than
written. Extract the 82 pre-audit (qwen) and post-audit (Opus-revised)
versions into `data/raw/paired_summaries/`, recording the model for each side.
`git show c7a0efd2^:<path>` gives the pre-audit text. **Cost: a script, no
human ratings.**

### Step 2 — rater demographics *(one email, no ratings)*

`organizational_affiliation` is empty for all 28 accounts, so the sentence
"acceptable to librarians and library scientists" is currently unevidenced —
five of the 14 contributing raters signed up with gmail addresses. Ask the 14
for role, institution type, years in role, and familiarity with the
games-in-libraries literature. **Cost: one email. Blocks the Phase 1 population
claim.**

### Step 3 — AI summary ratings *(zero human cost, highest value)*

This is the single largest piece of outstanding work and none of it is human.
4–6 model families disjoint from the generator, 5 repetitions each, 3 prompt
phrasings, over all 198 articles.

Why it matters more than any human round: **AI-human agreement needs one human
and one AI per article, and the AI can rate everything — so the sample is all
154 existing human reviews, not the 33 double-rated articles.** That is 4.7×
the human-human baseline, at a CI half-width of ±0.056 against ±0.122.
**Phase 2 was never sample-limited.** It just has not been run.

### Step 4 — build 25–30 seeded negative controls *(generation, not recruitment)*

Corrupt real summaries in known ways: truncate to page one, swap entities and
numbers, append a fabricated finding, force the Purpose/Methods/Findings
scaffold onto a link list, substitute a summary of a different article,
summarise from the abstract alone.

**Cost: generation time, no human ratings yet.**

### Step 5 — the human round: ~50 ratings total

This is the only genuinely new human work, and it is two tasks folded into one
pass through the app.

| task | ratings | what it unlocks |
| --- | --- | --- |
| rate the 25–30 negative controls | 30 | sensitivity — can raters detect bad summaries at all |
| rate ~20 weak/strong pairs, blind and counterbalanced | 40 | discriminant validity — can the rubric detect *better* summaries |
| **total** | **70** | |

70 ratings is 3.5 × the 20-article queue — **about 15 hours for one person**,
but it should not be one person. Spread across the **7 raters who already
contributed 10+ reviews**, it is **10 ratings and roughly 2 hours each**, half
the queue they already completed.

No rater may see both versions of the same article, so the pairs must be split
across raters — which the counterbalancing requires anyway.

### Step 6 — adjudicate the disagreements *(one sitting)*

4 primary-set articles have a rater spread of ≥2 points (7 including the
flagged reviews). **Cost: ~40 minutes with two or three people.**

### Step 7 — second coder on the comment themes *(~2 hours)*

All 73 free-text notes were themed by one reader, so that layer carries no
reliability estimate — the only part of the analysis with an unmeasured error
term. **Cost: ~2 hours of one person.**

### Step 8 — optional: a handful of human-written summaries

If anyone can write even 6–10 (three each from two or three people), it
restores a weak version of the original machine-versus-human arm — reportable
as a bounded observation rather than a statistical claim. Entirely optional;
the §4 contrast is the real replacement. **Cost: 6–10 summaries if available,
otherwise skip.**

---

## 3. Why new human ratings are needed at all

The existing 154 ratings already establish the acceptability rate well:
P(true rate > 80%) = 0.998. **More ratings of machine summaries would barely
move that.** The 50 new ratings buy two things the current data cannot produce
at any sample size, because the required conditions do not exist in it:

**Sensitivity.** Only 6 of 154 ratings are below acceptable (3.9%). There is
almost no bad-summary variance, so it is impossible to tell a rater who detects
quality from one who says "acceptable" by habit — and the same is true of an AI
auditor. Without seeded controls, any Phase 2 agreement figure is uninterpretable:
"always acceptable" already scores 86% raw agreement, and the genre-only
baseline scores the same 86% because the acceptable class dominates in both
genres. **This is the strongest reason for the human round, and the cheapest
finding in the design** — corruptions produce effects of d > 2.5, so 15–20
controls suffice to establish detection.

**Discriminant validity.** "Acceptable" means little in isolation, and a rubric
that rates everything acceptable cannot be shown to measure quality at all.
Rating the paired weak/strong machine summaries (§4) blind tests whether the
instrument detects a *known* quality difference. If it cannot separate a 14B
draft from an Opus revision of the same article, the 89% figure is close to
meaningless; if it can, that is direct positive evidence the instrument works.
This test does not exist in the study today and is the single biggest gap.

---

## 4. Phase 3 replacement: the model-tier contrast

Phase 3 needed a comparison condition. Human-written summaries were going to
supply it and do not exist. **The project already contains a better one, by
accident.**

Three machine-written tiers exist over the same corpus:

| tier | model | articles |
| --- | --- | --- |
| weak | `Qwen3-14B-AWQ` | 227 |
| strong | `qwen4-35b-a3b-w4a16`, then revised by `claude-opus-5` | 109 |
| **paired pre/post** | Opus revision of a qwen draft, both versions in git history | **84 (82 with genuinely different text)** |

Extracted and verified by `analysis/07_extract_paired_summaries.py`, which
writes `data/raw/paired_summaries/<key>/{weak,strong}.md` plus a manifest:

- **82 usable pairs** (84 audited files, 2 dropped because the revision left
  the prose unchanged)
- median text similarity **0.489**, range 0.033–0.907
- median length **8,330 → 11,096 characters**
- **80 of 82 are genuine rewrites**, not append-only: a median of only 56% of
  the weak text survives verbatim

Inspecting the diffs confirms the revisions are substantive rather than
cosmetic — Opus replaces "None. This is a practitioner-oriented review" with a
specific methodology description, swaps vague evidence citations for
quoted ones, and removes incorrect "not applicable" judgements.

**This is a free, paired, within-article comparison arm: same source document,
weak model versus frontier model, 82 items, no authoring required.** It costs
only rating time.

### What it lets you claim instead

The original Phase 3 claim ("indistinguishable from a researcher") is gone.
These are available in its place, and two are stronger:

1. **Discriminant validity — the important one.** If the rubric cannot separate
   a 14B summary from an Opus-revised one, it is not measuring quality, and
   the 89% acceptability rate means much less than it appears to. If it *can*,
   that is positive evidence the instrument works. **This is the test the study
   currently lacks entirely**, and it is the strongest available replacement
   for Phase 3.
2. **A quality ceiling.** How much better does a frontier model get on this
   task? That bounds how much of the remaining gap is fixable by model choice.
3. **AI-auditor validation with real variance.** Phase 2's central weakness is
   that 89% of items are acceptable, so "always acceptable" scores 86% raw
   agreement. A paired weak/strong set has *built-in* quality variation, so an
   AI auditor that cannot rank the pairs is exposed immediately.

### The honest limitation

**Every arm is machine-written.** This cannot support any claim about
machine-versus-human writing quality. The paper's framing has to change from
"as good as a researcher" to "acceptable to librarians, and the instrument
demonstrably separates quality tiers". That is a narrower claim, but it is
supportable, whereas the original is not.

### The one critical caveat

**Zero of the 84 Opus-revised articles overlap with the 113 humans have rated.**
That is not a flaw — it means the ratings would be fresh rather than
contaminated by prior exposure — but it does mean this arm requires its own
ratings. Budget: ~20 pairs × 2 versions = **40 ratings**, blind and
counterbalanced so no rater sees both versions of the same article.

---

## 5. The critical path

```
NOW
 |
 +-- extract 82 paired weak/strong summaries .... a script        [replaces Phase 3]
 +-- email the 14 raters for demographics ....... one email       [blocks Phase 1 claim]
 +-- pre-register margins + analysis plan ....... a document      [blocks 2 and 3]
 |
 +-- RUN THE AI RATINGS ......................... zero human cost [all of Phase 2]
 |     6 models x 5 reps x 3 prompts x 198 articles
 |     plus both sides of the 82 pairs
 |
 +-- build 25-30 negative controls .............. generation
 |
 +-- ONE HUMAN ROUND, 70 ratings ................ ~2 h x 7 people
 |     30 controls + 40 on 20 blinded pairs
 |
 +-- adjudicate 4 high-spread articles .......... ~40 min, one sitting
 +-- second coder on 73 notes ................... ~2 hours
 |
 +-- analyse and write
```

Pre-registration has to happen **before** the AI round, not after. The
equivalence margins for Phases 2 and 3 are the only part of this that cannot be
fixed retrospectively, and declaring them post hoc is the most common reason a
claim of this shape gets rejected.

---

## 6. Total cost, and what it buys

**Human effort: ~2 hours each from 7 existing raters, one 40-minute
adjudication sitting, 2 hours of theme coding, and one email.** Everything else
is compute and analysis.

With that, the supportable claims are:

- More than 80% of machine summaries are acceptable to librarians and LIS
  researchers (posterior probability 0.998), with the rater population
  documented.
- An LLM auditor reproduces held-out human verdicts about as often as another
  human does — the benchmark is **81.1%**, measured by leave-one-out on the
  existing data, not an arbitrary threshold.
- Both human and machine raters detect seeded corruptions at measured
  sensitivity, so the acceptability judgment reflects quality rather than
  acquiescence.
- The rubric separates a weak-model summary from a frontier-model revision of
  the same article, so the acceptability judgment tracks quality rather than
  rating everything acceptable by default.
- Results hold across model families, repetitions and prompt phrasings.

Still out of reach regardless of effort: per-article quality scores
(α = 0.19), the Good-versus-Excellent distinction (AC1 = 0.184), any claim that
LLM audits replace human judgment in general, and — now permanently — any
claim comparing machine summaries to researcher-written ones, since no
human-written summaries exist. The defensible
recommendation remains the hybrid — **AI audits everything, humans adjudicate
disagreements and a random audit sample.**

See [`LOW_DATA_STRATEGY.md`](LOW_DATA_STRATEGY.md) for why each of these is the
right move under the sample constraint, and [`METHOD.md`](METHOD.md) for the
full three-phase design.
