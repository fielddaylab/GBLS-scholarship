# Method: a three-phase validation of machine-generated literature summaries

This document is the study design, written to be read before the results. It
states what each phase claims, what evidence licenses that claim, and where a
phase cannot carry the weight people will want to put on it.

Status at time of writing (2026-12-08):

| phase | what it does | status |
| --- | --- | --- |
| **1** | Machine writes summaries; librarians rate them | **complete** — `results/README.md` |
| **2** | LLM raters audit the same summaries; test agreement with humans | **designed, not run** |
| **3** | Humans write summaries; test whether anyone can tell which is which | **designed, 20 of ~40 written** |

The phases are deliberately ordered so that each one's claim depends only on
evidence already established by the phase before it. Phase 2 cannot be
interpreted without Phase 1's human ceiling; Phase 3 cannot be interpreted
without Phase 1's rubric reliability.

---

## Phase 1 — machine summaries, human review

**Claim.** Machine-generated summaries of games-in-libraries scholarship are of
acceptable quality to librarians and library scientists.

**What was done.** 198 corpus articles summarised by **`Qwen3-14B-AWQ`**, then
rated in a purpose-built web app on a five-point ordinal
rubric (Unusable / Poor / Adequate / Good / Excellent) plus three 1–5
dimensions. Articles were assigned to raters by uniform random sampling without
replacement, 20 per rater to start and 5 per top-up. 154 usable reviews from
14 raters over 113 articles.

**Generator provenance — read this before citing any result.** Every one of the
113 rated articles was summarised by **`Qwen3-14B-AWQ`**, verified from the
`Coded_By` field of `1_coded_gbls_corpus_articles/*.md`. No other model
contributed a single rated summary. `qwen4-35b-a3b-w4a16` was first used on
**2026-12-08**, after this data collection closed, and **zero of its 109
summaries have ever been rated by a human.** Earlier drafts of this document
attributed the rated corpus to qwen4-35b and qwen3.7b; both were wrong.

The consequence is a hard scope limit: **every human-derived finding here
describes Qwen3-14B-AWQ output and nothing else.** It does not transfer to
qwen4-35b, to the Opus-revised summaries, or to any future generator without
new human ratings on that generator's output.

**Result.** Mean 4.44 / 5; 89% of ratings Good or Excellent; zero Unusable.
Raters agree substantially on the acceptable/not distinction (Gwet's
AC1 = 0.757) and not at all on Good versus Excellent (AC1 = 0.184).

**What this phase establishes for later phases:**

1. **The human ceiling.** AC1 = 0.757 on acceptability is the target Phase 2
   must match. An LLM rater cannot be asked to agree with humans better than
   humans agree with each other.
2. **The only usable scale.** Validation can only happen where humans are
   themselves reliable: the two-level acceptable (4–5) versus not (1–3) cut.
   The raw 1–5 (α = 0.19) and the 4-vs-5 boundary (AC1 = 0.184) are not
   measurable quantities in this instrument.
3. **A known failure mode to test against.** The dominant defect is
   fabrication — imposing a Purpose / Methods / Findings / Implications
   scaffold on sources that have none (n = 14, p = 0.007) — and it concentrates
   on non-scholarly genres (4.60 vs 4.18, p = 0.0018).

**Known limits.** Only 33 of 198 articles are double-rated, so every interval
is wide. Assignment was random but completion was not, and the double-rated
subset is ~16 points less scholarly than the unrated remainder, so the
coefficients are a floor measured on the harder end of the corpus. **No rater
demographics were collected** — see the blocker below.

### Blocker on Phase 1's own claim

The claim names "librarians and library scientists", but
`organizational_affiliation` is empty for all 14 raters. The only available
proxy is email domain: one each at `dpi.wi.gov`, `wisc.edu`, `neiu.edu`,
`appstate.edu`, `uw.edu`, `northbrook.info`, three at `foundry10.org`, and
**five at `gmail.com`**. The statistics are sound; the population claim is
undocumented.

Collect before the next round of data, as a one-time form:

- role — academic / public / school librarian, LIS faculty, LIS student, game
  studies researcher, other
- institution type and name
- years in role
- self-rated familiarity with the games-in-libraries literature
- whether the rater read the full source or skimmed (a covariate, not a
  disqualifier — the `rater_effort_limits` theme shows this varies)

