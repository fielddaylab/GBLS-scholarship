# Reviewer study results

**A QUALITY CHECK THE HUMAN REVIEW DISCOVERED:**
[`QUALITY_CHECK_DISCOVERY.md`](QUALITY_CHECK_DISCOVERY.md) — the reviewers'
free-text comments, not any metric, surfaced 11 summaries fabricated from
unreadable PDF bytes. The AI audit had scored nine of them 5.0. Includes the
replication showing that prompt instructions do not reliably prevent this, and
what changed in the pipeline as a result.

**LIMITATIONS AND FUTURE WORK:**
[`LIMITATIONS_AND_FUTURE_WORK.md`](LIMITATIONS_AND_FUTURE_WORK.md) — nine
limitations and six future directions. The construct-validity problem (the
rubric measures one factor, and the construct raters actually use is
fitness-for-purpose rather than summary quality) is recorded here as a
limitation and future work rather than a blocker: the two-lens rubric and a
further round of human review are the primary recommendation.

**JUDGE VALIDATION — the overnight result:**
[`JUDGE_SWEEP.md`](JUDGE_SWEEP.md) and
[`FEWSHOT_SCALING.md`](FEWSHOT_SCALING.md). 5,989 calls, five models, three
families, four framings, thresholds tuned out-of-sample. **No LLM judge beat a
screen that reads only the source's genre.** The judges perceive the defects
and disagree with humans about severity.

**INTAKE POLICY (new, effective 2026-12-09):**
[`INTAKE_POLICY.md`](INTAKE_POLICY.md) — no document is summarised until its
extracted text passes `analysis/15_check_source_texts.py`. 11 of 336 published
summaries were invented from unreadable PDF bytes, and the summary-level AI
audit missed 10 of them.

**ROUND 3 PROMPT:** `prompt_library/extract_one_article_round3.md` — genre-aware
generation. Every change answers a defect human reviewers named, with a measured
effect size, and all are floor-raising (they remove ways of being wrong rather
than asking for more content).

**GENERATOR CHOICE: [`GENERATOR_DECISION.md`](GENERATOR_DECISION.md)** — why
Qwen3-14B-AWQ stays the generator until a human round or a validated judge
exists, and why the acceptance rate is conditional on corpus genre mix as well
as on the model.

**WHAT TO DO NEXT: [`NEXT_STEPS_2026-12-09.md`](NEXT_STEPS_2026-12-09.md)** —
ordered by dependency: what can start today, the one decision that gates
everything else, and what is already settled.

**START HERE: [`STATUS_SUMMARY.md`](STATUS_SUMMARY.md)** — four answers in one
place: can the Qwen3 summaries be trusted, is there a working AI stand-in for
human review, can the rater comments be used as data, and what models to use
for new articles.

## Model provenance — read before citing anything here

| what | model | human-rated? |
| --- | --- | --- |
| the **113 rated summaries** | **`Qwen3-14B-AWQ`** | yes — 154 reviews, 14 raters |
| 109 newer summaries (2026-12-08) | `qwen4-35b-a3b-w4a16` | **no — zero human ratings** |
| the paired arm's revised side | `claude-opus-5` | no |
| the 227 taxonomy codings | `Qwen3.7b` (`AI_QWEN37B`) | compared against humans |
| the 5,880 audit ratings | `deepseek-v4.1-flash-1017` | n/a — it is the judge |

**Every human-derived finding in this directory describes `Qwen3-14B-AWQ`
output.** `qwen4-35b-a3b-w4a16` was first used on 2026-12-08, after data
collection closed. Phrasing a result as "machine summaries are acceptable"
generalises across generators and is **not supported** — name the model.

Verified from the `Coded_By` field of `1_coded_gbls_corpus_articles/*.md`;
reproduce with `python3 analysis/11_model_provenance.py`.


How the online ratings of summary quality and taxonomy coding turned out.

**The study design is in [`METHOD.md`](METHOD.md)** — three phases, what each
one can and cannot claim, and the sample sizes each claim requires. Read that
first if you want the shape of the argument; read this file for Phase 1's
findings.

**The human rater pool is closed.** `METHOD.md` sizes a second recruitment
round that is not going to happen;
[`LOW_DATA_STRATEGY.md`](LOW_DATA_STRATEGY.md) is what to do instead — five
routes to a defensible claim, four of which need no new human ratings.

**Can the summaries be trusted? Can a synthesis built on them be?**
[`TRUST_AND_SYNTHESIS.md`](TRUST_AND_SYNTHESIS.md) — the two questions have
different answers, and the synthesis layer currently has no validity evidence
at all.

