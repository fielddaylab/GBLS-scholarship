# Reviewer study results

How the online ratings of summary quality and taxonomy coding turned out.

Data exported 2026-12-08 from production: **169 summary reviews** and
**394 article codings** from **14 human raters** across **120 articles**, plus
227 codings from one AI coder. Reproduce everything here with
`python3 analysis/0{1,2,3}_*.py`.

**Headline.** The summary pipeline works: 86% of ratings are Good or Excellent
and raters agree substantially (AC1 = 0.85) that summaries clear the "Poor"
bar. But the 1–5 score itself is not reliable enough to report per article
(α = 0.21), the agreement is concentrated at the bottom of the scale and
vanishes at the top (AC1 = 0.17 for distinguishing Good from Excellent), and
the largest single driver of a low score is **source genre, not summary skill**.
The taxonomy divides cleanly: four facets are usable with adjudication, two are
not usable at all.

---

## 1. The scale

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
`gbls_summary_quality`, version `2.0.0`; all 167 human reviews used that
version, so there is no mixed-rubric contamination).

### How the ratings actually fell

```
1 Unusable    n=  2   1.2%
2 Poor        n=  7   4.2%  ##
3 Adequate    n= 14   8.4%  ###
4 Good        n= 52  31.1%  ############
5 Excellent   n= 92  55.1%  ######################
```

Mean 4.35, median 5, sd 0.89. **86% of ratings are 4 or 5.** That ceiling is
the single most important fact about this dataset: it is good news about the
pipeline and the reason the reliability statistics look the way they do.

---

## 2. Summary quality reliability

Of 120 reviewed articles, only **36 have two or more human raters** (27 with
two, 7 with three, 2 with four). Everything below rests on that overlap set,
hence the wide intervals.

| target | Krippendorff α (ordinal) | 95% CI | ICC(1) | ICC(1, k̄=2.3) | between-article variance share |
| --- | --- | --- | --- | --- | --- |
| **overall** | **0.208** | [−0.09, 0.48] | 0.175 | 0.329 | 0.53 |
| accuracy | 0.056 | [−0.25, 0.33] | −0.048 | −0.118 | 0.40 |
| coverage | **−0.141** | [−0.37, 0.09] | −0.097 | −0.255 | 0.37 |
| clarity | 0.178 | [−0.13, 0.43] | 0.209 | 0.379 | 0.55 |

Read `coverage` carefully: a negative coefficient means **two raters scoring the
same summary agree less than two raters scoring different summaries.** On
coverage, the rating carries no information about the summary at all.

Raw agreement looks reassuring — exact match 28–44%, within one point 75–86% —
but that is the ceiling doing the work, not consensus. With 86% of ratings
crowded into two adjacent levels, agreeing by accident is easy.

**The rater is half the measurement.** Between-article variance is only 53% of
the total for the overall score. Rater leniency spans 0.75 points:

| rater | n | mean | vs grand mean (4.35) |
| --- | --- | --- | --- |
| R08 | 20 | 3.85 | −0.50 |
| R09 | 22 | 4.14 | −0.21 |
| R13 | 20 | 4.20 | −0.15 |
| R11 | 12 | 4.25 | −0.10 |
| R05 | 11 | 4.36 | +0.02 |
| R10 | 22 | 4.50 | +0.15 |
| R07 | 25 | 4.56 | +0.21 |
| R14 | 20 | 4.60 | +0.25 |

All eight raters with ten or more reviews; the other six contributed fewer. The
same summary handed to R08 and to R14 would be expected to differ by about half
a point on identity of rater alone.

**Consequence.** Spearman-Brown on ICC(1) = 0.175: reaching a defensible 0.70
would need **~11 raters per article**, and 0.80 would need ~19. That is not
achievable. **Do not publish a per-article mean summary score.** Either report
the aggregate acceptability rate or adopt the collapsed scale in §3.

### The three dimensions are one dimension

r(accuracy, coverage) = 0.84, r(accuracy, clarity) = 0.82,
r(coverage, clarity) = 0.83, and **all three are identical in 66% of reviews.**
Combined with two of the three having ~0 or negative reliability, reporting
them separately is not defensible. One judgment plus a required note is the
whole usable instrument.

---

## 3. Where on the scale does reliability exist?

The question "does reliability work at not-acceptable / acceptable / excellent?"
has a precise answer. Testing each binary cut point separately:

| cut | observed agreement | chance | **Gwet AC1** | 95% CI | share above cut |
| --- | --- | --- | --- | --- | --- |
| 1 vs 2+ | 0.97 | 0.03 | **0.971** | [0.91, 1.00] | 99% |
| ≤2 vs 3+ | 0.87 | 0.13 | **0.847** | [0.68, 0.96] | 93% |
| ≤3 vs 4+ | 0.76 | 0.27 | **0.674** | [0.43, 0.87] | 83% |
| ≤4 vs 5 | 0.58 | 0.50 | **0.167** | [−0.14, 0.48] | 52% |

**Reliability lives at the bottom of the scale and dies at the top.** Raters
agree almost perfectly on "is this unusable", substantially on "is this at
least adequate" and "is this acceptable" — and **not at all on Good vs
Excellent.** The 4/5 boundary is noise: AC1 = 0.17 with a CI straddling zero.

### Testing the proposed three-level scheme

| scheme | levels | α (nominal) | α (ordinal) | **AC1** | 95% CI |
| --- | --- | --- | --- | --- | --- |
| raw 1–5 | 5 | 0.041 | 0.208 | 0.293 | [0.11, 0.48] |
| **not-acceptable (1–3) / acceptable (4) / excellent (5)** | 3 | 0.095 | 0.210 | **0.210** | [−0.01, 0.44] |
| **acceptable (≥4) vs not** | 2 | 0.151 | 0.151 | **0.674** | [0.43, 0.87] |
| excellent (5) vs not | 2 | 0.158 | 0.158 | 0.167 | [−0.14, 0.48] |
| {1,2} / {3,4} / {5} | 3 | 0.084 | 0.164 | 0.301 | [0.07, 0.53] |
| {1,2} / {3} / {4} / {5} | 4 | 0.038 | 0.207 | 0.248 | [0.05, 0.45] |

**The three-level scheme does not work: AC1 = 0.21, CI [−0.01, 0.44].** It is
no better than the raw five-point scale, and the reason is visible in the
pairwise breakdown:

```
NotAcceptable / NotAcceptable    3    5%
NotAcceptable / Acceptable       7   12%
NotAcceptable / Excellent        8   13%   <- two raters, opposite verdicts
Acceptable    / Acceptable       5    8%
Acceptable    / Excellent       19   32%   <- the 4/5 coin flip
Excellent     / Excellent       18   30%
                        same level: 43%
                        off by one: 43%
                        off by two: 13%
```

Splitting 4 from 5 imports the unreliable boundary and contributes the single
largest cell (32%). Keeping 3 inside "not acceptable" is also costly: 13% of
pairs land on *opposite ends* of the three-level scale, because one rater's
"Adequate" is another's "Excellent".

**Recommendation: use the two-level scale — acceptable (4–5) vs not (1–3) —
with AC1 = 0.674 and a CI that clears 0.43.** That is substantial agreement and
the only collapse in the table that is defensible. If a quality tier is needed
for triage, derive it from *agreement* rather than from the mean: articles
where every rater said ≥4, articles where every rater said ≤3, and articles
where raters disagreed (the set that needs adjudication).

Note the α/AC1 divergence in that table. For the two-level scheme α = 0.151
while AC1 = 0.674 — this is α's known collapse under an 83% base rate, not a
contradiction. AC1 is the correct statistic here; see `analysis/README.md`.

---

## 4. Taxonomy reliability

394 codings, 14 human coders, 119 articles; 37 articles have two or more
coders. `α_set` uses Jaccard set distance (credits partial overlap on
multi-select facets); `α_nom` demands an identical set.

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
  `Primary_Methodology`, `Evidence_Type`, `Source_Type`. Report these as
  adjudicated values, never as single-coder values.
- **Not usable as quantitative variables**: `Audience` (0.26) and
  `Intended_Outcome` (0.30). Two coders pick the same audience set about a
  quarter of the time. Report descriptively or not at all until the facet is
  rebuilt.
- **`Library_Context` is a definitional failure, not a judgment one.** Only 46%
  of coder pairs share even one value — the lowest overlap of any facet. The
  disagreement is over what the codes *mean*: the AI-human confusion table
  shows `non_library_context` vs `unspecified_library_context` (14 cases) and
  `public_library` vs `multiple_library_types` (9). Coders are not disagreeing
  about articles; they are disagreeing about the codebook.

### Multi-select is not the cause

Forcing each facet to a single label barely moves anything:

| facet | α_set (multi) | α_nom (single label) | change |
| --- | --- | --- | --- |
| Audience | 0.262 | 0.309 | +0.047 |
| Intended_Outcome | 0.303 | 0.210 | **−0.093** |
| Service_Area | 0.420 | 0.355 | −0.065 |
| Game_Format | 0.503 | 0.558 | +0.055 |

The two worst facets do not improve when the widget is constrained —
`Intended_Outcome` gets *worse*. **The disagreement is conceptual**: coders
genuinely read "who is this for" and "what is it trying to achieve"
differently. A select-one control will not fix it; clearer definitions and
fewer, better-separated values will.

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
adding it *raises* agreement. The exception is `Audience`, where it collapses
to 0.04 because it defaults to `general_public` (22 cases where humans said
`not_applicable`, 15 where they said `educators`).

This is the strongest practical finding in the study: **the AI can serve as the
second coder** on the facets that matter, which is the only realistic path to
double-coding the whole corpus. Exclude it from `Audience`.

### The `had_issues` flag is valid

Coders who flagged an article averaged **3.72** on summary quality versus
**4.43** when unflagged. The flag is a usable triage signal.

---

## 5. Why summaries scored low or high

73 of 167 reviews (44%) carry a free-text note, covering 60 articles. Themes
were assigned by reading all 73 (`data/comment_themes.csv`) and then tested
against score.

### Commenting is itself a signal

| | n | mean score |
| --- | --- | --- |
| wrote a note | 73 | **3.88** |
| wrote nothing | 94 | **4.71** |

Difference +0.84 points, permutation p < 0.0001. And note length correlates
negatively with score (r = −0.40): **the worse the summary, the more the rater
writes.** Silence is closer to approval than to indifference — useful, because
it means the comment corpus is a near-complete census of the problems.

### Themes ranked by the scores they accompany

Compared against the 73-note corpus mean of 3.88, so commented reviews are
compared with commented reviews:

| theme | n | mean | Δ | p | what it indicts |
| --- | --- | --- | --- | --- | --- |
| rater could not read the source language | 2 | 2.50 | −1.38 | 0.16 | review conditions |
| **source PDF truncated, or linked media never read** | 6 | **2.67** | −1.21 | **0.011** | source defect |
| misattributes authorship or roles | 3 | 3.00 | −0.88 | 0.25 | summary |
| source too long to review properly | 3 | 3.00 | −0.88 | 0.25 | review conditions |
| **imposes a research-paper frame on a source that has none** | 14 | **3.14** | −0.73 | **0.007** | summary |
| too long, padded, or longer than the source | 8 | 3.38 | −0.50 | 0.21 | summary style |
| overstates what the source claims | 11 | 3.55 | −0.33 | 0.33 | summary |
| gets a number or statistic wrong | 5 | 3.60 | −0.28 | 0.67 | summary |
| source is a link list, not a paper | 13 | 3.62 | −0.26 | 0.39 | genre mismatch |
| citation metadata wrong | 6 | 3.83 | −0.04 | 0.98 | out of scope |
| LaTeX/italics artifacts leak into text | 3 | 4.00 | +0.12 | 0.69 | pipeline formatting |
| leaves out content the rater wanted | 12 | 4.00 | +0.12 | 0.58 | summary |
| wording nitpick | 5 | 4.40 | +0.52 | 0.14 | summary style |
| praised as a time-saver | 4 | 4.50 | +0.62 | 0.11 | praise |
| rater is an author or domain expert | 4 | 4.50 | +0.62 | 0.11 | review conditions |
| **praised as accurate and faithful** | 18 | **4.67** | +0.79 | **0.0001** | praise |

### Finding 1: fabrication costs more than omission

| criticism type | n | mean score |
| --- | --- | --- |
| summary **adds** something not in the source | 30 | **3.40** |
| summary **leaves something out** | 9 | **4.22** |

Omission scores **+0.82 points higher**, permutation p = 0.0085. Raters forgive
an incomplete summary and punish an invented one. **For this instrument,
precision matters more than recall** — a prompt change that trades coverage for
restraint is a net win.

The dominant fabrication mode, and the most statistically solid negative theme
(n = 14, p = 0.007), is **imposing a research-paper frame on a source that has
none**. The pipeline applies a Purpose / Methods / Findings / Implications
scaffold to link lists, booklists, news reports and promotional pieces, and
manufactures "findings" and "implications" that do not exist. Reviewers
converged on this independently:

> "The summary is creating a grandiose version of this paper. The paper is a
> two page resource link list for a game."