Then report acceptability **by rater stratum**. "Acceptable to practising
librarians (n = X) and to LIS researchers (n = Y)" is a far stronger claim than
an undifferentiated pool, and it is the difference between a publishable
population claim and an anecdote about 14 people.

---

## Phase 2 — LLM raters, validated against humans

**Claim.** LLM quality audits agree with human raters closely enough to be used
in place of human review going forward.

This is an **equivalence claim**, not a correlation claim, and equivalence
requires a margin fixed in advance. "We found AC1 = 0.71, which is close to the
human 0.757" is not a result; it is a number with a hopeful adjective attached.

### The trap that would invalidate this phase

**89% of human ratings are 4 or 5. A model that always answers "4" achieves
~89% raw agreement with humans and a respectable-looking AC1 while having no
ability to judge anything.** Every agreement figure must be reported alongside
four trivial comparators:

| baseline | what it does | raw agreement with humans |
| --- | --- | --- |
| constant acceptable | always "4+" | **86%** |
| constant not-acceptable | always "≤3" | 14% |
| base-rate random | samples the observed 89/11 marginal | **88%** |
| genre-only | majority class by `Source_Type`, never reads the summary | **86%** |

Those are measured, not hypothetical — `analysis/05_power_and_design.py`
computes them against the real human ratings.

Two consequences, and the second is the important one:

1. **A model scoring 86% agreement has demonstrated nothing.** Any headline
   agreement figure must be reported next to these rows.
2. **The genre-only baseline collapses into the constant baseline on this
   corpus.** Because the acceptable class dominates within *both* genres,
   "majority class by genre" just predicts "acceptable" everywhere and scores
   the same 86%. So this corpus cannot distinguish a model that reads summaries
   from one that reads only metadata — there is no bad-summary variance for
   either to track. Raw agreement is structurally uninformative here, which is
   why the negative controls below are not a refinement but a **precondition**
   for Phase 2 meaning anything at all.

Only **6 of 154 ratings (3.9%) are below acceptable.** That is the entire
signal available for a rater to detect, and it is why agreement must be
supplemented with sensitivity on known-bad items.

### Seeded negative controls

Phase 1's corpus contains almost no bad summaries: 0 Unusable and 6 Poor out of
154 ratings. **A rater that cannot detect badness is statistically
indistinguishable from a good rater on this corpus**, which means agreement
alone cannot validate anything.

Inject 20–30 deliberately corrupted summaries, blind to human and LLM raters
alike:

| corruption | what it tests |
| --- | --- |
| truncation — summarise page 1 only | detection of missing content |
| entity swap — alter author names, institutions, numbers | factual checking |
| fabricated finding — append a plausible absent result | hallucination detection |
| genre inflation — force the scaffold onto a link list | **the observed real failure mode** |
| wrong article — a summary of a different paper | gross mismatch detection |
| abstract-only — summarise from the abstract alone | shallow-source detection |

Then report **sensitivity on known-bad** for every rater, human and machine.
This converts the question from "do they agree?" into "can they detect?", and
it is the single highest-value addition to the whole design. It also yields the
only clean estimate of *human* sensitivity — which is the real ceiling Phase 2
must match, and which Phase 1 could not measure because no bad summaries
existed to detect.

### Avoiding circularity

If the model family that wrote the summaries also audits them, agreement is
confounded with self-preference, a documented LLM-as-judge bias.

- Auditing models must be **disjoint from the generators** (`qwen4-35b-a3b-w4a16`,
  `qwen3.7b`) — use Claude, GPT, Gemini, Llama.
- Include one generator-family auditor **as a measured bias condition**, not as
  a headline result, and report the self-preference delta explicitly.
- Blind auditors to generator identity, and do not disclose that the summaries
  are machine-written.

### Required analysis

1. **Pre-register the equivalence margin** before looking at any data — e.g.
   AI-human AC1 within 0.10 of human-human, with the lower CI bound above 0.60.
2. **Compute on the same articles**, so human-human and AI-human agreement come
   from one overlap set and the comparison is paired.
3. **Stratify by genre.** A model could match humans overall while failing on
   non-scholarly sources, which is exactly where the quality problems are. If
   equivalence does not hold in both strata, the claim is scoped to scholarly
   sources.
4. **Self-consistency: ≥5 runs per article per model** at the intended
   temperature. A model that disagrees with itself cannot be a measurement
   instrument; intra-model AC1 is its own reliability ceiling. This is cheap and
   is the fastest way to disqualify a candidate.