**Which model for what?** [`MODEL_STRATEGY.md`](MODEL_STRATEGY.md) — the
four jobs (writing summaries, auditing them, scaling to the exhaustive corpus,
and the RAG interface) and the measured basis for each choice.

**AI rating run in progress** (started 2026-12-09) —
[`AI_RUN_LOG.md`](AI_RUN_LOG.md) records the auditors, the configuration, and
the two upstream quirks that had to be handled.

**Which model goes where?** [`MODEL_ROLES.md`](MODEL_ROLES.md) separates the
generator role (historical, fixed) from the auditor role (your choice), and
shows which auditors are disjoint from which arm. Read it before running the
AI round.

**Starting from here?** [`NEXT_STEPS.md`](NEXT_STEPS.md) is the checklist:
what exists today, what has to be collected, and what the whole remaining
plan costs (about 90 minutes each from seven existing raters, plus compute).

Reproduce everything here from the committed raw export:

```sh
cd analysis
python3 00_clean_data.py                  # data/raw -> data/clean + exclusions ledger
python3 01_summary_quality_reliability.py
python3 02_taxonomy_reliability.py
python3 03_comment_themes.py
python3 04_sampling_and_coverage.py
python3 05_power_and_design.py            # sample sizes for phases 2 and 3
python3 06_lowdata_strategies.py          # claims available with no new human data
```

**Dataset.** 189 summary reviews and 414 codings exported from production
2026-12-08 (`data/raw/`). Cleaning removes 40 instrument-test rows and flags 13
confounded reviews, leaving a primary analysis set of **154 human reviews from
14 raters over 113 articles**, plus 167 human codings and 227 AI codings. Every
exclusion is itemised in `data/clean/exclusions.csv`.

**Headline.** The summary pipeline works: 89% of ratings are Good or Excellent
and raters agree substantially (AC1 = 0.76) that a summary clears the
acceptability bar. But the 1–5 score is not reliable per article (α = 0.19),
agreement is concentrated at the bottom of the scale and absent at the top
(AC1 = 0.18 for Good vs Excellent), and the largest driver of a low score is
**source genre, not summary skill**. The taxonomy divides cleanly: four facets
are usable with adjudication, two are not usable at all.

---

## 0. Executive summary

### The human verdict on the machine summaries

154 reviews from 14 librarians and researchers across 113 articles. Mean
**4.44 / 5**, median 5. The distribution matters more than the mean:

| | Unusable | Poor | Adequate | Good | Excellent |
| --- | --- | --- | --- | --- | --- |
| n | **0** | 6 | 11 | 47 | 90 |
| share | 0% | 3.9% | 7.1% | 30.5% | 58.4% |

**The pipeline produces summaries that librarians consider usable, and that
result is solid.** It is the one claim in this report that survives every
robustness check, because it is a statement about an aggregate rate rather than
about any individual score. Not one article in the double-rated set drew an
"Unusable" from any rater.

### What can be trusted

| claim | evidence | status |
| --- | --- | --- |
| 89% of summaries are acceptable (4–5) | AC1 = 0.757, CI [0.53, 0.91] | **trustworthy** |
| Nothing in the corpus is unusable | AC1 = 1.000 at the 1-vs-2+ cut | **trustworthy** |
| Non-scholarly sources summarise worse | 4.60 vs 4.18, p = 0.0018; corroborated by note rate 29% vs 55% | **trustworthy** |
| Fabrication is punished more than omission | 3.41 vs 4.22, p = 0.0174 | **trustworthy** |
| The AI coder matches humans on 7 of 8 facets | α_set inside the human range | **trustworthy** |
| Any individual article's score | α = 0.19; ~half the variance is the rater | **not trustworthy** |
| Good (4) vs Excellent (5) | AC1 = 0.184, CI crosses zero | **not trustworthy** |
| accuracy / coverage / clarity as separate constructs | r = 0.78–0.81; coverage α = −0.096 | **not trustworthy** |
| Audience, Intended_Outcome facets | α = 0.26, 0.30 | **not trustworthy** |

The single most important caveat: rater means run from **4.00 (R08) to 4.88
(R10)**. The same summary handed to those two raters would be expected to
differ by nearly a full point on identity of rater alone. Any sentence of the
form "article X received a 4.2" is not defensible.

### Which scales are reliable

Reliability lives at the bottom of the scale and dies at the top:

| cut | Gwet AC1 | usable? |
| --- | --- | --- |
| 1 vs 2+ | **1.000** | yes |
| ≤2 vs 3+ | **0.894** | yes |
| ≤3 vs 4+ (acceptable vs not) | **0.757** | **yes — use this** |
| ≤4 vs 5 (good vs excellent) | **0.184** | no |

