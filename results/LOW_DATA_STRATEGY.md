# Making strong claims without more human data

Written because the human rater pool is effectively closed: 14 raters, 154
reviews, 33 double-rated articles, and 20 human-written summaries by one
author. The sample sizes in `METHOD.md` §Phase 3 assumed a second recruitment
round. This document is what to do instead.

The short version: **the constraint is much less damaging than it looks,
because four of the five strongest available claims do not need more human
ratings at all.** What has to change is which claims are made, not how much
data backs them.

Every figure here is computed by `analysis/05_power_and_design.py` and
`analysis/06_lowdata_strategies.py`.

### Units used in this document

**"Rater-load" means one 20-article queue** — the batch the app assigns a new
rater (`QUEUE_INITIAL = 20`). It is a unit of *work*, not of people.

Measured from the real timestamps in `data/raw/summary_reviews.csv` (88
consecutive review gaps within a sitting, excluding breaks over an hour):

| | minutes per review |
| --- | --- |
| lower quartile | 7.2 |
| **median** | **12.6** |
| upper quartile | 21.1 |

So one rater-load ≈ **4.2 hours** of one person's time. All human-effort
estimates below are quoted in rater-loads and converted to hours at the
measured median.

---

## 1. The asymmetry that rescues Phase 2

This is the single most important fact in the low-data situation, and it is
easy to miss.

**Human-human agreement** requires two humans on the same article. Only
**33 articles** qualify, and that number cannot grow without new raters.

**AI-human agreement** requires one human and one AI on the same article. The
AI can rate everything. So the usable sample is **every human review that
exists: 154 comparisons across 113 articles.**

| comparison | usable n | CI half-width |
| --- | --- | --- |
| human vs human | 33 articles | ±0.122 |
| **AI vs human** | **154 reviews** | **±0.056** |
| AI vs human, rater-clustered (ICC 0.10) | 77 effective | ±0.080 |

**Phase 2 is not sample-limited.** It has a 4.7× larger sample than the
human-human baseline it is being compared against, and it needs zero new human
effort — only AI inference, which is free and repeatable.

The practical consequence: the precision bottleneck is the *human-human
ceiling*, not the AI estimate. So report the comparison in the direction that
respects that, and treat the ceiling's width as the honest limit on the
conclusion rather than pretending the AI estimate is equally uncertain.

---

## 2. Reframe from "agrees with truth" to "substitutes for a human"

The claim people reach for — "the AI agrees with human judgment" — implies a
ground truth that does not exist here. Human raters only agree with each other
81% of the time.

**The decision-relevant question is different and much more defensible: if you
replace one human rater with the AI, does the study's conclusion change?**

Leave-one-out on the existing data gives the benchmark directly. Hold out each
human verdict on a multi-rated article and ask whether the remaining human(s)
reproduce it:

> **A held-out human verdict is reproduced by the other humans 60 / 74 = 81.1%
> of the time.**

That is the bar. Not 95%, not 100% — **81%**. The AI is then held to the
standard of "as good as the human you would otherwise have recruited", which is:

- **achievable** — the taxonomy result already showed Qwen matching humans on
  7 of 8 facets
- **defensible** — no one can object that the AI should beat a standard humans
  themselves do not meet
- **free** — the human side is already collected; the AI side is inference

Report it as a substitution analysis: human-substitute accuracy 81.1%
(n = 74), AI-substitute accuracy X% (n = 154), with the difference and its
interval. If the AI lands inside the human band, the claim is "the AI is
interchangeable with an additional human rater on this task", which is exactly
the operational claim the project needs.

---

## 3. Negative controls: the cheapest statistical power available

Phase 1 could not measure whether raters detect bad summaries, because the
corpus contains almost none (6 of 154 ratings below acceptable, 3.9%). Seeded
corruptions fix that — and they are powerful out of all proportion to their
cost, for three reasons.

**You set the sample size yourself.** No recruitment. Injecting controls is a
generation task.

**The effects are enormous.** A summary of the wrong article, or one with a
fabricated finding, should score 1–2 against 4.4 for clean summaries — a gap of
over 2 points where sd ≈ 0.8, so Cohen's *d* > 2.5. Required n per arm:

| effect size | n per arm |
| --- | --- |
| d = 1.0 | 13 |
| d = 1.5 | 6 |
| d = 2.0 | 4 |
| d = 2.5 | 2 |

**15–20 controls is enough to establish whether a rater detects corruption at
all.** That is a positive, high-powered finding from almost no data — the
opposite of the Phase 3 equivalence problem.

**Detection is a within-rater contrast.** The same rater sees clean and
corrupted items, so each rater is their own control and between-rater leniency
(the 0.88-point spread that wrecks the per-article score) cancels out entirely.

And the AI side scales for free:

- 30 controls × 1 human rating each = **30 human ratings** (~1.5 rater-loads)
- 30 controls × 6 models × 5 repetitions = **900 AI ratings**, zero cost

For precision on a sensitivity *estimate* rather than just detection:

| half-width | controls needed |
| --- | --- |
| ±0.20 | 16 |
| ±0.15 | 28 |
| ±0.10 | 62 |

**Recommendation: 25–30 controls.** Enough for a confident detection claim and
a usable sensitivity estimate, at about one and a half rater-loads of human
effort.

---

## 4. Phase 3 with the 20 summaries that already exist

Two changes make 20 summaries carry a real claim.

### Stop asking "which is human"

A forced-choice detection task is the expensive design, because equivalence to
chance needs large n. With 20 summaries × 15 raters and an ICC correction, the
effective n is 125, which can only detect accuracy down to **0.611**. A result
of 54% would have to be reported as "not significantly above chance, 95% CI
[45%, 63%]" — honest, but the interval fails to exclude a real effect.

### Ask for blinded quality ratings instead

Mix the 20 human-written summaries in among the machine ones and have raters
score them on the **Phase 1 rubric, blind to origin**. This is strictly better
with a small sample:

1. It uses the instrument already validated in Phase 1 (AC1 = 0.757), rather
   than a new task with unknown properties.
2. It asks about **quality**, which is what the paper actually cares about,
   rather than **detectability**, which is a proxy.
3. It has far more power, because the ordinal score carries more information
   than a binary guess.

Power on the ordinal comparison at n = 20 per arm:

| detectable gap | n per arm |
| --- | --- |
| d = 0.5 (~0.4 points) | 50 |
| **d = 0.8 (~0.6 points)** | **20** |
| d = 1.0 (~0.8 points) | 13 |

So 20 per arm supports: **"no quality difference larger than ~0.6 points was
detectable between machine-written and researcher-written summaries."** That is
bounded, honest, and useful — and it is a statement about the thing that
matters.