5. **Prompt robustness** across ≥3 phrasings. If the coefficient moves with
   wording, the finding is about the prompt.
6. **Never pool models.** Report per-model, and report an ensemble (majority
   vote of k models) separately — the ensemble is the likely recommendation.
7. **Two-level scale only**, per Phase 1.

### Precedent already in hand

The taxonomy side of Phase 1 ran this comparison for *coding* rather than
rating, and it worked: `qwen3.7b` matched human-human α_set on 7 of 8 facets
and **improved** it on `Primary_Methodology` (0.501 → 0.555), while collapsing
on `Audience` (0.262 → 0.043) because it defaults to `general_public`. That
result is the strongest prior for Phase 2 and it also sets the reporting
discipline: per-facet, per-model, with the failures named.

---

## Phase 3 — human-written summaries as the comparison condition

> **Constraint added after this section was written:** no further human
> recruitment is available, so the 40-summary / 5-author design below is not
> reachable. See [`LOW_DATA_STRATEGY.md`](LOW_DATA_STRATEGY.md) §4 for the
> version that works with the existing 20 summaries — the short answer is to
> replace the forced-choice detection task with blinded quality rating on the
> already-validated Phase 1 rubric.

**Claim, as initially framed.** Neither humans nor machines can distinguish
summaries written by `qwen3.7b` — an old, small model — from summaries written
by a researcher.

### Why that framing cannot be claimed as stated

"Could not distinguish" is a **null result**. Failing to reject the null is not
evidence of equivalence; it is equally consistent with "there is no difference"
and "the study was too small to find one." As written, the claim is
unfalsifiable in the direction it wants to go.

Two defensible reframings, both requiring a margin fixed in advance:

**(A) Equivalence to chance on detection.** Forced-choice: a rater sees a
human-written and a machine-written summary and picks which is human. The claim
is that accuracy's confidence interval falls entirely inside
[0.5 − M, 0.5 + M]. This is a *positive* claim about indistinguishability and
is the one that matches David's intent.

**(B) Non-inferiority on quality.** Rate both conditions on the Phase 1
two-level scale; claim that machine acceptability is not worse than
human-written by more than M. One-sided, directional, and substantially cheaper
than two-sided equivalence.

Run both. They answer different questions — (A) is about style and surface
plausibility, (B) is about usefulness — and a strong paper reports both.

### How many human-written summaries are needed

**For design B (quality non-inferiority)**, n per arm at 80% power, assuming the
observed 89% acceptability:

| margin | summaries per arm |
| --- | --- |
| ±5 pts | 486 |
| ±7.5 pts | 216 |
| ±10 pts | 122 |
| ±15 pts | 54 |
| ±20 pts | 31 |

A ±10-point margin needs 122 human-written summaries, which is not realistic.
**Design B is therefore the weaker arm** and should be reported with an honest
margin (±15 to ±20) rather than oversold.

**For design A (forced-choice detection)**, the unit is *trials*, not
summaries — one summary can be judged by many raters. This is what makes
Phase 3 affordable:

| human summaries | raters | trials | effective n | margin |
| --- | --- | --- | --- | --- |
| 20 | 15 | 300 | 125 | ±0.111 |
| 20 | 25 | 500 | 147 | ±0.103 |
| 30 | 15 | 450 | 187 | ±0.091 |
| **40** | **15** | **600** | **250** | **±0.079** |
| 60 | 15 | 900 | 375 | ±0.064 |

(Trials sharing a summary are correlated; the effective-n column applies a
design effect at intra-summary ICC = 0.10. Without that correction 20 × 15
would appear to buy ±0.072, which would be optimistic by half.)

**Answer: 40 human-written summaries, judged by ~15 raters.** That supports a
detection claim with a ±0.08 margin, which is a defensible "indistinguishable
from chance". Twenty summaries only reaches ±0.11, which is a weak equivalence
margin for a headline claim.

### The confound that matters more than the sample size

**20 summaries all written by one person tests whether raters can distinguish
`qwen3.7b` from David Gagnon — not from "a researcher."** Author is completely
confounded with condition, so a null result is ambiguous between "the model
writes like researchers" and "the model happens to write like this one
researcher."