**Use two levels: acceptable (4–5) versus not (1–3).** The three-level
not-acceptable / acceptable / excellent scheme scores AC1 = 0.284 and fails,
because it splits precisely at the unreliable boundary — and that split
produces the largest single disagreement cell, 33% of all rater pairs. Reaching
a conventional 0.70 on the raw 1–5 scale would require roughly **12 raters per
article**.

For triage tiers, derive them from *agreement* rather than from the mean: all
raters ≥4, all raters ≤3, and disagreed-needs-adjudication.

### What was removed, and why

53 exclusions, every one itemised in `data/clean/exclusions.csv`:

| what | n | mean score | why |
| --- | --- | --- | --- |
| instrument tests | 40 | — | the project lead's own rows from building the tool; confirmed not data |
| rater could not judge | 9 | 2.78 | truncated PDF, unreadable language, substance in unwatched linked media |
| rater not independent | 4 | 4.50 | rater authored or is a domain expert on the source |
| citation-metadata complaints | 6 | 3.83 | **kept** — out of scope, but the rater still judged the summary |

The nine could-not-judge reviews are the important ones: they score a **broken
input**, not a summary. One scored a 1 while writing *"The tool did a great job
of summarizing the first page, but it's obvious that much of the article is
missing."* The six citation-metadata reviews were kept because all six come
from a single rater, so dropping them would skew the rater mix worse than the
confound does. Full reasoning in §9.

Nothing is deleted from `data/raw/`; the 13 confounded rows are flagged, and
`load_reviews(include_flagged=True)` restores them. Excluding them shifts the
mean +0.09 and moves every coefficient slightly more conservative.

### How to make the summaries better

1. **Make the Purpose / Methods / Findings / Implications scaffold conditional
   on source type.** Highest-value change available, and it fixes two findings
   at once: the genre gap (§8) and the fabrication penalty (§7) are the same
   defect from different angles. A structured-abstract template cannot
   represent a link list or a news report, so it invents the missing parts.
2. **Forbid a library-application sentence where the source makes none.**
   Reviewers caught this repeatedly on pure game-studies theory papers.
3. **Tune toward restraint over coverage.** Raters forgive incompleteness and
   punish invention, so trading recall for precision is a net win here.
4. **Gate corpus intake** on PDF completeness, extractable text, language, and
   linked-media dependence. Nine reviews in this dataset scored a broken input.
5. **Prioritise the weak genres** — blogs at 3.50 and toolkits at 3.89 against
   4.58 for journal articles.

### How to make the analysis better

The measurement is currently weaker than the thing it measures. In order of
payoff:

1. **Get more double coding.** 33 of 198 articles have two or more ratings.
   This one constraint is why every interval in this report is wide, and it is
   the only fix that improves all of them at once.
2. **Fix the queue, not the raters.** 13 accounts hold a 20-article queue and
   have submitted nothing. The shortfall is onboarding and follow-up, not
   throughput.
3. **Stop assigning purely at random.** The sampler draws independently per
   rater, so overlap is accidental (§1). Deliberately routing the same articles
   to 2–3 raters would build the overlap set directly instead of hoping for it.
4. **Address the selection problem.** Assignment was random but completion was
   not, so the double-rated subset is ~16 points less scholarly than the
   unrated remainder — and non-scholarly sources draw more disagreement. The
   reliability figures are a **floor measured on the hard end of the corpus**,
   not a corpus-wide estimate. Stratifying future assignment by genre removes
   this caveat.
5. **Collapse the rubric** to one judgment plus a required note. Three
   collinear dimensions, two with ~zero reliability, cost rater effort and buy
   nothing.
6. **Use the AI as the second coder** on the seven facets where it is
   interchangeable, excluding `Audience`. The only affordable route to
   corpus-wide double coding.
7. **Double-code the comment themes.** All 73 notes were themed by a single
   reader, so that layer carries no reliability estimate — the one part of this
   analysis with an unmeasured error term.
8. **Train raters on the 4/5 boundary, or abandon it.** Abandoning is cheaper
   and the data supports it.

### The honest one-sentence framing

The summaries are good, and we can demonstrate that they are *acceptable* — but
we cannot yet defend a claim about any single summary, or about how good the
good ones are.

---

## 1. How summaries were assigned

From `site/server.mjs`:

```
listQueueableArticles()   every article with BOTH a .json and a .pdf
pickUnseen(userId, n)     shuffled(all.filter(not already queued)).slice(0, n)
shuffled()                Fisher-Yates with Math.random()
```

**Uniform random sampling without replacement, drawn per rater.** A new rater
is seeded with 20 articles (`QUEUE_INITIAL`); finishing all of them unlocks
"get more", which appends 5 (`QUEUE_STEP`). Draws are independent *across*
raters — nothing balances coverage, targets a fixed number of raters per
article, or stratifies by genre. **Overlap between raters is incidental**, a
birthday-problem by-product of independent draws from a 198-article pool. That
is why only a sixth of the corpus ended up double-rated: nothing was trying to
make that happen.