Run the forced-choice task too, since it is nearly free once summaries are in
the app, but report it as **secondary and directional** ("detection did not
exceed chance") rather than as an equivalence claim the sample cannot support.

### The single-author confound still applies

20 summaries by one author tests the model against *that author*. With no new
authors available, the honest move is to **scope the claim in the sentence that
states it**: "indistinguishable in rated quality from summaries written by an
experienced games-and-libraries researcher (n = 1 author, 20 summaries)". That
is a weaker claim than the generalised one, but it is true, and a reviewer will
accept a narrow true claim over a broad unsupported one.

A cheap partial mitigation: ask **two colleagues for three summaries each**.
Six summaries from two extra authors will not support an author random effect,
but it does let you report that the result holds in the same direction for
three authors, which blunts the obvious objection at almost no cost.

---

## 5. Bayesian reporting: a stronger statement from identical data

Frequentist intervals on small samples produce "we could not rule out" phrasing
that reads as failure. The same data under a Bayesian posterior produces a
direct positive probability statement.

**Phase 1 acceptability** (137 of 154 ratings were 4+), uniform Beta(1,1)
prior, giving a Beta(138, 18) posterior:

| claim | posterior probability |
| --- | --- |
| true acceptability rate > 75% | **1.000** |
| true acceptability rate > 80% | **0.998** |
| true acceptability rate > 85% | **0.906** |

"There is a 99.8% posterior probability that more than 80% of machine summaries
are acceptable to this rater population" is a strong, defensible, *positive*
claim — from exactly the data that yields an uncomfortably wide frequentist
interval.

**Phase 3 detection**, illustrated at 65 of 125 effective trials (52%):

| claim | posterior probability |
| --- | --- |
| accuracy within ±15 pts of chance | 0.999 |
| accuracy within ±10 pts of chance | 0.963 |
| accuracy within ±5 pts of chance | 0.694 |

A frequentist TOST at a ±10-point margin would fail to reject with this sample.
The Bayesian statement — "P(detection accuracy within 10 points of chance) =
0.96" — is a positive equivalence-style claim the sample *can* support.

This is not a trick, and it should not be presented as one: state the prior,
report the posterior, and show sensitivity to a sceptical prior. But it is the
correct inferential tool for small-sample equivalence, and switching to it costs
nothing but the analysis code.

---

## 6. Multiply AI observations instead of human ones

Everything on the AI side is repeatable at no marginal cost, and several
genuinely strong claims live entirely there:

- **Self-consistency.** 5+ runs per article per model. A model that disagrees
  with itself cannot be an instrument, and intra-model AC1 is its own
  reliability ceiling. Pure compute.
- **Cross-model agreement.** With 6 models you get 15 pairwise agreements. If
  models from different families converge on the same verdicts, that is
  evidence the judgment is about the summary rather than about one model's
  quirks — and it needs no humans.
- **Ensemble against the human ceiling.** A majority vote of k models is likely
  the actual production recommendation, and its agreement with humans can be
  estimated on all 154 reviews.
- **Prompt robustness.** 3+ phrasings per model. If coefficients move with
  wording, that is a finding about measurement, not about the corpus.
- **Ablations.** Rate summaries with the source text withheld. A model that
  scores the same without the source is not checking fidelity — a sharp,
  cheap, purely computational result.

---

## 7. Strengthen the existing data rather than adding to it

Three things cost analysis time only:

**Adjudicate the disagreements.** On the primary set, 4 double-rated articles
have a spread of ≥2 points (7 including the flagged reviews). Resolving those
few by discussion both improves the reference standard and documents *why*
raters diverged. That is ~40 minutes of conversation, not a recruitment round.

**Double-code the comment themes.** All 73 notes were themed by one reader, so
that layer currently carries no reliability estimate — the only part of the
analysis with an unmeasured error term. A second coder on 73 short notes is a
couple of hours and closes a real hole.

**Report the rater-stratified result once demographics exist.** Collecting role
and institution from 14 existing raters is one email, not a study, and it
converts "154 reviews" into "acceptable to practising librarians and to LIS
researchers" — the population claim the paper needs.

---

## 8. Recommended plan under the real constraint

Ordered by claim strength per unit of human effort:

| # | action | human cost | what it buys |
| --- | --- | --- | --- |
| 1 | Rater demographics from the existing 14 | one email | makes Phase 1's population claim true |
| 2 | AI ratings on all 198 articles, 6 models × 5 reps × 3 prompts | **zero** | Phase 2 at n = 154, self-consistency, cross-model, ensemble |
| 3 | Substitution analysis vs the 81.1% human benchmark | **zero** | the defensible replacement claim |
| 4 | Bayesian posteriors for all headline claims | **zero** | positive statements instead of wide intervals |
| 5 | 25–30 seeded negative controls | 30 ratings (1.5 loads) | sensitivity, the one high-powered finding |
| 6 | Blinded quality rating of the existing 20 human summaries | 20 ratings (1.0 load) | bounded Phase 3 quality claim |
| 7 | Adjudicate the high-spread articles | ~40 min, one sitting | better reference standard |
| 8 | Second coder on the 73 comment notes | ~2 hours | closes the unmeasured error term |
| 9 | 3 summaries each from 2 more authors | 6 summaries | blunts the single-author objection |

### What "about 2.5 rater-loads plus a meeting" means concretely

Items 5 and 6 are the only ones needing new human *ratings*: 30 + 20 = **50
ratings**, which is 2.5 × the 20-article queue — hence "2.5 rater-loads", or
**10.5 hours if one person did all of it**.

It should not be one person. Item 6 needs several raters per summary anyway,
and spreading item 5 guards against one rater's idiosyncrasy. Across the
**7 raters who already contributed 10+ reviews each** in the primary set:

| spread across | ratings each | time each |
| --- | --- | --- |
| 5 raters | 10 | ~126 min |
| **7 raters** | **7** | **~90 min** |
| 10 raters | 5 | ~63 min |

**So the real ask is roughly 90 minutes from each of the seven people who
already did the work** — about a third of the 20-article queue they completed
the first time.

"A meeting" is item 7. On the primary set, **4 articles** have a rater spread
of ≥2 points (7 if the flagged reviews are included). Talking those through at
~10 minutes each is **about 40 minutes with two or three people** — one
sitting, not a work package.

Items 1–4 are free, and item 2 is where the statistical weight actually comes
from.

### What this plan can claim

- More than 80% of machine summaries are acceptable to librarians and LIS
  researchers, with 99.8% posterior probability.
- LLM audits reproduce held-out human verdicts about as often as other humans do
  (81.1% benchmark), on 154 paired comparisons.
- Both human and machine raters detect seeded corruptions at measured
  sensitivity, so the acceptability judgment reflects quality rather than
  acquiescence.
- Blind raters score machine summaries no more than ~0.6 points below those
  written by an experienced researcher.
- Results are stable across 6 model families, 5 repetitions and 3 prompt
  phrasings.

### What it still cannot claim

- Per-article quality scores (α = 0.19, unchanged by any of this).
- The Good-versus-Excellent distinction (AC1 = 0.184).
- Generalisation beyond one human author in Phase 3.
- That LLM audits replace human judgment in general — the supported
  recommendation remains the hybrid: **AI audits everything, humans adjudicate
  disagreements and a random audit sample.**

The strongest honest framing available without more data:

> Machine-generated summaries of this literature are acceptable to librarians
> at a high rate; an LLM auditor reproduces human acceptability verdicts as
> reliably as a second human rater would; and blinded raters do not score them
> meaningfully below researcher-written summaries. We therefore recommend AI
> audit with human adjudication, not AI replacement.
