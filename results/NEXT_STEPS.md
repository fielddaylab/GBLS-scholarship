# What is required from here

Taken from the top: what exists, what has to be collected, and what can be
built from data already in hand. Written 2026-12-08, after Phase 1 closed and
with no further human recruitment available.

**The two direct answers:**

- **New human-written summaries?** Only the 20 David has already written, and
  they are **not in the repo** — committing them is step 1. No new authoring is
  required for the core claim. Six more summaries from two colleagues is a
  cheap, optional hardening step.
- **New human ratings of summaries?** **Yes, but only ~50 of them**, and not
  for the reason you would expect. They are not needed to improve the existing
  acceptability estimate — they are needed because two things cannot be
  measured at all with the current data: whether raters detect *bad* summaries,
  and how machine summaries compare with human-written ones.

Everything else — the whole of Phase 2 — needs no human effort.

---

## 1. Asset inventory: what exists right now

| asset | state |
| --- | --- |
| machine summaries | **198** — all queueable articles, complete |
| human summary ratings | **154** primary, from 14 raters | 
| double-rated articles | **33** |
| AI taxonomy codings | **227** (Qwen3.7b, all 8 shared facets) |
| **AI summary ratings** | **2** — effectively zero; Phase 2 is unbuilt |
| **human-written summaries** | **0 in the repo** — David's 20 exist but are uncommitted |
| author abstracts | 20 usable, but a different genre (see §4) |
| seeded negative controls | **0** |
| rater demographics | **0 of 28 accounts** |
| raters with ≥10 reviews | **7** |

The gaps that block claims are the four bolded rows. Two of them (AI ratings,
negative controls) cost no human time. One is a file commit. One is an email.

---

## 2. What must be collected — the whole list

Ordered by what blocks what. Human cost is quoted in ratings, and in minutes at
the measured median of 12.6 min per review.

### Step 1 — commit the 20 human-written summaries *(no new work)*

They are not in the repository. Until they are, Phase 3 has no data at all.
Add them under `data/raw/human_written_summaries/`, one file per article, with
the author recorded. **Cost: a commit.**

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
| rate the 20 human-written summaries, blind, mixed in among machine ones | 20 | the Phase 3 quality comparison |
| **total** | **50** | |

50 ratings is 2.5 × the 20-article queue — **10.5 hours for one person**, but it
should not be one person. Spread across the **7 raters who already contributed
10+ reviews**, it is **7 ratings and about 90 minutes each**, roughly a third of
the queue they already completed.

### Step 6 — adjudicate the disagreements *(one sitting)*

4 primary-set articles have a rater spread of ≥2 points (7 including the
flagged reviews). **Cost: ~40 minutes with two or three people.**

### Step 7 — second coder on the comment themes *(~2 hours)*

All 73 free-text notes were themed by one reader, so that layer carries no
reliability estimate — the only part of the analysis with an unmeasured error
term. **Cost: ~2 hours of one person.**

### Step 8 — optional: 6 more human-written summaries

Three each from two colleagues. Will not support an author random effect, but
lets Phase 3 report that the result holds in the same direction across three
authors instead of one. **Cost: 6 summaries.**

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

**A comparison condition.** "Acceptable" means little in isolation. Rating the
20 human-written summaries blind, on the same rubric, converts an absolute
percentage into a relative claim — the far more defensible result.

---

## 4. Things that look like shortcuts but are not

**Author abstracts as the human-written arm.** The repo holds 2,305 harvested
reference abstracts, but only **20** match a queueable article with a
substantive abstract, and just 10 of those are already rated. Worse, an author
abstract is a *different genre*: written pre-publication, promotional in
intent, and never critical of its own methods. Comparing machine summaries to
author abstracts measures something other than what the paper claims. **Not a
substitute.**

**More ratings of machine summaries.** Tempting because it is the familiar
task, but it is the lowest-value human work available here. It refines an
estimate that is already strong and does nothing for the two real gaps.

**A forced-choice "which is human" task as the headline.** With 20 summaries it
can only detect accuracy above 0.611, so a near-chance result cannot be
reported as equivalence. Run it as a cheap secondary measure; do not build the
claim on it. Blinded quality rating on the Phase 1 rubric is strictly better at
this sample size.

---

## 5. The critical path

```
NOW
 |
 +-- commit the 20 human summaries .............. a commit        [blocks Phase 3]
 +-- email the 14 raters for demographics ....... one email       [blocks Phase 1 claim]
 +-- pre-register margins + analysis plan ....... a document      [blocks 2 and 3]
 |
 +-- RUN THE AI RATINGS ......................... zero human cost [all of Phase 2]
 |     6 models x 5 reps x 3 prompts x 198 articles
 |
 +-- build 25-30 negative controls .............. generation
 |
 +-- ONE HUMAN ROUND, 50 ratings ................ ~90 min x 7 people
 |     30 controls + 20 blinded human-written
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

**Human effort: ~90 minutes each from 7 existing raters, one 40-minute
adjudication sitting, 2 hours of theme coding, one email, and one commit.**
Everything else is compute and analysis.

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
- Blind raters score machine summaries no more than ~0.6 points below
  researcher-written ones (n = 1–3 authors, scope stated in the claim).
- Results hold across model families, repetitions and prompt phrasings.

Still out of reach regardless of effort: per-article quality scores
(α = 0.19), the Good-versus-Excellent distinction (AC1 = 0.184), and any claim
that LLM audits replace human judgment in general. The defensible
recommendation remains the hybrid — **AI audits everything, humans adjudicate
disagreements and a random audit sample.**

See [`LOW_DATA_STRATEGY.md`](LOW_DATA_STRATEGY.md) for why each of these is the
right move under the sample constraint, and [`METHOD.md`](METHOD.md) for the
full three-phase design.