The data agrees with the code. Simulating the implied model (4000 draws
matching the observed queue sizes) against the real assignment pattern:

| assigned to | observed | model mean | 95% range | verdict |
| --- | --- | --- | --- | --- |
| 0 raters | 16 | 12.7 | [7, 19] | consistent |
| 1 rater | 36 | 36.8 | [28, 46] | consistent |
| 2 raters | 43 | 51.5 | [40, 63] | consistent |
| 3+ raters | 103 | 97.0 | [89, 105] | consistent |

---

## 2. Coverage: how many summaries got how many ratings

Denominator is the **198 articles eligible for assignment** (both `.json` and
`.pdf` present); all 198 have a generated summary.

**Primary analysis set** (confounded reviews excluded):

| human ratings | articles | share |
| --- | --- | --- |
| **0** | **85** | 42.9% |
| **1** | **80** | 40.4% |
| **2** | **27** | 13.6% |
| **3** | 4 | 2.0% |
| **4** | 2 | 1.0% |

→ **0: 85  1: 80  2: 27  3+: 6.** Usable for reliability (≥2 raters): **33**.

Including the 13 confounded reviews: 0: 78, 1: 84, 2: 27, 3+: 9 (36 usable).
Taxonomy codings: 0: 79, 1: 82, 2: 28, 3+: 9 (37 usable).

### Assignment was random. Completion was not.

30 accounts hold a queue and **13 of them submitted nothing at all**. The idle
queues are the entire coverage shortfall — those articles were assigned, just
never rated. So the double-rated subset is selected by *which raters finished*,
not by random assignment, and that is a genuine threat to the IRR estimate.

| group | n | scholarly share |
| --- | --- | --- |
| 0 ratings | 85 | 80% |
| 1 rating | 80 | 66% |
| 2+ ratings (the IRR set) | 33 | **58%** |

The IRR set is **~16 points less scholarly** than the articles that went
unrated (permutation p = 0.090 — suggestive, not established). Non-scholarly
sources score lower and draw more disagreement, so the reliability
coefficients below are measured on the *harder* end of the corpus. **Treat them
as a floor, not as a corpus-wide point estimate.** Scores themselves do not
differ significantly between singly- and multiply-rated articles (4.49 vs
4.38, p = 0.42).

---

## 3. The scale

Summary quality is a **five-point ordinal rubric with named levels**, presented
as radio buttons with the definition on hover (`site/public/app.js`,
`renderOverallQualityForm`):

| score | label | meaning |
| --- | --- | --- |
| 1 | Unusable | Substantially misrepresents the article |
| 2 | Poor | Significant errors, distortions or omissions |
| 3 | Adequate | Accurate on main points; omits important nuance |
| 4 | Good | Accurate on arguments, methods, findings; minor omissions |
| 5 | Excellent | Effective stand-in for reading the full article |

Raters also score three 1–5 dimensions — `accuracy`, `coverage`, `clarity` —
defined in `site/public/summary_quality_rubric.md` (rubric
`gbls_summary_quality` v2.0.0 on every human review, so no mixed-rubric
contamination).

### How the ratings fell (primary set)

```
1 Unusable    n=  0   0.0%
2 Poor        n=  6   3.9%  ##
3 Adequate    n= 11   7.1%  ###
4 Good        n= 47  30.5%  ############
5 Excellent   n= 90  58.4%  #######################
```

Mean 4.44, median 5, sd 0.79. **89% of ratings are 4 or 5.** That ceiling is
the most important fact about this dataset: good news about the pipeline, and
the reason the reliability statistics look as they do.

---

## 4. Summary quality reliability

33 articles carry two or more primary-set raters (27 with two, 4 with three, 2
with four). Everything below rests on that overlap set, hence the wide
intervals.

| target | Krippendorff α (ordinal) | 95% CI | ICC(1) | ICC(1, k̄) | between-article variance |
| --- | --- | --- | --- | --- | --- |
| **overall** | **0.192** | [−0.10, 0.47] | 0.158 | 0.296 | 0.53 |
| accuracy | 0.059 | [−0.23, 0.34] | −0.067 | −0.163 | 0.40 |
| coverage | **−0.096** | [−0.34, 0.15] | −0.075 | −0.184 | 0.40 |
| clarity | 0.147 | [−0.14, 0.42] | 0.141 | 0.270 | 0.52 |

Read `coverage` carefully: a negative coefficient means **two raters scoring the
same summary agree less than two raters scoring different summaries.** On
coverage the rating carries no information about the summary.