| authors | each writes | total | verdict |
| --- | --- | --- | --- |
| 1 | 20 | 20 | **confounded — cannot generalise** |
| 3 | 10 | 30 | minimum viable |
| **4–5** | **8–10** | **40** | **comfortable** |

Author must enter the analysis as a **random effect**, so between-author
variance is separated from the condition effect. Otherwise one unusually
machine-like or unusually distinctive writer drives the whole result.

**Cheapest path to 40 from 5 authors:** David's 20 already exist. Ask four of
the 14 existing Phase 1 raters for 10 each. They already know the corpus and
the rubric, which removes the training cost and keeps the writing standard
comparable. That clears the confound and roughly doubles detection power.

### Which articles the human authors should write about

Genre mix of the candidate pools (`analysis/05_power_and_design.py`):

| pool | n | scholarly |
| --- | --- | --- |
| current double-rated | 33 | 58% |
| single-rated | 80 | 66% |
| unrated | 85 | 80% |

Draw the Phase 3 articles so the human-written set matches the **corpus** mix
rather than the convenience mix, and deliberately include non-scholarly sources.
Phase 1 showed the machine is weakest exactly there (4.18 vs 4.60), so a Phase 3
set drawn only from journal articles would test the model where it is strongest
and overstate indistinguishability.

### Additional Phase 3 requirements

- **Machine judges too.** Run the Phase 2 models on the same forced-choice task.
  "Machines also cannot tell" is a second, independent arm of the same claim and
  costs only compute.
- **Blind and counterbalance.** No rater may see both conditions for the same
  article. Randomise presentation order and which condition appears first.
- **Match the writing brief exactly.** Human authors must get the same
  instructions, length target, and structure guidance the model received, or the
  comparison measures brief compliance rather than writing ability.
- **Pre-register `qwen3.7b` as the generator.** The claim is specifically about
  an old, small model, which makes it *stronger* than a frontier-model result —
  but only if the generator is fixed in advance rather than selected post hoc
  from whichever model performed best.
- **Collect rater confidence** per trial. Near-chance accuracy paired with high
  confidence is a more interesting finding than near-chance accuracy with low
  confidence: it means raters believe they can tell and cannot.

---

## What the three phases together do and do not support

**Supported, with the additions above:**

- Machine summaries are rated acceptable by librarians at a rate that human
  raters agree on (Phase 1 + demographics).
- LLM audits reproduce human acceptability judgments at human-level agreement,
  beat trivial baselines, and detect seeded defects at human-level sensitivity
  (Phase 2).
- Neither human nor machine judges distinguish small-model summaries from
  researcher-written ones at better than chance, within a pre-registered margin
  (Phase 3).

**Not supported, however the data falls:**

- That LLM audits replace human judgment of summary quality *in general*. The
  result is bounded by this corpus, this rubric, this generator, and this rater
  pool.
- That machine summaries are *as good as* researcher-written ones. Phase 3 at a
  realistic sample size supports non-inferiority within a stated margin, not
  equality.
- Anything about the 4-vs-5 distinction, or about per-article scores.

**The honest operational recommendation** that all three phases do support is a
**hybrid pipeline**: LLM audits everything; humans adjudicate the
disagreement set and a random audit sample. That is also exactly what the
Phase 1 taxonomy result supports, which makes it one consistent finding rather
than three separate ones.

---

## Dependency order

Phase 2 and Phase 3 share the human round, so they should be run together:

1. **Collect rater demographics.** Blocks Phase 1's population claim. One form.
2. **Pre-register margins and the analysis plan** for Phases 2 and 3 before
   collecting a single new rating.
3. **Build the negative-control set** (20–30 corrupted summaries) and commission
   **20 more human-written summaries** from 4 additional authors.
4. **Run one human round, ~90–100 reviews.** Targets the 80 single-rated
   articles to take the double-rated count from 33 to ~100 (CI ±0.20 → ±0.11),
   genre-stratified to fix the selection bias, with the negative controls and
   the forced-choice trials folded into the same queues.
5. **Run the LLM round** — 4–6 disjoint model families × 5 repetitions × 3
   prompt variants, over all 198 articles plus controls plus forced-choice
   trials. Fully automatable.
6. **Analyse**, reporting per-model figures, all four baselines, self-consistency,
   negative-control sensitivity, genre-stratified equivalence, and the
   self-preference delta.

The human round is the only expensive step, and it is far smaller than a
re-run: roughly five rater-loads of 20 reviews each. Everything else is compute.