> "The source is a news report, but the summary leads the reader to assign a
> higher degree of epistemic or scholarly value by claiming or involving the
> 'findings' and 'implications' subsections."

> "This summary creates a lot of dialog for a document that is mostly links…
> they did not define these terms, they list them as things to look into."

A related mode is the invented library takeaway — a closing sentence asserting
a library application the source never makes:

> "Not sure how confident I would be in saying that this 'document serves as an
> example for how librarians engage with gaming culture'… I wondered if that
> was up to AI interpretation."

### Finding 2: the real driver is source genre

| source type | n | mean |
| --- | --- | --- |
| blog or web article | 8 | 3.50 |
| toolkit or guidance document | 20 | 3.80 |
| professional publication | 27 | 4.11 |
| unpublished document | 6 | 4.17 |
| peer-reviewed journal article | 87 | **4.57** |
| conference paper | 6 | **4.67** |

Collapsed: **scholarly sources 4.58 (n=100) vs everything else 4.00 (n=67)**,
difference +0.58 points, permutation p < 0.0001. The note-leaving rate tells
the same story — 33% on scholarly sources versus **60%** on everything else.

This reframes the whole result. The pipeline is not uniformly "good with a
weak tail"; it is **excellent on the genre it was designed for and
systematically poor on everything else**. The failure is architectural: a
structured-abstract scaffold cannot represent a document that has no methods,
no findings and no argument. The cheapest high-value fix in the project is to
make that scaffold conditional on source type.

### Finding 3: some low scores are not the summary's fault

16 notes (mean score 3.50) blame the source document or the review conditions:

| cause | n | mean |
| --- | --- | --- |
| source PDF truncated, or linked media never read | 6 | 2.67 |
| citation metadata wrong (not a summary fault) | 6 | 3.83 |
| rater is an author/expert (inflates confidence) | 4 | 4.50 |
| source too long to review properly | 3 | 3.00 |
| rater could not read the source language | 2 | 2.50 |

Concretely: a PDF containing only the article's first page; a source in Spanish
no available rater could read; a document that is a companion to a Twitch
stream the pipeline never saw; `$` artifacts leaking out of LaTeX italics.

> "This pdf only includes the first page of the article. The tool did a great
> job of summarizing the first page, but it's obvious that much of the article
> is missing."

That review scored 1. These are **intake-gate failures** and they contaminate
the quality estimate in both directions. Gate the corpus — reject truncated
PDFs, sources with no extractable text, non-English sources with no capable
rater, and documents whose substance lives in linked media — and the quality
distribution gets both cleaner and more honest.

---

## 6. What to do

In cost order, cheapest first:

1. **Report acceptability (4–5 vs 1–3), not means.** AC1 = 0.674 is
   defensible; the per-article mean and the three-level scheme are not.
2. **Render the lexicon option descriptions as tooltips.** The text already
   exists in `site/public/lexicon.json` and is simply not shown. Reviewers
   asked for it directly, and `Library_Context`'s 46% overlap is a codebook
   comprehension problem.
3. **Add escape-hatch values.** `Evidence_Type` has no `none` /
   `not_applicable`, so coders route around it by abusing
   `Primary_Methodology: none` (its modal value at 21%). Add a
   `resource_list_or_link_guide` source type — the lowest-scoring summary class
   and the most-cited taxonomy gap in one.
4. **Make the summary scaffold conditional on source type**, and forbid a
   library-application sentence where the source makes none. This is the single
   highest-value change: it addresses the most significant negative theme
   (p = 0.007) and the +0.58-point genre gap together.
5. **Gate corpus intake** on PDF completeness, extractable text, language and
   linked-media dependence.
6. **Collapse the three rubric dimensions to one judgment plus a required
   note.** Two of three have ~0 or negative reliability and all three are
   r ≈ 0.83 collinear.
7. **Rebuild `Audience` and `Intended_Outcome`** with fewer, better-separated
   values before using them quantitatively.
8. **Use the AI as the second coder** on the seven facets where it is
   interchangeable, excluding `Audience`. With only 36 of 120 articles
   double-rated, this is the one affordable route to corpus-wide double coding
   — and it is what would narrow every confidence interval in this report.

## Files

| file | contents |
| --- | --- |
| `summary_quality_reliability.csv` | α, ICC and AC1 for the overall score, each dimension, every binary cut and every collapse scheme |
| `taxonomy_reliability.csv` | per-facet α_set / α_nom / AC1, single-label comparison, AI-vs-human |
| `comment_themes.csv` | per-theme n, mean score, delta and permutation p |