**The rater is half the measurement.** Between-article variance is 53% of the
total for the overall score. Rater means (primary set, raters with ≥10
reviews):

| rater | n | mean | vs grand mean (4.44) |
| --- | --- | --- | --- |
| R08 | 19 | 4.00 | −0.44 |
| R13 | 20 | 4.20 | −0.24 |
| R09 | 21 | 4.24 | −0.20 |
| R11 | 11 | 4.36 | −0.07 |
| R14 | 20 | 4.60 | +0.16 |
| R07 | 23 | 4.61 | +0.17 |
| R10 | 17 | 4.88 | +0.45 |

The same summary handed to R08 and to R10 would be expected to differ by nearly
a full point on identity of rater alone.

**Consequence.** Spearman-Brown on ICC(1) = 0.158: reaching a defensible 0.70
needs **~12 raters per article**, 0.80 needs ~21. Not achievable. **Do not
publish a per-article mean summary score.**

### The three dimensions are one dimension

r(accuracy, coverage) = 0.81, r(accuracy, clarity) = 0.79,
r(coverage, clarity) = 0.78, and **all three are identical in 67% of reviews.**
With two of the three at ~0 or negative reliability, reporting them separately
is not defensible.

---

## 5. Where on the scale does reliability exist?

Testing each binary cut point separately:

| cut | observed agreement | chance | **Gwet AC1** | 95% CI | share above |
| --- | --- | --- | --- | --- | --- |
| 1 vs 2+ | 1.00 | 0.00 | **1.000** | [1.00, 1.00] | 100% |
| ≤2 vs 3+ | 0.90 | 0.09 | **0.894** | [0.75, 0.98] | 95% |
| ≤3 vs 4+ | 0.81 | 0.23 | **0.757** | [0.53, 0.91] | 86% |
| ≤4 vs 5 | 0.59 | 0.49 | **0.184** | [−0.12, 0.52] | 57% |

**Reliability lives at the bottom of the scale and dies at the top.** Raters
agree perfectly that nothing here is Unusable, strongly on "at least adequate",
substantially on "acceptable" — and **not at all on Good vs Excellent.** The
4/5 boundary is noise: AC1 = 0.18, CI straddling zero.

### Testing the proposed three-level scheme

| scheme | levels | α (nominal) | α (ordinal) | **AC1** | 95% CI |
| --- | --- | --- | --- | --- | --- |
| raw 1–5 | 4 | 0.058 | 0.192 | 0.317 | [0.10, 0.54] |
| **not-acceptable (1–3) / acceptable (4) / excellent (5)** | 3 | 0.113 | 0.200 | **0.284** | [0.05, 0.54] |
| **acceptable (≥4) vs not** | 2 | 0.202 | 0.202 | **0.757** | [0.53, 0.91] |
| excellent (5) vs not | 2 | 0.149 | 0.149 | 0.184 | [−0.12, 0.52] |

**The three-level scheme does not work: AC1 = 0.284, CI [0.05, 0.54].** It is
barely better than the raw five-point scale and far worse than the two-level
collapse. The pairwise breakdown shows why:

```
NotAcceptable / NotAcceptable    2    4%
NotAcceptable / Acceptable       4    8%
NotAcceptable / Excellent        6   12%   <- opposite verdicts
Acceptable    / Acceptable       4    8%
Acceptable    / Excellent       17   33%   <- the 4/5 coin flip
Excellent     / Excellent       18   35%
                        same level: 47%
                        off by one: 41%
                        off by two: 12%
```

Splitting 4 from 5 imports the unreliable boundary and contributes the largest
disagreement cell (33%). Keeping 3 inside "not acceptable" also costs: 12% of
pairs land on *opposite ends* of the three-level scale, because one rater's
Adequate is another's Excellent.

**Recommendation: use two levels — acceptable (4–5) vs not (1–3) — at
AC1 = 0.757.** That is substantial agreement and the only defensible collapse
in the table. If a quality tier is needed for triage, derive it from
*agreement* rather than from the mean: all raters ≥4, all raters ≤3, or
disagreed (the set needing adjudication).

Note the α/AC1 divergence: for the two-level scheme α = 0.202 while
AC1 = 0.757. That is α's known collapse under an 86% base rate, not a
contradiction. AC1 is the correct statistic here; see `analysis/README.md`.

---

## 6. Taxonomy reliability

167 human codings, 14 coders, 119 articles; 37 articles have ≥2 coders.
`α_set` uses Jaccard set distance (credits partial overlap on multi-select);
`α_nom` demands an identical set.

| facet | **α_set** | 95% CI | α_nom | AC1 | exact | any overlap | mean selections | band |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Game_Format | **0.503** | [0.34, 0.63] | 0.371 | 0.368 | 35% | 68% | 1.28 | moderate |
| Primary_Methodology | **0.501** | [0.35, 0.63] | 0.392 | 0.437 | 41% | 65% | 1.22 | moderate |
| Evidence_Type | **0.493** | [0.34, 0.65] | 0.454 | 0.511 | 49% | 62% | 1.13 | moderate |
| Source_Type | **0.476** | [0.32, 0.62] | 0.385 | 0.532 | 51% | 68% | 1.08 | moderate |
| Service_Area | 0.420 | [0.29, 0.54] | 0.267 | 0.327 | 30% | 70% | 1.49 | moderate |
| Library_Context | 0.353 | [0.16, 0.52] | 0.332 | 0.391 | 38% | 46% | 1.13 | fair |
| Intended_Outcome | **0.303** | [0.16, 0.42] | 0.157 | 0.207 | 19% | 65% | 1.52 | fair |
| Audience | **0.262** | [0.10, 0.40] | 0.184 | 0.254 | 27% | 51% | 1.59 | fair |

Pooled across all eight: α_set = 0.506, α_nom = 0.395.

- **Usable with adjudication** (α_set ≈ 0.48–0.50): `Game_Format`,
  `Primary_Methodology`, `Evidence_Type`, `Source_Type`. Report as adjudicated
  values, never single-coder values.
- **Not usable quantitatively**: `Audience` (0.26) and `Intended_Outcome`
  (0.30). Two coders pick the same audience set about a quarter of the time.
- **`Library_Context` is a definitional failure, not a judgment one.** Only 46%
  of coder pairs share even one value — the lowest overlap of any facet. The
  confusion table shows `non_library_context` vs `unspecified_library_context`
  (14 cases) and `public_library` vs `multiple_library_types` (9). Coders are
  disagreeing about the codebook, not about the articles.

### Multi-select is not the cause

| facet | α_set (multi) | α_nom (single label) | change |
| --- | --- | --- | --- |
| Audience | 0.262 | 0.309 | +0.047 |
| Intended_Outcome | 0.303 | 0.210 | **−0.093** |
| Service_Area | 0.420 | 0.355 | −0.065 |
| Game_Format | 0.503 | 0.558 | +0.055 |

Forcing a single choice does not rescue the weak facets — `Intended_Outcome`
gets *worse*. **The disagreement is conceptual**: coders read "who is this for"
and "what is it trying to achieve" differently. A select-one control will not
fix it; clearer definitions and fewer, better-separated values will.

### The AI coder is interchangeable on 7 of 8 facets

| facet | humans only | humans + AI | AI vs human | verdict |
| --- | --- | --- | --- | --- |
| Primary_Methodology | 0.501 | 0.523 | **0.555** | AI *improves* reliability |
| Game_Format | 0.503 | 0.480 | 0.481 | interchangeable |
| Source_Type | 0.476 | 0.465 | 0.436 | interchangeable |
| Evidence_Type | 0.493 | 0.441 | 0.423 | interchangeable |
| Library_Context | 0.353 | 0.349 | 0.352 | interchangeable |
| Intended_Outcome | 0.303 | 0.273 | 0.270 | interchangeable |
| Service_Area | 0.420 | 0.327 | 0.307 | degraded |
| **Audience** | 0.262 | 0.080 | **0.043** | **not usable** |

Qwen3.7b (227 codings, all 2026-06-28) disagrees with humans no more than
humans disagree with each other on seven facets, and on `Primary_Methodology`
adding it *raises* agreement. It collapses on `Audience` because it defaults to
`general_public` (22 cases where humans said `not_applicable`, 15 where they
said `educators`).

This is the strongest practical finding in the study: **the AI can serve as the
second coder** on the facets that matter, the only realistic path to
double-coding a corpus where 165 of 198 articles currently have fewer than two
human ratings.

### The `had_issues` flag is valid

Coders who flagged an article averaged **4.00** on summary quality (n = 14)
versus **4.49** unflagged (n = 139). Still a usable triage signal, though the
gap narrows on the primary set — several of the flagged articles were the ones
with broken source PDFs, and those reviews are now excluded.

---

## 7. Fabrication versus omission

The central question for a summarisation pipeline: when raters punish a
summary, is it for *inventing* or for *leaving out*?

| criticism type | n | mean score |
| --- | --- | --- |
| summary **adds** something not in the source | 27 | **3.41** |
| summary **leaves something out** | 9 | **4.22** |

**Omission scores +0.81 points higher, permutation p = 0.0174.**

Fabrication-type themes are `inflation_false_scholarliness`,
`overstatement_of_claims`, `factual_error_numbers` and
`attribution_authorship_error`; omission-type is `omission_missing_content`,
with reviews carrying both counted as fabrication. Definitions live in
`load.py` (`FABRICATION_THEMES`, `OMISSION_THEMES`).

**Raters forgive an incomplete summary and punish an invented one. Precision
matters more than recall for this instrument** — a prompt change that trades
coverage for restraint is a net win, and the reverse is a net loss.

The dominant fabrication mode, and the most statistically solid negative theme
(n = 14, p = 0.007), is **imposing a research-paper frame on a source that has
none**. The pipeline applies a Purpose / Methods / Findings / Implications
scaffold to link lists, booklists, news reports and promotional pieces, and
manufactures findings and implications that do not exist:

> "The summary is creating a grandiose version of this paper. The paper is a
> two page resource link list for a game."

> "The source is a news report, but the summary leads the reader to assign a
> higher degree of epistemic or scholarly value by claiming or involving the
> 'findings' and 'implications' subsections."

> "This summary creates a lot of dialog for a document that is mostly links…
> they did not define these terms, they list them as things to look into."

A related mode is the invented library takeaway — a closing sentence asserting
an application the source never makes:

> "Not sure how confident I would be in saying that this 'document serves as an
> example for how librarians engage with gaming culture'… I wondered if that
> was up to AI interpretation."

---

## 8. Genre is the real driver

| source type | n | mean |
| --- | --- | --- |
| blog or web article | 8 | 3.50 |
| toolkit or guidance document | 18 | 3.89 |
| professional publication | 25 | 4.36 |
| peer-reviewed journal article | 83 | **4.58** |
| unpublished document | 4 | 4.75 |
| conference paper | 5 | **4.80** |

Collapsed: **scholarly 4.60 (n=94) vs everything else 4.18 (n=60), difference
+0.41 points, permutation p = 0.0018.** The note-leaving rate tells the same
story — 29% on scholarly sources versus **55%** on everything else.

This reframes the whole result. The pipeline is not uniformly "good with a weak
tail"; it is **excellent on the genre it was designed for and systematically
poor on everything else.** The failure is architectural: a structured-abstract
scaffold cannot represent a document that has no methods, no findings and no
argument. Making that scaffold conditional on source type is the cheapest
high-value fix in the project, and it addresses the fabrication finding in §7
at the same time — the two are the same defect seen from different angles.

### Commenting is itself a signal

| | n | mean score |
| --- | --- | --- |
| wrote a note | 60 | 4.00 |
| wrote nothing | 94 | 4.71 |

Difference +0.71 points, p < 0.0001, and note length correlates negatively with
score (r = −0.45): **the worse the summary, the more the rater writes.**
Silence is closer to approval than to indifference, which means the comment
corpus is a near-complete census of the problems.

---

## 9. What was excluded, and why

`00_clean_data.py` writes `data/clean/exclusions.csv`, one row per dropped
rating with a reason. Nothing is ever removed from `data/raw/`.

| rule | n | treatment |
| --- | --- | --- |
| `R1_instrument_test` | 40 | hard exclusion |
| `R5_rater_could_not_judge` | 9 | flagged, excluded from primary |
| `R6_rater_not_independent` | 4 | flagged, excluded from primary |

**R1 — instrument tests (40 rows).** The project lead's 20 reviews and 20
codings, submitted while building the tool between 2026-06-26 and 2026-10-08
and confirmed on 2026-12-08 to be tests rather than ratings. Deleted from
production that day. Ten articles lost their only human rating as a result.

**R5 and R6 — the 16 "not the summary's fault" reviews.** These were reported
earlier as one group. They are not homogeneous, and splitting them matters:

| group | n | mean score | excluded? |
| --- | --- | --- | --- |
| source defect / language barrier / effort limits | 9 | **2.78** | **yes** |
| rater is an author or domain expert | 4 | **4.50** | **yes** |
| citation metadata complaint | 6 | 3.83 | **no — kept** |

- *Could not judge* (9 reviews, mean 2.78). The rater states outright that they
  could not evaluate the summary against the source: a PDF containing only page
  one, a Spanish-language article no available rater reads, a document whose
  substance lives in an unwatched Twitch VOD. The score measures a broken
  input, so it is excluded. One such review scored 1 while saying *"The tool did
  a great job of summarizing the first page, but it's obvious that much of the
  article is missing."*
- *Not independent* (4 reviews, mean 4.50). The rater authored or is a domain
  expert on the source. Not an independent judge, and the bias runs upward, so
  excluded.
- *Citation metadata* (6 reviews, mean 3.83). Out of scope for summary quality,
  but the rater still judged the summary. **All six come from a single rater**,
  so dropping them would remove that rater's voice and skew the rater mix —
  a worse distortion than the one it would fix. Kept, marked in the `confound`
  column so any analysis can drop them with one flag.

**Sensitivity.** Mean overall is 4.44 on the primary set (154 reviews) versus
4.35 with all 167 included — a +0.09 shift. The exclusions remove mostly low
scores, so they nudge the headline up; the reliability figures all move in the
conservative direction (overall α 0.208 → 0.192). Both sets are available:
`load_reviews()` for primary, `load_reviews(include_flagged=True)` for
sensitivity.

---

## 10. What to do

In cost order, cheapest first:

1. **Report acceptability (4–5 vs 1–3), not means.** AC1 = 0.757 is
   defensible; the per-article mean and the three-level scheme are not.
2. **Render the lexicon option descriptions as tooltips.** The text already
   exists in `site/public/lexicon.json` and is simply not shown. Reviewers
   asked for it directly, and `Library_Context`'s 46% overlap is a codebook
   comprehension problem.
3. **Add escape-hatch values.** `Evidence_Type` has no `none` /
   `not_applicable`, so coders route around it by abusing
   `Primary_Methodology: none` (its modal value at 21%). Add
   `resource_list_or_link_guide` — the lowest-scoring summary class and the
   most-cited taxonomy gap in one.
4. **Make the summary scaffold conditional on source type**, and forbid a
   library-application sentence where the source makes none. Highest-value
   single change: it addresses both the fabrication penalty (§7) and the
   +0.41-point genre gap (§8).
5. **Gate corpus intake** on PDF completeness, extractable text, language and
   linked-media dependence. Nine reviews in this dataset scored a broken input
   rather than a summary.
6. **Collapse the three rubric dimensions to one judgment plus a required
   note.** Two of three have ~0 or negative reliability and all three are
   r ≈ 0.80 collinear.
7. **Rebuild `Audience` and `Intended_Outcome`** with fewer, better-separated
   values before using them quantitatively.
8. **Use the AI as the second coder** on the seven facets where it is
   interchangeable, excluding `Audience`. With 165 of 198 articles below two
   human ratings, this is the one affordable route to corpus-wide double
   coding — and the only thing that would narrow every confidence interval in
   this report.
9. **Fix the queue, not the raters.** 13 accounts hold a 20-article queue and
   have submitted nothing. The coverage problem is onboarding and follow-up,
   not throughput.

## Files

| file | contents |
| --- | --- |
| **`NEXT_STEPS_2026-12-09.md`** | **current next steps, by dependency — supersedes `NEXT_STEPS.md`** |
| `NEXT_STEPS.md` | earlier inventory and critical path (pre-audit-run; kept for history) |
| **`MODEL_ROLES.md`** | **generator vs auditor: which model goes where, and self-preference** |
| **`QUALITY_CHECK_DISCOVERY.md`** | **how the human review found the fabrication defect, and why no automated check could** |
| **`LIMITATIONS_AND_FUTURE_WORK.md`** | **what the data does not support, and what would extend it** |
| **`JUDGE_SWEEP.md`** | **5 judges x 3 framings vs the pre-registered bar; nothing clears** |
| **`FEWSHOT_SCALING.md`** | **calibration improves ranking and degrades calibration; still fails** |
| **`AI_RUN_LOG.md`** | **the AI rating run: auditors, config, upstream quirks, what it can settle** |
| **`MODEL_STRATEGY.md`** | **which model for summaries, audits, the exhaustive review and RAG** |
| **`GENERATOR_DECISION.md`** | **which generator for the next round, and the genre-mix caveat** |
| **`STATUS_SUMMARY.md`** | **where the project stands: the four answers, and what to do next** |
| **`TRUST_AND_SYNTHESIS.md`** | **trusting the summaries, and verifying the review built from them** |
| **`METHOD.md`** | **the three-phase study design: claims, threats, and required sample sizes** |
| **`LOW_DATA_STRATEGY.md`** | **what is claimable with no further human data, and the recommended plan** |
| `sampling_and_coverage.csv` | assignment model test, rating-count ladder, IRR-set bias check |
| `summary_quality_reliability.csv` | α, ICC and AC1 for the overall score, each dimension, every binary cut and every collapse scheme |
| `taxonomy_reliability.csv` | per-facet α_set / α_nom / AC1, single-label comparison, AI-vs-human |
| `comment_themes.csv` | per-theme n, mean score, delta and permutation p |
| `power_and_design.csv` | key quantities for planning Phases 2 and 3 |
| `model_provenance.csv` | generator per arm, and auditor disjointness |
| `lowdata_strategy.csv` | the substitution benchmark, control counts, and Bayesian posteriors |
